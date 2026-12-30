# Repo rules

## Naming commands and skills

Every command and skill name follows `<domain>-<action>[-<object>]`, in lowercase kebab-case.

- **Domain** is what the work is for: `blog`, `video`, `talk` or `social`. For a new kind of work, add a new one-word domain, and list it here.
- **Action** is a verb, from this set: `create`, `review`, `fix`, `accept`, `edit`, `cut`, `pick`, `track`. Reuse one of these before adding a new verb, and list any new verb here.
- **Object** is optional, and says what the action works on, such as `title`, `reel` or `grammar`.
- Keep the whole name to four words or fewer.

Examples: `blog-review-grammar`, `blog-create-title`, `video-cut-reel`, `video-pick-frame`, `talk-create-recap`.

Where they go:

- **Command:** `commands/<name>.md`, directly in `commands/`, with no subfolders. The domain in the name does the grouping.
- **Skill:** `skills/<name>/SKILL.md`. The `name:` in its frontmatter must equal the folder name.

Whenever you create or rename a command or skill:

1. Check the name against these rules before writing any file. If the name I asked for breaks them, suggest one that fits and use it, unless I insist on mine.
2. Make sure no other command or skill already has that name.
3. Document it in its domain's page in `docs/`, such as `docs/blog.md`. For a new domain, add a page there and a row to the Features table in `README.md`.
4. When renaming, update every reference to the old name, including `docs/`, `README.md`, `SETUP.md`, other commands and skills, `agents/openai.yaml` and `evals/evals.json`.
