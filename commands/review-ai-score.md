---
description: Score a blog draft for AI-generated text and mark the flagged sentences
argument-hint: [draft or section, optional]
disable-model-invocation: true
---

Check how much of my blog draft reads as AI-generated, using the `ai-detect` MCP server. Scope: $ARGUMENTS (if empty, the whole draft we are working on; if it is unclear which draft, ask).

If the `ai-detect` server is not connected, tell me and stop. Do not use another detector instead.

## Steps

1. Take the plain text of the draft. Leave out struck-through text, code blocks, image captions, reviewer notes, and the metadata sections above the Introduction.
2. Score it with `detect_ai_text`, sentence by sentence.
3. In the draft, add a light red background to every sentence flagged as AI or likely AI. Do not mark headings or code.
4. Do not rewrite any flagged text. Rewrites by AI usually get flagged again, so I will rewrite them myself.

## Notes

- This only marks sentences. It does not add or remove text, so the track-changes rules do not apply to it.
- Scores from this detector will not match Pangram exactly. Use it while writing, and check the final draft in Pangram.

## Report

Report only in tables, with a few words per cell. Skip empty tables and any intro, summary or closing text.

- **Score:** Scope | AI % | Human %
- **Flagged:** Location | Start of sentence | Label
