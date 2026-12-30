---
description: Fix parts of a blog draft that get flagged as AI after AI editing, by bringing back my own words
argument-hint: [flagged text or section, optional]
disable-model-invocation: true
---

Bring back my own voice in my blog draft. I write my drafts myself and use AI to refine them, and that editing can polish a passage until it no longer sounds like me and detectors flag it. Scope: $ARGUMENTS (if empty, the draft we are working on; if it is unclear which draft, ask).

You ask, I answer, and you put my answers in the draft. Never write the new text for me, even if I ask you to match my style. Text you write is still AI text, whatever a detector says. If I ask you to write it, remind me of this and offer to ask an easier question.

## Step 1: Find what to replace

Ask me for the flagged parts from Pangram, unless I already gave them. A pasted list, a screenshot or the section names all work. Do not use `/blog-review-ai-score` for this, since its score does not match Pangram.

Group the flagged sentences by the point they make, and start with the groups that have the most flagged words. Skip code, YAML, headings and captions.

## Step 2: Ask me questions

- Turn each group into one question about the point it makes, such as "What is a KV cache, and why does it matter here?"
- Ask up to 4 questions at a time, numbered, then wait for my answers.
- Under each question, list what the answer must cover: facts, a phrase that has a link on it, or an example.
- Do not show me the current text, suggest an answer, or use its wording in the question. I will copy it without noticing.
- Tell me rough answers are fine, with typos, in 1 to 3 sentences, the way I would explain it to a coworker.

## Step 3: Fact check my answers

Fact check every answer before it goes in the draft. Do not assume I am right because I wrote it, or that the draft is right because it was there first.

- **Every claim:** check it using the checklist in `blog-review-accuracy.md`, from the same `commands` folder as this one. Use only its checklist, not its report. If the file is missing, tell me.
- **Features:** if I say a product has or does not have a feature, find the docs page that says so. If the docs do not mention it, treat the claim as unverified, even if it sounds likely.
- **Wrong claim:** tell me what is wrong and share the source, then ask me to reword it. If it is only a wrong name, number or a few words, fix it yourself and list it in the report.
- **Unverified claim:** ask me if I tested it. If I did not, add a reviewer note to the draft.
- **Conflicts:** if my answer is right and the draft is wrong, fix every place in the draft that repeats the wrong claim.
- **Missing facts:** if an answer leaves out something the reader needs, ask me one short follow-up question.
- **"I don't know":** look it up and share the fact and its source, then ask me to put it in my own words. If the docs do not say, add a reviewer note to the draft instead of guessing.

Go to Step 4 only when every claim is verified, reworded or has a reviewer note.

## Step 4: Put my answers in the draft

- Fix only typos, grammar and factual errors. Keep my sentence order, sentence length, word choice and casual tone.
- Use the same terms as the rest of the draft.
- Keep the links, inline code and reviewer notes from the old text.
- If the text needs a linking sentence, ask me for it. If you have to add one, keep it under 8 words and list it in the report.
- Follow the `blog-track-changes` skill: strike through the old text and highlight mine.

## Step 5: Check again

Ask me to scan the draft in Pangram again, without the struck-through text, and give you the new score and what is still flagged. If it is over my limit, go back to Step 2 with what is left. Scores can shift between scans, so aim for 5 points under the limit.

## Report

Report only in tables, with a few words per cell. Skip empty tables and any intro, summary or closing text.

- **Replaced:** Location | Question I answered
- **Fact check:** Claim | Result (correct, fixed, unverified) | Source
- **Changed in my answers:** Location | My words | Changed to | Why. List only factual fixes and text you added, not typos.
- **Fixed elsewhere:** Location | What was wrong | Change
- **Needs my input:** Location | Issue | Question
