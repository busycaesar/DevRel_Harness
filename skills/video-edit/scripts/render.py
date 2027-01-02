#!/usr/bin/env python3
"""Step 3 of a video edit: render a video from an edit file. Purely mechanical: the same video and
the same edit file always give the same output, byte for byte, on the same ffmpeg version.

    python3 render.py EDIT.json --video VIDEO --out DIR --plan     # the plan only, no render
    python3 render.py EDIT.json --video VIDEO --out DIR --repeat-review PLAN_REVIEW

The edit file is the whole recipe. make_edit.py writes it from step 2's decisions; nobody needs to
write it by hand. Every key except "words" is optional:
{
  "format": "youtube",                  # or "short": vertical 1080x1920 with burned captions
  "words": [{"w": "Hello", "start": 0.5, "end": 0.8}, ...],  # the transcript, in VIDEO's time
  "ranges": [[62.0, 88.5], [140.2, 171.0]],  # what to keep (default: everything)
  "blocks": [[0.5, 60.0], [95.0, 300.0], [60.4, 94.0]],  # youtube: play the kept parts in this order
                                        # instead of the recording's; first word start to last word end
  "speed": 1.0,                         # 1.0 to 1.25; picture and voice together, pitch kept
  "max_seconds": 90,                    # warn when the result is this long or longer
  "chapters": [[0, "Intro"], [95.0, "How the camera works"]],  # youtube: mapped to the edit
  "style": "smooth",                    # or "youtube", "tight" (fast, social) or "podcast" (gentle)
  "pauses": {"max": 0.5},               # override the style's pause limit
  "fillers": ["um", "uh", "er", "erm", "hmm"],
  "extra_fillers": [],                  # opt-in: "like", "so", "you know", "basically"
  "stutters": true, "retakes": true, "voiced_gaps": true,
  "cut": [[61.2, 74.8, "tangent about the weather"]],
  "exact_cut": [[54.12, 54.62, "audible filler absent from transcript"]],
  "keep": [[300.0, 302.5]],             # protect a demo, never restore a dropped word
  "keep_word": [[42, "go", "intentional echo"]],  # index (zero-based), original word, why
  "replace": {"Cyrus Rex": "OSIRIS-REx"},  # fix misheard names in captions
  "punch_in": 1.10,                     # youtube: zoom on jump cuts; 0 turns it off
  "focus_x": 0.5,                       # short, camera parts: horizontal centre of the speaker
  "focus_spans": [[147.9, 157.5, 0.70]],  # short: another crop centre for pieces starting in a span
  "screen": [[75.0, 171.0]],            # short: when the screen is shared
  "screen_cam": [0.744, 0.042, 0.233, 0.331],  # short: the webcam overlay (x, y, w, h of the frame);
                                        # screen parts then stack the face cam above the screen
  "screen_focus": [0.27, 0.07, 0.46, 0.55],  # short, stacked: the part of the screen to show
  "screen_cam_face_y": 0.38,            # short, stacked: vertical centre of the face in the overlay
  "layout": {"screen_top": 0.26, "picture_h": 1640,  # "background": another color than the brand's
             "caption_bottom": 0.955, "caption_size": 0.032, "caption_chars": 30},  # short
  "caption_breaks": [467.95],           # times where a new caption must start
  "caption_joins": [303.0],             # times of a jump inside one sentence: no new caption
  "captions": {"srt": true, "burn": false},   # burn defaults to true for a short
  "audio": {"denoise": true, "lufs": -14}
}
All times are in VIDEO's time. Words outside "ranges" are dropped; inside them, pauses, fillers,
stutters and retakes are tightened as the style says.

--plan writes edit-plan.md (every removal with its reason, the length, and possible retakes) and
manifest.json without rendering. A render writes video.mp4, captions.srt, chapters.txt (youtube),
cuts.jpg (frames either side of the biggest cuts), edit-report.md and manifest.json. The manifest's
"kept_spans" map VIDEO's time to the result's time.
Needs ffmpeg (any build) and Pillow (pip install pillow). Standard library otherwise.
"""
import argparse, array, functools, json, math, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import review_repeats as review

FONT_DIR = os.path.join(HERE, "..", "fonts")  # used only without the brand folder, such as when just this skill was copied
FONT_FILE = "OpenSans-Bold.ttf"
FONT_URL = "https://raw.githubusercontent.com/googlefonts/opensans/main/fonts/ttf/"
DEFAULT_FILLERS = ["um", "uh", "uhm", "umm", "uhh", "er", "erm", "ah", "ahh", "hmm"]
KEEP_REPEATS = {"very", "really", "that", "had", "is", "bye", "no", "yeah", "so", "ha", "go", "knock", "well"}
RETAKE_CUES = ["let me start over", "let me say that again", "let me try that again", "let me redo that",
               "let me rephrase that", "scratch that", "take two"]
FUNCTION_WORDS = {"a", "an", "the", "of", "to", "for", "and", "that", "with", "on", "in", "is", "our", "my",
                  "your", "their", "at", "by", "from", "as", "or", "but", "so", "i", "we", "it"}
PRESETS = {
    # pauses longer than "max" shrink to a beat: "mid" inside a sentence, "end" after one,
    # "topic" at a long gap; removals shorter than "min_cut" are left alone (a jump cut costs more)
    "smooth": {"max": 0.30, "mid": 0.12, "end": 0.16, "topic": 0.22, "min_cut": 0.12, "punch_in": 0, "lufs": -14},
    "youtube": {"max": 0.50, "mid": 0.30, "end": 0.45, "topic": 0.90, "min_cut": 0.40, "punch_in": 1.10, "lufs": -14},
    "tight": {"max": 0.30, "mid": 0.22, "end": 0.25, "topic": 0.50, "min_cut": 0.25, "punch_in": 1.15, "lufs": -14},
    "podcast": {"max": 0.80, "mid": 0.40, "end": 0.60, "topic": 1.00, "min_cut": 0.60, "punch_in": 0, "lufs": -16},
}
PRE_ROLL = 0.10        # never start a kept piece less than this before a word
VERTICAL = (1080, 1920)
EYE_LINE = 0.38
SR = 8000              # analysis sample rate (enough to find speech edges, and fast)
WIN = 0.01             # 10 ms analysis windows
WARNINGS = []
BITEXACT = ["-map_metadata", "-1", "-fflags", "+bitexact", "-flags:v", "+bitexact", "-flags:a", "+bitexact"]


def warn(msg):
    WARNINGS.append(msg)
    print("warning: " + msg, file=sys.stderr)


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        sys.exit("ffmpeg failed:\n" + r.stderr[-1500:])
    return r


def check_tools():
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        sys.exit("ffmpeg is not installed. Mac: brew install ffmpeg. Windows: winget install ffmpeg. "
                 "Linux: sudo apt install ffmpeg.")


def probe(path):
    out = json.loads(run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate:stream_tags=rotate:format=duration",
                          "-of", "json", path]).stdout)
    st = out["streams"][0]
    w, h = st["width"], st["height"]
    if str(st.get("tags", {}).get("rotate", "0")) in ("90", "270"):
        w, h = h, w
    num, _, den = st.get("r_frame_rate", "30/1").partition("/")
    try:
        fps = float(num) / float(den or 1)
    except (ValueError, ZeroDivisionError):
        fps = 30.0
    if not 23.5 <= fps <= 60.5:
        fps = 30.0
    return w, h, float(out["format"]["duration"]), fps


