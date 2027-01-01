#!/usr/bin/env python3
"""Review playback in order, before encoding and again on the actual file.

Run scan, probe, then require with the same stage and arguments. Only decisions.json
is editable. All other files live in the temporary review directory. Renderer imports
the dependency-free verification path, even under python -I.
"""
import argparse
import difflib
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
CONFIG = HERE.parents[2] / "threshold.json"


def read(path):
    return json.loads(Path(path).read_text(encoding="utf8"))


def write(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    tmp.replace(path)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def file_hash(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def binding(stage, manifest, video_hash, edit_hash, transcript_hash=None):
    """Bind every decision to the media, exact edit, playback order, speed and scan rules."""
    if manifest.get("edit_sha256", edit_hash) != edit_hash:
        raise ValueError("edit changed, remake the plan")
    key = "source_sha256" if stage == "plan" else "render_sha256"
    if manifest.get(key, video_hash) != video_hash:
        raise ValueError("video changed, use its own manifest")
    return digest([stage, video_hash, edit_hash, transcript_hash, manifest["kept_spans"],
                   manifest.get("speed", 1), manifest.get("words_sha256"), manifest.get("cut_conflicts"),
                   manifest.get("plan_review") if stage == "final" else None,
                   read(CONFIG)["repeatReview"], file_hash(__file__), file_hash(HERE / "repeat_audio.py")])


def require(directory, key):
    path = Path(directory)
    report = read(path / "report.json")
    if report["binding"] != key:
        raise ValueError("stale review, scan again in a fresh folder")
    if report["conflicts"]:
        raise ValueError("blocked removals in the plan, correct the edit first")
    ids = {f["id"] for f in report["flags"]}
    decisions = read(path / "decisions.json")
    if decisions["report"] != digest(report) or set(decisions["items"]) != ids:
        raise ValueError("missing, extra or outdated decisions")
    if ids:
        probe = read(path / "probes.json")
        if (probe["report"] != digest(report) or set(probe["items"]) != ids or
                any(len(pair) != 2 or pair[0]["range"][1] != pair[1]["range"][0]
                    or any("words" not in side for side in pair) for pair in probe["items"].values())):
            raise ValueError("missing or outdated probes")
    pending = []
    seen = set()
    for k, item in decisions["items"].items():
        # A proposed cut is still present in this version. Only a new scan can clear it.
        if item.get("action") != "keep" or any(
                not isinstance(item.get(field), str) or item[field].strip().lower() in
                ("", "-", "ok", "yes", "keep", "todo", "n/a", "unknown", "overlap", "checked",
                 "false positive", "transcript overlap", "intentional", "resolved")
                for field in ("reason", "evidence")):
            pending.append(k)
            continue
        verdict = (item["reason"].strip().casefold(), item["evidence"].strip().casefold())
        if verdict in seen:
            pending.append(k)
        seen.add(verdict)
    if pending:
        raise ValueError(f"{len(pending)} unresolved repeat flags: {', '.join(sorted(pending))}")
    return {"binding": key, "reviewed": len(ids), "decisions": digest(decisions)}


def flag(kind, start, split, end, detail):
    return dict(kind=kind, start=round(start, 3), split=round(split, 3), end=round(end, 3), detail=detail)


def project(words, spans, speed):
    """Match the renderer and check_video's playback clock, including joins and moved blocks."""
    elapsed = 0.0
    for a, b in spans:
        for w in words:
            if a <= (w["start"] + w["end"]) / 2 < b:
                yield dict(w=w["w"], start=(elapsed + max(a, w["start"]) - a) / speed,
                           end=(elapsed + min(b, w["end"]) - a) / speed)
        elapsed += b - a


def source_ranges(start, end, spans, speed):
    result, elapsed = [], 0.0
    for a, b in spans:
        lo, hi = max(0, start * speed - elapsed), min(b-a, end * speed - elapsed)
        if hi > lo:
            result.append([round(a+lo, 3), round(a+hi, 3)])
        elapsed += b - a
    return result


def keys(words):
    return [re.sub(r"[^\w]", "", w["w"].casefold()) for w in words]


def near(left, right):
    """A plural, clipped word, changed word or single insertion in a restart."""
    if len(left) == len(right):
        diffs = [(a, b) for a, b in zip(left, right) if a != b]
        if len(diffs) != 1:
            return False
        a, b = diffs[0]
        if len(left) >= 3:
            return True
        if min(len(a), len(b)) < 3 or a[0] != b[0]:
            return False
        return difflib.SequenceMatcher(None, a, b).ratio() >= (.85 if len(left) == 1 else .7)
    if len(left) > len(right):
        left, right = right, left
    return len(left) >= 2 and any(left == right[:i] + right[i+1:] for i in range(1, len(right)-1))


def text_flags(words, settings, clock=1):
    """Exact or near, even across punctuation, rows, different takes and cuts."""
    # Hundreds of overlapping n-grams can describe one ASR loop. Keep the raw transcript
    # intact and require a decision on the complete run before looking for other pairs.
    from transcribe import collapse_loops
    words, loops = collapse_loops(words)
    for loop in loops:
        a, b = loop["start"], loop["end"]
        yield flag("loop", a, (a+b)/2, b, f"{loop['repeated']} × {loop['times']}")
    tokens = keys(words)
    for w, token in zip(words, tokens):
        duration = (w["end"] - w["start"]) * clock
        limit = settings["longWordSeconds"]
        if token.isalpha() and len(token) <= 3:
            limit = min(limit, settings["shortWordSeconds"])
        if duration + 1e-6 >= limit:
            yield flag("stretch", w["start"], (w["start"] + w["end"]) / 2, w["end"],
                       f"{w['w']} ({duration:.2f}s)")
    limit = settings["maxPhraseWords"]
    # Keep the longest explanation for nested matches of the same pair of attempts.
    pairs = []
    for i in range(len(tokens)):
        for n in range(1, min(limit, len(tokens) - i) + 1):
            left = tokens[i:i+n]
            if not all(left):
                continue
            for gap in range(1 if n == 1 else 4):
                j = i + n + gap
                if j >= len(tokens) or words[j]["start"] - words[i+n-1]["end"] > 3:
                    break
                for m in ([n] if gap else [n, n-1, n+1]):
                    if not 1 <= m <= limit or j+m > len(tokens):
                        continue
                    right = tokens[j:j+m]
                    if not all(right):
                        continue
                    if left == right:
                        kind = "exact"
                    elif near(left, right):
                        kind = "near"
                    else:
                        continue
                    pairs.append((i, i+n, j, j+m, kind))
    picked = []
    def priority(p):
        return (p[4] == "exact", p[1]-p[0]+p[3]-p[2])

    for i, h, j, k, kind in sorted(pairs, key=priority, reverse=True):
        if any((a <= i and h <= b and c <= j and k <= d) or
               (kind == "near" and min(b, h)-max(a, i) >= 2 and min(d, k)-max(c, j) >= 2)
               for a, b, c, d in picked):
            continue
        picked.append((i, h, j, k))
        yield flag(kind, words[i]["start"], words[j]["start"], words[k-1]["end"],
                   " ".join(tokens[i:h]) + " / " + " ".join(tokens[j:k]))


def check_pieces(transcript, video_hash, samples):
    meta = transcript.get("review", {})
    edges = meta.get("edges_16k", [])
    if (meta.get("video_sha256") != video_hash or meta.get("model") != "small"
            or not transcript.get("words") or len(edges) < 2 or edges[0] != 0 or edges[-1] != samples
            or any(not 0 < b-a <= 12 * 16000 for a, b in zip(edges, edges[1:]))):
        raise ValueError("need a complete local --model small --pieces transcript of this video")


def find_flags(pcm, spec, manifest, transcript, stage, settings):
    import repeat_audio
    spans = manifest["kept_spans"]
    speed = manifest.get("speed", 1)
    clock = speed if stage == "plan" else 1
    planned = list(project(spec["words"], spans, speed))
    flags = list(text_flags(planned, settings, speed))
    for f in flags:
        f["origin"] = "source"
    if stage == "final":
        from check_video import differences, pieces
        heard = transcript["words"]
        for f in text_flags(heard, settings):
            flags.append(dict(f, origin="pieces"))
        for d in differences(pieces(planned), pieces(heard)):
            if d["twice"]:
                flags.append(dict(flag("extra", d["start"], (d["start"] + d["end"]) / 2,
                                       d["end"], d["heard"]), origin="pieces"))
    for score, a, b, length in repeat_audio.matches(pcm, settings["audioScore"]):
        flags.append(dict(flag("audio", a/clock, b/clock, (b+length)/clock,
                               f"similar sound, score {score}"), origin="audio"))
    # When both transcripts found the same pair, retain both readings in one decision.
    # Do not merge neighbouring restarts, or acoustic-only and stretched-word findings.
    combined = []
    for f in flags:
        if f["origin"] == "pieces":
            twin = next((p for p in combined if p["origin"] == "source" and p["kind"] == f["kind"]
                         and abs(p["split"]-f["split"]) < .35 and abs(p["start"]-f["start"]) < .5), None)
            if twin:
                twin["pieces"] = f
                continue
        combined.append(f)
    flags = sorted(combined, key=lambda f: (f["start"], f["split"]))
    for i, f in enumerate(flags, 1):
        f["id"] = f"R{i:03}"
        f["source"] = source_ranges(f["start"], f["end"], spans, speed)
    return flags


def probe_table(flags, probes):
    """Readable companion to the full timing evidence."""
    lines = ["# Repeat checks", "", "| ID | Playback seconds | Finding | Before split | After split |",
             "|---|---|---|---|---|"]
    for f in flags:
        sides = [" ".join(w for w, _ in side["words"]) or "(no words)" for side in probes[f["id"]]]
        detail = f["detail"] + (" + " + f["pieces"]["detail"] if "pieces" in f else "")
        cells = [f["id"], f"{f['start']:.2f} / {f['split']:.2f} / {f['end']:.2f}",
                 f"{f['origin']} {f['kind']} — {detail}", *sides]
        lines.append("| " + " | ".join(c.replace("|", "&#124;").replace("\n", " ") for c in cells) + " |")
    return "\n".join(lines) + "\n"


def run(args):
    folder = args.out
    manifest, spec = read(args.manifest), read(args.edit)
    final = args.stage == "final"
    video_hash, edit_hash = file_hash(args.video), file_hash(args.edit)
    transcript = read(args.transcript) if args.transcript else {}
    if not spec.get("words") and not final:
        spec["words"] = transcript["words"]
    if "words_sha256" in manifest and manifest["words_sha256"] != digest(spec["words"]):
        raise ValueError("wrong source transcript")
    key = binding(args.stage, manifest, video_hash, edit_hash, digest(transcript) if final else None)
    if args.action == "require":
        if final and (not manifest.get("plan_review") or not manifest.get("render_sha256")):
            raise ValueError("older render, no verified plan review")
        print(require(folder, key))
        return
    import repeat_audio
    clock = 1 if final else manifest.get("speed", 1)
    pcm = repeat_audio.decode(args.video, None if final else manifest["kept_spans"])
    if abs(len(pcm) / repeat_audio.RATE / clock - manifest["seconds"]) > .25:
        raise ValueError("audio duration disagrees with manifest")
    if final:
        check_pieces(transcript, video_hash, len(pcm))
    if args.action == "probe":
        report = read(folder / "report.json")
        if report["binding"] != key:
            raise ValueError("stale review, scan again")
        probes = repeat_audio.probe(pcm, report["flags"], clock)
        write(folder / "probes.json", dict(report=digest(report), items=probes))
        (folder / "review.md").write_text(probe_table(report["flags"], probes), encoding="utf8")
        print(f"{len(probes)} pairs of independently decoded windows, see review.md")
        return
    folder.mkdir(parents=True, exist_ok=True)
    if (folder / "decisions.json").exists():
        raise ValueError("existing decisions, reuse the scan or choose a fresh review directory")
    flags = find_flags(pcm, spec, manifest, transcript, args.stage, read(CONFIG)["repeatReview"])
    report = dict(stage=args.stage, binding=key, seconds=manifest["seconds"], flags=flags,
                  conflicts=manifest.get("cut_conflicts", []))
    write(folder / "report.json", report)
    choices = {f["id"]: dict(action="", reason="", evidence="") for f in flags}
    write(folder / "decisions.json", dict(report=digest(report), items=choices))
    print(f"{len(flags)} repeat flags, {len(report['conflicts'])} blocked removals. Review required.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=["scan", "probe", "require"])
    ap.add_argument("stage", choices=["plan", "final"])
    for option in ("video", "edit", "manifest", "out"):
        ap.add_argument("--" + option, type=Path, required=True)
    ap.add_argument("--transcript", type=Path, help="required for final, or a plan with external words")
    try:
        run(ap.parse_args())
    except (ValueError, KeyError, OSError) as exc:
        sys.exit(f"Repeat review blocked: {exc}")
