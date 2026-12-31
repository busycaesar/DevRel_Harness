---
name: video-create-table
description: Step 1 of a video edit. Turn a topic's raw clips, or any video, into a word-timed transcript and a numbered table of its sentences, with a frame, screen-or-camera view and on-screen motion for every row. For a topic's finished YouTube video, it moves the shared table to that video's time instead of transcribing again. Purely mechanical, so the same input always gives the same table. Use when a video needs a table before an edit, or when asked for a video's transcript or table.
license: MIT
---

# Create the table

Turn a video into the transcript and table that every later step reads. This step makes no decisions: no sections, no roles, nothing about what to cut. That is step 2, `video-pick-rows`.

The scripts are in this skill's folder at `../video-edit/scripts/`. Call that folder `SCRIPTS`. For a topic, get every path with `python3 SCRIPTS/video_project.py paths TOPIC`, where TOPIC is its name, or `.` for the topic folder you are in. Never write a folder or file name yourself: every path comes from this JSON, which follows `video-structure.json`. If the topic name matches several topics or none, list the topics (`topics`) and ask.

There are two sources, and each has its own mode.

## Source: the raw clips (default)

1. **Get one video.** Run `python3 SCRIPTS/video_project.py join-raw TOPIC`. It prints the video to use: the only raw clip, or the clips joined in order into the shared video. For a video given by any other path, use that path.
2. **Make the table:**

   ```bash
   python3 SCRIPTS/create_table.py VIDEO --out SHARED_DIR --terms "NAMES"
   ```

   `SHARED_DIR` is `shared.dir` from the paths. Pass the names and jargon you can expect, such as product and people names, with `--terms`, so they're spelled right.

If `python3` lacks the packages, run the same script with `uv run --no-project --python 3.12 --with faster-whisper python -I SCRIPTS/create_table.py ...`. Run `python3 SCRIPTS/check_setup.py` when something is missing. Transcription is always local, so the audio never leaves the machine.

The table goes in the shared folder, and it's reused afterwards. Skip this step when `shared.table` already exists and is newer than every raw clip, and say that you reused it.

## Source: the YouTube video

A short cut from the finished YouTube video needs the table in that video's time. Don't transcribe again: the YouTube release's manifest says which raw time ended up where.

1. Check that the YouTube release has its `video` and `manifest`, and that `shared.table` exists. If either is missing, say so: the YouTube video has to be made with `/devrel:orch-video-create youtube` first.
2. Convert the table, into a fresh temporary folder, never the shared folder:

   ```bash
   python3 SCRIPTS/retime.py --shared SHARED_DIR --manifest YOUTUBE_MANIFEST --out TMP/table
   ```

   It writes `transcript.json`, `table.json` and `table.md` in the YouTube video's time, with only the words that made it into the video. Each row keeps its row number in the shared table as `rawRow`.

The video for steps 2 and 3 is then the YouTube video, not the raw clips.

## Keep it repeatable

- Don't change the settings between runs of the same video: the model (`small.en` by default), the terms, and the thresholds at the top of `create_table.py`. They are written into `table.json`.
- If `transcript.json` already exists in the shared folder, it is reused. To transcribe again, for example with new `--terms`, delete `transcript.json` first and say so.
- Never edit the files by hand. Fixes to names belong in step 2, as `replace`.

## Report

Give the source, the number of rows and the length, and the paths of `table.md`, `table.json`, `transcript.json` and the video steps 2 and 3 should use. Mention every line that starts "Transcript repaired": Whisper repeated a word in a loop there, and the loop was removed, so step 2 should check that stretch against the audio.
