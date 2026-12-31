# Blog Harness Setup

Instructions for Claude Code. The user asked you to set up Blog Harness in the current folder. Follow the steps in order, keep your messages short, and tell the user only what they need to know or do.

## Rules

- Never ask for the Notion token in the chat, and never print it or write it to a file. The user saves it in their own terminal.
- Never overwrite or delete the user's files. If something is in the way, stop and ask.
- Give every command for the user to run on a single line.
- Do not install anything without asking first.

## Step 1: Check the folder and tools

1. Tell the user which folder you are in, and ask them to confirm that it is where they want to work on their blogs.
2. Check that `git`, `node` and `npx` are available. If any is missing, tell the user how to install it and stop.

## Step 2: Get the harness

The repo must end up in a folder named `.claude` inside the blog folder.

- **No `.claude` folder:** run `git clone https://github.com/busycaesar/DevRel_Harness.git .claude`.
- **`.claude` contains only `settings.local.json`:** Claude Code created it. Clone the repo into `.claude-new`, move `settings.local.json` into it, remove the empty `.claude` folder, then rename `.claude-new` to `.claude`.
- **`.claude` is already this repo:** do not clone again. Continue with Step 3.
- **`.claude` contains anything else:** stop, list what is in it, and ask the user what to do.

If the blog folder is itself a git repo, suggest adding `.claude/` to its `.gitignore`.

## Step 3: Link the MCP config

Claude Code reads `.mcp.json` from the blog folder, not from `.claude`.

- **No `.mcp.json` in the blog folder:** run `ln -s .claude/.mcp.json .mcp.json`. On Windows without symlinks, copy the file instead.
- **`.mcp.json` already links to `.claude/.mcp.json`:** do nothing.
- **Any other `.mcp.json`:** ask before adding the `notion` and `drawio` servers from `.claude/.mcp.json` to it. Keep everything that is already there.

## Step 4: Notion token

Check whether the token is set, without printing it: `[ -n "$NOTION_TOKEN" ] && echo set || echo missing`. If it is set, skip to Step 5.

If it is missing, guide the user through this:

1. Open https://www.notion.so/profile/integrations and create an internal integration that can read, insert and update content.
2. In its **Access** tab, select the page that holds their blogs.
3. Copy the token, then run the command for their shell in a separate terminal and paste the token when asked:
   - **zsh:** `read -rs "t?Notion token: " && echo "export NOTION_TOKEN=$t" >> ~/.zshrc && unset t`
   - **bash:** `read -rsp "Notion token: " t && echo "export NOTION_TOKEN=$t" >> ~/.bashrc && unset t`
   - **Anything else:** tell them how to set the `NOTION_TOKEN` environment variable permanently.

Tell them the token is stored as plain text in that file, so they should never commit it or share it.

## Step 5: Check the setup

Confirm that these exist in the blog folder:

- `.claude/commands/orch-blog-review.md`
- `.claude/skills/blog-track-changes/SKILL.md`
- `.claude/scripts/ai-score/detect.js`
- `.mcp.json`, containing the `notion` and `drawio` servers

If anything is missing, fix it before you continue.

## Step 6: Finish

Tell the user to:

1. Close Claude Code, open a new terminal, and start Claude Code again in the blog folder.
2. Approve the `notion` and `drawio` servers when asked.
3. Run `/mcp` to check that both are connected.

The `buffer` server, for posting to social media through Buffer, is optional. It reads `BUFFER_API_KEY` from a `.env` file in the blog folder, so they can skip it or decline it when asked. The `buffer-2` server is the same for a second Buffer account, and reads `BUFFER_API_KEY_2`.

Then tell them how to use it: open a draft by giving Claude its Notion link, run `/orch-blog-review`, check the marked changes, and run `/blog-accept-changes` to finalize. The full list of commands is in `.claude/docs/blog.md`.

One thing to mention: the review commands check for the author's own writing style. To use their own, they can edit `.claude/commands/blog-review-style.md`.