def stamp(t):
    t = max(0, t)
    h, rem = divmod(int(t), 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def is_short(spec):
    return spec.get("format", "youtube") == "short"


def reel_speed(spec):
    sp = float(spec.get("speed", 1.0) or 1.0)
    if not 1.0 <= sp <= 1.25:
        sys.exit(f"speed {sp} is outside 1.0 to 1.25")
    return sp


def in_ranges(spec, t):
    return any(float(a) <= t < float(b) for a, b in spec["ranges"])


def clean(w):
    return re.sub(r"[^\w']", "", w.lower())


# ---------- looking and listening ----------

def audio_energy(src):
    """Loudness of every 10 ms of audio, in dB, plus the room's noise floor."""
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", str(SR),
                        "-f", "s16le", "-"], capture_output=True)
    if p.returncode != 0 or not p.stdout:
        return [], -60.0
    a = array.array("h")
    a.frombytes(p.stdout[: len(p.stdout) // 2 * 2])
    n = int(SR * WIN)
    db = []
    import operator
    for i in range(0, len(a) - n, n):
        seg = a[i:i + n]
        rms = math.sqrt(sum(map(operator.mul, seg, seg)) / n) / 32768
        db.append(20 * math.log10(rms) if rms > 1e-6 else -120.0)
    floor = sorted(db)[len(db) // 10] if db else -60.0
    return db, floor


def visual_events(src):
    """Black frames and shot changes (both found by filters in every ffmpeg build)."""
    # skipping the loop filter and non-reference frames roughly triples decode speed; cut points
    # are snapped to whole frames afterwards anyway
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-an", "-skip_loop_filter:v", "all",
                        "-skip_frame:v", "noref", "-i", src, "-vf",
                        "scale=160:-2,blackdetect=d=0.08:pix_th=0.10:pic_th=0.90,select='gt(scene\\,0.3)',showinfo",
                        "-f", "null", "-"], capture_output=True, text=True)
    blacks = [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r.stderr)]
    scenes = [float(t) for t in re.findall(r"pts_time:([\d.]+)", r.stderr)]
    return blacks, scenes


def loud(db, t):
    i = int(t / WIN)
    return db[i] if 0 <= i < len(db) else -120.0


def quiet_after(db, floor, t, limit, stop):
    """First time at or after t where 30 ms stay under the noise floor + 6 dB, plus 30 ms.
    None if there's no such spot within limit (or before stop)."""
    th, k, run_q = floor + 6, t, 0.0
    while k < min(t + limit, stop):
        run_q = run_q + WIN if loud(db, k) < th else 0.0
        if run_q >= 0.03:
            return min(k + 0.03, stop)
        k += WIN
    return None


def quiet_before(db, floor, t, limit, stop):
    th, k, run_q = floor + 6, t, 0.0
    while k > max(t - limit, stop):
        run_q = run_q + WIN if loud(db, k) < th else 0.0
        if run_q >= 0.03:
            return max(k - 0.03, stop)
        k -= WIN
    return None


# ---------- deciding what to cut ----------

def sentences_of(words, gap=0.8):
    out, start = [], 0
    for i, w in enumerate(words):
        nxt = words[i + 1] if i + 1 < len(words) else None
        if nxt is None or w["w"][-1:] in ".?!" or nxt["start"] - w["end"] > gap:
            out.append((start, i))
            start = i + 1
    return out


def mark(words, spec):
    """A reason for every word that goes (None = keep), and possible retakes for a person."""
    reason = [None] * len(words)
    maybe = []
    fillers = set(clean(f) for f in spec.get("fillers", DEFAULT_FILLERS))
    extra = [f.lower().split() for f in spec.get("extra_fillers", [])]
    cw = [clean(w["w"]) for w in words]
    for i, c in enumerate(cw):
        nxt = cw[i + 1] if i + 1 < len(cw) else ""
        prv = cw[i - 1] if i else ""
        agreement = (c == "mm" and nxt == "hmm") or (c == "hmm" and prv == "mm")  # "mm hmm" means yes
        if (c in fillers or (c == "mm" and "mm" in fillers)) and not agreement:
            gap_l = words[i]["start"] - words[i - 1]["end"] if i else 1
            gap_r = words[i + 1]["start"] - words[i]["end"] if i + 1 < len(words) else 1
            if max(gap_l, gap_r) >= 0.04:  # fused to both neighbours: cutting it would clip them
                reason[i] = "filler"
        for ph in extra:
            if cw[i:i + len(ph)] == ph and (len(ph) > 1 or words[i]["w"].endswith(",")
                                             or (i > 0 and words[i - 1]["w"].endswith(","))):
                for k in range(i, i + len(ph)):
                    reason[k] = "filler"
    if spec.get("stutters", True):
        for i in range(len(words) - 1):
            gap = words[i + 1]["start"] - words[i]["end"]
            if (cw[i] and cw[i] == cw[i + 1] and cw[i] not in KEEP_REPEATS and gap < 0.25
                    and not words[i]["w"].endswith(",")):
                reason[i] = reason[i] or "stutter"
        for i in range(len(words) - 3):  # "it's the it's the engine": a restarted phrase
            if (cw[i:i + 2] == cw[i + 2:i + 4] and cw[i] and cw[i] not in KEEP_REPEATS
                    and words[i + 2]["start"] - words[i + 1]["end"] < 0.5):
                reason[i] = reason[i] or "stutter"
                reason[i + 1] = reason[i + 1] or "stutter"
    if spec.get("retakes", True):
        sents = sentences_of(words)
        text = " ".join(cw)
        for cue in RETAKE_CUES:
            for m in re.finditer(r"\b" + re.escape(cue) + r"\b", text):
                ci = text[:m.start()].count(" ")
                ce = ci + len(cue.split()) - 1
                si = next((a for a, b in sents if a <= ci <= b), ci)
                prev = next(((a, b) for a, b in sents if b == si - 1), None)
                nxt = next(((a, b) for a, b in sents if a == ce + 1), None)
                start = si
                if prev and nxt:  # the take before the cue goes only if the next one repeats it
                    pa = set(cw[prev[0]:prev[1] + 1])
                    na = set(cw[nxt[0]:nxt[1] + 1])
                    if pa and len(pa & na) / len(pa) >= 0.5:
                        start = prev[0]
                for k in range(start, min(ce + 1, len(words))):
                    reason[k] = reason[k] or "retake"
        for (a1, b1), (a2, b2) in zip(sents, sents[1:]):
            if words[a2]["start"] - words[b1]["end"] > 20:
                continue
            n = min(3, b1 - a1 + 1, b2 - a2 + 1)
            same_open = n >= 2 and cw[a1:a1 + n] == cw[a2:a2 + n]
            if not same_open:
                continue
            unfinished = words[b1]["w"][-1:] not in ".?!"
            if unfinished and (b1 - a1 + 1) <= 8:
                for k in range(a1, b1 + 1):
                    reason[k] = reason[k] or "retake"
            else:
                maybe.append((words[a1]["start"], " ".join(w["w"] for w in words[a1:b1 + 1]),
                              " ".join(w["w"] for w in words[a2:b2 + 1])))
    for item in spec.get("cut", []):
        s, e = float(item[0]), float(item[1])
        for i, w in enumerate(words):
            if w["start"] >= s - 0.02 and w["end"] <= e + 0.02:
                reason[i] = "cut: " + (item[2] if len(item) > 2 else "by hand")
    # Only a reviewed exception to an automatic mark may change the spoken words.
    for i, expected, why in spec.get("keep_word", []):
        if (not isinstance(i, int) or not 0 <= i < len(words) or words[i]["w"] != expected
                or reason[i] not in ("stutter", "filler", "retake") or not isinstance(why, str)
                or not why.strip() or not in_ranges(spec, (words[i]["start"] + words[i]["end"]) / 2)):
            raise ValueError(f"Invalid keep_word at {i}: check the word, automatic mark, range and reason")
        reason[i] = None
    return reason, maybe


def cut_conflicts(words, reason, spec, spans, fps):
    """Check the frame intervals that actually play, after all merges, holds and moves."""
    kept = [(round(a * fps), round(b * fps)) for a, b in spans]
    protected = [(math.floor(a * fps), math.ceil(b * fps)) for a, b in spec.get("keep", [])]
    issues = []

    def check(a, b, why, index=None):
        start, end = round(a * fps), round(b * fps)
        problems = []
        if start >= end:
            if index is None:
                problems.append("exact_cut rounds to zero frames")
            # Zero-length ASR tokens carry no interval. Check the timestamp itself.
            end = start + 1
        if any(x < end and y > start for x, y in protected):
            problems.append("overlaps keep")
        if any(x < end and y > start for x, y in kept):
            problems.append("still plays")
        if problems:
            issues.append({"word_index": index, "start": a, "end": b, "reason": why,
                           "problem": ", ".join(problems)})

    for i, (w, why) in enumerate(zip(words, reason)):
        if why:
            check(w["start"], w["end"], why, i)
    for a, b, label in spec.get("exact_cut", []):
        check(a, b, f"exact_cut: {label}")
    return issues


