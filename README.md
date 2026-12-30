# DevRel Harness

Claude Code skills and commands I use for developer relations work: editing videos, writing blogs, announcing talks and posting to social media. The video skills run locally with Python and ffmpeg.

## Setup

Open Claude Code in the folder where you want to work, and paste this:

```txt
Set up the harness in this folder by following https://raw.githubusercontent.com/busycaesar/DevRel_Harness/Master/SETUP.md
```

Claude clones the harness as the folder's `.claude` directory and guides you through the parts only you can do, such as creating your Notion token.

It connects these MCP servers:

- [Notion](https://github.com/makenotion/notion-mcp-server), to read and edit blog drafts. Needs `NOTION_TOKEN`.
- [Draw.io](https://github.com/jgraph/drawio-mcp), to create diagrams.
- [Buffer](https://buffer.com), to post to Instagram, YouTube, LinkedIn and other channels. Optional. It needs `BUFFER_API_KEY` in a `.env` file in the folder.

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

## Blog commands

I write the drafts in Notion. The harness reviews and edits them while keeping every AI change visible.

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

## Talk commands

For speaking sessions. Give each one the event page link, plus anything extra such as technologies, highlights or tone.

| Command | What it does |
|---|---|
| `/talk-create-announcement` | Writes a 4 to 5 line post announcing an upcoming talk, from the event page |
| `/talk-create-recap` | Writes a 4 to 5 line thank-you post after the talk, with slides, recording or repo links if you have them |

Both ask for the talk title, date, technologies and location if they can't find them, and use `[ORGANIZER NAME]` and `[SPONSOR NAME]` placeholders when those aren't known.

## Posting

With the Buffer server connected, ask in plain words, e.g. "post this banner on Instagram with this caption". Posts go into your Buffer queue unless you ask to post now, and once one is sent it can't be unsent, so ask to see it first if you want to check it.

## Naming

Every command and skill is named `<domain>-<action>[-<object>]`, such as `blog-review-grammar` or `video-cut-reel`. The full rules are in [`AGENTS.md`](AGENTS.md), which Claude Code and Codex read before creating or renaming one.

## Credits

- `video-edit` is based on [social-media-skills/video-editing-skill](https://github.com/social-media-skills/video-editing-skill) by Frank Heijdenrijk (MIT).
- `video-cut-reel` reuses the `video-edit` pipeline above.
- `scripts/ai-score` is by Conor Bronsdon ([MIT](scripts/ai-score/LICENSE)).
- Poppins font under the SIL Open Font License.

## License

MIT. See [`LICENSE`](LICENSE).
