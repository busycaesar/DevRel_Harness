# Video Editing Skills

Agent skills for editing talking-head videos and screen recordings (YouTube, courses, demos, podcasts). They run locally with Python and ffmpeg. No paid API required.

| Skill | What it does |
|---|---|
| [`edit-raw-video`](skills/edit-raw-video/) | Edits a recording into a finished MP4, follows spoken cut cues, and preserves meaningful screen actions and walkthrough sections |
| [`pick-thumbnail-frame`](skills/pick-thumbnail-frame/) | Exports real stills from a video, favoring direct eye contact, naturally open eyes, and a relaxed closed mouth |
| [`create-thumbnail`](skills/create-thumbnail/) | Designs a finished thumbnail from the exact portrait still you supply |
| [`cut-out-reel`](skills/cut-out-reel/) | Cuts a captioned vertical 9:16 reel from a longer video: shows you the full script with timings, cuts exactly the parts you pick, stacks your face cam over the screen, and re-transcribes the result to check it |

## Video folder

Point the skills at the folder where you keep your videos by copying [`config.example.json`](config.example.json) to `~/.config/video-editing-skills/config.json` and setting `videosDir`. Each video topic gets its own folder:

```text
<videosDir>/<topic>/
├── raw/          1.mp4, 2.mov, ... recorded clips, in order
├── youtube/      video.mp4 and thumbnail.*
├── shorts/1/     video.mp4 and a vertical thumbnail.* (2/, 3/ ... for more shorts)
└── work/         intermediate files
```

Then ask by topic, e.g. "edit the harness video" or "make a short for desk-setup".

## Usage

Ask your agent:

- "Edit walkthrough.mp4"
- "Pick a thumbnail frame from walkthrough.mp4"
- "Use $create-thumbnail to design a thumbnail using the portrait frame I attached"
- "Make a reel from walkthrough.mp4"

## Credits

- `edit-raw-video` is based on [social-media-skills/video-editing-skill](https://github.com/social-media-skills/video-editing-skill) by Frank Heijdenrijk (MIT).
- `cut-out-reel` reuses the `edit-raw-video` pipeline above.
- Poppins font under the SIL Open Font License.

## License

MIT. See [`LICENSE`](LICENSE).