def plan_spans(words, reason, spec, total, fps, db, floor, blacks, scenes):
    """Source-time spans to keep, and a log of every removal with its reason."""
    st = PRESETS.get(spec.get("style", "smooth"), PRESETS["youtube"])
    max_gap = float(spec.get("pauses", {}).get("max", st["max"]))
    use_voice = spec.get("voiced_gaps", True) and db
    kept = [i for i, r in enumerate(reason) if r is None]
    if not kept:
        sys.exit("Every word would be cut; check the cut ranges")
    marks = sorted(scenes + [t for b in blacks for t in b])

    def snap(t):
        return round(t * fps) / fps

    def card_in(a, b):
        return any(bs < b and be > a for bs, be in blacks) or any(a < t < b for t in scenes)

    def word_end(i):  # the transcriber's end, pushed out to where the sound actually stops
        e = words[i]["end"]
        q = quiet_after(db, floor, e, 0.25, words[i + 1]["start"] if i + 1 < len(words) else total) if db else None
        return q if q is not None else e + 0.03

    def word_start(i):
        s = words[i]["start"]
        q = quiet_before(db, floor, s, 0.20, words[i - 1]["end"] if i else 0.0) if db else None
        t = min(q if q is not None else s - 0.03, s - PRE_ROLL)
        if i and reason[i - 1] == "outside reel":  # never reach back into a word that was not picked
            t = min(s, max(t, words[i - 1]["end"]))
        return t

    spans, removed = [], []
    first = kept[0]
    s0 = max(0.0, word_start(first) - 0.15)
    for t in marks:  # don't open on the last frames of a title card or another shot
        if s0 - 1.0 < t < words[first]["start"] - 0.05:
            s0 = max(s0, t + 0.04)
    if first:
        s0 = max(s0, min(words[first - 1]["end"], words[first]["start"]))
    open_from = 0.0
    for ks, ke in sorted((float(x), float(y)) for x, y in spec.get("keep", [])):
        if ke <= words[first]["start"] - 0.2 and ks < s0:  # a kept opening card before the first word
            spans.append((ks, ke))
            open_from = ke
    cur = [s0, word_end(first)]
    if first > 0:
        why = ", ".join(sorted({reason[k].split(":")[0] for k in range(first) if reason[k]})) or "opening"
        removed.append((open_from, s0, why, " ".join(words[k]["w"] for k in range(first))))
    elif spans and s0 - open_from >= 0.12:
        removed.append((open_from, s0, "opening", ""))
    elif s0 > 0.5 and not spans:
        removed.append((0.0, s0, "opening", ""))
    for prev, i in zip(kept, kept[1:]):
        between = list(range(prev + 1, i))
        out_e, in_s = word_end(prev), word_start(i)
        gap = words[i]["start"] - words[prev]["end"]
        sentence_end = words[prev]["w"][-1:] in ".?!"
        long_gap = gap > 3.0 or card_in(words[prev]["end"], words[i]["start"])
        target = st["topic"] if long_gap else st["end"] if sentence_end else st["mid"]
        voiced = (use_voice and gap > 0.35 and not between and
                  sum(1 for k in range(int((out_e + 0.05) / WIN), int((in_s - 0.05) / WIN))
                      if 0 <= k < len(db) and db[k] > floor + 12) * WIN > 0.15)
        if not (between or gap > max_gap or voiced):
            cur[1] = word_end(i)
            continue
        # keep part of the pause as a beat: 60% after the last word, 40% before the next
        free = max(0.0, in_s - out_e)
        keep_beat = min(target, free)
        cut_s = out_e + keep_beat * 0.6
        cut_e = in_s - keep_beat * 0.4
        for bs, be in blacks:  # remove a whole title card or black gap, not most of it
            if bs < cut_e and be > cut_s:
                cut_s, cut_e = min(cut_s, max(out_e, bs)), max(cut_e, min(in_s, be))
        for t in scenes:  # a shot change just inside a kept edge: move the edge past it
            if cut_e <= t < cut_e + 0.5 and t < words[i]["start"] - 0.05:
                cut_e = t
            if cut_s - 0.5 < t <= cut_s and t > words[prev]["end"] + 0.05:
                cut_s = t
        # A pause may have spare handles. Removed speech cannot supply those handles.
        # Never shorten a neighbouring kept word to resolve overlapping ASR timestamps.
        if between:
            cut_s = max(words[prev]["end"], min(cut_s, words[prev + 1]["start"]))
            cut_e = min(words[i]["start"], max(cut_e, words[i - 1]["end"]))
        cut_s, cut_e = snap(cut_s), snap(cut_e)
        size = cut_e - cut_s
        if size < (0.12 if between else st["min_cut"]):
            cur[1] = word_end(i)
            continue
        # a "keep" range inside the gap (a title card, a silent demo) stays, split out as its own piece
        holds = sorted((max(cut_s, float(ks)), min(cut_e, float(ke))) for ks, ke in spec.get("keep", [])
                       if float(ks) < cut_e and float(ke) > cut_s)
        for ks, ke in holds:
            if ks - cut_s >= 0.12:
                cur[1] = snap(cut_s)
                spans.append(tuple(cur))
                removed.append((cut_s, ks, "pause", ""))
                cur = [snap(ks), snap(ke)]
            else:
                cur[1] = snap(ke)
            cut_s = snap(ke)
        if cut_e - cut_s < 0.12:
            cur[1] = word_end(i)
            continue
        cur[1] = cut_s
        spans.append(tuple(cur))
        if between:
            why = ", ".join(sorted({reason[k].split(":")[0] for k in between}))
        elif long_gap:
            why = "long gap or title card" if card_in(cut_s, cut_e) else "long gap"
        else:
            why = "sound with no words" if voiced and gap <= max_gap else "pause"
        removed.append((cut_s, cut_e, why, " ".join(words[k]["w"] for k in between)))
        cur = [cut_e, word_end(i)]
    end = min(total, cur[1] + 0.4)
    if kept[-1] + 1 < len(words):
        end = min(end, max(words[kept[-1]]["end"], words[kept[-1] + 1]["start"]))
    for t in marks:  # stop before an end card or a new shot
        if cur[1] < t < end:
            end = t - 0.04
    cur[1] = end
    spans.append(tuple(cur))
    if total - end > 0.5:
        removed.append((end, total, "ending", ""))
    spans = [(snap(s), snap(e)) for s, e in spans if e - s > 0.05]
    merged = []  # a kept piece under 0.4 s flickers; join it only to a touching neighbour
    for s, e in spans:
        if merged and (e - s < 0.4 or merged[-1][1] - merged[-1][0] < 0.4) and s - merged[-1][1] < 0.15:
            merged[-1] = (merged[-1][0], e)
        else:
            merged.append((s, e))
    return finish_spans(merged, removed, spec, db, floor, fps)



def subtract_ranges(spans, cuts):
    """Subtract half-open intervals, preserving their source order."""
    for start, end in cuts:
        result = []
        for s, e in spans:
            if e <= start or s >= end:
                result.append((s, e))
                continue
            if s < start:
                result.append((s, start))
            if end < e:
                result.append((end, e))
        spans = result
    return spans


