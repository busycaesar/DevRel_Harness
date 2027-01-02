---
name: video-edit
description: Step 3 of a video edit. Render a video from an edit file, as a YouTube video or a vertical short with burned captions. Purely mechanical, so the same video and edit file always give the same output, byte for byte. Use after video-pick-rows, or to re-render a release from its saved edit.json.
metadata:
  version: 2.0.0
license: MIT
---

# Edit the video

Render exactly what the edit file says. Make no editorial decisions here: what stays, the cuts, the captions, the layout and the speed are all in the edit file. To change the video, change the edit file in step 2, never this step.

The scripts are in `scripts/` in this skill's folder.

## Inputs

- **The edit file**, written by `make_edit.py` in `video-pick-rows`. A release keeps its own as `edit` in the paths from `python3 scripts/video_project.py release TOPIC youtube` (or `short N`), where TOPIC is its name, or `.` for the topic folder you are in.
- **The video the edit file's times refer to.** For an edit from the raw clips, that's the shared video printed by `python3 scripts/video_project.py join-raw TOPIC`. For a short cut from the YouTube video, it's the YouTube video.

## Render

Use the plan from the caller. When running on its own, start with a plan in a fresh temporary folder.

```bash
python3 scripts/render.py EDIT --video VIDEO --out PLAN --plan
```

Use the caller’s verified plan review, or have `/devrel:video-review-plan` review it. Follow [repeat review](references/repeat-review.md). Return blocked removals and unresolved repeats to step 2. After clearance use its PLAN_REVIEW directory and a separate temporary output directory.

```bash
python3 scripts/render.py EDIT --video VIDEO --out TMP --repeat-review PLAN_REVIEW
```

The plan prints the length and writes `edit-plan.md`, with every removal and its reason, and possible retakes left in. The render writes `video.mp4`, `captions.srt`, `manifest.json`, `chapters.txt` (YouTube), `cuts.jpg` and `edit-report.md`. If `python3` lacks Pillow, use `uv run --no-project --python 3.12 --with pillow python -I scripts/render.py ...`.

## Check

- Read the warnings in the output and in `manifest.json`, such as a range that starts mid-sentence, a short over its time limit, or sound and picture out of sync.
- Run the edge check, and report each edge where the voice is still sounding just outside the kept audio:

  ```bash
  python3 scripts/check_edges.py VIDEO TMP/manifest.json --transcript TRANSCRIPT
  ```

Don't fix anything here. Report the problems, so step 2 can change the edit file, for example with an `exact_cut` or a moved range, and render again.

## Save

Get the review and fresh transcript from `/devrel:video-review-final` for this exact output. Run the following immediately before saving. Stop on failure or any unresolved finding. Always review again after an edit or a new render.

```bash
python3 scripts/review_repeats.py require final --video TMP/video.mp4 --edit EDIT --manifest TMP/manifest.json --transcript FINAL_TRANSCRIPT --out FINAL_REVIEW
```

Copy `video.mp4`, `captions.srt`, `manifest.json` and the edit file into the release, using the paths from `release`. If the release already has a `video.mp4`, ask before replacing it, unless `/devrel:orch-video-create` runs this: it moves the old one aside and goes on. Never change anything in the raw clips or the shared folder.

The renderer's rules for pauses, fillers, audio, framing and captions are in [editing rules](references/editing-rules.md). Publishing is a separate request: use `/devrel:video-publish-youtube` for YouTube, and `/devrel:orch-social-create-post` for the other platforms.
