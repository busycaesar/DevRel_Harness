# Repo rules

## Naming skills

Everything here is a skill, because Claude Code and Codex both load skills from a plugin, and only Claude Code loads commands. Never add a `commands/` folder.

Every skill name follows `<domain>-<action>[-<object>]`, in lowercase kebab-case.

- **Domain** is what the work is for: `blog`, `video`, `talk` or `social`. For a new kind of work, add a new one-word domain, and list it here.
- **Action** is a verb, from this set: `create`, `review`, `fix`, `accept`, `edit`, `cut`, `pick`, `track`, `publish`. Reuse one of these before adding a new verb, and list any new verb here.
- **Object** is optional, and says what the action works on, such as `title`, `reel` or `grammar`.
- Keep the whole name to four words or fewer, not counting the `orch-` prefix.

Examples: `blog-review-grammar`, `blog-create-title`, `video-create-table`, `video-pick-frame`, `talk-create-gratitude-post`.

### Orchestrators

An orchestrator is a skill that does no work itself: it only calls other skills in order, passes results between them, and asks me for approvals. Its name starts with `orch-`, followed by the usual name, such as `orch-video-create` or `orch-social-create-post`.

- Every step an orchestrator calls is a regular skill, named by the rules above, and it must also work when run on its own.
- A step that only one orchestrator uses starts its description with `Step of /devrel:orch-<name>:`.
- When a skill grows several separate jobs, suggest splitting it into steps and an orchestrator.

Where they go:

- `skills/<name>/SKILL.md`, with no folders in between. The domain in the name does the grouping, and the `name:` in its frontmatter must equal the folder name.
- **A skill that runs only when I ask for it by name,** such as every orchestrator and anything that posts or changes a draft: add `disable-model-invocation: true` to its frontmatter for Claude Code, and `agents/openai.yaml` with `policy:` and `allow_implicit_invocation: false` for Codex.

Whenever you create or rename a skill:

1. Check the name against these rules before writing any file. If the name I asked for breaks them, suggest one that fits and use it, unless I insist on mine.
2. Make sure no other skill already has that name.
3. Document it in its domain's page in `docs/`, such as `docs/blog.md`. For a new domain, add a page there and a row to the Features table in `README.md`.
4. When renaming, update every reference to the old name, including `docs/`, `README.md`, `SETUP.md`, other skills, `agents/openai.yaml` and `evals/evals.json`.

## Plugin

This repo is a plugin called `devrel` for Claude Code and Codex. A skill runs as `/devrel:<name>` in Claude Code, and `$<name>` in Codex. Everything in a skill must work in both.

- In text, write another skill with its prefix, such as `/devrel:blog-create-title`. File and folder names never have it.
- In a skill, give the path of a repo file outside its folder as `HARNESS/...`, and start the skill with the line that explains it, as in `blog-create-slides`. Never use a path relative to the working folder, which can be any folder.
- Never use `$ARGUMENTS` or `${CLAUDE_PLUGIN_ROOT}`, which only Claude Code fills in. For the input, write "whatever was passed to this skill".

## Outside services

A skill must keep working when I change an MCP server, so it never depends on one it doesn't own.

- **Posting to social media:** only `social-publish-post` uses the posting service (Buffer now). It has three jobs, `channels`, `check` and `publish`. Every other skill follows one of those jobs, and never names the service, its tools or its limits.
- **Reading and editing documents** (Notion now), and **diagrams** (Draw.io now): say what is needed, such as "open the link with a connected tool", and never name a server or its tools.
- **A new service with its own tools or limits:** give it one step that owns it, and list it here.

## Thresholds

Every threshold I can change, such as the longest a short may be or the most slides in a carousel, goes in `threshold.json` at the repo root, with a `description`. Skills read it from there and never repeat its numbers. A platform's own limit, such as Instagram's 20 images per carousel, belongs only in the step that posts to that platform.