def finish_spans(spans, removed, spec, db, floor, fps):
    """Apply editor-verified cuts and trim stacked room tone on the final timeline."""
    protected = [(math.floor(s * fps) / fps, math.ceil(e * fps) / fps)
                 for s, e in spec.get("keep", [])]
    for start, end, label in spec.get("exact_cut", []):
        if not 0 <= start < end:
            raise ValueError(f"Invalid exact_cut interval: {start}, {end}")
        cut = (round(start * fps) / fps, round(end * fps) / fps)
        if cut[0] >= cut[1]:
            continue
        for lo, hi in subtract_ranges([cut], protected):
            for s, e in spans:
                if max(s, lo) < min(e, hi):
                    removed.append((max(s, lo), min(e, hi), f"cut: {label}", ""))
            spans = subtract_ranges(spans, [(lo, hi)])
    if not spans:
        sys.exit("Every span would be cut; check exact_cut")
    smooth = spec.get("style", "smooth") == "smooth" and spec.get("voiced_gaps", True)
    if not smooth or not db:
        return spans, sorted(removed)

    # The two quiet handles share one beat. Examine complete frames, conservatively,
    # with a ceiling for noisy rooms and an absolute threshold for digital silence.
    threshold = min(-33.0, max(-55.0, floor + 9.0))
    def quiet_frame(frame):
        a = math.floor(frame / fps / WIN)
        b = math.ceil((frame + 1) / fps / WIN)
        return b <= len(db) and max(db[a:b]) <= threshold

    timeline = [[round(s * fps), round(e * fps)] for s, e in spans]
    for left, right in zip(timeline, timeline[1:]):
        l, r = left[1], right[0]
        while l > left[0] + 1 and quiet_frame(l - 1):
            l -= 1
        while r < right[1] - 1 and quiet_frame(r):
            r += 1
        tail, head = left[1] - l, r - right[0]
        budget = max(2, round(0.10 * fps))
        if tail + head <= budget:
            continue
        keep_tail = min(tail, max(budget - head, (budget + 1) // 2))
        new_left, new_right = l + keep_tail, r - (budget - keep_tail)
        if any(s < new_right / fps and e > new_left / fps for s, e in protected):
            continue
        if new_left < left[1]:
            removed.append((new_left / fps, left[1] / fps, "join pause", ""))
        if new_right > right[0]:
            removed.append((right[0] / fps, new_right / fps, "join pause", ""))
        left[1], right[0] = new_left, new_right
    return [(s / fps, e / fps) for s, e in timeline], sorted(removed)


def block_splits(spec, spans, db, fps):
    """The source times where one block ends and the next begins, in recording order."""
    blocks = sorted((float(s), float(e)) for s, e in spec["blocks"])
    splits = []
    for (_, lo), (hi, _) in zip(blocks, blocks[1:]):
        if hi < lo - 0.02:
            sys.exit(f"blocks overlap at {stamp(hi)}")
        # the last cut between the two, so a protected stretch after a block stays with it
        gaps = [b for (_, a), (b, _) in zip(spans, spans[1:]) if b - a > 0.001 and b > lo and a < hi]
        if gaps:
            splits.append(gaps[-1])
            continue
        t = (lo + hi) / 2  # no cut there: split at the quietest moment between the words
        ks = [k for k in range(int(lo / WIN) + 1, int(hi / WIN)) if 1 <= k < len(db) - 1] if db else []
        if ks:
            t = (min(ks, key=lambda k: (max(db[k - 1:k + 2]), abs(k * WIN - t))) + 0.5) * WIN
        splits.append(round(t * fps) / fps)
    return splits


def block_of(t, splits):
    return sum(1 for x in splits if t >= x)


def story_order(spec, splits):
    """Block numbers, counted in recording order, in the order they play."""
    starts = [float(s) for s, _ in spec["blocks"]]
    return [sorted(starts).index(s) for s in starts]


def move_blocks(spans, splits, order, fps):
    """The kept spans in story order, split where a block ends."""
    groups = [[] for _ in order]
    for s, e in spans:
        cuts = [s] + [t for t in splits if s < t < e] + [e]
        for a, b in zip(cuts, cuts[1:]):
            if b - a >= 0.5 / fps:
                groups[block_of((a + b) / 2, splits)].append((a, b))
    return [span for k in order for span in groups[k]]


def word_out(w, spans):
    """A word's start and end in the result, when blocks have moved: inside the span that holds most
    of it, because the time just outside a span can play somewhere else entirely."""
    acc, best = 0.0, None
    for s, e in spans:
        a, b = max(w["start"], s), min(w["end"], e)
        if best is None or b - a > best[0]:
            a, b = min(max(a, s), e), max(min(b, e), s)
            best = (min(w["end"], e) - max(w["start"], s), acc + a - s, acc + max(a, b) - s)
        acc += e - s
    return best[1], best[2]


def to_out(t, spans):
    acc = 0.0
    for s, e in spans:
        if t <= s:
            return acc
        if t <= e:
            return acc + (t - s)
        acc += e - s
    return acc


def start_out(t, words, spans):
    """Where the word that starts at source time t is in the result, when blocks have moved."""
    return word_out(min(words, key=lambda w: abs(w["start"] - t)), spans)[0]


# ---------- captions ----------

def srt_time(t):
    ms = int(round(max(0, t) * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def apply_replace(text, rep):
    for a, b in rep.items():
        text = re.sub(r"\b" + re.escape(a) + r"\b", b, text, flags=re.I)
    return text


def caption_events(words, reason, spans, rep, max_chars=42, lines=2, fps=30.0, breaks=(), joins=(), moved=False):
    """Captions in output time: at most `lines` lines of `max_chars`, 1 to 7 s, breaking at
    sentence ends and pauses; gaps under 0.3 s closed, 2 frames left between captions."""
    kept, prev_w, prev_i, jumps = [], None, None, set()
    for i, r in enumerate(reason):
        if r is not None:
            continue
        w = words[i]["w"]
        # a jump to another part of the recording starts a new caption, like a sentence end
        jump = prev_i is not None and any(reason[k] == "outside reel" for k in range(prev_i + 1, i))
        if jump and any(abs(words[i]["start"] - float(t)) < 0.6 for t in joins):
            jump = False  # a jump inside one sentence, joined on purpose
        if (prev_w is None or prev_w[-1:] in ".?!" or jump) and w[:1].islower():
            w = w[:1].upper() + w[1:]
        if jump:
            jumps.add(len(kept) - 1)
        at = word_out(words[i], spans) if moved else (to_out(words[i]["start"], spans), to_out(words[i]["end"], spans))
        kept.append((*at, w))
        prev_w, prev_i = w, i
    # multi-word names become one token first, so a caption break can never split them
    phrases = [(k.lower().split(), v) for k, v in rep.items() if len(k.split()) > 1]
    if phrases:
        merged, j = [], 0
        while j < len(kept):
            for key, val in phrases:
                seg = kept[j:j + len(key)]
                if len(seg) == len(key) and [clean(x[2]) for x in seg] == [clean(k) for k in key]:
                    tail = re.sub(r"^[\w']+", "", seg[-1][2].split()[-1])  # keep trailing punctuation
                    merged.append((seg[0][0], seg[-1][1], val + tail))
                    jumps_shift = {m for m in jumps if j <= m < j + len(key) - 1}
                    if jumps_shift:
                        jumps.add(len(merged) - 1)
                    j += len(key)
                    break
            else:
                merged.append(kept[j])
                j += 1
        if len(merged) != len(kept):  # rebuild jump positions on the merged list
            starts = {x[0] for k, x in enumerate(kept) if k - 1 in jumps}
            jumps = {k - 1 for k, x in enumerate(merged) if x[0] in starts and k > 0}
        kept = merged
    for t in breaks:  # forced caption breaks (a section intro gets its own caption)
        ot = start_out(float(t), words, spans) if moved else to_out(float(t), spans)
        for k in range(len(kept) - 1):
            if kept[k][1] <= ot + 0.05 and kept[k + 1][0] >= ot - 0.05:
                jumps.add(k)
                if kept[k][2][-1:].isalnum():
                    kept[k] = (kept[k][0], kept[k][1], kept[k][2] + ".")
                nx = kept[k + 1]
                kept[k + 1] = (nx[0], nx[1], nx[2][:1].upper() + nx[2][1:])
                break
    limit = max_chars * lines
    events, cur = [], []
    for j, (s, e, w) in enumerate(kept):
        cur.append((s, e, w))
        nxt = kept[j + 1] if j + 1 < len(kept) else None
        text = " ".join(x[2] for x in cur)
        too_long = nxt is not None and len(text) + 1 + len(nxt[2]) > limit
        if (nxt is None or w[-1:] in ".?!" or j in jumps or too_long or nxt[0] - e > 0.6 or e - cur[0][0] > 6.0
                or (w[-1:] in ",;:" and len(text) > limit * 0.6)):
            events.append([cur[0][0], cur[-1][1], apply_replace(text, rep)])
            cur = []
    two = 2 / fps
    for k, ev in enumerate(events):
        nxt = events[k + 1][0] if k + 1 < len(events) else ev[1] + 1.5
        end = max(ev[1] + 0.5, ev[0] + 1.0)  # time to finish reading
        if nxt - end < 0.3:
            end = nxt - two  # close small gaps so captions don't flicker
        ev[1] = max(ev[0] + 0.5, min(end, nxt - two, ev[0] + 7.0))
    length = sum(e - s for s, e in spans)
    return [(s, min(e, length), text) for s, e, text in events if s < length]


def split_lines(text, max_chars=42):
    """Best two-line break: both lines fit, similar length, not after a small word or inside a name."""
    if len(text) <= max_chars:
        return [text]
    words = text.split()
    best = None
    for k in range(1, len(words)):
        a, b = " ".join(words[:k]), " ".join(words[k:])
        cost = abs(len(a) - len(b)) + (100 if max(len(a), len(b)) > max_chars else 0)
        if clean(words[k - 1]) in FUNCTION_WORDS:
            cost += 25
        if words[k - 1][:1].isupper() and words[k][:1].isupper() and words[k - 1][-1:] not in ".,?!":
            cost += 25  # don't split "Osiris / Rex"
        if words[k - 1][-1:] in ",.;:":
            cost -= 10
        if best is None or cost < best[0]:
            best = (cost, [a, b])
    return best[1]


def write_srt(events, path):
    with open(path, "w", encoding="utf-8") as fh:
        for n, (s, e, text) in enumerate(events, 1):
            fh.write(f"{n}\n{srt_time(s)} --> {srt_time(e)}\n" + "\n".join(split_lines(text)) + "\n\n")


def load_pillow():
    try:
        from PIL import Image, ImageDraw, ImageFont
        return Image, ImageDraw, ImageFont
    except ImportError:
        sys.exit("Burned-in captions and the cut sheet need Pillow: pip install pillow")


@functools.lru_cache(maxsize=None)
def brand():
    """brand/brand.json from the repo this skill is in, with its folder, or nothing if there is none."""
    folder = HERE
    while os.path.dirname(folder) != folder:
        folder = os.path.dirname(folder)
        path = os.path.join(folder, "brand", "brand.json")
        if os.path.exists(path):
            return {**json.load(open(path, encoding="utf-8")), "dir": os.path.dirname(path)}
    return {}


def caption_color(name, fallback):
    """A caption color from the brand, as (r, g, b, a)."""
    value = brand().get("colors", {}).get(name, fallback)
    return tuple(int(value[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def short_background(spec):
    """The color behind a short's picture, as ffmpeg writes it: the edit file's, or else the brand's."""
    color = brand().get("colors", {}).get("background", "#000000")
    return spec.get("layout", {}).get("background", color.lower().replace("#", "0x"))


@functools.lru_cache(maxsize=None)
def font(size):
    _, _, ImageFont = load_pillow()
    named = brand().get("fonts", {}).get("heading")
    if named:
        path = os.path.join(brand()["dir"], named)
        if not os.path.exists(path):
            sys.exit(f"The heading font in brand/brand.json doesn't exist: {path}")
        return ImageFont.truetype(path, size)
    path = os.path.join(FONT_DIR, FONT_FILE)
    if not os.path.exists(path):
        os.makedirs(FONT_DIR, exist_ok=True)
        try:  # some skill registries strip binary files; fetch the open-licensed font once
            import urllib.request
            urllib.request.urlretrieve(FONT_URL + FONT_FILE, path)
        except Exception:
            if shutil.which("curl"):
                subprocess.run(["curl", "-sfL", FONT_URL + FONT_FILE, "-o", path], check=False)
    if os.path.exists(path) and os.path.getsize(path) > 10000:
        return ImageFont.truetype(path, size)
    warn("caption font missing; using Pillow's default font")
    return ImageFont.load_default(size)


def burn_overlays(events, out_w, out_h, length, tmp, caption_bottom=0.955, caption_size=0.032, caption_chars=30):
    """Transparent PNG per caption plus an ffmpeg concat list with the timing."""
    Image, ImageDraw, _ = load_pillow()
    vertical = out_h > out_w
    size = int(out_h * (caption_size if vertical else 0.042))
    f = font(size)
    bottom = out_h * (caption_bottom if vertical else 0.92)  # vertical: below the screen and the face
    stroke = max(2, int(size * 0.08))
    ink, outline = caption_color("text", "#FFFFFF"), caption_color("background", "#000000")
    Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0)).save(os.path.join(tmp, "cap-blank.png"))
    listing, t = [], 0.0
    for n, (s, e, text) in enumerate(events):
        if s > t + 0.001:
            listing.append(("cap-blank.png", s - t))
        img = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        lines = split_lines(text, caption_chars if vertical else 42)
        fs = f
        widest = max(d.textlength(ln, font=f) for ln in lines)
        if widest > out_w * 0.9:  # never wider than the frame
            fs = font(max(24, int(size * out_w * 0.9 / widest)))
        lh = int(size * 1.22)
        top = bottom - lh * len(lines)
        for i, ln in enumerate(lines):
            d.text((out_w / 2 + 2, top + i * lh + 3), ln, font=fs, fill=outline[:3] + (130,), anchor="ma")
            d.text((out_w / 2, top + i * lh), ln, font=fs, fill=ink, anchor="ma",
                   stroke_width=stroke, stroke_fill=outline)
        name = f"cap-{n:05d}.png"
        img.save(os.path.join(tmp, name), optimize=True)
        listing.append((name, max(0.04, e - s)))
        t = max(t, e)
    if length > t:
        listing.append(("cap-blank.png", length - t))
    with open(os.path.join(tmp, "captions.txt"), "w", encoding="utf-8") as fh:
        fh.write("ffconcat version 1.0\n")
        for name, d in listing:
            fh.write(f"file '{name}'\nduration {d:.3f}\n")
        fh.write(f"file '{listing[-1][0]}'\n")
    return "captions.txt"


def chapters_out(spec, spans, length, speed, words):
    ch = spec.get("chapters") or []
    if not ch:
        return []
    out = []
    if spec.get("blocks"):
        out = sorted(((start_out(float(t), words, spans) / speed, title) for t, title in ch), key=lambda c: c[0])
    else:
        for t, title in sorted(ch, key=lambda c: float(c[0])):
            out.append((0.0 if float(t) <= 0.5 else to_out(float(t), spans) / speed, title))
    out[0] = (0.0, out[0][1])
    if len(out) < 3:
        warn("chapters: YouTube needs at least 3")
    for (a, _), (b, _) in zip(out, out[1:] + [(length, None)]):
        if b - a < 10:
            warn(f"chapters: one is under 10 s after editing ({stamp(a)})")
    return out


# ---------- render ----------

PICTURE_H = 1640       # camera crop, or face cam + screen focus, fill 0-1640; the caption band is below
                       # (about 15% of the frame), so the face and the items shown are never captioned


def picture_h(spec):
    return int(spec.get("layout", {}).get("picture_h", PICTURE_H)) // 2 * 2


def frame_filter(spec, src_w, src_h, zoom, mode="camera", n=0):
    if not is_short(spec):  # youtube: the source framing, with an optional punch-in
        mode = "source"
    if mode == "screen" and spec.get("screen_cam"):  # face cam on top, the screen's focus below
        ow, oh = VERTICAL
        bg = short_background(spec)
        x, y, w, h = (float(v) for v in spec["screen_cam"])
        fx, fy, fw, fh = (float(v) for v in spec.get("screen_focus", [0, 0, 1, 1]))
        sw, sh_src = int(fw * src_w) // 2 * 2, int(fh * src_h) // 2 * 2
        sx, sy = int(fx * src_w), int(fy * src_h)
        sh = int(sh_src * ow / sw) // 2 * 2                       # screen pane height at full width
        cam_h = (picture_h(spec) - sh) // 2 * 2                           # the face cam gets the rest
        if cam_h < 480:
            sys.exit(f"screen_focus is too tall for the stack ({sh} px); make it wider or shorter")
        cw = int(w * src_w) // 2 * 2
        ch = min(int(h * src_h), int(cw * cam_h / ow)) // 2 * 2
        face = float(spec.get("screen_cam_face_y", 0.38)) * h * src_h
        cx = int(x * src_w)
        cy = int(y * src_h + min(max(face - ch / 2, 0), h * src_h - ch))
        # cover the overlay where it overlaps the focus, so the face isn't shown twice
        ox0, oy0 = max(x, fx), max(y, fy)
        ox1, oy1 = min(x + w, fx + fw), min(y + h, fy + fh)
        box = ""
        if ox1 > ox0 and oy1 > oy0 and spec.get("layout", {}).get("hide_cam_in_screen", True):
            box = (f"drawbox=x={int((ox0 - fx) / fw * ow)}:y={int((oy0 - fy) / fh * sh)}:"
                   f"w={int((ox1 - ox0) / fw * ow) + 2}:h={int((oy1 - oy0) / fh * sh) + 2}:color={bg}:t=fill,")
        return (f"split=2[sa{n}][sb{n}];[sa{n}]crop={cw}:{ch}:{cx}:{cy},scale={ow}:{cam_h}:flags=lanczos[cam{n}];"
                f"[sb{n}]crop={sw}:{sh_src}:{sx}:{sy},scale={ow}:{sh}:flags=lanczos,{box}setsar=1[scr{n}];"
                f"[cam{n}][scr{n}]vstack=inputs=2,pad={ow}:{oh}:0:0:color={bg},setsar=1")
    if mode == "screen":  # the whole frame, fitted to the width, never cropped
        ow, oh = VERTICAL
        lay = spec.get("layout", {})
        fh = int(src_h * ow / src_w) // 2 * 2
        top = int(min(max(float(lay.get("screen_top", 0.26)) * oh, 0), oh - fh)) // 2 * 2
        bg = short_background(spec)
        return (f"scale={ow}:{fh}:flags=lanczos,pad={ow}:{oh}:0:{top}:color={bg},setsar=1")
    if mode == "camera":  # short, camera: a crop that fills the top, captions below it
        ow, oh = VERTICAL
        bg = short_background(spec)
        ph = picture_h(spec)
        ch = int(src_h / zoom) // 2 * 2
        cw = int(ch * ow / ph) // 2 * 2
        x = int(min(max(float(spec.get("focus_x", 0.5)) * src_w - cw / 2, 0), src_w - cw))
        y = int(min(max(EYE_LINE * src_h * (1 - 1 / zoom), 0), src_h - ch))
        return (f"crop={cw}:{ch}:{x}:{y},scale={ow}:{ph}:flags=lanczos,"
                f"pad={ow}:{oh}:0:0:color={bg},setsar=1")
    if zoom <= 1.001:
        return "setsar=1"
    cw, ch = int(src_w / zoom) // 2 * 2, int(src_h / zoom) // 2 * 2
    x = int(min(max(float(spec.get("focus_x", 0.5)) * src_w - cw / 2, 0), src_w - cw))
    y = int(min(max(EYE_LINE * src_h * (1 - 1 / zoom), 0), src_h - ch))
    return f"crop={cw}:{ch}:{x}:{y},scale={src_w}:{src_h}:flags=lanczos,setsar=1"


def zoom_plan(spans, spec, scenes, blacks=()):
    """Change framing where a jump cut needs hiding: always at a cut that removed a second or
    more, otherwise only when at least 4 s (2.5 in tight) passed since the last change. A cut
    onto a new camera shot needs no punch-in."""
    st = PRESETS.get(spec.get("style", "smooth"), PRESETS["youtube"])
    punch = min(1.2, float(spec.get("punch_in", st["punch_in"]) or 0))
    if not punch or punch <= 1.0:
        return [1.0] * len(spans)
    hold = 2.5 if spec.get("style") == "tight" else 4.0
    zooms, z, since = [], 1.0, 0.0
    for i, (s, e) in enumerate(spans):
        if i > 0:
            removed = abs(s - spans[i - 1][1])  # a moved block can jump back
            new_shot = any(spans[i - 1][1] - 0.1 <= t <= s + 0.1 for t in scenes)
            if not new_shot and (removed >= 1.0 or (since >= hold and removed >= st["min_cut"])):
                z = punch if z == 1.0 else 1.0
                since = 0.0
        card = any(bs <= s + 0.05 and be >= e - 0.05 for bs, be in blacks)
        zooms.append(1.0 if card else z)  # never punch into a title card
        since += e - s
    return zooms


def screen_at(spec, s, e):
    mid = (s + e) / 2
    return any(float(a) <= mid < float(b) for a, b in spec.get("screen", []))


def split_for_framing(spans, zooms, spec):
    """Split kept pieces where the screen share starts or stops, so each piece has one framing."""
    marks = sorted({float(t) for r in spec.get("screen", []) for t in r})
    pieces = []
    for (s, e), z in zip(spans, zooms):
        cuts = [s] + [t for t in marks if s + 0.04 < t < e - 0.04] + [e]
        for a, b in zip(cuts, cuts[1:]):
            pieces.append((a, b, z, "screen" if screen_at(spec, a, b) else "camera"))
    return pieces


def focus_at(spec, t):
    """Camera crop centre for a piece starting at source time t: the first "focus_spans" entry
    [start, end, focus_x] that holds t, otherwise "focus_x"."""
    for a, b, x in spec.get("focus_spans", []):
        if float(a) - 0.05 <= t < float(b):
            return float(x)
    return float(spec.get("focus_x", 0.5))


def render_chunks(spec, src, spans, zooms, src_w, src_h, fps, tmp, chunk=60):
    """One ffmpeg pass per group of pieces (trim and concat in a single filter graph):
    frame-exact, so sound and picture stay together however many cuts there are."""
    speed = reel_speed(spec)
    pieces = split_for_framing(spans, zooms, spec)
    spans = [(a, b) for a, b, _, _ in pieces]
    parts = []
    groups = []
    for i in range(len(spans)):  # a jump back starts a new pass, so ffmpeg never holds a whole block in memory
        if not groups or len(groups[-1]) == chunk or spans[i][0] < spans[i - 1][1] - 0.001:
            groups.append([])
        groups[-1].append(i)
    for gi, idx in enumerate(groups):
        seek = max(0.0, math.floor((spans[idx[0]][0] - 1.0) * fps) / fps)
        end = spans[idx[-1]][1]
        graph, labels = [], []
        for n, i in enumerate(idx):
            s, e = spans[i][0] - seek, spans[i][1] - seek
            d = e - s
            mode = pieces[i][3]
            frames = max(1, round(d / speed * fps))  # whole output frames; audio cut to match
            od = frames / fps
            graph.append(f"[0:v]trim=start={s:.6f}:end={e:.6f},setpts=(PTS-STARTPTS)/{speed:.4f},fps={fps:.6f},"
                         f"tpad=stop_mode=clone:stop=2,trim=end_frame={frames},setpts=PTS-STARTPTS,"
                         f"{frame_filter(dict(spec, focus_x=focus_at(spec, spans[i][0])), src_w, src_h, 1.0 if mode == 'screen' else pieces[i][2], mode, n)}[v{n}]")
            tempo = f",atempo={speed:.4f}" if speed != 1.0 else ""
            graph.append(f"[0:a]atrim=start={s:.6f}:end={e:.6f},asetpts=PTS-STARTPTS,"
                         f"afade=t=in:d=0.004,afade=t=out:st={max(0, d - 0.004):.4f}:d=0.004{tempo},"
                         f"apad=whole_dur={od:.6f},atrim=end={od:.6f}[a{n}]")
            labels.append(f"[v{n}][a{n}]")
        graph.append(f"{''.join(labels)}concat=n={len(idx)}:v=1:a=1[cv][ca]")
        out = os.path.join(tmp, f"part-{gi:03d}.mov")
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{seek:.6f}", "-t", f"{end - seek + 0.5:.3f}", "-i", src,
             "-filter_complex", ";".join(graph), "-map", "[cv]", "-map", "[ca]", "-r", f"{fps:.6f}", *BITEXACT,
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-profile:v", "high", "-g", "60",
             "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
             "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", out])
        parts.append(os.path.basename(out))
        print(f"  rendered pieces {idx[0] + 1}-{idx[-1] + 1} of {len(spans)}", flush=True)
    with open(os.path.join(tmp, "parts.txt"), "w", encoding="utf-8") as fh:
        fh.writelines(f"file '{p}'\n" for p in parts)
    joined = os.path.join(tmp, "joined.mov")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "parts.txt", "-c", "copy", *BITEXACT,
         joined], cwd=tmp)
    return joined


def stream_durations(path):
    out = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration",
                          "-of", "json", path]).stdout)
    return {s["codec_type"]: float(s.get("duration", 0) or 0) for s in out["streams"]}


