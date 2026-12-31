---
name: blog-create-questions
description: "Step of /devrel:orch-blog-fix-ai-flags: writes questions that draw out my own words for the parts of a blog draft flagged as AI"
argument-hint: [flagged text or section, optional]
disable-model-invocation: true
---

Write questions about the parts of my blog draft that get flagged as AI, so my answers can replace them in my own words. Flagged parts: whatever was passed to this skill (if empty, the flagged parts from this conversation; if there are none, ask me for the flagged parts from Pangram. A pasted list, a screenshot or the section names all work).

Only write the questions. Never write the new text for me or suggest an answer.

## Group the flagged parts

Group the flagged sentences by the point they make, and start with the groups that have the most flagged words. Skip code, YAML, headings and captions.

## Write the questions

- Turn each group into one question about the point it makes, such as "What is a KV cache, and why does it matter here?"
- Under each question, list what the answer must cover: facts, a phrase that has a link on it, or an example.
- Do not show me the current text, suggest an answer, or use its wording in the question. I will copy it without noticing.

## Return

The questions, numbered in the order above, each with what the answer must cover and the group of flagged sentences it replaces. The group is for the later steps: never show me its text.

When I run this command on its own, ask me up to 4 questions at a time, then wait for my answers. Tell me rough answers are fine, with typos, in 1 to 3 sentences, the way I would explain it to a coworker.
