#!/usr/bin/env python3
"""Measure a finished video against the edit that made it, for video-review-final: is what the
viewer hears and sees what was meant?

    python3 check_video.py VIDEO --edit EDIT.json --manifest manifest.json --captions captions.srt \
        --transcript NEW/transcript.json --out DIR

NEW/transcript.json is a new transcript of VIDEO itself, made with transcribe.py --pieces, which
hears the stumbles a normal transcript tidies up, and another model than the recording's. Purely
mechanical: it finds the places to check and never decides what is wrong.

Writes, in DIR:
  heard.md     what the new transcript hears, with times, for a reviewer with fresh eyes
  facts.md     - problems a number can prove: length, sound and picture, black frames, loudness,
                 chapters, captions
               - words said twice that the recording's transcript doesn't have. Transcribers tidy up
                 stumbles, so these are often real, and nobody could have seen them in the plan
               - other words that differ from what was meant, close to a cut and elsewhere. A word
                 that lost its end often still reads whole here, because the transcriber guesses it:
                 check_edges.py is what finds those
               - fillers that are left, sentences that share wording, and long silences
  frames-N.jpg frames to look at: the start, the end, each chapter and every moment where the words
               are about a key, a token or a password; for a short, also both sides of every cut

Needs ffmpeg and Pillow (pip install pillow). Standard library otherwise.
"""
import argparse, bisect, difflib, io, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_plan import cell_text, clean, sentences, shared_wording, stamp  # noqa: E402 (also checks Pillow)
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

NEAR_CUT = 0.6                # seconds from a cut for a difference to be worth a listen
SAME_WORD = 0.7               # how alike two spellings must be to be the same word
FULL_SCAN = 300.0             # longer videos are checked for black at key frames and around cuts only
LOUDNESS = 1.5                # LU the loudness may be off its target
FILLERS = {"um", "uh", "uhm", "umm", "uhh", "er", "erm", "ah", "ahh", "hmm", "mm"}
PRIVATE = re.compile(r"\b(keys?|tokens?|passwords?|secrets?|credentials?|log ?in|sign ?in)\b", re.I)
SMALL = set("a an the to in on of at by for and or is are it this that these we i do does from with".split())
NUMBERS = {w: str(n) for n, w in enumerate("zero one two three four five six seven eight nine ten".split())}


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def pieces(words):
    """Single comparable words: "fine-tuning" is two, "three" is "3", and punctuation is gone."""
    out = []
    for w in words:
        for part in re.split(r"[-\s/]+", w["w"]):
            key = clean(part).replace("'", "")
            if key and key not in FILLERS:
                out.append({"key": NUMBERS.get(key, key), "text": part, "start": w["start"], "end": w["end"]})
    return out


def differences(meant, heard):
    """Stretches where the two don't say the same. Spelling, and where a word is split, don't count."""
    a, b = [w["key"] for w in meant], [w["key"] for w in heard]
    out = []
    for op, i, j, k, m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        x, y = "".join(a[i:j]), "".join(b[k:m])
        if x and y and difflib.SequenceMatcher(None, x, y, autojunk=False).ratio() >= SAME_WORD:
            continue
        inside = meant[i:j] or heard[k:m]
        # extra words that are also said right before or right after: a stumble or a restart
        extra, twice = b[k:m], False
        for n in range(len(extra), 0, -1):
            near = [b[max(0, k - n - 1):k], b[m:m + n + 1]]
            if len("".join(extra[:n])) > 3 and any(extra[x:x + n] == side[y:y + n] for side in near
                                                  for x in range(len(extra) - n + 1) for y in range(len(side) - n + 1)):
                twice = n >= 2 or len(extra) == 1
                break
        out.append({"twice": twice and m - k > j - i, "start": inside[0]["start"], "end": inside[-1]["end"], "meant": " ".join(w["text"] for w in meant[i:j]),
                    "heard": " ".join(w["text"] for w in heard[k:m]),
                    "around": " ".join(w["text"] for w in meant[max(0, i - 4):i]) + " [...] "
                              + " ".join(w["text"] for w in meant[j:j + 4])})
    return out


def confirmed(diffs, others):
    """The differences that the captions show as well. When the captions agree with what is heard,
    only the recording's transcript was wrong or badly timed, and the viewer gets the right thing."""
    out = []
    for d in diffs:
        mine = {clean(w) for w in (d["heard"] or d["meant"]).split()}
        side = "heard" if d["heard"] else "meant"
        if any(o["start"] < d["end"] + 2 and o["end"] > d["start"] - 2
               and mine & {clean(w) for w in o[side].split()} for o in others):
            out.append(d)
    return out


