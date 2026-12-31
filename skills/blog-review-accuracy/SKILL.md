---
name: blog-review-accuracy
description: Review and fix the accuracy of a blog draft
argument-hint: [draft or section, optional]
disable-model-invocation: true
---

Review my blog draft for accuracy, using the checklist below. Scope: whatever was passed to this skill (if empty, the whole draft we are working on; if it is unclear which draft, ask).

Fix the issues you find without waiting for my approval, then give me the report. Ignore struck-through text, since it is already removed.

## Checklist

- Every claim is accurate. It's checked against official docs, source or my own testing.
- If you can't verify a claim from docs or source, leave it unchanged, list it as unverified in the report, and ask me there whether I tested it.
- Assumptions are marked as assumptions.
- Setup-specific details are marked as specific to that setup, not presented as true everywhere.
- Example and demo values are marked as examples, not recommended defaults.
- Product limits are described as product limits, not as things the reader configured.
- Nothing is outdated or replaced by a newer release.
- Claims that depend on a version say which version.
- Time words are right. A feature isn't called "new" if it shipped long ago, or "upcoming" if it's already released.
- Quotes, paraphrased text, statistics and benchmarks link to their source. Other claims don't need a link.
- Borrowed code credits its source.
- No text is too close to its source. List it under "Needs my input" so I can reword it.

## Report

Report only in tables, with a few words per cell. Skip empty tables, checks that passed, and any intro, summary or closing text.

- **Fixed:** Location | Issue | Change
- **Needs my input:** Location | Claim or issue | Question. Include every unverified claim and anything you couldn't fix without me.
