#!/usr/bin/env python3
"""Measure an edit plan before it's rendered, for video-review-plan: what the viewer will hear, and
what was cut while the screen was changing.

    python3 check_plan.py EDIT.json PLAN/manifest.json --video VIDEO --table TABLE.json --out DIR

PLAN/manifest.json comes from render.py --plan, and VIDEO is the video the edit file's times refer
to. Purely mechanical: it finds the places to look at and never decides what is wrong.

Writes, in DIR:
  planned.md   only what the viewer will hear, in story order, with the time in the result. It says
               nothing about what was cut, so a reviewer can read it with fresh eyes
  facts.md     the same plan from the editor's side:
                 - sentences that share wording, which may be a retake or a repeat
                 - words that were cut, by row
                 - cuts where the screen changed, with a picture of each in cuts/
                 - silent parts that stay, which may be a wait
                 - joins where parts of the recording were put in another order
  cuts/NNN.jpg frames from just before, during and just after a cut, with the time of each. "NNN"
               is the cut's number in facts.md
  motion.json  the measurements, reused when the same cut is checked again

How the screen is measured: small grey frames, 4 a second, in a grid of 32x18 cells. A cell counts
as changed when over 2% of it did, which one typed letter or a moved cursor is enough for. Cells
that keep moving for a while before or after a cut are a webcam overlay, which can change place
during a recording, and are left out. For each cut:
  peak   the most cells that changed at once: a menu, a scroll or a new page is 30 or more
  jump   the cells that differ between the last frame before the cut and the first one after it,
         which is the jump the viewer sees
A cut is "large" when either one is large, and "small" when only something like a cursor moved.

Needs ffmpeg and Pillow (pip install pillow). Standard library otherwise.
"""
import argparse, io, json, math, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

try:
    from PIL import Image, ImageChops, ImageDraw, ImageFont
except ImportError:
    sys.exit("Pillow is missing: pip install pillow, or run this with "
             "uv run --no-project --python 3.12 --with pillow python -I check_plan.py ...")

W, H, CELL, FPS = 640, 360, 20, 4          # analysis frames, and the size of a cell in them
COLS, ROWS = W // CELL, H // CELL
PIXEL_CHANGE = 24                          # grey levels a pixel must move to count as changed
CELL_CHANGE = 5                            # of 255: the share of a cell's pixels that must change
KEY_GAP = 3.0                              # seconds between the key frames that show where a webcam is
KEY_SPAN = 16                              # how many of them to look at on each side of a cut
OVERLAY = 0.8                              # a cell that changes in this share of them is a webcam
LARGE_PEAK, LARGE_JUMP = 30, 12            # cells, of 576
MIN_CUT = 1.0                              # shorter cuts are ordinary pauses
LONG_CUT = 30.0                            # longer cuts are sampled at key frames only
SHARED_WORDS = 5                           # words in a row that two sentences must share
VERSION = 1                                # raise it when a measurement changes


def stamp(t):
    m, s = divmod(round(max(0.0, t), 1), 60)
    h, m = divmod(int(m), 60)
    return f"{h}:{m:02d}:{s:04.1f}" if h else f"{m}:{s:04.1f}"


def clean(w):
    return re.sub(r"[^\w']", "", w.lower())


def cell_text(s):
    return s.replace("|", "\\|")


# ---------- the picture ----------

