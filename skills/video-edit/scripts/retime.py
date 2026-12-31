#!/usr/bin/env python3
"""Move the shared transcript and table from raw time to the time of a rendered video.

    python3 retime.py --shared SHARED_DIR --manifest RELEASE/manifest.json --out DIR

A short cut from youtube/video.mp4 needs the transcript in that video's time. The video was rendered
from the raw clips, and its manifest's "kept_spans" say which raw time ended up where, so there is no
need to transcribe again. Mechanical: the same inputs always give the same files.

Writes transcript.json, table.json and table.md to DIR. Only words that are in the video are kept.
Rows keep their raw row number as "rawRow", and their frame points at the shared frames folder.
Standard library only.
"""
import argparse, json, os, sys


def stamp(t):
    m, s = divmod(t, 60)
    h, m = divmod(int(m), 60)
    return f"{h}:{m:02d}:{s:04.1f}" if h else f"{int(m)}:{s:04.1f}"


def main():
    ap = argparse.ArgumentParser(description="Move the shared transcript and table to a rendered video's time.")
    ap.add_argument("--shared", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    words = json.load(open(os.path.join(a.shared, "transcript.json"), encoding="utf-8"))["words"]
    table = json.load(open(os.path.join(a.shared, "table.json"), encoding="utf-8"))
    m = json.load(open(a.manifest, encoding="utf-8"))
    spans, speed = m["kept_spans"], float(m.get("speed", 1.0))
    if not spans:
        sys.exit("The manifest has no kept_spans")

    def place(t):
        """Where raw time t is in the video, or None if it was cut."""
        acc = 0.0
        for s, e in spans:
            if s <= t <= e:
                return round((acc + t - s) / speed, 3)
            acc += e - s
        return None

    moved = any(b[0] < a[1] - 0.001 for a, b in zip(spans, spans[1:]))  # blocks play in another order

    def place_word(w):
        """A word's start and end, inside the span that holds its middle."""
        acc, mid = 0.0, (w["start"] + w["end"]) / 2
        for s, e in spans:
            if s <= mid <= e:
                return tuple(round((acc + min(max(t, s), e) - s) / speed, 3) for t in (w["start"], w["end"]))
            acc += e - s

    new_index, out_words = {}, []
    for i, w in enumerate(words):
        mid = place((w["start"] + w["end"]) / 2)
        if mid is None:
            continue
        s, e = place_word(w) if moved else (place(w["start"]), place(w["end"]))
        s = s if s is not None else mid
        e = e if e is not None else mid
        new_index[i] = len(out_words)
        out_words.append({"w": w["w"], "start": min(s, mid), "end": max(e, mid)})

    if moved:  # words and rows go in the order they play
        by_time = sorted(range(len(out_words)), key=lambda k: (out_words[k]["start"], k))
        at = {old: new for new, old in enumerate(by_time)}
        out_words = [out_words[k] for k in by_time]
        new_index = {i: at[k] for i, k in new_index.items()}
    rows, source_rows = [], table["rows"]
    if moved:
        source_rows = sorted(source_rows, key=lambda r: min(
            (new_index[i] for i in range(r["first"], r["last"] + 1) if i in new_index), default=-1))
    for r in source_rows:
        ids = [new_index[i] for i in range(r["first"], r["last"] + 1) if i in new_index]
        if not ids:
            continue
        rows.append(dict(r, n=len(rows) + 1, rawRow=r["n"], first=ids[0], last=ids[-1],
                         start=out_words[ids[0]]["start"], end=out_words[ids[-1]]["end"],
                         text=" ".join(out_words[i]["w"] for i in ids),
                         frame=os.path.join(os.path.abspath(a.shared), r["frame"]),
                         changes=[t for t in (place(c) for c in r["changes"]) if t is not None]))
        if r["view"] == "mixed":  # the switch moves with the video; if it was cut, the row starts as "to"
            t = place(r["switch"])
            if t is None or t <= rows[-1]["start"]:
                rows[-1] = {k: v for k, v in rows[-1].items() if k not in ("from", "to", "switch")} | {"view": r["to"]}
            elif t >= rows[-1]["end"]:
                rows[-1] = {k: v for k, v in rows[-1].items() if k not in ("from", "to", "switch")} | {"view": r["from"]}
            else:
                rows[-1]["switch"] = t
    os.makedirs(a.out, exist_ok=True)
    video = m.get("video", "video.mp4")
    json.dump({"source": "retimed from " + table["video"], "video": video, "duration": m["seconds"],
               "words": out_words}, open(os.path.join(a.out, "transcript.json"), "w", encoding="utf-8"),
              ensure_ascii=False)
    out_table = dict(table, video="video.mp4", duration=m["seconds"], words=len(out_words), rows=rows,
                     retimedFrom=table["video"])
    json.dump(out_table, open(os.path.join(a.out, "table.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    md = [f"# Table: the rendered video\n", f"{len(rows)} rows, {stamp(m['seconds'])} long. Times are in the rendered video; "
          "\"Raw\" is the row number in the shared table.\n",
          "| # | Raw | Time | Length | Words | View | Motion |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        view = f"mixed ({r['from']} to {r['to']} at {stamp(r['switch'])})" if r["view"] == "mixed" else r["view"]
        md.append(f"| {r['n']} | {r['rawRow']} | {stamp(r['start'])} | {r['end'] - r['start']:.1f}s | {r['text']} "
                  f"| {view} | {r['motionLabel']} |")
    open(os.path.join(a.out, "table.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print(f"{len(out_words)} of {len(words)} words and {len(rows)} rows are in the video -> {a.out}")


if __name__ == "__main__":
    main()
