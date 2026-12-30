# Video

Four skills turn a raw recording into a YouTube video, Shorts and thumbnails. They run locally with Python and ffmpeg, and Claude picks them up from what you ask.

| Skill | What it does |
|---|---|
| [`video-edit`](../skills/video-edit/) | Edits a recording into a finished MP4 |
| [`video-cut-reel`](../skills/video-cut-reel/) | Cuts a captioned vertical 9:16 reel from a longer video |
| [`video-pick-frame`](../skills/video-pick-frame/) | Exports real stills of the speaker for a thumbnail |
| [`video-create-thumbnail`](../skills/video-create-thumbnail/) | Designs a finished thumbnail from a still you supply |

## Topic folders

Each video gets its own folder under `videosDir` (see [Setup](setup.md#video-folder)):

```text
<videosDir>/<topic>/
├── raw/            1.mp4, 2.mov, ... recorded clips, joined in numeric order (any video format)
├── youtube/
│   ├── video.mp4   the edited video for YouTube
│   └── thumbnail.* the landscape thumbnail
├── shorts/
│   └── 1/, 2/ ...  one folder per short
│       ├── video.mp4   the reel
│       └── thumbnail.* the vertical cover
└── work/           transcripts, specs, contact sheets and drafts
```

Ask by topic, such as "edit the harness video" or "make a short for desk-setup". Topic names match loosely, so "desk", "Desk Setup" and "desk-setup" find the same folder. You can also name any file directly, such as "edit walkthrough.mp4".

The skills never change anything in `raw/`. Before replacing a `video.mp4` or a thumbnail, they move the old one to `work/` with a timestamped name.

`scripts/video_project.py` resolves the paths:

```bash
python3 scripts/video_project.py topics           # list topics
python3 scripts/video_project.py paths harness    # every path for a topic, as JSON
python3 scripts/video_project.py init new-topic   # create the folders for a new topic
python3 scripts/video_project.py join-raw harness # join raw clips into work/raw-joined.mp4
```

## Edit a recording

**Ask:** "Edit the harness video" or "edit walkthrough.mp4".

`video-edit` makes the editorial decisions itself and delivers a checked MP4. It doesn't ask a questionnaire or wait for a render confirmation. If you ask to review the script or stop at the plan, it does that instead.

1. Checks the machine with `check_setup.py`.
2. Transcribes with word timestamps.
3. Maps the screen-share walkthrough, so meaningful scrolls and cursor moves are kept.
4. Follows spoken edit cues, such as "cut that", and removes the cue and what it points at.
5. Chooses what the viewer hears:
   - **Whole takes:** keeps the complete, fluent delivery.
   - **Restarts:** keeps the corrected second delivery and splices at the shared boundary.
   - **Repeats:** keeps the clearest explanation, along with any unique examples from the other.
   - **Fillers:** removes audible "uh", "um" and hesitation sounds, checked against the audio.
6. Plans and renders with `edit_video.py`, then tightens every join.
7. Checks the opening, joins and sign-off, and that audio and video lengths agree.

### Styles

| | smooth (default) | youtube | tight | podcast |
|---|---|---|---|---|
| Pauses shortened when longer than | 0.30 s | 0.50 s | 0.30 s | 0.80 s |
| Beat kept mid-sentence | 0.12 s | 0.30 s | 0.22 s | 0.40 s |
| Beat kept after a sentence | 0.16 s | 0.45 s | 0.25 s | 0.60 s |
| Beat kept at a long gap | 0.22 s | 0.90 s | 0.50 s | 1.00 s |
| Smallest pause worth cutting | 0.12 s | 0.40 s | 0.25 s | 0.60 s |
| Punch-in | off | 1.10x | 1.15x | off |
| Loudness | -14 LUFS | -14 LUFS | -14 LUFS | -16 LUFS |

### Edit spec

The agent writes an `edit.json` and runs:

```bash
python3 scripts/edit_video.py edit.json --transcript work/transcript.json --out edited/ --plan
python3 scripts/edit_video.py edit.json --transcript work/transcript.json --out edited/
```

The keys you're most likely to need:

| Key | What it does |
|---|---|
| `cut` | Word-based ranges to remove, as `[start, end, reason]` |
| `exact_cut` | A checked source-time interval the transcript missed |
| `keep` | Protected ranges that are never cut |
| `replace` | Fixes misheard names in the captions |
| `style` | `smooth`, `youtube`, `tight` or `podcast` |
| `captions` | `{"srt": true, "burn": false}` |
| `chapters` | `[[0, "Intro"], [95.0, "How it works"]]` |
| `format` | `source`, or `vertical` for 1080x1920 |

The full schema is at the top of [`edit_video.py`](../skills/video-edit/scripts/edit_video.py). Thresholds and the audio chain are in [`editing-rules.md`](../skills/video-edit/references/editing-rules.md).

### Output

- **`edited.mp4`:** H.264 and AAC at the source resolution and frame rate, with frame-exact cuts and levelled audio.
- **`captions.srt`:** timed to the edit.
- **`chapters.txt`:** YouTube chapters, starting at 0:00.
- **`cuts.jpg`, `edit-report.md`, `manifest.json`:** the biggest joins, every removal with its reason, and warnings.

For a topic, the finished video is copied to `youtube/video.mp4`.

## Cut a reel

**Ask:** "Make a short for the harness video" or "make a reel from walkthrough.mp4".

You decide what the reel says, and `video-cut-reel` handles the cutting, framing, captions and checks:

1. Transcribes the video and maps its layout and sections.
2. Shows you the full script with timings, plus a suggested selection.
3. Applies your picks and reports the length, until you approve.
4. Reads the planned script on its own and flags gaps.
5. Renders, then transcribes the finished reel to check it.

By default the reel is 1080x1920, under 60 seconds, at 1.25x speed, in the `smooth` style, with burned captions.

**Layout:** each part shows what the source shows at that moment. A screen share with a webcam overlay is stacked: your face cam enlarged on top, and the part of the screen that matters below. Camera parts are a steady crop on the speaker. Captions sit in their own band at the bottom, so they never cover the face or the screen.

For a topic, the reel is cut from `youtube/video.mp4` and saved as the next `shorts/N/video.mp4`. The spec schema is at the top of [`cut_reel.py`](../skills/video-cut-reel/scripts/cut_reel.py).

## Pick a thumbnail frame

**Ask:** "Pick a thumbnail frame from the harness video."

`video-pick-frame` exports real stills, never generated ones. It looks at settled, full-camera moments and favours direct eye contact, naturally open eyes and a relaxed closed mouth. It rejects blinks, motion blur and mid-speech mouth shapes. It exports a PNG at the source's framing and resolution, and gives you the timestamp of the file it used.

## Design a thumbnail

**Ask:** "Use $video-create-thumbnail to design a thumbnail for the harness video using the portrait frame I attached."

`video-create-thumbnail` needs the portrait still you choose. It doesn't pick one itself. It builds:

- **Landscape (1920x1080):** the title over a softly blurred topic image on the left, and you cut out on the right with a tight white glow.
- **Short (1080x1920):** the vertical version, reusing the same portrait, title and topic image.

It never regenerates or reshapes your face. It exports the finished PNG and the transparent cutout. For a topic, they go to `youtube/thumbnail.png` and `shorts/N/thumbnail.png`.
