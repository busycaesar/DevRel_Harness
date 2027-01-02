# Blog

I write the drafts in Notion. These commands review and edit them, and every AI change stays visible until I accept it. They read and write the draft through the [Notion MCP server](https://github.com/makenotion/notion-mcp-server), and create diagrams through [Draw.io](https://github.com/jgraph/drawio-mcp).

## Workflow

1. Write the draft in Notion.
2. Run `/devrel:orch-blog-review` and check the highlighted and struck-through changes.
3. Undo anything you don't want.
4. Scan the draft in Pangram.
5. If parts I wrote get flagged as AI, run `/devrel:orch-blog-fix-ai-flags` and answer the questions.
6. Run `/devrel:blog-accept-changes`.
7. Run `/devrel:blog-create-title`, `/devrel:blog-create-banner`, `/devrel:orch-blog-create-carousel` and `/devrel:orch-blog-create-announcement` to publish and share it.

Open a draft by giving Claude its Notion link.

## Tracking changes

The [`blog-track-changes`](../skills/blog-track-changes/) skill applies to every edit, without being asked:

| Change | How it shows |
|---|---|
| Added text | Highlighted in yellow |
| Removed text | Struck through and left in place |
| Replaced text | The old text struck through, followed by the new text highlighted |
| Moved text | Struck through in its old place, and highlighted in its new one |

It marks only the smallest phrase that changed, and never removes your existing marks. `/devrel:blog-accept-changes` finalizes the draft: it deletes the struck-through text and removes the highlights.

## Review commands

| Command | What it does |
|---|---|
| `/devrel:orch-blog-review` | Runs the eight reviews below in order and gives one report |
| `/devrel:blog-review-structure` | Checks and fixes structure and flow |
| `/devrel:blog-review-accuracy` | Checks and fixes accuracy, and lists claims it can't verify |
| `/devrel:blog-review-code` | Checks and fixes code blocks, and lists fixes that could change what the code does |
| `/devrel:blog-review-redundancy` | Finds and removes repeated content |
| `/devrel:blog-review-style` | Checks the draft against my writing style and fixes clear mismatches |
| `/devrel:blog-review-terms` | Makes each concept use the same term throughout |
| `/devrel:blog-review-grammar` | Fixes grammar, spelling and punctuation without changing the wording or tone |
| `/devrel:orch-blog-review-ai-score` | Scores the draft for AI-generated text and marks the flagged sentences in light red |

The reviews fix issues without asking first, then report the changes in tables. Anything they can't fix alone is listed under "Needs my input". Each command covers the whole draft unless you name a section, such as `/devrel:orch-blog-review intro section only`.

**Your own style:** `/devrel:blog-review-style` checks against my writing style. To use your own, edit [`commands/blog-review-style.md`](../commands/blog-review-style.md).

## AI detection

`/devrel:orch-blog-review-ai-score` never rewrites anything, because AI rewrites usually get flagged again. It combines four free sources:

- The detector script from [avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing), in [`scripts/ai-score/`](../scripts/ai-score/), which returns a 0 to 100 score.
- The pattern catalog from [blader/humanizer](https://github.com/blader/humanizer).
- Statistical signals and vocabulary tiers from [brandonwise/humanizer](https://github.com/brandonwise/humanizer).
- Rule-based and judge scoring from [TerminalSkills ai-content-detection](https://github.com/TerminalSkills/skills).

It's an orchestrator: it runs three steps, combines their scores into the final score, and marks the flagged sentences. Each step also runs on its own, and only reads the draft.

| Step | What it does |
|---|---|
| `/devrel:blog-review-ai-detector` | Runs the detector script and returns its score |
| `/devrel:blog-review-ai-checklist` | Labels each sentence against the checklist of AI signals |
| `/devrel:blog-review-ai-smoothness` | Finds the paragraphs that are too smooth to read as human, and scores them |

`/devrel:orch-blog-fix-ai-flags` handles parts I wrote that get flagged anyway. It asks me for the parts Pangram flagged, asks me questions about them, fact-checks my answers, and puts them in the draft in my own words. Then it asks me to scan again in Pangram, and repeats until the score is under my limit. It's an orchestrator too: it asks the questions and waits for my answers, and these steps do the rest.

| Step | What it does |
|---|---|
| `/devrel:blog-create-questions` | Writes questions that draw out my own words for each flagged part |
| `/devrel:blog-review-answers` | Fact-checks my answers against the accuracy checklist before they go in the draft |
| `/devrel:blog-edit-flags` | Replaces each flagged part with my answers, as tracked changes |

## Publishing commands

| Command | What it does |
|---|---|
| `/devrel:blog-create-title` | Suggests 5 titles and a closing question for the readers |
| `/devrel:blog-create-banner` | Designs the blog banner (1000x420) in your [cover style](brand.md#covers) |
| `/devrel:blog-create-carousel` | Turns the blog into carousel slide text, within the slide limit in `threshold.json` |
| `/devrel:blog-create-slides` | Draws each slide as an image, with the colors and fonts of your [brand](brand.md). The same text always gives the same images |
| `/devrel:orch-blog-create-carousel` | Runs `/devrel:blog-create-carousel`, then `/devrel:blog-create-slides`, writes the caption with `/devrel:blog-create-announcement`, asks for your approval at each step, and posts it through `/devrel:orch-social-create-post` |
| `/devrel:blog-create-announcement` | Writes a post that announces the blog |
| `/devrel:orch-blog-create-announcement` | Runs `/devrel:blog-create-announcement`, asks for your approval, then posts it through `/devrel:orch-social-create-post` |

`/devrel:orch-blog-create-announcement` posts to the platforms listed for it in [`platforms.json`](../platforms.json): LinkedIn and X. Add "also Instagram" when you run it to post there too. After you approve the post, it asks if you have a photo to go with it.

```txt
/devrel:orch-blog-create-announcement https://dev.to/... also Instagram
```

`/devrel:orch-blog-create-carousel` posts to Instagram and LinkedIn, as `platforms.json` lists them. The slides start with a cover holding the blog title. To restyle them, edit [`brand/brand.json`](brand.md) for the colors, the fonts and your handle, and [`brand/slides.json`](../brand/slides.json) for the sizes and slide numbers.

```txt
/devrel:orch-blog-create-carousel conversational https://dev.to/...
```

To post the others, see [Social](social.md).
