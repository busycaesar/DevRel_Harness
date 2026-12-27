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
| `/review` | Runs the six reviews below in order and gives one report |
| `/review-structure` | Checks and fixes structure and flow |
| `/review-accuracy` | Checks and fixes accuracy, and lists claims it can't verify |
| `/review-redundancy` | Finds and removes repeated content |
| `/review-style` | Checks the draft against my writing style and fixes clear mismatches |
| `/review-terms-standardization` | Makes each concept use the same term throughout |
| `/review-grammar` | Fixes grammar, spelling and punctuation without changing the wording or tone |
| `/accept-changes` | Finalizes the draft by deleting struck-through text and removing highlights |

The review commands fix issues without asking first, then report the changes in tables. Each command covers the whole draft unless you name a section, such as `/review intro section only`.

### Typical workflow

1. Write the draft in Notion.
2. Run `/review` and check the highlighted and struck-through changes.
3. Undo anything you don't want.
4. Run `/accept-changes`.

## How to run the project?

You need Claude Code, Node.js (for `npx`) and a Notion account.

1. In the folder you write your blogs from, clone this repo as `.claude`:

   ```bash
   git clone https://github.com/busycaesar/Blog_Harness.git .claude
   ```

2. Link the MCP config, since Claude Code reads it from the project root and not from `.claude`:

   ```bash
   ln -s .claude/.mcp.json .mcp.json
   ```

3. Create an internal integration in [Notion](https://www.notion.so/profile/integrations) that can read, insert and update content. In its **Access** tab, select the page that holds your blogs.

4. Set the integration's token as an environment variable named `NOTION_TOKEN`. Never commit the token.

5. Start Claude Code in the blog folder and approve the two MCP servers. Run `/mcp` to check that they are connected.

## Author

[Dev J. Shah](https://github.com/busycaesar)
