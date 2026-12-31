---
name: video-pick-rows
description: Step 2 of a video edit. Read a video's table and decide which rows stay, for a YouTube video or a short, then write the edit file the renderer follows. For YouTube it keeps everything except restarts, retakes, edit cues and repeats. For shorts it plans one or several, suggests rows, and the person picks, under the shorts limit each. Use after video-create-table, or when asked to choose what goes in an edit.
license: MIT
---

# Pick the rows

This is the only step of an edit that uses judgment. Read the table, decide what the viewer hears, and write it all down. The renderer (`video-edit`) then follows the file exactly, so every decision has to be in it.

The scripts are in this skill's folder at `../video-edit/scripts/`. Call that folder `SCRIPTS`. Get every path from `python3 SCRIPTS/video_project.py paths TOPIC`, never by writing folder names yourself.

## Inputs

- **The target:** `youtube` or `short`, and for shorts how many, if the person said.
- **The table** from step 1: `table.md` to read and `table.json` for the script, with `transcript.json`. From the raw clips they're in the shared folder. For shorts cut from the YouTube video, step 1 gives a table in that video's time, and its row numbers are the ones you show.
- **The release** it's for: `release TOPIC youtube`, or `release TOPIC short next` for a new short.

Read the whole table. Each row has a frame, a view (screen, camera or mixed) and a motion label. Open a row's frame whenever it matters: the view is `mixed`, the motion is `lots`, there is a change, or the words refer to something on screen ("as you can see", "this one").

## YouTube: keep everything, drop only what a viewer shouldn't hear

Keep every row by default. Drop a row only for one of these reasons, and write the reason in `why`:

- **Restarts.** When the speaker starts a phrase over, drop the first try and keep the corrected one. Within a row, keep only the corrected part with `phrases`. For "this system sits inside the dot Claude, inside the dot Claude directory", the result should be "this system sits inside the dot Claude directory".
- **Retakes.** When a passage is delivered twice, keep the complete, fluent take, even if it came first. Keep unique examples and caveats from the other take when they add something.
- **Spoken edit cues.** Drop "cut", "cut the clip for…" and other remarks to the editor, and the material they clearly target. Keep ordinary uses of the word "cut". When the target is unclear, drop the least and say so.
- **Repeats.** When the same point is explained twice, minutes apart, keep the clearest complete version.

Never drop a row just to make the video shorter. Fillers, pauses and stutters inside rows are cut by the renderer, so don't drop rows for them.

**Protect what's on screen.** Where the table shows motion between or during rows, such as scrolling, clicking or a demo, check the frames. Keep the stretch with a `keep` range in `render`, including its lead-in and settle, so the renderer doesn't shorten it as a pause.

**Sections.** Find where each topic starts, usually where the speaker announces it, and list them in `sections` by row number. They become the YouTube chapters, so give at least 3, each at least 10 seconds long.

## Shorts: plan the set first

When the person asks for several shorts, or for shorts without saying how many, plan the set before picking any rows:

- Find the sections, as below, and their lengths at the chosen speed.
- Propose the set: for each short, its topic, the rows it would use and its length. Each short stands on its own, stays under the limit, and doesn't repeat another short's rows. With no count given, suggest one from the topics and their lengths, and say why.
- Wait for their approval of the set. Then pick the rows of each short in turn, as below. Each short gets its own decisions and edit file.

## Picking a short's rows: suggest, then the person picks

1. **Find the sections** as above, and give each row a role: `Intro` when it introduces its topic, `Detail` when it adds more, plus `Intro (video)` for the opening, `Outro` for the sign-off and `Restart` for a restart.
2. **Show the table** in your reply: every row's number, time, words, length and role. Point out any row that something on screen contradicts.
3. **Suggest a set of rows** with its length at the chosen speed (1.0 to 1.25, default 1.25). Cover the points that matter, keep the statement and its main reason for each, introduce each section with the speaker's own intro line, keep the source order, and finish every thought. Name everything you left out.
4. **Apply their picks exactly.** They answer with row numbers, words to keep from a row, or topics ("only the intros of topics 1, 3 and 7"). Rows they don't list are out. If a reply could mean keep or cut, say how you read it. When a kept line ends in a dangling clause ("which I use as", "because I have"), offer to drop it with a phrase.
5. **Check the length.** The limit is the release's `maxSeconds`, which comes from `threshold.json`. Over it, say so, name the biggest parts, and suggest what to drop. Repeat until they approve.
6. **Read it in isolation.** Write the picked rows out as one passage and read it as someone who only hears this short: is anything left hanging, does every "this" or "then" refer to something they heard or can see, does it repeat a claim the video corrects? Show the gaps with the rows that would fix them. Don't change their picks yourself.

If they tell you to decide yourself, choose with the rules in step 3, say what you left out, and go on.

## Short layout

For a short, also measure the layout and put it in `render`. Use full-resolution frames from the rows you kept, with `SCRIPTS/contact_sheet.py VIDEO --every 5 --out SHEET.jpg` to see the whole video:

- **`screen`** is filled in from the table's view column. Check it against the frames where the view is `mixed`, and give your own `screen` in `render` if it's wrong. Never invent a screen share, and never hide one.
- **`screen_cam`:** if the screen share has a webcam overlay, its box as `[x, y, w, h]` fractions of the frame, measured to the pixel. Screen parts then stack the face cam above the screen.
- **`screen_focus`:** the part of the screen with the content and the cursor, leaving out browser edges and the overlay. Keep it wide and short, about 0.45 x 0.55 of a 16:9 frame.
- **`focus_x`:** the speaker's horizontal centre in camera parts. Use `focus_spans` where the item being talked about sits off-centre.
- Captions sit in their own band at the bottom and must never touch the face or the item being shown.

## Write the decisions and the edit file

Write `decisions.json` in a fresh temporary folder (format at the top of `SCRIPTS/make_edit.py`):

```json
{"rows": "all", "drop": [3, 4], "why": {"3": "restart", "4": "retake of row 5"},
 "phrases": {"7": "this system sits inside the dot Claude directory"},
 "sections": [[1, "Intro"], [12, "How it works"]],
 "render": {"replace": {"cloud code": "Claude Code"}, "keep": [[301.5, 309.0]]}}
```

For a short, `rows` is the list of picked row numbers in story order, and `render` holds `speed` and the layout. Fix misheard names with `replace`. Then make the edit file:

```bash
python3 SCRIPTS/make_edit.py --table TABLE_JSON --transcript TRANSCRIPT_JSON --decisions DECISIONS --format youtube --out TMP/edit.json
```

For a short, use `--format short --max-seconds MAX` with the release's `maxSeconds`. Write each edit file to the temporary folder; the orchestrator copies it into the release once the render is approved. For several shorts, number them in the planned order, such as `short-1/edit.json` and `short-2/edit.json`.

## Report

Give the rows dropped with their reasons (YouTube), or the kept rows with their length (short), the sections, and anything you were unsure of.