def loudness(path, chain):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af",
                        ",".join(chain + ["loudnorm=print_format=json"]), "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    return json.loads(m.group(0)) if m else None


def audio_chain(joined, spec, floor):
    """Gain to about -20 LUFS, rumble filter, noise reduction set from the measured room noise,
    gentle compression, then a limiter and one clean gain to the target: linear, no pumping."""
    a = spec.get("audio", {})
    st = PRESETS.get(spec.get("style", "smooth"), PRESETS["youtube"])
    target = float(a.get("lufs", st["lufs"]))
    m = loudness(joined, [])
    gain = (-20.0 - float(m["input_i"])) if m and m["input_i"] not in ("-inf", "inf") else 0.0
    chain = [f"volume={gain:.2f}dB", "highpass=f=80"]
    floor_after = floor + gain
    if a.get("denoise", True) and floor_after > -60:
        chain.append(f"afftdn=nr=10:nf={max(-80, min(-20, round(floor_after)))}:tn=1")
    chain.append("acompressor=threshold=-24dB:ratio=3:attack=5:release=120")
    m2 = loudness(joined, chain)
    g2 = (target - float(m2["input_i"])) if m2 and m2["input_i"] not in ("-inf", "inf") else 0.0
    limit = 10 ** ((-2.0 - g2) / 20)  # peaks end at -2 dBFS: headroom for the AAC encoder
    if limit < 0.0625:
        warn("the recording is very quiet; the limiter is working hard to reach the target loudness")
        limit = 0.0625
    chain += [f"alimiter=limit={min(1.0, limit):.4f}:level=false", f"volume={g2:.2f}dB"]
    return chain


