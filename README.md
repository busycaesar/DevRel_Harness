# DevRel Harness

Claude Code skills and commands for developer relations work: editing videos, writing blogs, announcing talks and posting to social media.

## Features

| Domain | What it does | Docs |
|---|---|---|
| **Video** | Edits raw recordings into finished videos, cuts captioned vertical reels, picks thumbnail frames and designs thumbnails, all locally with Python and ffmpeg | [Video](docs/video.md) |
| **Blog** | Reviews and edits Notion drafts with every AI change visible, scores them for AI-generated text, and writes titles, banners, carousels and announcement posts | [Blog](docs/blog.md) |
| **Talk** | Writes announcement and thank-you recap posts for speaking sessions, from the event page | [Talk](docs/talk.md) |
| **Posting** | Publishes to Instagram, YouTube, LinkedIn and more through Buffer | [Posting](docs/posting.md) |

## Getting started

Open Claude Code in the folder where you want to work, and paste this:

```txt
Set up the harness in this folder by following https://raw.githubusercontent.com/busycaesar/DevRel_Harness/Master/SETUP.md
```

Claude installs the harness and guides you through the parts only you can do, such as creating your Notion token. Requirements, MCP servers and the video folder config are in [Setup](docs/setup.md).

## Documentation

All usage details are in [`docs/`](docs/):

- [Setup](docs/setup.md)
- [Video](docs/video.md)
- [Blog](docs/blog.md)
- [Talk](docs/talk.md)
- [Posting](docs/posting.md)

## Project structure

```text
├── commands/     slash commands, named <domain>-<action>, such as blog-review.md
├── skills/       skills, one folder each, such as video-edit/
├── scripts/      shared scripts, such as the AI-score detector
├── docs/         documentation, one page per domain
├── SETUP.md      install steps that Claude follows
├── AGENTS.md     rules for agents working on this repo
└── .mcp.json     Notion, Draw.io and Buffer MCP servers
```

## Contributing

Every command and skill is named `<domain>-<action>[-<object>]`, such as `blog-review-grammar` or `video-cut-reel`. The full rules are in [`AGENTS.md`](AGENTS.md). Claude Code and Codex read them before creating or renaming one.

## Credits

- `video-edit` is based on [social-media-skills/video-editing-skill](https://github.com/social-media-skills/video-editing-skill) by Frank Heijdenrijk (MIT).
- `video-cut-reel` reuses the `video-edit` pipeline.
- `scripts/ai-score` is from [avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing) by Conor Bronsdon ([MIT](scripts/ai-score/LICENSE)).
- Poppins font under the SIL Open Font License.

## License

MIT. See [`LICENSE`](LICENSE).

## Author

[Dev J. Shah](https://github.com/busycaesar)
