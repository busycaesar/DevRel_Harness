---
name: blog-edit-flags
description: "Step of /devrel:orch-blog-fix-ai-flags: replaces the parts of a blog draft flagged as AI with my own answers, as tracked changes"
argument-hint: [my answers and the parts they replace, optional]
disable-model-invocation: true
---

Put my answers in my blog draft, in place of the parts flagged as AI. Input: whatever was passed to this skill (if empty, my fact-checked answers from this conversation and the flagged parts each one replaces; if it is unclear which part an answer replaces, ask).

Use only my words. Never write the new text for me. Text you write is still AI text, whatever a detector says.

## Put my answers in the draft

- Fix only typos, grammar and factual errors. Keep my sentence order, sentence length, word choice and casual tone.
- Use the same terms as the rest of the draft.
- Keep the links, inline code and reviewer notes from the old text.
- If the text needs a linking sentence, ask me for it. If you have to add one, keep it under 8 words and list it in the report.
- Follow the `blog-track-changes` skill: strike through the old text and highlight mine.

## Report

Report only in tables, with a few words per cell. Skip empty tables and any intro, summary or closing text.

- **Replaced:** Location | Question I answered
- **Changed in my answers:** Location | My words | Changed to | Why. List only factual fixes and text you added, not typos.
