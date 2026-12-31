---
name: blog-accept-changes
description: Finalize a blog draft by accepting all tracked changes
argument-hint: [draft or section, optional]
disable-model-invocation: true
---

Accept the tracked changes in my blog draft. Scope: whatever was passed to this skill (if empty, the whole draft we are working on; if it is unclear which draft, ask).

1. Delete all struck-through text, and any code block labelled "Removed:" along with its label.
2. Remove the yellow highlight and the light red AI-score highlight, but keep the text. Delete the "Added:" labels.
3. Clean up any leftover double spaces or empty lines. Do not change any wording.

If a strikethrough looks intentional rather than a tracked edit, ask me before deleting it.
