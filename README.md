<pre>
██████╗ ███████╗██╗   ██╗██████╗ ███████╗██╗
██╔══██╗██╔════╝██║   ██║██╔══██╗██╔════╝██║
██║  ██║█████╗  ██║   ██║██████╔╝█████╗  ██║
██║  ██║██╔══╝  ╚██╗ ██╔╝██╔══██╗██╔══╝  ██║
██████╔╝███████╗ ╚████╔╝ ██║  ██║███████╗███████╗
╚═════╝ ╚══════╝  ╚═══╝  ╚═╝  ╚═╝╚══════╝╚══════╝
  
██╗  ██╗ █████╗ ██████╗ ███╗   ██╗███████╗███████╗███████╗
██║  ██║██╔══██╗██╔══██╗████╗  ██║██╔════╝██╔════╝██╔════╝
███████║███████║██████╔╝██╔██╗ ██║█████╗  ███████╗███████╗
██╔══██║██╔══██║██╔══██╗██║╚██╗██║██╔══╝  ╚════██║╚════██║
██║  ██║██║  ██║██║  ██║██║ ╚████║███████╗███████║███████║
╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝╚══════╝╚══════╝╚══════╝
</pre>

Claude Code skills and commands for developer relations work: editing videos, writing blogs, announcing talks and posting to social media.

## Features

| Domain | What it does | Docs |
|---|---|---|
| **Video** | Turns raw recordings into YouTube videos and captioned shorts in repeatable steps, picks thumbnail frames and designs thumbnails, all locally with Python and ffmpeg, then writes titles and publishes to YouTube | [Video](docs/video.md) |
| **Blog** | Reviews and edits Notion drafts with every AI change visible, scores them for AI-generated text, writes titles, banners and announcement posts, makes carousel slide images, and posts them once you approve | [Blog](docs/blog.md) |
| **Talk** | Writes announcement and thank-you posts for speaking sessions from the event page, and posts them once you approve | [Talk](docs/talk.md) |
| **Brand** | Keeps your colors, fonts, handle and photo in one place, and designs covers from them, used for thumbnails and blog banners | [Brand](docs/brand.md) |
| **Social** | Publishes to Instagram, LinkedIn, X, Bluesky and Threads through Buffer, and finds the right accounts to mention | [Social](docs/social.md) |

## Getting started

The harness is a Claude Code plugin called `devrel`. Install it once, restart Claude Code, and its commands work from any folder, such as `/devrel:orch-video-create`:

```bash
claude plugin marketplace add busycaesar/DevRel_Harness && claude plugin install devrel@devrel
```

Tokens, requirements, updates and the videos folder are in [Setup](docs/setup.md).

## Project structure

```text
├── .claude-plugin/       makes this repo an installable plugin
├── commands/             slash commands, such as orch-blog-review.md
├── skills/               skills, one folder each, such as video-edit/
├── brand/                your colors, fonts and pictures, set in brand.json
├── scripts/              shared scripts: the AI-score detector and the slide renderer
├── docs/                 documentation, one page per domain
├── video-structure.json  the layout of your video folders
├── platforms.json        where each kind of post goes, such as LinkedIn and X
├── threshold.json        thresholds you can change, such as the longest short
├── SETUP.md              install steps that Claude follows
├── AGENTS.md             rules for agents working on this repo
└── .mcp.json             Notion, Draw.io and two Buffer MCP servers
```

## Contributing

Every command and skill is named `<domain>-<action>[-<object>]`, such as `blog-review-grammar` or `video-pick-rows`. Orchestrators, which only run other commands in order, start with `orch-`, such as `orch-video-create`. The full rules are in [`AGENTS.md`](AGENTS.md). Claude Code and Codex read them before creating or renaming one.

## Credits

- `video-edit` is based on [social-media-skills/video-editing-skill](https://github.com/social-media-skills/video-editing-skill) by Frank Heijdenrijk (MIT).
- `video-create-table` and `video-pick-rows` build on the `video-edit` pipeline.
- `scripts/ai-score` is from [avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing) by Conor Bronsdon ([MIT](scripts/ai-score/LICENSE)).
- Open Sans font, for covers, carousel slides and video captions, under the Apache License 2.0.

## License

MIT. See [`LICENSE`](LICENSE).

## Author

[Dev J. Shah](https://github.com/busycaesar)