def cut_sheet(out, spans, removed_sizes, path, n=18, speed=1.0, vertical=True):
    """Frames 2 before and 2 after the biggest cuts, to check for flashes and jumps."""
    Image, ImageDraw, _ = load_pillow()
    fps = 30.0
    times, acc = [], 0.0
    for i, (s, e) in enumerate(spans[:-1]):
        acc += (e - s) / speed
        times.append((removed_sizes[i] if i < len(removed_sizes) else 0, acc))
    picks = sorted(sorted(times, reverse=True)[:n], key=lambda x: x[1])
    if not picks:
        return None
    tw, th = (135, 240) if vertical else (240, 135)
    sheet = Image.new("RGB", (tw * 2 + 30, (th + 10) * len(picks)), "#111111")
    with tempfile.TemporaryDirectory() as tmp:
        for row, (_, t) in enumerate(picks):
            for col, dt in enumerate((-2 / fps, 2 / fps)):
                p = os.path.join(tmp, f"f{row}-{col}.jpg")
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, t + dt):.3f}", "-i", out,
                                "-frames:v", "1", "-vf", f"scale={tw}:{th}", p], capture_output=True)
                if os.path.exists(p):
                    sheet.paste(Image.open(p), (col * (tw + 10), row * (th + 10)))
            ImageDraw.Draw(sheet).text((tw * 2 + 14, row * (th + 10) + 4), stamp(t), fill=(200, 200, 200))
    sheet.save(path, quality=80)
    return path


