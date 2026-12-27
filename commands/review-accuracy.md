---
description: Review and fix the accuracy of a blog draft
argument-hint: [draft or section, optional]
disable-model-invocation: true
---

Review my blog draft for accuracy, using the checklist below. Scope: $ARGUMENTS (if empty, the whole draft we are working on; if it is unclear which draft, ask).

Fix the issues you find without waiting for my approval, then give me the report. Ignore struck-through text, since it is already removed.

## Checklist

- Every claim is accurate. It's checked against official docs, source or my own testing. Sources don't necessarily need to be cited in the post.
- If you can't verify a claim from docs or source, leave it unchanged, list it as unverified in the report, and ask me there whether I tested it.
- Assumptions are marked as assumptions.
- Setup-specific details are marked as specific to that setup, not presented as true everywhere.
- Example and demo values are marked as examples, not recommended defaults.
- Product limits are described as product limits, not as things the reader configured.

## Report

Report only in tables, with a few words per cell. Skip empty tables, checks that passed, and any intro, summary or closing text.

- **Fixed:** Location | Issue | Change
- **Needs my input:** Location | Claim or issue | Question. Include every unverified claim and anything you couldn't fix without me.
