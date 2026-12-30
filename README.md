<pre>
██████╗ ██╗      ██████╗  ██████╗   ██╗  ██╗ █████╗ ██████╗ ███╗   ██╗███████╗███████╗███████╗
██╔══██╗██║     ██╔═══██╗██╔════╝   ██║  ██║██╔══██╗██╔══██╗████╗  ██║██╔════╝██╔════╝██╔════╝
██████╔╝██║     ██║   ██║██║  ███╗  ███████║███████║██████╔╝██╔██╗ ██║█████╗  ███████╗███████╗
██╔══██╗██║     ██║   ██║██║   ██║  ██╔══██║██╔══██║██╔══██╗██║╚██╗██║██╔══╝  ╚════██║╚════██║
██████╔╝███████╗╚██████╔╝╚██████╔╝  ██║  ██║██║  ██║██║  ██║██║ ╚████║███████╗███████║███████║
╚═════╝ ╚══════╝ ╚═════╝  ╚═════╝   ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝╚══════╝╚══════╝╚══════╝
</pre>

## Description

A set of Claude Code skills, commands and tools I use to write my blogs. I write the drafts in Notion, and the harness helps me review and edit them while keeping every AI change visible.

## Tech Stack

- [Claude Code](https://code.claude.com/docs)
- [Notion MCP server](https://github.com/makenotion/notion-mcp-server), to read and edit drafts
- [Draw.io MCP server](https://github.com/jgraph/drawio-mcp), to create diagrams and open them in the Draw.io editor

## Features

### Skill

Claude picks this up on its own.

| Skill | What it does |
|---|---|
| `track-changes` | Highlights the text AI adds to a draft and strikes through the text it removes |

### Commands

| Command | What it does |
|---|---|
| `/review` | Runs the eight reviews below in order and gives one report |
| `/review-structure` | Checks and fixes structure and flow |
| `/review-accuracy` | Checks and fixes accuracy, and lists claims it can't verify |
| `/review-code` | Checks and fixes code blocks, and lists fixes that could change what the code does |
| `/review-redundancy` | Finds and removes repeated content |
| `/review-style` | Checks the draft against my writing style and fixes clear mismatches |
| `/review-terms-standardization` | Makes each concept use the same term throughout |
| `/review-grammar` | Fixes grammar, spelling and punctuation without changing the wording or tone |
| `/review-ai-score` | Scores the draft for AI-generated text and marks the flagged sentences in light red |
| `/fix-false-ai-detection` | Fixes parts that get flagged as AI after AI editing, by asking me questions, fact checking my answers and using my own words |
| `/accept-changes` | Finalizes the draft by deleting struck-through text and removing highlights |
| `/create-title` | Suggests 5 titles and a closing question for the readers |
| `/create-banner` | Writes an image prompt for the blog banner |
| `/create-carousel` | Turns the blog into Instagram carousel slides |
| `/create-announcement` | Writes the LinkedIn and X posts that announce the blog |

The review commands fix issues without asking first, then report the changes in tables. Each command covers the whole draft unless you name a section, such as `/review intro section only`.

### Typical workflow

1. Write the draft in Notion.
2. Run `/review` and check the highlighted and struck-through changes.
3. Undo anything you don't want.
4. Scan the draft in Pangram.
5. If parts I wrote get flagged as AI, run `/fix-false-ai-detection` and answer the questions.
6. Run `/accept-changes`.
7. Run `/create-title`, `/create-banner`, `/create-carousel` and `/create-announcement` to publish and share it.

## How to run the project?

Open Claude Code in the folder where you want to work on your blogs, and paste this:

```txt
Set up Blog Harness in this folder by following https://raw.githubusercontent.com/busycaesar/Blog_Harness/Master/SETUP.md
```

Claude does the setup and guides you through the parts only you can do, such as creating your Notion token.

## Author

[Dev J. Shah](https://github.com/busycaesar)
