# Setup

## Install

Open Claude Code in the folder where you want to work, and paste this:

```txt
Set up the harness in this folder by following https://raw.githubusercontent.com/busycaesar/DevRel_Harness/Master/SETUP.md
```

Claude follows [`SETUP.md`](../SETUP.md). It:

1. Clones this repo as the folder's `.claude` directory, so Claude Code loads the skills and commands from it.
2. Links `.claude/.mcp.json` as the folder's `.mcp.json`.
3. Walks you through creating a Notion token, without ever seeing it.
4. Checks the install and tells you how to start.

Restart Claude Code in the folder afterwards, and approve the MCP servers when asked.

**Codex and other agents:** copy the folders under [`skills/`](../skills/) into your agent's skills directory, such as `~/.codex/skills/`. Commands are Claude Code only.

## Requirements

| For | You need |
|---|---|
| Everything | [Claude Code](https://code.claude.com/docs), `git`, `node` and `npx` |
| Video skills | Python 3.8 or newer, ffmpeg, and Pillow (`pip install pillow`), or `uv` to run them without installing anything |
| Video transcription | `pip install faster-whisper`. The table step always transcribes locally, so the transcript repeats exactly |

Check the video setup with:

```bash
python3 .claude/skills/video-edit/scripts/check_setup.py
```

## MCP servers

[`.mcp.json`](../.mcp.json) connects three servers:

| Server | Used for | Needs |
|---|---|---|
| [Notion](https://github.com/makenotion/notion-mcp-server) | Reading and editing blog drafts | `NOTION_TOKEN` in your shell environment |
| [Draw.io](https://github.com/jgraph/drawio-mcp) | Creating diagrams | Nothing |
| [Buffer](https://buffer.com) | Posting to social media (optional) | `BUFFER_API_KEY` in a `.env` file in the working folder, and `BUFFER_API_KEY_2` for a second Buffer account (the `buffer-2` server) |

Keep tokens out of git. `.env` is already in `.gitignore`.

## Video folder

The video skills find your recordings through [`video-structure.json`](../video-structure.json), at the repo root. Its `root` is the folder that holds one folder per topic, `~/Videos/OBS` by default. On a machine where your videos are elsewhere, change `root`, or set `VIDEO_ROOT` to the folder for that machine only. The folder layout is in [Video](video.md#topic-folders).

**Codex and other agents:** the video skills look for `video-structure.json` in a parent folder of their scripts. If you copied only `skills/`, set `VIDEO_STRUCTURE` to the file's path.
