# Setup

## Install

The harness is a Claude Code plugin called `devrel`, installed from GitHub. Run this once:

```bash
claude plugin marketplace add busycaesar/DevRel_Harness && claude plugin install devrel@devrel
```

Restart Claude Code afterwards. Every skill then works from any folder, with the plugin's name in front, such as `/devrel:orch-video-create`. For help with the tokens as well, paste this into Claude Code instead:

```txt
Set up the DevRel harness by following https://raw.githubusercontent.com/busycaesar/DevRel_Harness/Master/SETUP.md
```

**Update** to the latest pushed version, then restart Claude Code:

```bash
claude plugin marketplace update devrel && claude plugin update devrel@devrel
```

The plugin is a copy of what's on GitHub. To change a skill, a threshold or a style, edit the repo, push, and update. To turn the plugin off, so its skills and MCP servers don't load, run `claude plugin disable devrel@devrel`.

### Codex

The same plugin works in Codex. Run this once, then restart Codex:

```bash
codex plugin marketplace add busycaesar/DevRel_Harness && codex plugin add devrel@devrel
```

Type `$` and the skill's name, such as `$orch-video-create`, followed by your input. Where these docs say `/devrel:<name>`, use `$<name>`. To update, then restart Codex:

```bash
codex plugin marketplace upgrade devrel && codex plugin add devrel@devrel
```

## Requirements

| For | You need |
|---|---|
| Everything | [Claude Code](https://code.claude.com/docs), `git`, `node` and `npx` |
| Video skills | Python 3.8 or newer, ffmpeg, and Pillow (`pip install pillow`), or `uv` to run them without installing anything |
| Video transcription | `pip install faster-whisper`. The table step always transcribes locally, so the transcript repeats exactly |

Check the video setup with this, from the repo:

```bash
python3 skills/video-edit/scripts/check_setup.py
```

## MCP servers

[`.mcp.json`](../.mcp.json) connects three servers:

| Server | Used for | Needs |
|---|---|---|
| [Notion](https://github.com/makenotion/notion-mcp-server) | Reading and editing blog drafts, and reading video scripts | `NOTION_TOKEN` in `~/.claude/devrel.env` |
| [Draw.io](https://github.com/jgraph/drawio-mcp) | Creating diagrams | Nothing |
| [Buffer](https://buffer.com) | Posting to social media (optional) | `BUFFER_API_KEY` in `~/.claude/devrel.env`, and `BUFFER_API_KEY_2` for a second Buffer account (the `buffer-2` server) |

The `?account=2` in the `buffer-2` address only makes it differ from `buffer`: a plugin's servers with the same address count as one, and the second is dropped.

Keep tokens out of git. `~/.claude/devrel.env` holds one `NAME=value` per line, and it's outside the repo. Claude Code and Codex both read it. When you work in the repo itself, a `.env` there works too, and is already in `.gitignore`.

## Video folder

The video skills find your recordings through [`video-structure.json`](../video-structure.json), at the repo root. Its `root` is the folder that holds one folder per topic, `~/Videos/OBS` by default. On a machine where your videos are elsewhere, set `VIDEO_ROOT` to the folder for that machine only. The folder layout is in [Video](video.md#topic-folders).
