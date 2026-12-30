# Video and Blog Harness

Claude Code skills, commands and tools I use to make my videos and write my blogs. The video skills run locally with Python and ffmpeg. The blog harness reviews and edits drafts in Notion while keeping every AI change visible.

## Video skills

| Skill | What it does |
|---|---|
| [`video-edit`](skills/video-edit/) | Edits a recording into a finished MP4, follows spoken cut cues, and preserves meaningful screen actions and walkthrough sections |
| [`video-pick-frame`](skills/video-pick-frame/) | Exports real stills from a video, favoring direct eye contact, naturally open eyes, and a relaxed closed mouth |
| [`video-create-thumbnail`](skills/video-create-thumbnail/) | Designs a finished thumbnail from the exact portrait still you supply |
| [`video-cut-reel`](skills/video-cut-reel/) | Cuts a captioned vertical 9:16 reel from a longer video: shows you the full script with timings, cuts exactly the parts you pick, stacks your face cam over the screen, and re-transcribes the result to check it |

### Video folder

Point the skills at the folder where you keep your videos by copying [`config.example.json`](config.example.json) to `~/.config/video-editing-skills/config.json` and setting `videosDir`. Each video topic gets its own folder:

```text
<videosDir>/<topic>/
├── raw/          1.mp4, 2.mov, ... recorded clips, in order
├── youtube/      video.mp4 and thumbnail.*
├── shorts/1/     video.mp4 and a vertical thumbnail.* (2/, 3/ ... for more shorts)
└── work/         intermediate files
```

Then ask by topic, e.g. "edit the harness video" or "make a short for desk-setup". You can also name a file directly:

- "Edit walkthrough.mp4"
- "Pick a thumbnail frame from walkthrough.mp4"
- "Use $video-create-thumbnail to design a thumbnail using the portrait frame I attached"
- "Make a reel from walkthrough.mp4"

## Blog harness

I write the drafts in Notion. The harness uses the [Notion MCP server](https://github.com/makenotion/notion-mcp-server) to read and edit them, and the [Draw.io MCP server](https://github.com/jgraph/drawio-mcp) to create diagrams.

| Skill | What it does |
|---|---|
| [`blog-track-changes`](skills/blog-track-changes/) | Highlights the text AI adds to a draft and strikes through the text it removes. Claude picks this up on its own |

| Command | What it does |
|---|---|
| `/blog-review` | Runs the eight reviews below in order and gives one report |
| `/blog-review-structure` | Checks and fixes structure and flow |
| `/blog-review-accuracy` | Checks and fixes accuracy, and lists claims it can't verify |
| `/blog-review-code` | Checks and fixes code blocks, and lists fixes that could change what the code does |
| `/blog-review-redundancy` | Finds and removes repeated content |
| `/blog-review-style` | Checks the draft against my writing style and fixes clear mismatches |
| `/blog-review-terms` | Makes each concept use the same term throughout |
| `/blog-review-grammar` | Fixes grammar, spelling and punctuation without changing the wording or tone |
| `/blog-review-ai-score` | Scores the draft for AI-generated text and marks the flagged sentences in light red |
| `/blog-fix-ai-flags` | Fixes parts that get flagged as AI after AI editing, by asking me questions, fact checking my answers and using my own words |
| `/blog-accept-changes` | Finalizes the draft by deleting struck-through text and removing highlights |
| `/blog-create-title` | Suggests 5 titles and a closing question for the readers |
| `/blog-create-banner` | Writes an image prompt for the blog banner |
| `/blog-create-carousel` | Turns the blog into Instagram carousel slides |
| `/blog-create-announcement` | Writes the LinkedIn and X posts that announce the blog |

The review commands fix issues without asking first, then report the changes in tables. Each command covers the whole draft unless you name a section, such as `/blog-review intro section only`.

### Typical workflow

1. Write the draft in Notion.
2. Run `/blog-review` and check the highlighted and struck-through changes.
3. Undo anything you don't want.
4. Scan the draft in Pangram.
5. If parts I wrote get flagged as AI, run `/blog-fix-ai-flags` and answer the questions.
6. Run `/blog-accept-changes`.
7. Run `/blog-create-title`, `/blog-create-banner`, `/blog-create-carousel` and `/blog-create-announcement` to publish and share it.

### Setup

Open Claude Code in the folder where you want to work on your blogs, and paste this:

```txt
Set up the harness in this folder by following https://raw.githubusercontent.com/busycaesar/DevRel_Harness/Master/SETUP.md
```

Claude does the setup and guides you through the parts only you can do, such as creating your Notion token.

## Talk commands

For speaking sessions. Give each one the event page link, plus anything extra such as technologies, highlights or tone.

| Command | What it does |
|---|---|
| `/talk-create-announcement` | Writes a 4 to 5 line post announcing an upcoming talk, from the event page |
| `/talk-create-recap` | Writes a 4 to 5 line thank-you post after the talk, with slides, recording or repo links if you have them |

Both ask for the talk title, date, technologies and location if they can't find them, and use `[ORGANIZER NAME]` and `[SPONSOR NAME]` placeholders when those aren't known.

## Credits

- `video-edit` is based on [social-media-skills/video-editing-skill](https://github.com/social-media-skills/video-editing-skill) by Frank Heijdenrijk (MIT).
- `video-cut-reel` reuses the `video-edit` pipeline above.
- `scripts/ai-score` is by Conor Bronsdon ([MIT](scripts/ai-score/LICENSE)).
- Poppins font under the SIL Open Font License.

## License

MIT. See [`LICENSE`](LICENSE).
