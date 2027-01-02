# Repo rules

## Naming commands and skills

Every command and skill name follows `<domain>-<action>[-<object>]`, in lowercase kebab-case.

- **Domain** is what the work is for: `blog`, `video`, `talk`, `social` or `brand`. For a new kind of work, add a new one-word domain, and list it here.
- **Action** is a verb, from this set: `create`, `review`, `fix`, `accept`, `edit`, `cut`, `pick`, `track`, `publish`. Reuse one of these before adding a new verb, and list any new verb here.
- **Object** is optional, and says what the action works on, such as `title`, `reel` or `grammar`.
- Keep the whole name to four words or fewer, not counting the `orch-` prefix.

Examples: `blog-review-grammar`, `blog-create-title`, `video-create-table`, `video-pick-frame`, `talk-create-gratitude-post`.

### Orchestrators

An orchestrator is a command that does no work itself: it only calls other commands or skills in order, passes results between them, and asks me for approvals. Its name starts with `orch-`, followed by the usual name, such as `orch-video-create` or `orch-social-create-post`.

- Every step an orchestrator calls is a regular command or skill, named by the rules above, and it must also work when run on its own.
- A step that only one orchestrator uses starts its description with `Step of /devrel:orch-<name>:`.
- When a command grows several separate jobs, suggest splitting it into steps and an orchestrator.

Where they go:

- **Command:** `commands/<name>.md`, directly in `commands/`, with no subfolders. The domain in the name does the grouping.
- **Skill:** `skills/<name>/SKILL.md`. The `name:` in its frontmatter must equal the folder name.

Whenever you create or rename a command or skill:

1. Check the name against these rules before writing any file. If the name I asked for breaks them, suggest one that fits and use it, unless I insist on mine.
2. Make sure no other command or skill already has that name.
3. Document it in its domain's page in `docs/`, such as `docs/blog.md`. For a new domain, add a page there and a row to the Features table in `README.md`.
4. When renaming, update every reference to the old name, including `docs/`, `README.md`, `SETUP.md`, other commands and skills, `agents/openai.yaml` and `evals/evals.json`.

## Plugin

This repo is a Claude Code plugin called `devrel`, so every command and skill runs as `/devrel:<name>`.

- In text, write another command with its prefix, such as `/devrel:blog-create-title`. File and folder names never have it.
- In a command, give the path of any repo file as `${CLAUDE_PLUGIN_ROOT}/...`, never relative to the working folder, which can be any folder.

## Outside services

A command must keep working when I change an MCP server, so it never depends on one it doesn't own.

- **Posting to social media:** only `social-publish-post` uses the posting service (Buffer now). It has three jobs, `channels`, `check` and `publish`. Every other command follows one of those jobs, and never names the service, its tools or its limits.
- **Reading and editing documents** (Notion now), and **diagrams** (Draw.io now): say what is needed, such as "open the link with a connected tool", and never name a server or its tools.
- **A new service with its own tools or limits:** give it one step that owns it, and list it here.

## Brand

Every color, font, logo, handle and brand picture goes in [`brand/`](brand/), set in `brand/brand.json`. The text sizes and layout of slides are in `brand/slides.json`. Commands, skills and scripts read it from there and never name a color or a font of their own. There is one font family, so never add a second. There are three colors: `text`, `background` and `accent`. The accent is for one thing per image, and never for text. The size of an image stays with the command that makes it. Only `brand-create-cover` describes how a cover looks: anything that needs one gives it the size, the title and the pictures. My photo isn't in the repo, since the repo is public.

## Thresholds

Every threshold I can change, such as the longest a short may be or the most slides in a carousel, goes in `threshold.json` at the repo root, with a `description`. Commands and skills read it from there and never repeat its numbers. A platform's own limit, such as Instagram's 20 images per carousel, belongs only in the step that posts to that platform.

