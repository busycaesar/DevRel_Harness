#!/usr/bin/env python3
"""Step 1 of a video edit: turn a video into a transcript and a numbered table of its sentences.

    python3 create_table.py VIDEO --out SHARED_DIR [--terms "Claude, Fedora"] [--model small.en]

Purely mechanical: the same video and options always give the same files. There is no judgment
here. Sections, roles and what to cut are decided later, in step 2.

Writes, in SHARED_DIR:
  transcript.json  every word with its start and end, in the video's time (reused if it exists)
  transcript.txt   one timestamped line per sentence
  table.json       the rows, for the other scripts
  table.md         the same rows, for reading
  frames/0001.jpg  a still from the middle of every row

Each row is one sentence: it ends at sentence punctuation, at a pause over 0.8 s, or after 40 words.
For every row, the table also measures the picture, from small grey frames taken twice a second:
  view     "screen" (a shared screen: large flat areas), "camera", or "mixed", with "from", "to" and
           "switch", the time it changes.
           Measured, not seen, so check the frame when it matters.
  motion   the share of the picture that changes between frames, on average: still (under 1%),
           some (1-5%) or lots (over 5%), such as scrolling, typing or moving
  change   the times where most of the picture changed at once, such as a new page or window

Needs ffmpeg. Transcription runs transcribe.py with pinned settings (local engine, temperature 0,
fixed beam), so it repeats exactly. Standard library otherwise.
"""
import argparse, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, RATE = 160, 90, 2           # analysis frames: 160x90 grey, twice a second
SCREEN_FLAT = 0.45                # share of flat pixels above which a frame is a shared screen
PIXEL_CHANGE = 12                 # grey levels a pixel must move to count as changed
SCENE_CHANGE = 0.5                # share of the picture that changes at once for a "change"
MAX_GAP, MAX_WORDS = 0.8, 40


def stamp(t):
    m, s = divmod(t, 60)
    h, m = divmod(int(m), 60)
    return f"{h}:{m:02d}:{s:04.1f}" if h else f"{int(m)}:{s:04.1f}"


def probe(path):
    out = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height,r_frame_rate:format=duration", "-of", "json", path],
        capture_output=True, text=True, check=True).stdout)
    st = out["streams"][0]
    num, _, den = st.get("r_frame_rate", "30/1").partition("/")
    return st["width"], st["height"], round(float(num) / float(den or 1), 3), float(out["format"]["duration"])


def transcribe(video, out_dir, model, terms):
    path = os.path.join(out_dir, "transcript.json")
    if os.path.exists(path):
        print(f"  reusing {path}", flush=True)
    else:
        cmd = [sys.executable, os.path.join(HERE, "transcribe.py"), video, "--engine", "local",
               "--model", model, "--out", out_dir]
        if terms:
            cmd += ["--terms", terms]
        if subprocess.run(cmd).returncode != 0:
            sys.exit("transcription failed")
    data = json.load(open(path, encoding="utf-8"))
    return data["words"], data.get("repairs", [])


def make_rows(words):
    rows, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if (nxt is None or w["w"][-1:] in ".?!" or nxt["start"] - w["end"] > MAX_GAP
                or len(cur) >= MAX_WORDS):
            rows.append(cur)
            cur = []
    return rows


