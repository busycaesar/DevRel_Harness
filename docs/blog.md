# Blog

I write the drafts in Notion. These commands review and edit them, and every AI change stays visible until I accept it. They read and write the draft through the [Notion MCP server](https://github.com/makenotion/notion-mcp-server), and create diagrams through [Draw.io](https://github.com/jgraph/drawio-mcp).

## Workflow

1. Write the draft in Notion.
2. Run `/blog-review` and check the highlighted and struck-through changes.
3. Undo anything you don't want.
4. Scan the draft in Pangram.
5. If parts I wrote get flagged as AI, run `/blog-fix-ai-flags` and answer the questions.
6. Run `/blog-accept-changes`.
7. Run `/blog-create-title`, `/blog-create-banner`, `/blog-create-carousel` and `/blog-create-announcement` to publish and share it.

Open a draft by giving Claude its Notion link.

## Tracking changes

The [`blog-track-changes`](../skills/blog-track-changes/) skill applies to every edit, without being asked:

| Change | How it shows |
|---|---|
| Added text | Highlighted in yellow |
| Removed text | Struck through and left in place |
| Replaced text | The old text struck through, followed by the new text highlighted |
| Moved text | Struck through in its old place, and highlighted in its new one |

It marks only the smallest phrase that changed, and never removes your existing marks. `/blog-accept-changes` finalizes the draft: it deletes the struck-through text and removes the highlights.

## Review commands

| Command | What it does |
|---|---|
| `/blog-review` | Runs the eight reviews below in order and gives one report |
| `/blog-review-structure` | Checks and fixes structure and flow |
| `/blog-review-accuracy` | Checks and fixes accuracy, and lists claims it can't verify |
| `/blog-review-code` | Checks and fixes code blocks, and lists fixes that could change what the code does |
| `/blog-review-redundancy` | Finds and removes repeated content |
| `/blog-review-style` | Checks the draft against my writing style and fixes clear mismatches |
| `/blog-review-terms` | Makes each concept use the same term throughout |
| `/blog-review-grammar` | Fixes grammar, spelling and punctuation without changing the wording or tone |
| `/blog-review-ai-score` | Scores the draft for AI-generated text and marks the flagged sentences in light red |

The reviews fix issues without asking first, then report the changes in tables. Anything they can't fix alone is listed under "Needs my input". Each command covers the whole draft unless you name a section, such as `/blog-review intro section only`.

**Your own style:** `/blog-review-style` checks against my writing style. To use your own, edit [`commands/blog-review-style.md`](../commands/blog-review-style.md).

## AI detection

`/blog-review-ai-score` never rewrites anything, because AI rewrites usually get flagged again. It combines four free sources:

- The detector script from [avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing), in [`scripts/ai-score/`](../scripts/ai-score/), which returns a 0 to 100 score.
- The pattern catalog from [blader/humanizer](https://github.com/blader/humanizer).
- Statistical signals and vocabulary tiers from [brandonwise/humanizer](https://github.com/brandonwise/humanizer).
- Rule-based and judge scoring from [TerminalSkills ai-content-detection](https://github.com/TerminalSkills/skills).

`/blog-fix-ai-flags` handles parts I wrote that get flagged anyway. It asks me questions about those parts, fact-checks my answers, and rewrites them in my own words.

## Publishing commands

| Command | What it does |
|---|---|
| `/blog-create-title` | Suggests 5 titles and a closing question for the readers |
| `/blog-create-banner` | Writes an image prompt for the blog banner |
| `/blog-create-carousel` | Turns the blog into Instagram carousel slides |
| `/blog-create-announcement` | Writes the LinkedIn and X posts that announce the blog, counting the X post's characters |

To post them, see [Posting](posting.md).
