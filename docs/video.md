# Video

Skills that turn raw recordings into a YouTube video, shorts and thumbnails. They run locally with Python and ffmpeg.

| Skill or command | What it does |
|---|---|
| `/devrel:orch-video-create` | Runs the whole edit for a topic: a YouTube video, or one or more shorts from the raw clips or the YouTube video |
| `/devrel:orch-video-create-thumbnail` | Makes the YouTube and vertical thumbnails: shows you up to `thumbnail.stillChoices` stills (in `threshold.json`), you pick one, and it designs both |
| [`video-create-table`](../skills/video-create-table/) | Step 1: transcribes a video and builds a numbered table of its sentences, or converts that table for the YouTube video |
| [`video-pick-rows`](../skills/video-pick-rows/) | Step 2: decides which rows stay, and writes the edit file |
| [`video-edit`](../skills/video-edit/) | Step 3: renders a video from an edit file |
| [`video-pick-frame`](../skills/video-pick-frame/) | Exports real stills of the speaker for a thumbnail |
| [`video-create-thumbnail`](../skills/video-create-thumbnail/) | Designs a finished thumbnail from a still you supply |
| `/devrel:video-publish-youtube` | Publishes a short or a small video to YouTube, or prepares the manual upload of a big one |
| `/devrel:video-create-title` | Suggests 3 titles and a 2-3 line description, from what the video says |

## Topic folders

Each video topic, such as `harness` or `desk-setup`, has its own folder. The whole layout is described in one file, [`video-structure.json`](../video-structure.json), at the repo root:

```text
<root>/<topic>/
├── raw/            1.mp4, 2.mp4, ... recorded clips, in order
├── shared/         made once from the raw clips, used by every step
│   ├── raw.mp4         the raw clips joined, when there is more than one
│   ├── transcript.json, transcript.txt
│   ├── table.json, table.md
│   ├── frames/         a still for every row
│   └── thumbnail-vertical.png   the vertical thumbnail, for every short
├── youtube/        a release
└── shorts/
    └── 1/, 2/ ...  a release each
```

A **release** is one finished video: `video.mp4`, `thumbnail.<image>`, and the files that made it, `edit.json`, `captions.srt` and `manifest.json`. A short's thumbnail is the vertical version of the YouTube one, with the same text and images. Shorts are limited to `shorts.maxSeconds` in [`threshold.json`](../threshold.json).

No skill writes a folder or file name itself. They all ask `video_project.py` for paths, so to change the layout, edit `video-structure.json` and nothing else. Its `root` is where your videos are, `~/Videos/OBS` by default; set `VIDEO_ROOT` to use another folder on one machine.

```bash
python3 skills/video-edit/scripts/video_project.py topics                # list topics
python3 skills/video-edit/scripts/video_project.py paths harness         # every path for a topic, as JSON
python3 skills/video-edit/scripts/video_project.py release harness short next   # the paths for a new short
python3 skills/video-edit/scripts/video_project.py init new-topic        # create the folders for a new topic
python3 skills/video-edit/scripts/video_project.py join-raw harness      # join the raw clips into the shared video
```

Use `.` instead of a name for the topic folder you are in. Topic names match loosely, so "desk", "Desk Setup" and "desk-setup" find the same folder. Nothing in `raw/` is ever changed.

## Make a video

```txt
/devrel:orch-video-create youtube
/devrel:orch-video-create youtube https://www.notion.so/my-script
/devrel:orch-video-create short make it about the guards
/devrel:orch-video-create short --from youtube 3
```

Start the session in the topic's folder, such as `harness/`. The command works on that folder, so it never asks for the topic.

The source is the raw clips unless you say `--from youtube`. For shorts, you can give how many you want; without a number, it suggests one from the topics and their lengths.

For a YouTube video, you can also give the Notion link of your script. You don't have to follow it word for word, or record it in order: it's matched by meaning, and whole sections move to where the script has them. Record the intro and the conclusion first and the main part last, and the video still plays intro, main part, conclusion. Nothing is cut because of the script, and anything you said that isn't in it stays after what you said just before. You see the new order, and any script section you didn't record, before it renders. The page has to be shared with your Notion integration, as in [Setup](setup.md). Shorts don't use the script.

`/devrel:orch-video-create` runs three steps in order:

| Step | Skill | Input | Output | Judgment |
|---|---|---|---|---|
| 1 | `video-create-table` | The raw clips, or the YouTube video | The transcript, the table and the frames | None: mechanical |
| 2 | `video-pick-rows` | The table, and the script if you gave one | The edit file | All of it |
| 3 | `video-edit` | The video and the edit file | The finished video | None: mechanical |

Steps 1 and 3 are mechanical, so they repeat exactly: the same video always gives the same table, and the same video and edit file always give the same output, byte for byte. Every decision lives in the edit file. To change a video, change its edit file and render again.

Before rendering, `/devrel:orch-video-create` shows you a summary and waits for your OK. After rendering, it checks every edge for clipped words, sends any problem back to step 2, and renders again.

### Step 1: the table

The transcript is made locally with faster-whisper at fixed settings, so it repeats exactly. Each row is one sentence: it ends at sentence punctuation, at a pause over 0.8 seconds, or after 40 words. For every row, the table also measures the picture:

| Column | What it means |
|---|---|
| View | `screen` (a shared screen), `camera`, or `mixed`, with the time it switches. Measured from how much of the frame is flat, so check the frame when it matters |
| Motion | How much of the picture changes: still, some or lots, such as scrolling or typing |
| Change | When most of the picture changed at once, such as a new page |
| Frame | A still from the middle of the row |