def read_srt(path):
    out = []
    for block in re.split(r"\n\s*\n", open(path, encoding="utf-8").read().strip()):
        m = re.search(r"(\d+):(\d+):(\d+)[,.](\d+) --> (\d+):(\d+):(\d+)[,.](\d+)\s*\n(.*)", block, re.S)
        if m:
            g = [int(x) for x in m.groups()[:8]]
            out.append((g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000, g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000,
                        " ".join(m[9].split())))
    return out


def black_parts(video, length, joins, pool):
    """[start, end] of every black picture. A flash comes from a cut, so that's where a long video is
    looked at frame by frame."""
    look = "scale=160:-2,blackdetect=d=0.03:pix_th=0.10:pic_th=0.95"

    def scan(before, start=0.0):
        log = run(["ffmpeg", "-hide_banner", "-nostats", "-threads", "2", "-skip_loop_filter:v", "all", *before,
                   "-i", video, "-an", "-vf", look, "-f", "null", "-"]).stderr
        return [(start + float(s), start + float(e))
                for s, e in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", log)]

    if length <= FULL_SCAN:
        return scan([])
    found = list(pool.map(lambda j: scan(["-ss", f"{max(0.0, j - 0.3):.3f}", "-t", "0.6"], max(0.0, j - 0.3)), joins))
    merged = []
    for s, e in sorted([x for part in found for x in part] + scan(["-skip_frame:v", "nokey"])):
        if merged and s <= merged[-1][1] + 0.1:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    return merged


def frame(video, t, width):
    p = subprocess.run(["ffmpeg", "-v", "error", "-threads", "2", "-ss", f"{max(0.0, t):.3f}", "-i", video,
                        "-frames:v", "1", "-vf", f"scale={width}:-2", "-c:v", "ppm", "-f", "image2pipe", "-"],
                       capture_output=True)
    return Image.open(io.BytesIO(p.stdout)).convert("RGB") if p.stdout else None


def sheets(video, shots, vertical, out, pool):
    """Labelled frames, several to an image. Returns the number of images."""
    width, cols, rows = (360, 4, 2) if vertical else (760, 2, 4)
    for old in os.listdir(out):
        if re.fullmatch(r"frames-\d+\.jpg", old):
            os.remove(os.path.join(out, old))
    images = list(pool.map(lambda s: frame(video, s[0], width), shots))
    tiles = [(label, t, img) for (t, label), img in zip(shots, images) if img]
    try:
        font = ImageFont.load_default(18)
    except TypeError:  # Pillow before 10.1 has one size only
        font = ImageFont.load_default()
    per = cols * rows
    for page in range(0, len(tiles), per):
        part = tiles[page:page + per]
        w, h = part[0][2].size
        sheet = Image.new("RGB", (w * cols, (h + 26) * ((len(part) + cols - 1) // cols)), "#111111")
        draw = ImageDraw.Draw(sheet)
        for k, (label, t, img) in enumerate(part):
            x, y = (k % cols) * w, (k // cols) * (h + 26)
            draw.text((x + 6, y + 3), f"{stamp(t)}  {label}"[:w // 9], fill="#ffffff", font=font)
            sheet.paste(img, (x, y + 26))
        sheet.save(os.path.join(out, f"frames-{page // per + 1}.jpg"), quality=82)
    return (len(tiles) + per - 1) // per


def main():
    ap = argparse.ArgumentParser(description="Measure a finished video against the edit that made it.")
    ap.add_argument("video")
    ap.add_argument("--edit", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--captions", help="the captions.srt of the render")
    ap.add_argument("--transcript", required=True, help="a new transcript.json of VIDEO itself")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if not os.path.exists(a.video):
        sys.exit(f"Video not found: {a.video}")
    spec = json.load(open(a.edit, encoding="utf-8"))
    made = json.load(open(a.manifest, encoding="utf-8"))
    heard = json.load(open(a.transcript, encoding="utf-8"))["words"]
    short, speed = made.get("format") == "short", float(made.get("speed", 1.0))
    os.makedirs(a.out, exist_ok=True)

    meant, joins, acc, before = [], [], 0.0, None
    for s, e in made["kept_spans"]:
        if before is not None and abs(s - before) > 0.02:
            joins.append(acc / speed)
        for w in spec["words"]:
            if s <= (w["start"] + w["end"]) / 2 < e:
                meant.append({"w": w["w"], "start": (acc + max(0, w["start"] - s)) / speed,
                              "end": (acc + min(e, w["end"]) - s) / speed})
        acc += e - s
        before = e

    def to_cut(start, end):
        k = bisect.bisect(joins, start)
        return min([max(0.0, start - j, j - end) for j in joins[max(0, k - 1):k + 2]] or [999.0])

    # what numbers can prove
    info = json.loads(run(["ffprobe", "-v", "error", "-show_entries",
                           "stream=codec_type,width,height,duration:format=duration", "-of", "json", a.video]).stdout)
    lengths = {s["codec_type"]: float(s.get("duration", 0)) for s in info["streams"]}
    size = next(((s["width"], s["height"]) for s in info["streams"] if s["codec_type"] == "video"), (0, 0))
    length = float(info["format"]["duration"])
    print("  watching and listening...", flush=True)
    with ThreadPoolExecutor(4) as pool:
        sound = pool.submit(run, ["ffmpeg", "-hide_banner", "-nostats", "-i", a.video, "-vn", "-af",
                                  "silencedetect=noise=-45dB:d=2,ebur128=framelog=quiet", "-f", "null", "-"])
        black, sound = black_parts(a.video, length, joins, pool), sound.result().stderr
        bad = [f"The plan warned: {w}" for w in made.get("warnings", [])
               if not re.search(r"^range |is outside the ranges", w)]
        if abs(length - float(made["seconds"])) > 0.5:
            bad.append(f"The video is {length:.1f} s but its manifest says {made['seconds']:.1f} s: they may not "
                       "belong together, so don't trust the rest")
        if "audio" not in lengths:
            bad.append("There is no sound")
        elif abs(lengths["audio"] - lengths["video"]) > 0.1:
            bad.append(f"Sound and picture differ by {abs(lengths['audio'] - lengths['video']):.2f} s at the end")
        limit = spec.get("max_seconds")
        if limit and length >= float(limit):
            bad.append(f"It is {length:.1f} s long; the limit is {float(limit):g} s")
        if short and size != (1080, 1920):
            bad.append(f"It is {size[0]}x{size[1]}, not 1080x1920")
        for s, e in black:
            bad.append(f"Black picture at {stamp(s)}, for {e - s:.2f} s")
        loud = re.findall(r"I:\s+(-?[\d.]+) LUFS", sound)
        target = float(spec.get("audio", {}).get("lufs", -16 if spec.get("style") == "podcast" else -14))
        if loud and abs(float(loud[-1]) - target) > LOUDNESS:
            bad.append(f"Loudness is {loud[-1]} LUFS; the target is {target:g}")
        chapters = [(float(t), title) for t, title in made.get("chapters", [])]
        if chapters:
            if chapters[0][0] > 0:
                bad.append("The first chapter doesn't start at 0:00")
            if len(chapters) < 3:
                bad.append("There are fewer than 3 chapters, so YouTube ignores them")
            for (s, title), (e, _) in zip(chapters, chapters[1:] + [(length, "")]):
                if e - s < 10:
                    bad.append(f"Chapter \"{title}\" is {e - s:.1f} s long; YouTube needs 10")
        captions = read_srt(a.captions) if a.captions and os.path.exists(a.captions) else []
        if not captions:
            bad.append("There are no captions to check")
        for (s, e, text), nxt in zip(captions, captions[1:] + [None]):
            if e > length + 0.1:
                bad.append(f"Caption at {stamp(s)} runs past the end of the video")
            if nxt and nxt[0] < e - 0.01:
                bad.append(f"Captions overlap at {stamp(nxt[0])}")
        cap_words = []
        for s, e, text in captions:  # a caption has one time, so its words are spread over it
            parts = text.split()
            cap_words += [{"w": w, "start": s + (e - s) * k / len(parts), "end": s + (e - s) * (k + 1) / len(parts)}
                          for k, w in enumerate(parts)]
        from_captions = differences(pieces(cap_words), pieces(heard))

        sents = sentences([dict(w, row=0) for w in heard])
        md, left = ["# What the viewer hears\n", f"{stamp(length)} long.\n"], list(chapters)
        for s in sents:
            while left and left[0][0] <= s[0]["start"] + 0.5:
                md.append(f"\n## {left.pop(0)[1]}\n")
            md.append(f"- {stamp(s[0]['start'])} {' '.join(w['w'] for w in s)}")
        open(os.path.join(a.out, "heard.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")

        diffs = differences(pieces(meant), pieces(heard))
        if cap_words:
            diffs = [d for d in diffs if d["twice"]] + confirmed([d for d in diffs if not d["twice"]], from_captions)
            diffs.sort(key=lambda d: d["start"])
        for d in diffs:
            d["cut"] = to_cut(d["start"], d["end"])
        twice = [d for d in diffs if d["twice"]]
        near = [d for d in diffs if not d["twice"] and d["cut"] <= NEAR_CUT]
        far = [d for d in diffs if not d["twice"] and d["cut"] > NEAR_CUT]
        row = lambda d: (f"| {stamp(d['start'])} | {d['start']:.2f}-{d['end']:.2f} | {cell_text(d['meant']) or '-'} "
                         f"| {cell_text(d['heard']) or '-'} | {cell_text(d['around'])} |")
        head = ["| Time | In seconds | Meant | Heard | Words around it |", "|---|---|---|---|---|"]
        f = ["# Facts about the finished video\n",
             f"{stamp(length)} long, {size[0]}x{size[1]}, {len(joins)} cuts, {len(captions)} captions, "
             f"{loud[-1] if loud else '?'} LUFS.\n", "## Problems the numbers show\n"]
        f += [f"- {b}" for b in bad] or ["None."]
        f += [f"\n## Said twice, and not in the recording's transcript: {len(twice)}\n",
              "Often a real stumble or restart. Listen again to each one.\n", *head]
        f += [row(d) for d in twice]
        f += [f"\n## Words that differ, close to a cut: {len(near)}\n",
              f"Within {NEAR_CUT:g} s of a cut. Listen again to each one before calling it a problem.\n", *head]
        f += [row(d) for d in near]
        f += [f"\n## Words that differ, away from a cut: {len(far)}\n",
              "Usually one of the transcripts misheard, which also shows names the captions may have wrong.\n", *head]
        f += [row(d) for d in far]
        if cap_words:
            # neither transcript heard it: a word the speaker never said, or a name to check
            spoken = differences(pieces(cap_words), pieces(meant))
            odd = [d for d in from_captions if {clean(w) for w in d["meant"].split()} - SMALL and any(
                o["start"] < d["end"] + 2 and o["end"] > d["start"] - 2
                and {clean(w) for w in d["meant"].split()} & {clean(w) for w in o["meant"].split()} for o in spoken)]
            f += [f"\n## Captions that neither transcript agrees with: {len(odd)}\n",
                  "Names, numbers and grammar fixed on purpose are here too, but not small words such as \"the\". Look for the ones that read wrong, or that "
                  "change what was said.\n",
                  "| Time | Caption | Heard | Words around it |", "|---|---|---|---|"]
            f += [f"| {stamp(d['start'])} | {cell_text(d['meant'])} | {cell_text(d['heard']) or '-'} "
                  f"| {cell_text(d['around'])} |" for d in odd]
        fill = [w for w in heard if clean(w["w"]) in FILLERS]
        f += [f"\n## Fillers heard: {len(fill)}\n", ", ".join(f"{w['w']} {stamp(w['start'])}" for w in fill) or "None."]
        f += ["\n## Sentences that share wording\n", "Possible retakes, restarts or repeats. Many are fine.\n",
              "| Time | Words | Time | Words | Shared |", "|---|---|---|---|---|"]
        for (j, k), phrase in shared_wording(sents):
            x, y = sents[j], sents[k]
            f.append(f"| {stamp(x[0]['start'])} | {cell_text(' '.join(w['w'] for w in x))[:160]} | {stamp(y[0]['start'])} "
                     f"| {cell_text(' '.join(w['w'] for w in y))[:160]} | {phrase} |")
        quiet = re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", sound)
        f += ["\n## Silences of 2 seconds or more\n",
              ", ".join(f"{stamp(float(e) - float(d))} for {float(d):.1f} s" for e, d in quiet) or "None."]
        if chapters:
            f += ["\n## Chapters\n", "| Starts | Title | First words heard |", "|---|---|---|"]
            for t, title in chapters:
                f.append(f"| {stamp(t)} | {cell_text(title)} | "
                         f"{cell_text(' '.join([w['w'] for w in heard if w['start'] >= t - 0.3][:14]))} |")

        shots = [(0.1, "start"), (max(0.0, length - 0.3), "end")]
        shots += [(t + 0.5, f"chapter: {title}") for t, title in chapters[1:]]
        last = -99.0
        for s in sents:  # a secret often shows a moment after it's talked about
            if PRIVATE.search(" ".join(w["w"] for w in s)):
                for t in (s[0]["start"], s[-1]["end"]):
                    if t - last >= 4:
                        shots.append((t, "private?"))
                        last = t
        if short:
            shots += [(max(0.0, j + d), label) for j in joins for d, label in ((-0.07, "before a cut"), (0.07, "after it"))]
        pages = sheets(a.video, sorted(shots), size[1] > size[0], a.out, pool)
    with open(os.path.join(a.out, "facts.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(f) + "\n")
    print(f"{len(bad)} problems in the numbers, {len(twice)} things said twice, {len(near)} differences close to a cut, {len(far)} elsewhere, "
          f"{len(fill)} fillers, {pages} images of frames")
    print(f"{os.path.join(a.out, 'facts.md')}, heard.md, frames-N.jpg")


if __name__ == "__main__":
    main()
