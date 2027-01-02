#!/usr/bin/env python3
"""Turn step 2's decisions into the edit file that render.py follows.

    python3 make_edit.py --table SHARED/table.json --transcript SHARED/transcript.json \
        --decisions decisions.json --format youtube --out RELEASE/edit.json [--max-seconds 90]

Mechanical: the same inputs always give the same edit file. All the judgment is in decisions.json:

{
  "rows": "all",                 # or a list of row numbers [1, 2, 5], in story order
  "drop": [3, 4],                # with "all": rows to leave out (restarts, retakes, tangents)
  "phrases": {"7": "the words to keep"},   # keep only these exact words of a row
  "why": {"3": "restart", "4": "retake of row 5"},   # a reason per dropped row, for the report
  "sections": [[1, "Intro"], [12, "How it works"]],  # the row where each section starts
  "order": [[1, 11], [40, 90], [12, 39]],  # youtube: play these blocks of rows [first, last] in this
                                 # order, when it was recorded in another; every kept row in one block
  "render": {"replace": {"cloud": "Claude"}, ...}   # any render.py key; "speed" only when the
                                 # person asked for another one than shorts.speed in threshold.json
}

The edit file gets: the kept rows, the "ranges" they make, every transcript word (so it needs
nothing else to render), "chapters" from the sections (youtube), "blocks" from the order (youtube,
only when it differs from the recording), "caption_breaks" at each section
start (short), "screen" from the table's view column (short, unless "render" gives one), and
"max_seconds". It prints each kept row with its length, and the total. Standard library only.
"""
import argparse, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import video_project


def clean(s):
    return re.sub(r"[^\w']", "", s.lower())


def stamp(t):
    m, s = divmod(max(0.0, t), 60)
    return f"{int(m)}:{s:04.1f}"


def screen_spans(rows, gap=3.0):
    """When the screen is shared, from the table's view column: whole rows, split at a switch."""
    spans = []
    for r in rows:
        view = r["view"]
        if view == "screen":
            span = [r["start"], r["end"]]
        elif view == "mixed" and "screen" in (r.get("from"), r.get("to")):
            span = [r["switch"], r["end"]] if r["to"] == "screen" else [r["start"], r["switch"]]
        else:
            continue
        if spans and span[0] - spans[-1][1] <= gap:
            spans[-1][1] = max(spans[-1][1], span[1])
        else:
            spans.append(span)
    return [[round(a, 2), round(b, 2)] for a, b in spans]


def story_blocks(order, kept):
    """The kept rows of each block, in story order. Blocks that already follow each other in the
    recording become one, so a recording that is in order gives a single block."""
    blocks, seen = [], set()
    for first, last in order:
        block = [n for n in kept if int(first) <= n <= int(last)]
        if int(first) > int(last) or seen & set(block):
            sys.exit(f"order: block {first}-{last} is backwards or repeats a row of another block")
        seen |= set(block)
        if block and blocks and kept.index(block[0]) == kept.index(blocks[-1][-1]) + 1:
            blocks[-1] += block
        elif block:
            blocks.append(block)
    missing = [n for n in kept if n not in seen]
    if missing:
        sys.exit(f"order: these kept rows are in no block: {missing}")
    return blocks


def short_speed():
    """shorts.speed from threshold.json, so a short never depends on step 2 to write it."""
    try:
        speed = video_project.thresholds().get("shorts", {}).get("speed")
    except SystemExit:  # only this skill was copied, without the repo's settings
        speed = None
    if not speed:
        print("warning: no shorts.speed in threshold.json; the short plays at 1x", file=sys.stderr)
    return speed or 1.0


