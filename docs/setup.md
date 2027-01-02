# Setup

## Install

The harness is a Claude Code plugin called `devrel`, installed from GitHub. Run this once:

```bash
claude plugin marketplace add busycaesar/DevRel_Harness && claude plugin install devrel@devrel
```

Restart Claude Code afterwards. Every command then works from any folder, with the plugin's name in front, such as `/devrel:orch-video-create`. For help with the tokens as well, paste this into Claude Code instead:

```txt
Set up the DevRel harness by following https://raw.githubusercontent.com/busycaesar/DevRel_Harness/Master/SETUP.md
```

**Update** to the latest pushed version, then restart Claude Code:

```bash
claude plugin marketplace update devrel && claude plugin update devrel@devrel
```

The plugin is a copy of what's on GitHub. To change a command, a threshold or a style, edit the repo, push, and update. To turn the plugin off, so its commands and MCP servers don't load, run `claude plugin disable devrel@devrel`.

### Codex

Codex runs skills, and it can't use the commands as they are. So [`update_codex.py`](../scripts/update_codex.py) makes a copy of the repo with every command turned into a skill, and installs that. Clone the repo, then run this from its folder, the first time and after every change:

```bash
python3 scripts/update_codex.py
```

Restart Codex afterwards. Type `$` and the name, such as `$orch-video-create`, followed by your input. Where these docs say `/devrel:<name>`, use `$<name>`. It uses the files on your computer, so you don't have to push first, but a new file has to be added to git. Never edit the copy in `~/.codex`, since the next update replaces it.

**Other agents:** copy the folders under [`skills/`](../skills/) into your agent's skills directory. The commands work only in Claude Code and Codex.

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

Keep tokens out of git. `~/.claude/devrel.env` holds one `NAME=value` per line, and it's outside the repo. When you work in the repo itself, a `.env` there works too, and is already in `.gitignore`.

## Video folder

The video skills find your recordings through [`video-structure.json`](../video-structure.json), at the repo root. Its `root` is the folder that holds one folder per topic, `~/Videos/OBS` by default. On a machine where your videos are elsewhere, set `VIDEO_ROOT` to the folder for that machine only. The folder layout is in [Video](video.md#topic-folders).

**Other agents:** the video skills look for `video-structure.json` in a parent folder of their scripts. If you copied only `skills/`, set `VIDEO_STRUCTURE` to the file's path.