def analysis_frames(video):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-an", "-vf",
                          f"fps={RATE},scale={W}:{H}:flags=area,format=gray", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    n = W * H
    return [raw[k * n:(k + 1) * n] for k in range(len(raw) // n)]


def flatness(f):
    flat = 0
    for y in range(0, H - 1):
        row, below = y * W, (y + 1) * W
        for x in range(0, W - 1):
            p = f[row + x]
            if abs(p - f[row + x + 1]) <= 1 and abs(p - f[below + x]) <= 1:
                flat += 1
    return flat / ((W - 1) * (H - 1))


def changed(a, b):
    return sum(1 for p, q in zip(a, b) if abs(p - q) > PIXEL_CHANGE) / len(a)


def picture_facts(frames):
    """Per analysis frame: is it a screen, and how much changed since the frame before."""
    views = ["screen" if flatness(f) >= SCREEN_FLAT else "camera" for f in frames]
    deltas = [0.0] + [changed(frames[k - 1], frames[k]) for k in range(1, len(frames))]
    return views, deltas


def row_facts(start, end, views, deltas):
    a, b = int(start * RATE), max(int(start * RATE) + 1, int(end * RATE) + 1)
    vs, ds = views[a:b], deltas[a + 1:b]
    if not vs:
        return {"view": "unknown"}, 0.0, []
    if all(v == vs[0] for v in vs):
        view = {"view": vs[0]}
    else:
        k = next(j for j in range(1, len(vs)) if vs[j] != vs[j - 1])
        view = {"view": "mixed", "from": vs[0], "to": vs[k], "switch": round((a + k) / RATE, 1)}
    motion = sum(ds) / len(ds) if ds else 0.0
    changes = [round((a + 1 + j) / RATE, 1) for j, d in enumerate(ds) if d >= SCENE_CHANGE]
    return view, motion, changes


def view_text(r):
    return f"mixed ({r['from']} to {r['to']} at {stamp(r['switch'])})" if r["view"] == "mixed" else r["view"]


def motion_label(m):
    return "still" if m < 0.01 else "some" if m <= 0.05 else "lots"


def save_frame(video, t, path):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1",
                    "-vf", "scale=480:-2", "-q:v", "4", "-fflags", "+bitexact", "-flags:v", "+bitexact",
                    path], check=True)


def main():
    ap = argparse.ArgumentParser(description="Turn a video into a transcript and a table of its sentences.")
    ap.add_argument("video")
    ap.add_argument("--out", required=True, help="the topic's shared folder")
    ap.add_argument("--model", default="small.en", help="faster-whisper model")
    ap.add_argument("--terms", default="", help="names and jargon to spell right")
    a = ap.parse_args()
    video = os.path.abspath(a.video)
    if not os.path.exists(video):
        sys.exit(f"Video not found: {video}")
    os.makedirs(a.out, exist_ok=True)
    width, height, fps, duration = probe(video)
    words, repairs = transcribe(video, a.out, a.model, a.terms)
    print("  measuring the picture...", flush=True)
    views, deltas = picture_facts(analysis_frames(video))
    frames_dir = os.path.join(a.out, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    rows = []
    for n, ids in enumerate(make_rows(words), 1):
        start, end = words[ids[0]]["start"], words[ids[-1]]["end"]
        view, motion, changes = row_facts(start, end, views, deltas)
        frame = f"frames/{n:04d}.jpg"
        save_frame(video, (start + end) / 2, os.path.join(a.out, frame))
        rows.append({"n": n, "first": ids[0], "last": ids[-1], "start": start, "end": end,
                     "text": " ".join(words[i]["w"] for i in ids), **view,
                     "motion": round(motion, 4), "motionLabel": motion_label(motion),
                     "changes": changes, "frame": frame})
    table = {"video": os.path.basename(video), "duration": duration, "width": width, "height": height,
             "fps": fps, "words": len(words), "settings": {"model": a.model, "terms": a.terms,
             "maxGap": MAX_GAP, "maxWords": MAX_WORDS, "screenFlat": SCREEN_FLAT}, "repairs": repairs,
             "rows": rows}
    with open(os.path.join(a.out, "table.json"), "w", encoding="utf-8") as fh:
        json.dump(table, fh, indent=1, ensure_ascii=False)
    md = [f"# Table: {table['video']}\n", f"{len(rows)} rows, {stamp(duration)} long. Times are in this video.\n",
          *[f"Transcript repaired at {stamp(r['start'])}-{stamp(r['end'])}: Whisper repeated \"{r['repeated']}\" "
            f"{r['times']} times; check what was said there.\n" for r in repairs],
          "| # | Time | Length | Words | View | Motion | Change | Frame |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['n']} | {stamp(r['start'])} | {r['end'] - r['start']:.1f}s | {r['text']} | {view_text(r)} "
                  f"| {r['motionLabel']} | {', '.join(stamp(t) for t in r['changes'])} | {r['frame']} |")
    with open(os.path.join(a.out, "table.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    print(f"{len(rows)} rows -> {os.path.join(a.out, 'table.json')}, table.md, frames/")


if __name__ == "__main__":
    main()