def main():
    ap = argparse.ArgumentParser(description="Make the edit file from step 2's decisions.")
    ap.add_argument("--table", required=True)
    ap.add_argument("--transcript", required=True)
    ap.add_argument("--decisions", required=True)
    ap.add_argument("--format", choices=["youtube", "short"], required=True)
    ap.add_argument("--max-seconds", type=float)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    table = json.load(open(a.table, encoding="utf-8"))
    words = json.load(open(a.transcript, encoding="utf-8"))["words"]
    d = json.load(open(a.decisions, encoding="utf-8"))
    rows = {r["n"]: r for r in table["rows"]}
    render = dict(d.get("render", {}))
    if a.format == "short" and not render.get("speed"):
        render["speed"] = short_speed()
    speed = float(render.get("speed", 1.0))

    if d.get("rows", "all") == "all":
        drop = {int(n) for n in d.get("drop", [])}
        order = [n for n in sorted(rows) if n not in drop]
    else:
        order = [int(n) for n in d["rows"]]
    blocks = []
    if d.get("order"):
        if a.format != "youtube" or d.get("rows", "all") != "all":
            sys.exit("\"order\" is only for a YouTube edit with \"rows\": \"all\"")
        blocks = story_blocks(d["order"], order)
    moved = len(blocks) > 1
    phrases = {int(k): v for k, v in d.get("phrases", {}).items()}
    for n in order + list(phrases):
        if n not in rows:
            sys.exit(f"row {n} does not exist (1-{len(rows)})")

    kept, keep_ids = [], []
    for n in order:
        r = rows[n]
        ids = list(range(r["first"], r["last"] + 1))
        if phrases.get(n):
            p = [clean(x) for x in phrases[n].split() if clean(x)]
            ws = [clean(words[i]["w"]) for i in ids]
            hit = [j for j in range(len(ws) - len(p) + 1) if ws[j:j + len(p)] == p]
            if not p or not hit:
                sys.exit(f"row {n}: \"{phrases[n]}\" is not in: {r['text']}")
            ids = ids[hit[0]:hit[0] + len(p)]
        kept.append({"n": n, "keep": phrases.get(n)})
        keep_ids.append(ids)

    ranges = []  # consecutive words make one range; a jump (dropped row or new order) starts another
    for ids in keep_ids:
        for i in ids:
            if ranges and ranges[-1][1] == i - 1:
                ranges[-1][1] = i
            else:
                ranges.append([i, i])
    spans = [[round(words[x]["start"] - 0.01, 3), round(words[y]["end"] + 0.01, 3)] for x, y in ranges]

    edit = {"format": a.format, "made_from": {"video": table["video"], "duration": table["duration"],
            "table_rows": len(rows)}, "rows": kept}
    if a.max_seconds:
        edit["max_seconds"] = a.max_seconds
    sections = sorted((int(n), title) for n, title in d.get("sections", []))
    if moved:
        ids_of = dict(zip(order, keep_ids))
        edit["blocks"] = [[words[ids_of[b[0]][0]]["start"], words[ids_of[b[-1]][-1]]["end"]] for b in blocks]
        # a chapter starts at the first row of its section that is kept, in story order
        story = [n for b in blocks for n in b]
        starts = {}
        for k, (n, title) in enumerate(sections):
            stop = sections[k + 1][0] if k + 1 < len(sections) else len(rows) + 1
            first = next((m for m in order if n <= m < stop), None)
            if first is None:
                print(f"warning: no rows are kept in section \"{title}\"; it gets no chapter", file=sys.stderr)
            else:
                starts[first] = title
        if starts:
            edit["chapters"] = [[words[ids_of[n][0]]["start"], starts[n]] for n in story if n in starts]
    elif sections and a.format == "youtube":
        edit["chapters"] = [[0.0 if k == 0 else rows[n]["start"], title] for k, (n, title) in enumerate(sections)]
    if sections and a.format == "short":
        edit["caption_breaks"] = [rows[n]["start"] for n, _ in sections[1:] if n in order]
    if a.format == "short" and "screen" not in render:
        edit["screen"] = screen_spans([rows[n] for n in sorted(rows)])
    edit.update(render)
    edit["ranges"] = spans
    edit["words"] = words
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(edit, fh, indent=1, ensure_ascii=False)

    total = 0.0
    for item, ids in zip(kept, keep_ids):
        secs = (words[ids[-1]]["end"] - words[ids[0]]["start"]) / speed
        total += secs
        print(f"| {item['n']} | {stamp(words[ids[0]]['start'])} | {secs:.1f}s | {' '.join(words[i]['w'] for i in ids)[:100]} |")
    print(f"{len(kept)} of {len(rows)} rows kept, {len(spans)} ranges. About {total:.0f} s at {speed:g}x before "
          f"pauses and fillers are trimmed; render.py --plan gives the exact length.")
    if moved:
        print("Story order, by row: " + ", ".join(f"{b[0]}-{b[-1]}" for b in blocks))
    if a.max_seconds and total >= a.max_seconds:
        print(f"warning: that is over the {a.max_seconds:g} s limit", file=sys.stderr)
    print(a.out)


if __name__ == "__main__":
    main()