def main():
    ap = argparse.ArgumentParser(description="Render a video from an edit file.")
    ap.add_argument("edit")
    ap.add_argument("--video", required=True, help="the video the edit file's times refer to")
    ap.add_argument("--out", required=True, help="folder for video.mp4 and its files")
    ap.add_argument("--transcript", help="only for an edit file without \"words\"")
    ap.add_argument("--repeat-review", help="directory of the resolved plan review, required to encode")
    ap.add_argument("--plan", action="store_true", help="write edit-plan.md and manifest.json only, no render")
    a = ap.parse_args()
    check_tools()
    spec = json.load(open(a.edit, encoding="utf-8"))
    if spec.get("format", "youtube") not in ("youtube", "short"):
        sys.exit("\"format\" must be \"youtube\" or \"short\"")
    short = is_short(spec)
    src = os.path.abspath(a.video)
    if not os.path.exists(src):
        sys.exit(f"Video not found: {src}")
    if spec.get("words"):
        words = spec["words"]
    elif a.transcript:
        words = json.load(open(a.transcript, encoding="utf-8"))["words"]
    else:
        sys.exit("The edit file has no \"words\"; make it with make_edit.py, or pass --transcript")
    src_w, src_h, total, fps = probe(src)
    spec.setdefault("ranges", [[0.0, total]])
    if short:
        spec.setdefault("punch_in", 0)
    speed = reel_speed(spec)
    max_seconds = float(spec["max_seconds"]) if spec.get("max_seconds") else None
    os.makedirs(a.out, exist_ok=True)
    out_dir = os.path.abspath(a.out)
    print("  listening and looking...", flush=True)
    db, floor = audio_energy(src)
    blacks, scenes = visual_events(src)
    reason, maybe = mark(words, spec)
    for i, w in enumerate(words):  # everything outside the chosen ranges goes
        if reason[i] is None and not in_ranges(spec, (w["start"] + w["end"]) / 2):
            reason[i] = "outside reel"
    maybe = [m for m in maybe if in_ranges(spec, m[0])]
    for ra, rb in spec["ranges"]:  # every range should be a complete thought: whole sentences only
        inside = [i for i, w in enumerate(words) if float(ra) <= (w["start"] + w["end"]) / 2 < float(rb)]
        if not inside:
            warn(f"range {stamp(float(ra))}-{stamp(float(rb))} has no words")
            continue
        f, l = inside[0], inside[-1]
        if f > 0 and words[f - 1]["w"][-1:] not in ".?!" and words[f]["start"] - words[f - 1]["end"] < 0.8:
            warn(f"range {stamp(float(ra))}-{stamp(float(rb))} starts mid-sentence, after \"{words[f - 1]['w']}\"")
        if l + 1 < len(words) and words[l]["w"][-1:] not in ".?!" and words[l + 1]["start"] - words[l]["end"] < 0.8:
            warn(f"range {stamp(float(ra))}-{stamp(float(rb))} ends mid-sentence, before \"{words[l + 1]['w']}\"")
    for ks, ke in spec.get("keep", []):
        if not any(float(x) - 0.05 <= float(ks) and float(ke) <= float(y) + 0.05 for x, y in spec["ranges"]):
            warn(f"keep {stamp(float(ks))}-{stamp(float(ke))} is outside the ranges; it will still be shown")
    spans, removed = plan_spans(words, reason, spec, total, fps, db, floor, blacks, scenes)
    original_words, intended = words, reason.copy()
    if spec.get("exact_cut"):
        for i, w in enumerate(words):
            middle = (w["start"] + w["end"]) / 2
            if not any(s <= middle < e for s, e, _ in spec["exact_cut"]):
                continue
            # A corrected word may begin slightly inside an ASR-estimated cut.
            overlap = sum(max(0, min(w["end"], e) - max(w["start"], s)) for s, e in spans)
            if overlap < max(0.001, min(0.12, 0.35 * (w["end"] - w["start"]))):
                reason[i] = "cut: exact"

    moved = bool(spec.get("blocks"))
    breaks = list(spec.get("caption_breaks", []))
    if moved:  # everything above works in recording order; from here on, it's story order
        if short:
            sys.exit("\"blocks\" is only for a YouTube video")
        splits = block_splits(spec, spans, db, fps)
        order = story_order(spec, splits)
        spans = move_blocks(spans, splits, order, fps)
        by_block = sorted(range(len(words)), key=lambda i: (
            order.index(block_of((words[i]["start"] + words[i]["end"]) / 2, splits)), i))
        words, reason = [words[i] for i in by_block], [reason[i] for i in by_block]
        breaks += [float(s) for s, _ in spec["blocks"][1:]]

    conflicts = cut_conflicts(original_words, intended, spec, spans, fps)
    length = sum(e - s for s, e in spans)
    result_len = length / speed
    speech_kinds = {}
    for item in removed:
        for k in item[2].split(", "):
            speech_kinds.setdefault(k, [0, 0.0])
            speech_kinds[k][0] += 1
            speech_kinds[k][1] += (item[1] - item[0]) / len(item[2].split(", "))
    big = sum(v[1] for k, v in speech_kinds.items()
              if k in ("long gap", "long gap or title card", "opening", "ending", "outside reel"))
    in_speech = (total - length) - big
    spoken = sum(1 for r in reason if r is None)
    wpm_after = spoken / max(1.0, length) * 60 * speed
    pace_limit = 230 if short else 190
    if wpm_after > pace_limit:
        warn(f"pace is {wpm_after:.0f} words per minute; over {pace_limit} is hard to follow")
    if not short and (total - length) / total > 0.45:
        warn(f"{(total - length) / total * 100:.0f}% removed; over 45% usually means something was cut that shouldn't be")
    if max_seconds and result_len >= max_seconds:
        warn(f"the result is {result_len:.1f} s at {speed:g}x; the limit is {max_seconds:g} s")
    kinds = ", ".join(f"{v[0]} {k} ({v[1]:.0f} s)" for k, v in sorted(speech_kinds.items(), key=lambda x: -x[1][1]))
    on_screen = sum(min(e, float(y)) - max(s, float(x)) for s, e in spans for x, y in spec.get("screen", [])
                    if min(e, float(y)) > max(s, float(x)))
    summary = (f"{spec.get('format', 'youtube').capitalize()}: {stamp(total)} of source -> {result_len:.1f} s "
               f"({stamp(result_len)}) at {speed:g}x" + (f"; limit {max_seconds:g} s" if max_seconds else "") + ". "
               + (f"{on_screen / speed:.1f} s shows the screen, {(length - on_screen) / speed:.1f} s the camera. "
                  if short else "")
               + f"{in_speech:.0f} s trimmed inside the talking. "
               f"{len(spans) - 1} cuts, pace {wpm_after:.0f} words per minute. Removed: {kinds}")
    lines = [f"# Edit plan\n\n{summary}\n"]
    if conflicts:
        lines.append("## Blocked removals (source seconds, zero-based word index)\n")
        for item in conflicts:
            lines.append(f"- {item['start']:.3f}-{item['end']:.3f} #{item['word_index']} "
                         f"{item['reason']} — {item['problem']}")
        lines.append("")
        print(f"Blocked: {len(conflicts)} removal conflicts. See the report.", file=sys.stderr)
    if maybe:
        lines.append("## Possible retakes, not cut (check and add to \"cut\" or leave)\n")
        lines += [f"- {stamp(t)}: \"{first[:90]}\" then \"{second[:90]}\"" for t, first, second in maybe]
        lines.append("")
    lines += ["## Removals\n", "| Source time | Removed | Why | Words |", "|---|---|---|---|"]
    for s, e, why, txt in removed:
        if (why == "pause" and e - s < 1.0 and not txt) or why == "outside reel":
            continue
        lines.append(f"| {stamp(s)} | {e - s:.1f} s | {why} | {txt[:80]} |")
    shown = sum(1 for s, e, why, txt in removed
                if not (why == "pause" and e - s < 1.0 and not txt) and why != "outside reel")
    outside = sum(1 for r in removed if r[2] == "outside reel")
    lines.append(f"\nPlus {len(removed) - shown - outside} short pauses (under 1 s each), "
                 f"and {outside} stretches outside the ranges.")
    if moved:
        lines.append("\n## Order\n\nThe recording's parts play in this order:\n")
        lines += [f"{k}. source {stamp(float(s))}-{stamp(float(e))}" for k, (s, e) in enumerate(spec["blocks"], 1)]
    lines.append("\n## Timeline\n")
    acc = 0.0
    for s, e, _, mode in split_for_framing(spans, [1.0] * len(spans), spec):
        lines.append(f"- {stamp(acc / speed)}  source {stamp(s)}-{stamp(e)}" + (f"  {mode}" if short else ""))
        acc += e - s
    chapters = chapters_out(spec, spans, result_len, speed, words)
    manifest = {"video": os.path.basename(src), "format": spec.get("format", "youtube"),
                "source_seconds": round(total, 3), "seconds": round(result_len, 3), "speed": speed,
                "cuts": len(spans) - 1, "summary": summary, "cut_conflicts": conflicts,
                "edit_sha256": review.file_hash(a.edit), "source_sha256": review.file_hash(src),
                "words_sha256": review.digest(original_words),
                "chapters": [[round(t, 1), title] for t, title in chapters],
                "kept_spans": [[round(x, 3), round(y, 3)] for x, y in spans], "warnings": WARNINGS}
    name = "edit-plan.md" if a.plan else "edit-report.md"
    with open(os.path.join(out_dir, name), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(summary)
    print(f"{name}: {os.path.join(out_dir, name)}")
    if a.plan:
        with open(os.path.join(out_dir, "manifest.json"), "w", encoding="utf-8") as fh:
            json.dump(manifest, fh, indent=2, ensure_ascii=False)
        return
    if conflicts:
        sys.exit("Resolve all blocked removals before encoding. Run --plan for details.")
    if not a.repeat_review:
        sys.exit("Run the plan repeat review and pass --repeat-review DIR before encoding.")
    try:
        key = review.binding("plan", manifest, manifest["source_sha256"], manifest["edit_sha256"])
        manifest["plan_review"] = review.require(a.repeat_review, key)
    except (ValueError, KeyError, OSError) as exc:
        sys.exit(f"Plan repeat review blocked: {exc}")
    zooms = zoom_plan(spans, spec, scenes, blacks)
    cap = spec.get("captions", {})
    burn = cap.get("burn", short)
    rep = spec.get("replace", {})
    joins = spec.get("caption_joins", [])
    out = os.path.join(out_dir, "video.mp4")
    with tempfile.TemporaryDirectory() as tmp:
        joined = render_chunks(spec, src, spans, zooms, src_w, src_h, fps, tmp)
        dur = stream_durations(joined)
        if abs(dur.get("video", 0) - dur.get("audio", 0)) > 1.5 / fps:
            warn(f"picture and sound differ by {abs(dur['video'] - dur['audio']) * 1000:.0f} ms; check sync")
        chain = audio_chain(joined, spec, floor)
        out_w, out_h = VERTICAL if short else (src_w, src_h)
        events = [(s / speed, e / speed, t) for s, e, t in
                  caption_events(words, reason, spans, rep, max_chars=24 if (burn and short) else 42,
                                 lines=2, fps=fps, breaks=breaks, joins=joins, moved=moved)]
        cmd = ["ffmpeg", "-y", "-hide_banner", "-nostats", "-i", joined]
        if burn:
            lay = spec.get("layout", {})
            lst = burn_overlays(events, out_w, out_h, result_len, tmp, float(lay.get("caption_bottom", 0.955)),
                                float(lay.get("caption_size", 0.032)), int(lay.get("caption_chars", 30)))
            cmd += ["-f", "concat", "-safe", "0", "-i", lst, "-filter_complex",
                    f"[1:v]fps={fps:.6f},format=yuva420p[c];[0:v][c]overlay=0:0:format=yuv420:eof_action=pass,"
                    f"format=yuv420p[v];[0:a]{','.join(chain)},aresample=48000[a]", "-map", "[v]", "-map", "[a]"]
            cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high", "-g", "60",
                    "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
        else:
            cmd += ["-af", ",".join(chain) + ",aresample=48000", "-c:v", "copy"]  # picture is final already
        cmd += ["-c:a", "aac", "-b:a", "192k", "-ac", "2", *BITEXACT, "-movflags", "+faststart", out]
        print("  final pass: audio" + (" and captions" if burn else ""), flush=True)
        r = subprocess.run(cmd, capture_output=True, text=True, cwd=tmp)
        if r.returncode != 0:
            sys.exit("ffmpeg failed:\n" + r.stderr[-1500:])
    if cap.get("srt", True):
        write_srt([(s / speed, e / speed, t) for s, e, t in
                   caption_events(words, reason, spans, rep, fps=fps, breaks=breaks, joins=joins, moved=moved)],
                  os.path.join(out_dir, "captions.srt"))
    if burn and not short:
        warn("captions are burned in; don't also upload captions.srt to the same YouTube video (viewers see both)")
    if chapters:
        with open(os.path.join(out_dir, "chapters.txt"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(f"{stamp(t)} {title}" for t, title in chapters) + "\n")
    sizes = [abs(spans[i + 1][0] - spans[i][1]) for i in range(len(spans) - 1)]
    cut_sheet(out, spans, sizes, os.path.join(out_dir, "cuts.jpg"), speed=speed, vertical=short)
    final = stream_durations(out)
    if abs(final.get("video", 0) - final.get("audio", 0)) > 1.5 / fps:
        warn(f"final picture and sound differ by {abs(final['video'] - final['audio']) * 1000:.0f} ms")
    if max_seconds and final.get("video", 0) >= max_seconds:
        warn(f"the final video is {final['video']:.1f} s; the limit is {max_seconds:g} s")
    manifest["seconds"] = round(final.get("video", result_len), 3)
    manifest["warnings"] = WARNINGS
    manifest["render_sha256"] = review.file_hash(out)
    with open(os.path.join(out_dir, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2, ensure_ascii=False)
    print(f"Done: {out}")
    if WARNINGS:
        print(f"{len(WARNINGS)} warning(s); check them before posting.")


if __name__ == "__main__":
    main()
