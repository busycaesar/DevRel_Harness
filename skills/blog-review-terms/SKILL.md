---
name: blog-review-terms
description: Standardize the terms used in a blog draft
argument-hint: [draft or section, optional]
disable-model-invocation: true
---

Review my blog draft for terms standardization, using the checklist below. Scope: whatever was passed to this skill (if empty, the whole draft we are working on; if it is unclear which draft, ask).

Fix the issues you find without waiting for my approval, then give me the report. Ignore struck-through text, since it is already removed.

## Checklist

### Phase 1: Collect all terms

- Read the whole post from start to end.
- List every concept that's referred to more than once, whatever kind of term it is.
- Put them in order of first appearance, in this format: [First term used]: [other terms used for the same thing].
- Group only terms that mean exactly the same thing.

### Phase 2: Sort

- Mark each concept with one of three labels:
  - **Fine:** one form, or a fuller term used the first time and then one short form every time after.
  - **Fix:** three or more forms, or two forms used interchangeably.
  - **Exception:** a form that stays for a specific reason (a named product once it's introduced, a different concept, a code or metric name, an SEO keyword, a generic description).
- For each concept marked Fix, suggest the fuller first term and the short form to use after.

### Phase 3: Fix

- Use the fuller, more explanatory term the first time, then the same short form every time after.
- Keep capitalization consistent.
- Make sure no term is used before it's introduced.
- Change only the term and keep the rest of the wording.
- Replace a vague word with the correct technical term, only when it's more precise. Give the reason in the report.
- Format the same thing the same way everywhere, such as a file name always in inline code.

### Phase 4: Report

- Give a table with columns for "Term to use", "Replaced" and "Reason."
- List the exceptions, each with its reason.

### Phase 5: Re-check

- Read the post again for any forms you missed, terms used before they're introduced.

## Report

Report only in tables, with a few words per cell. Skip empty tables, checks that passed, and any intro, summary or closing text.

- **Fixed:** Term to use | Replaced | Reason
- **Exceptions:** Exception | Reason
- **Needs my input:** Location | Issue | Question. Include anything you couldn't fix without me.
