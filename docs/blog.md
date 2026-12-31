# Blog

I write the drafts in Notion. These commands review and edit them, and every AI change stays visible until I accept it. They read and write the draft through the [Notion MCP server](https://github.com/makenotion/notion-mcp-server), and create diagrams through [Draw.io](https://github.com/jgraph/drawio-mcp).

## Workflow

1. Write the draft in Notion.
2. Run `/orch-blog-review` and check the highlighted and struck-through changes.
3. Undo anything you don't want.
4. Scan the draft in Pangram.
5. If parts I wrote get flagged as AI, run `/orch-blog-fix-ai-flags` and answer the questions.
6. Run `/blog-accept-changes`.
7. Run `/blog-create-title`, `/blog-create-banner`, `/orch-blog-create-carousel` and `/orch-blog-create-announcement` to publish and share it.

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
| `/orch-blog-review` | Runs the eight reviews below in order and gives one report |
| `/blog-review-structure` | Checks and fixes structure and flow |
| `/blog-review-accuracy` | Checks and fixes accuracy, and lists claims it can't verify |
| `/blog-review-code` | Checks and fixes code blocks, and lists fixes that could change what the code does |
| `/blog-review-redundancy` | Finds and removes repeated content |
| `/blog-review-style` | Checks the draft against my writing style and fixes clear mismatches |
| `/blog-review-terms` | Makes each concept use the same term throughout |
| `/blog-review-grammar` | Fixes grammar, spelling and punctuation without changing the wording or tone |
| `/orch-blog-review-ai-score` | Scores the draft for AI-generated text and marks the flagged sentences in light red |

The reviews fix issues without asking first, then report the changes in tables. Anything they can't fix alone is listed under "Needs my input". Each command covers the whole draft unless you name a section, such as `/orch-blog-review intro section only`.

**Your own style:** `/blog-review-style` checks against my writing style. To use your own, edit [`commands/blog-review-style.md`](../commands/blog-review-style.md).

## AI detection

`/orch-blog-review-ai-score` never rewrites anything, because AI rewrites usually get flagged again. It combines four free sources:

- The detector script from [avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing), in [`scripts/ai-score/`](../scripts/ai-score/), which returns a 0 to 100 score.
- The pattern catalog from [blader/humanizer](https://github.com/blader/humanizer).
- Statistical signals and vocabulary tiers from [brandonwise/humanizer](https://github.com/brandonwise/humanizer).
- Rule-based and judge scoring from [TerminalSkills ai-content-detection](https://github.com/TerminalSkills/skills).

It's an orchestrator: it runs three steps, combines their scores into the final score, and marks the flagged sentences. Each step also runs on its own, and only reads the draft.

| Step | What it does |
|---|---|
| `/blog-review-ai-detector` | Runs the detector script and returns its score |
| `/blog-review-ai-checklist` | Labels each sentence against the checklist of AI signals |
| `/blog-review-ai-smoothness` | Finds the paragraphs that are too smooth to read as human, and scores them |

`/orch-blog-fix-ai-flags` handles parts I wrote that get flagged anyway. It asks me for the parts Pangram flagged, asks me questions about them, fact-checks my answers, and puts them in the draft in my own words. Then it asks me to scan again in Pangram, and repeats until the score is under my limit. It's an orchestrator too: it asks the questions and waits for my answers, and these steps do the rest.

| Step | What it does |
|---|---|
| `/blog-create-questions` | Writes questions that draw out my own words for each flagged part |
| `/blog-review-answers` | Fact-checks my answers against the accuracy checklist before they go in the draft |
| `/blog-edit-flags` | Replaces each flagged part with my answers, as tracked changes |

## Publishing commands

| Command | What it does |
|---|---|
| `/blog-create-title` | Suggests 5 titles and a closing question for the readers |
| `/blog-create-banner` | Writes an image prompt for the blog banner |
| `/blog-create-carousel` | Turns the blog into carousel slide text, within the slide limit in `threshold.json` |
| `/blog-create-slides` | Draws each slide as an image, from the style in `scripts/slides/style.json`. The same text always gives the same images |
| `/orch-blog-create-carousel` | Runs `/blog-create-carousel`, then `/blog-create-slides`, writes the caption with `/blog-create-announcement`, asks for your approval at each step, and posts it through `/orch-social-create-post` |
| `/blog-create-announcement` | Writes a post that announces the blog |
| `/orch-blog-create-announcement` | Runs `/blog-create-announcement`, asks for your approval, then posts it through `/orch-social-create-post` |

`/orch-blog-create-announcement` posts to the platforms listed for it in [`platforms.json`](../platforms.json): LinkedIn and X. Add "also Instagram" when you run it to post there too. After you approve the post, it asks if you have a photo to go with it.

```txt
/orch-blog-create-announcement https://dev.to/... also Instagram
```

`/orch-blog-create-carousel` posts to Instagram and LinkedIn, as `platforms.json` lists them. The slides start with a cover holding the blog title. To restyle them, edit `scripts/slides/style.json`: background, font, sizes, slide numbers and your handle.

```txt
/orch-blog-create-carousel conversational https://dev.to/...
```

To post the others, see [Social](social.md).