def grab(video, start, end, skip):
    """Small grey frames of a stretch."""
    size = W * H
    p = subprocess.run(["ffmpeg", "-v", "error", "-threads", "2", "-skip_loop_filter:v", "all",
                        "-skip_frame:v", skip, "-ss", f"{max(0.0, start):.3f}", "-t", f"{end - start:.3f}",
                        "-i", video, "-an", "-vf", f"fps={FPS},scale={W}:{H}:flags=area,format=gray",
                        "-f", "rawvideo", "-"], capture_output=True)
    return [Image.frombytes("L", (W, H), p.stdout[k * size:(k + 1) * size]) for k in range(len(p.stdout) // size)]


def changed_cells(a, b):
    diff = ImageChops.difference(a, b).point([255 if v > PIXEL_CHANGE else 0 for v in range(256)])
    return [i for i, v in enumerate(diff.reduce(CELL).tobytes()) if v >= CELL_CHANGE]


def key_changes(video):
    """[time, cells that changed since the one before] for key frames all through the video."""
    size, out, prev = W * H, [], None
    with tempfile.TemporaryFile("w+") as log:
        p = subprocess.Popen(["ffmpeg", "-hide_banner", "-nostats", "-threads", "2", "-skip_frame:v", "nokey",
                              "-i", video, "-an", "-vf",
                              f"select='isnan(prev_selected_t)+gte(t-prev_selected_t\\,{KEY_GAP:g})',"
                              f"scale={W}:{H}:flags=area,format=gray,showinfo",
                              "-fps_mode", "passthrough", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=log)
        while True:
            data = p.stdout.read(size)
            if len(data) < size:
                break
            frame = Image.frombytes("L", (W, H), data)
            out.append(changed_cells(prev, frame) if prev else [])
            prev = frame
        p.wait()
        log.seek(0)
        times = [float(t) for t in re.findall(r"pts_time:([\d.]+)", log.read())]
    if p.returncode != 0 or len(times) < len(out):
        sys.exit("ffmpeg could not read the key frames")
    return [[t, cells] for t, cells in zip(times, out)][1:]


def overlay_at(keys, start, end):
    """The cells of a webcam overlay around a cut, with one cell of margin. Before and after are
    counted apart, so a webcam that changes place near the cut is found in both places."""
    busy = set()
    for side in ([c for t, c in keys if t <= start][-KEY_SPAN:], [c for t, c in keys if t > end][:KEY_SPAN]):
        counts = {}
        for cells in side:
            for i in cells:
                counts[i] = counts.get(i, 0) + 1
        if len(side) >= KEY_SPAN // 2:  # too few near the start or the end to tell
            busy |= {i for i, n in counts.items() if n >= OVERLAY * len(side)}
    return {(y + dy) * COLS + x + dx for y, x in (divmod(i, COLS) for i in busy)
            for dy in (-1, 0, 1) for dx in (-1, 0, 1) if 0 <= y + dy < ROWS and 0 <= x + dx < COLS}


def measure(video, start, end, overlay):
    """How the screen changes in a cut. "moments" are the times of the biggest changes."""
    if end - start > LONG_CUT:
        inside = grab(video, start, end, "nokey")
        step = (end - start) / max(1, len(inside))
        second = start  # the time of the second frame
        frames = grab(video, start - 0.3, start, "noref")[-1:] + inside + grab(video, end, end + 0.3, "noref")[:1]
    else:
        step = 1 / FPS
        # lined up so the first frame is just before the cut, and the last one is right after it
        first = end + 0.05 - math.ceil((end - start + 0.1) / step) * step
        second = first + step
        frames = grab(video, first, end + 0.1, "noref")
    if len(frames) < 2:
        return {"peak": 0, "jump": 0, "moving": 0.0, "moments": []}
    sizes = [sum(1 for i in changed_cells(a, b) if i not in overlay) for a, b in zip(frames, frames[1:])]
    jump = sum(1 for i in changed_cells(frames[0], frames[-1]) if i not in overlay)
    # the three biggest changes, spread out, so the picture shows different things
    moments, apart = [], max(0.5, (end - start) / 6)
    for k in sorted(range(len(sizes)), key=lambda k: -sizes[k]):
        t = min(end, max(start, second + k * step))
        if sizes[k] and len(moments) < 3 and all(abs(t - m) >= apart for m in moments):
            moments.append(round(t, 2))
    return {"peak": max(sizes), "jump": jump, "moving": round(sum(1 for s in sizes if s) * step, 1),
            "moments": sorted(moments)}


def picture(video, cut, path):
    """One image: just before the cut, up to three moments inside it, and just after."""
    shots = [("before", cut["start"] - 0.1)] + [("cut", t) for t in cut["moments"]] + [("after", cut["end"] + 0.1)]
    tiles = []
    for label, t in shots:
        p = subprocess.run(["ffmpeg", "-v", "error", "-threads", "2", "-ss", f"{max(0.0, t):.3f}", "-i", video,
                            "-frames:v", "1", "-vf", "scale=800:-2", "-c:v", "ppm", "-f", "image2pipe", "-"],
                           capture_output=True)
        if p.stdout:
            tiles.append((f"{label}  {stamp(t)}", Image.open(io.BytesIO(p.stdout)).convert("RGB")))
    if not tiles:
        return False
    w, h = tiles[0][1].size
    sheet = Image.new("RGB", (w * 2, (h + 30) * ((len(tiles) + 1) // 2)), "#111111")
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.load_default(22)
    except TypeError:  # Pillow before 10.1 has one size only
        font = ImageFont.load_default()
    for k, (label, img) in enumerate(tiles):
        x, y = (k % 2) * w, (k // 2) * (h + 30)
        draw.text((x + 8, y + 2), label, fill="#ffffff" if label[0] != "c" else "#ffb347", font=font)
        sheet.paste(img, (x, y + 30))
    sheet.save(path, quality=80)
    return True


# ---------- the words ----------

def sentences(words, gap=0.8):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if nxt is None or w["w"][-1:] in ".?!" or nxt["row"] != w["row"] or nxt["start"] - w["end"] > gap:
            out.append(cur)
            cur = []
    return out


def shared_wording(sents):
    """Pairs of sentences with the same run of words, and a phrase said twice inside one sentence."""
    seen, pairs = {}, {}
    for k, s in enumerate(sents):
        toks = [clean(w["w"]) for w in s]
        for i in range(len(toks) - SHARED_WORDS + 1):
            key = tuple(toks[i:i + SHARED_WORDS])
            if key in seen and (seen[key] != (k, i)):
                j, _ = seen[key]
                pairs.setdefault((j, k), " ".join(key))
            else:
                seen[key] = (k, i)
    for k, (a, b) in enumerate(zip(sents, sents[1:])):  # a restart: the next sentence opens the same way
        ta, tb = [clean(w["w"]) for w in a[:3]], [clean(w["w"]) for w in b[:3]]
        if len(ta) >= 2 and ta == tb:
            pairs.setdefault((k, k + 1), " ".join(ta))
    for k, s in enumerate(sents):  # "the array of the array of"
        toks = [clean(w["w"]) for w in s]
        for i in range(len(toks) - 2):
            if toks[i:i + 3] in [toks[j:j + 3] for j in range(i + 1, min(i + 9, len(toks) - 2))]:
                pairs.setdefault((k, k), " ".join(toks[i:i + 3]))
                break
    return sorted(pairs.items())


def main():
    ap = argparse.ArgumentParser(description="Measure an edit plan before it's rendered.")
    ap.add_argument("edit")
    ap.add_argument("manifest", help="the manifest.json that render.py --plan wrote")
    ap.add_argument("--video", required=True, help="the video the edit file's times refer to")
    ap.add_argument("--table", required=True, help="table.json, for the row numbers")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    spec = json.load(open(a.edit, encoding="utf-8"))
    plan = json.load(open(a.manifest, encoding="utf-8"))
    table = json.load(open(a.table, encoding="utf-8"))
    if not os.path.exists(a.video):
        sys.exit(f"Video not found: {a.video}")
    spans, speed, total = plan["kept_spans"], float(plan.get("speed", 1.0)), float(plan["source_seconds"])
    short = spec.get("format") == "short"
    words = [dict(w) for w in spec["words"]]
    for r in table["rows"]:
        for i in range(r["first"], min(r["last"] + 1, len(words))):
            words[i]["row"] = r["n"]
    for w in words:
        w.setdefault("row", 0)
        w["mid"] = (w["start"] + w["end"]) / 2

    starts, acc = [], 0.0  # where each kept span starts in the result
    for s, e in spans:
        starts.append(acc)
        acc += e - s

    def out_time(t):
        """A source time in the result: inside its span, or at the first span after it in the recording."""
        for (s, e), at in zip(spans, starts):
            if s <= t <= e:
                return (at + t - s) / speed
        later = [(s, at) for (s, _), at in zip(spans, starts) if s > t]
        return min(later)[1] / speed if later else acc / speed

    heard = [w for s, e in spans for w in words if s <= w["mid"] < e]
    heard_ids = {id(w) for w in heard}
    sents = sentences(heard)
    os.makedirs(os.path.join(a.out, "cuts"), exist_ok=True)

    md = ["# What the viewer will hear\n", f"{stamp(acc / speed)} long. Times are in the finished video.\n"]
    chapters = {round(t, 1): title for t, title in plan.get("chapters", [])}
    for s in sents:
        t = out_time(s[0]["mid"])
        for at in sorted(c for c in chapters if c <= t + 0.5):
            md.append(f"\n## {chapters.pop(at)}\n")
        md.append(f"- {stamp(t)} {' '.join(w['w'] for w in s)}")
    with open(os.path.join(a.out, "planned.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")

    # cuts: what lies between two kept spans in the recording
    ordered = sorted(spans)
    edges = [(0.0, ordered[0][0])] + [(p[1], q[0]) for p, q in zip(ordered, ordered[1:])] + [(ordered[-1][1], total)]
    cuts = [{"start": round(s, 3), "end": round(e, 3)} for s, e in edges if e - s >= MIN_CUT]
    if short:  # a short leaves out most of the video on purpose, so check only inside the picked parts
        cuts = [c for c in cuts if any(float(x) <= c["start"] and c["end"] <= float(y) for x, y in spec["ranges"])]
    st = os.stat(a.video)
    key = {"version": VERSION, "size": st.st_size, "mtime": int(st.st_mtime)}
    cache_path = os.path.join(a.out, "motion.json")
    cache = json.load(open(cache_path, encoding="utf-8")) if os.path.exists(cache_path) else {}
    if cache.get("video") != key:
        cache = {"video": key, "cuts": {}}
    todo = [c for c in cuts if f"{c['start']:.3f}-{c['end']:.3f}" not in cache["cuts"]]
    workers = max(1, min(4, (os.cpu_count() or 2) // 2))
    with ThreadPoolExecutor(workers) as pool:
        if "keys" not in cache:
            print("  looking for a webcam overlay...", flush=True)
            cache["keys"] = key_changes(a.video)
            with open(cache_path, "w", encoding="utf-8") as fh:
                json.dump(cache, fh)
        print(f"  measuring {len(todo)} cuts ({len(cuts) - len(todo)} already measured)...", flush=True)
        for c, m in zip(todo, pool.map(lambda c: measure(
                a.video, c["start"], c["end"], overlay_at(cache["keys"], c["start"], c["end"])), todo)):
            cache["cuts"][f"{c['start']:.3f}-{c['end']:.3f}"] = m
            with open(cache_path, "w", encoding="utf-8") as fh:  # after every cut, so a stopped run resumes
                json.dump(cache, fh)
        for c in cuts:
            c.update(cache["cuts"][f"{c['start']:.3f}-{c['end']:.3f}"])
            inside = [w for w in words if c["start"] <= w["mid"] < c["end"]]
            c["words"] = " ".join(w["w"] for w in inside)
            c["large"] = c["peak"] >= LARGE_PEAK or c["jump"] >= LARGE_JUMP
        cuts = [c for c in cuts if c["peak"] or c["jump"]]
        large, small = [c for c in cuts if c["large"]], [c for c in cuts if not c["large"]]
        for n, c in enumerate(large, 1):
            c["n"] = n
        for old in os.listdir(os.path.join(a.out, "cuts")):
            if re.fullmatch(r"\d{3}\.jpg", old):
                os.remove(os.path.join(a.out, "cuts", old))
        print(f"  saving pictures of {len(large)} cuts...", flush=True)
        list(pool.map(lambda c: picture(a.video, c, os.path.join(a.out, "cuts", f"{c['n']:03d}.jpg")), large))

    f = ["# Facts about the plan\n", plan.get("summary", "") + "\n"]
    f += [f"- Warning: {w}" for w in plan.get("warnings", [])]
    f += ["\n## Sentences that share wording\n", "Possible retakes, restarts or repeats. Many are fine.\n",
          "| In the result | Row | Words | In the result | Row | Words | Shared |", "|---|---|---|---|---|---|---|"]
    for (j, k), phrase in shared_wording(sents):
        cells = []
        for s in (sents[j], sents[k]):
            cells += [stamp(out_time(s[0]["mid"])), str(s[0]["row"]), cell_text(" ".join(w["w"] for w in s))[:160]]
        f.append("| " + " | ".join(cells + [phrase]) + " |")
    f += ["\n## Words that were cut\n", "| Row | In the recording | Cut | Kept from the same row |", "|---|---|---|---|"]
    picked = {int(r["n"]) for r in spec.get("rows", [])}
    for r in table["rows"]:
        if short and r["n"] not in picked:  # the person picked a short's rows
            continue
        ids = range(r["first"], min(r["last"] + 1, len(words)))
        gone = [words[i]["w"] for i in ids if id(words[i]) not in heard_ids]
        if gone:
            kept = " ".join(words[i]["w"] for i in ids if id(words[i]) in heard_ids)
            f.append(f"| {r['n']} | {stamp(r['start'])} | {cell_text(' '.join(gone))} | {cell_text(kept) or 'nothing'} |")
    f += [f"\n## Cuts where the screen changed: {len(large)}\n",
          f"Cuts of {MIN_CUT:g} second or more. Silent ones first need a look: nothing was said, so only the "
          "picture shows what was lost.\n",
          "| Cut | In the recording | In seconds | Length | Peak | Jump | Picture moved | In the result | Words cut |",
          "|---|---|---|---|---|---|---|---|---|"]
    for c in sorted(large, key=lambda c: (bool(c["words"]), c["start"])):
        f.append(f"| {c['n']:03d} | {stamp(c['start'])}-{stamp(c['end'])} | {c['start']:.2f}-{c['end']:.2f} "
                 f"| {c['end'] - c['start']:.1f}s | {c['peak']} | {c['jump']} | {c['moving']:.1f}s "
                 f"| {stamp(out_time(c['end']))} | {cell_text(c['words'])[:120] or 'silent'} |")
    f += [f"\n## Cuts with only small movement: {len(small)}\n",
          "Usually the cursor, but it can be typing, so look when the words around it are about typing or "
          "changing something.\n",
          "| In the recording | In seconds | Length | Peak | Jump | Words cut |", "|---|---|---|---|---|---|"]
    f += [f"| {stamp(c['start'])}-{stamp(c['end'])} | {c['start']:.2f}-{c['end']:.2f} | {c['end'] - c['start']:.1f}s "
          f"| {c['peak']} | {c['jump']} | {cell_text(c['words'])[:120] or 'silent'} |" for c in small]
    f += ["\n## Silent parts that stay\n",
          "Where nobody speaks for 1 second or more. \"Protected\" means a \"keep\" range covers it.\n",
          "| In the result | In the recording | Length | Protected |", "|---|---|---|---|"]
    keeps = [(float(s), float(e)) for s, e in spec.get("keep", [])]
    for (s, e), at in zip(spans, starts):
        t = s
        for w in [w for w in words if s <= w["mid"] < e] + [None]:
            stop = e if w is None else w["start"]
            if stop - t >= 1.0:
                guarded = any(x < stop - 0.1 and y > t + 0.1 for x, y in keeps)
                f.append(f"| {stamp((at + t - s) / speed)} | {stamp(t)}-{stamp(stop)} | {(stop - t) / speed:.1f}s "
                         f"| {'yes' if guarded else 'no'} |")
            t = t if w is None else max(t, w["end"])
    moves = [(p, q, at) for p, q, at in zip(spans, spans[1:], starts[1:]) if q[0] < p[1] - 0.01 or
             any(p[1] <= s and e <= q[0] for s, e in spans)]
    if moves:
        f += ["\n## Joins between moved parts\n", "| In the result | Recording jumps |", "|---|---|"]
        f += [f"| {stamp(at / speed)} | {stamp(p[1])} to {stamp(q[0])} |" for p, q, at in moves]
    with open(os.path.join(a.out, "facts.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(f) + "\n")
    silent = sum(1 for c in large if not c["words"])
    print(f"{len(large)} cuts where the screen changed ({silent} silent), {len(small)} with small movement")
    print(f"{os.path.join(a.out, 'planned.md')}, facts.md, cuts/")


if __name__ == "__main__":
    main()
