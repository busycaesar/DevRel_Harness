---
name: blog-review-redundancy
description: Find and remove redundancy in a blog draft
argument-hint: [draft or section, optional]
disable-model-invocation: true
---

Review my blog draft for redundancy, using the checklist below. Scope: whatever was passed to this skill (if empty, the whole draft we are working on; if it is unclear which draft, ask).

Fix the issues you find without waiting for my approval, then give me the report. Ignore struck-through text, since it is already removed.

## Checklist

### Phase 1: Find all repeats

- Read the whole post from start to end.
- List every repeat, grouped by type:
  - **Within a sentence or paragraph:** the same idea said twice.
  - **Nearby:** the same thing explained in paragraphs close to each other.
  - **Same opening:** two paragraphs that start the same way.
  - **Across sections:** an idea explained again in a later section.
  - **Expected:** repeats in recaps, summaries and FAQs.
- For each repeat, give its location and quote the repeated part.

### Phase 2: Decide what to fix

- Mark each repeat as Fix or Keep.
  - **Fix:** repeats within a sentence or paragraph, nearby repeats, same openings, and repeats across sections that don't help skimmers.
  - **Keep:** repeats across sections that help skimmers, a plan followed by its code, and recaps or FAQs.

### Phase 3: Fix

- Remove the repeated part instead of rewriting the sentence.
- Keep the more specific version, the one with the numbers, names or details, and cut the general one.
- Keep my wording and change only what's needed for the sentence to still read correctly.
- Make sure words like "this" or "it" still point to something after a cut.

### Phase 4: Report

- List each fix with its location and what changed.
- List what was kept, each with its reason.

### Phase 5: Re-check

- Read the edited parts again to make sure each sentence still reads well, nothing important was lost, and no new repeats were introduced.

## Report

Report only in tables, with a few words per cell. Skip empty tables, checks that passed, and any intro, summary or closing text.

- **Fixed:** Location | Change
- **Kept:** Kept | Reason
- **Needs my input:** Location | Issue | Question. Include anything you couldn't fix without me.