When Whisper repeats a word in a loop, which it rarely does, the loop is removed and the table says where.

### Step 2: the decisions

- **YouTube:** every row stays except restarts, retakes, spoken edit cues ("cut that") and repeated explanations, each with its reason. On-screen demos are protected from being shortened as pauses, but silent waits, such as an install or a training run, are trimmed to `youtube.maxWaitSeconds` in `threshold.json`. The sections become the YouTube chapters. With a script, parts recorded out of order are moved into its order.
- **Shorts:** for several, it first proposes the set. For each short, it shows you the rows with a suggestion, and you pick by row or by topic, within the shorts limit. For the vertical layout, it measures the webcam overlay, the part of the screen to show, and the camera crop.

The decisions go through `make_edit.py`, which writes the edit file: the kept rows, the time ranges they make, every transcript word, and the render settings. Its format is at the top of [`make_edit.py`](../skills/video-edit/scripts/make_edit.py).

### Step 3: the render

[`render.py`](../skills/video-edit/scripts/render.py) follows the edit file. Inside the kept rows it still tightens pauses, and cuts fillers ("um", "uh"), stutters and retakes, as the style says:

| | smooth (default) | youtube | tight | podcast |
|---|---|---|---|---|
| Pauses shortened when longer than | 0.30 s | 0.50 s | 0.30 s | 0.80 s |
| Beat kept mid-sentence | 0.12 s | 0.30 s | 0.22 s | 0.40 s |
| Beat kept after a sentence | 0.16 s | 0.45 s | 0.25 s | 0.60 s |
| Beat kept at a long gap | 0.22 s | 0.90 s | 0.50 s | 1.00 s |
| Smallest pause worth cutting | 0.12 s | 0.40 s | 0.25 s | 0.60 s |
| Punch-in | off | 1.10x | 1.15x | off |
| Loudness | -14 LUFS | -14 LUFS | -14 LUFS | -16 LUFS |

- **YouTube:** the source size and framing, `captions.srt` and `chapters.txt`.
- **Short:** 1080x1920 with burned captions. A screen share with a webcam overlay is stacked: your face cam on top and the part of the screen that matters below. Camera parts are a steady crop on you. Captions sit in their own band at the bottom, so they never cover your face or the screen.

Every render also writes `manifest.json`, which records which parts of the source were kept, plus `cuts.jpg` and `edit-report.md` for checking. The rules for pauses, audio, framing and captions are in [`editing-rules.md`](../skills/video-edit/references/editing-rules.md).

## Shorts from the YouTube video

With `--from youtube`, step 1 doesn't transcribe again. It converts the shared table to the YouTube video's time, using the YouTube video's `manifest.json`, and steps 2 and 3 work on the YouTube video.

For several shorts, step 2 first proposes the set: each short's topic, rows and length, within the shorts limit each and without repeating each other. Once you approve it, you pick each short's rows in turn. They're rendered one at a time and saved as the next shorts, such as `shorts/1`, `shorts/2` and `shorts/3`. After each render, the short is transcribed again to check that it sounds right.

## Make the thumbnails

```txt
/devrel:orch-video-create-thumbnail
/devrel:orch-video-create-thumbnail "Desk Setup" youtube
```

Start the session in the topic's folder. The command runs the two skills below:

1. `video-pick-frame` picks stills of you from different moments, up to `thumbnail.stillChoices` in `threshold.json`.
2. You pick one, and a title from its suggestions if you didn't give one.
3. `video-create-thumbnail` makes the YouTube and the vertical version from it, and saves them once you approve.

The background comes from the video unless you give an image. Add `youtube` or `short` to make only that version. The vertical one is saved in `shared/`, and copied to every short that has no thumbnail yet.

## Pick a thumbnail frame

**Ask:** "Pick a thumbnail frame from the harness video."

`video-pick-frame` exports real stills, never generated ones. It looks at lively, full-camera moments and favours direct eye contact, naturally open eyes, hand gestures and an engaged expression; talking is fine. It rejects blank stares, blinks, blurred faces and cut-off hands, and gives each still a different pose. Your notes, such as "mouth closed", come first. It exports a PNG at the source's framing and resolution, and gives you the timestamp of the file it used.

## Design a thumbnail

**Ask:** "Use $video-create-thumbnail to design a thumbnail for the harness video using the portrait frame I attached."

`video-create-thumbnail` needs the portrait still you choose. It doesn't pick one itself. It builds:

- **Landscape (1920x1080):** the title over a softly blurred topic image on the left, and you cut out on the right with a tight white glow.
- **Short (1080x1920):** the vertical version, reusing the same portrait, title and topic image.

It never regenerates or reshapes your face. It saves the finished PNG as the release's thumbnail.

## Write the title and description

```txt
/devrel:video-create-title
/devrel:video-create-title short 1 for beginners
```

Start the session in the topic's folder. The command reads the captions of the YouTube video, or of the short you name, and suggests 3 titles from different angles and one description of 2-3 lines. It doesn't save or publish anything.

## Publish to YouTube

```txt
/devrel:video-publish-youtube
/devrel:video-publish-youtube short 1 unlisted
```

Start the session in the topic's folder. The command checks the video, prepares the title, the description and the chapters, and shows you a preview before anything goes out.

The posting service, Buffer, takes files up to 100 MB and 15 minutes, so shorts usually go up through it. Most full videos are bigger. For those, the command uploads nothing: it gives you the title, description, thumbnail and captions, in the order YouTube Studio asks for them. Buffer can't set a thumbnail or captions either, so add those in YouTube Studio.
