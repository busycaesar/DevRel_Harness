---
name: blog-review-code
description: Review and fix the code blocks in a blog draft
argument-hint: [draft or section, optional]
disable-model-invocation: true
---

Review the code in my blog draft, using the checklist below. Scope: whatever was passed to this skill (if empty, the whole draft we are working on; if it is unclear which draft, ask).

Fix the issues you find without waiting for my approval, then give me the report. Ignore struck-through text, since it is already removed.

## Checklist

- Every code block has a language set.
- Code is valid, with no syntax errors.
- Indentation is consistent.
- Code doesn't use a variable, file or resource that wasn't defined or explained earlier in the draft.
- Names in the code match the names in the text, such as files, models and resources.

Only fix the language, indentation and clear syntax errors. If a fix could change what the code does, don't make it. List it under "Needs my input".

## Report

Report only in tables, with a few words per cell. Skip empty tables, checks that passed, and any intro, summary or closing text.

- **Fixed:** Location | Issue | Change
- **Needs my input:** Location | Issue | Question. Include anything you couldn't fix without me.
