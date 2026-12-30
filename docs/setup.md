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
| Video skills | Python 3.8 or newer, ffmpeg, and Pillow (`pip install pillow`) |
| Video transcription | One of: `pip install faster-whisper` (local), `pip install openai-whisper` (local), `GROQ_API_KEY` or `OPENAI_API_KEY` (hosted), or an existing `.srt` / `.vtt` file |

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
| [Buffer](https://buffer.com) | Posting to social media (optional) | `BUFFER_API_KEY` in a `.env` file in the working folder |

Keep tokens out of git. `.env` is already in `.gitignore`.

## Video folder

The video skills find your recordings through one config file. Copy [`config.example.json`](../config.example.json) to `~/.config/video-editing-skills/config.json` and set `videosDir`:

```json
{
  "videosDir": "~/Videos/OBS"
}
```

To keep the config somewhere else, set `VIDEO_EDITING_CONFIG` to its path. The folder layout is in [Video](video.md#topic-folders).
