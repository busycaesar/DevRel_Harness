---
name: orch-video-create
description: Make a YouTube video or one or more shorts for the topic folder I'm in, from the raw clips or the finished YouTube video
argument-hint: "youtube|short [--from raw|youtube] [how many] [script link] [notes]"
disable-model-invocation: true
---

`HARNESS` below is the folder two levels above this skill's own folder. Use its full path wherever it appears.

You run the whole video edit for the topic folder this session started in, by calling the three steps in order. Each step is a skill. Follow its instructions and don't do its work yourself.

Input: whatever was passed to this skill. It holds:

- **The target:** `youtube` or `short`. Required.
- **The source:** `--from raw` (the default) or `--from youtube`, for shorts cut from the finished YouTube video. A YouTube video always comes from the raw clips.
- **How many shorts,** such as `3`. Optional: without it, step 2 suggests a number, or makes one short if I named a single subject.
- **The script,** as a link to a page or document, such as in Notion. Optional, and only for a YouTube video: it tells step 2 the structure I meant to follow, so parts I recorded out of order end up in the right place. For a short, tell me the script isn't used.
- **Notes for step 2,** such as "keep the demo at 5:10" or "one short about the guards". Optional.

If the target is missing, ask for it. Never ask for the topic: it's the folder the session started in.

Get every path from `video_project.py paths .`, in `HARNESS/skills/video-edit/scripts/`, run from the folder the session started in. The `.` means that folder, so pass it wherever a step asks for a TOPIC. If the script says it isn't a topic folder, tell me and stop. Never write a folder or file name yourself. Work in a fresh temporary folder.

If I gave a script for a YouTube video, first have step 2 do only its "Read the script" part, so a link that can't be opened shows up before the long transcription.

## 1. Table: `video-create-table`

Run step 1 for the source:

- **Raw clips:** it makes the shared table, or reuses it if the raw clips haven't changed.
- **YouTube video:** it converts the shared table to the YouTube video's time, without transcribing again. If there is no YouTube video yet, stop and offer to run `/devrel:orch-video-create youtube` first.

Tell me the source, the number of rows, the length, and any transcript repairs. Steps 2 and 3 use the table and the video that step 1 reports.

## 2. Decisions: `video-pick-rows`

Run step 2 for the target, with my notes and the script:

- **YouTube:** it keeps every row except restarts, retakes, edit cues and repeats. With a script, it also puts the parts in the script's order.
- **Shorts:** for more than one, or no count, it first proposes the set: each short's topic, rows and length. Wait for my approval of the set. Then, for each short, it suggests rows and I pick. Wait for my picks and my approval of the length before going on.

It writes one edit file per video to the temporary folder.

## 3. Review before rendering

Run the plan of step 3 (`render.py --plan`) for every edit file, and show me a short summary:

- **YouTube:** the length before and after, the rows dropped with their reasons, the chapters, and the possible retakes the plan left in. With a script, also the new order next to the recorded one, what moved, the script sections I didn't record, what I said that isn't in the script and where it went, and any line that sounds wrong in its new place.
- **Shorts:** for each short, its topic, kept rows, length against the release's `maxSeconds`, from `threshold.json` and layout.

Ask me to approve. If I ask for changes, send them back to step 2, then show the summary again. Don't render until I approve.

## 4. Render: `video-edit`

Run step 3 for each edit file, one at a time. If it reports a problem, such as a clipped word at an edge or a warning, send it back to step 2 to fix the decisions, then render again. Repeat until it's clean, or tell me what's left.

For a short, also check what the viewer hears, since the plan shows only what was meant to be kept. Transcribe the rendered short with `transcribe.py VIDEO --engine local --model small.en --terms "NAMES" --out FOLDER`, and read it against the picks. Look for pieces of neighbouring words at a join, an "uh", a false start such as "both both", or a clipped first or last sound, and use `probe_words.py` to check a stretch of the source. Look at frames from every layout and every join: the whole head is in frame, captions never touch the face or the screen, the screen text is readable, and names are spelled right. Send anything wrong back to step 2.

Save each result in its release, as `video-edit` says: `youtube`, or `shorts.next` for each new short, in the planned order. Ask before replacing an existing video.

## 5. Report

For each video, give me its path, its length, and anything you couldn't verify, plus the chapters for YouTube. You can't listen to them, so ask me to play each one once.

Only when I ask: titles and a description with `/devrel:video-create-title`; the thumbnails with `/devrel:orch-video-create-thumbnail`; publishing to YouTube with `/devrel:video-publish-youtube`, and to the other platforms with `/devrel:orch-social-create-post`.
