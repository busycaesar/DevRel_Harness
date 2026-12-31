# DevRel Harness Setup

Instructions for Claude Code. The user asked you to set up DevRel Harness, a Claude Code plugin. Follow the steps in order, keep your messages short, and tell the user only what they need to know or do.

## Rules

- Never ask for a token or key in the chat, and never print one or write it to a file. The user saves it in their own terminal.
- Never overwrite or delete the user's files. If something is in the way, stop and ask.
- Give every command for the user to run on a single line.
- Do not install anything without asking first.

## Step 1: Check the tools

Check that `git`, `node` and `npx` are available. If any is missing, tell the user how to install it and stop.

## Step 2: Install the plugin

Tell the user this adds the `devrel` plugin to all their Claude Code sessions, with its Notion, Draw.io and Buffer servers. Once they agree, run:

`claude plugin marketplace add busycaesar/DevRel_Harness && claude plugin install devrel@devrel`

If they have an older install, a clone of this repo as a folder's `.claude`, tell them it's no longer needed there and would load the commands twice. Don't remove it yourself.

## Step 3: Notion token

Check whether the token is set, without printing it: `[ -n "$NOTION_TOKEN" ] && echo set || echo missing`. If it is set, skip to Step 4.

If it is missing, guide the user through this:

1. Open https://www.notion.so/profile/integrations and create an internal integration that can read, insert and update content.
2. In its **Access** tab, select the page that holds their blogs.
3. Copy the token, then run the command for their shell in a separate terminal and paste the token when asked:
   - **zsh:** `read -rs "t?Notion token: " && echo "export NOTION_TOKEN=$t" >> ~/.zshrc && unset t`
   - **bash:** `read -rsp "Notion token: " t && echo "export NOTION_TOKEN=$t" >> ~/.bashrc && unset t`
   - **Anything else:** tell them how to set the `NOTION_TOKEN` environment variable permanently.

Tell them the token is stored as plain text in that file, so they should never commit it or share it.

## Step 4: Buffer keys (optional)

Buffer is only for posting to social media. Skip this step if the user doesn't want it. Otherwise, ask them to put `BUFFER_API_KEY=...` in `~/.claude/devrel.env` themselves, and `BUFFER_API_KEY_2=...` for a second Buffer account, then run `chmod 600 ~/.claude/devrel.env`.

## Step 5: Check and finish

Run `claude plugin details devrel@devrel` and confirm that it lists the commands, such as `orch-blog-review`, and the `notion` and `drawio` servers. Then tell the user to:

1. Close Claude Code, open a new terminal, and start Claude Code again in any folder.
2. Run `/mcp` to check that the servers are connected.

Then tell them how to use it: open a draft by giving Claude its Notion link, run `/devrel:orch-blog-review`, check the marked changes, and run `/devrel:blog-accept-changes` to finalize. The commands are listed at https://github.com/busycaesar/DevRel_Harness/tree/Master/docs.

One thing to mention: the review commands check for the author's own writing style. To use their own, they can fork the repo, edit `commands/blog-review-style.md`, and install from their fork.
