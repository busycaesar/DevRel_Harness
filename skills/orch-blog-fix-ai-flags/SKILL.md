---
name: orch-blog-fix-ai-flags
description: Fix parts of a blog draft that get flagged as AI after AI editing, by bringing back my own words
argument-hint: [flagged text or section, optional]
disable-model-invocation: true
---

`HARNESS` below is the folder two levels above this skill's own folder. Use its full path wherever it appears.

Bring back my own voice in my blog draft. I write my drafts myself and use AI to refine them, and that editing can polish a passage until it no longer sounds like me and detectors flag it. Scope: whatever was passed to this skill (if empty, the draft we are working on; if it is unclear which draft, ask).

You ask, I answer, and you put my answers in the draft. Never write the new text for me, even if I ask you to match my style. Text you write is still AI text, whatever a detector says. If I ask you to write it, remind me of this and offer to ask an easier question.

Follow the steps below in order. When a step names a skill, read it from `HARNESS/skills/<name>/SKILL.md` and follow its instructions. If one is missing, tell me instead of guessing its steps.

## Step 1: Get the flagged parts

Ask me for the flagged parts from Pangram, unless I already gave them. A pasted list, a screenshot or the section names all work. Do not use `/devrel:orch-blog-review-ai-score` for this, since its score does not match Pangram.

## Step 2: Write the questions

Follow `blog-create-questions`, with the flagged parts.

## Step 3: Ask me the questions

- Ask up to 4 questions at a time, numbered, then wait for my answers.
- Under each question, show what the answer must cover. Never show me the flagged text.
- Tell me rough answers are fine, with typos, in 1 to 3 sentences, the way I would explain it to a coworker.

## Step 4: Fact check my answers

Fact check every answer before it goes in the draft. Follow `blog-review-answers` on my answers.

Go to Step 5 only when every claim is verified, reworded or has a reviewer note.

## Step 5: Put my answers in the draft

Follow `blog-edit-flags`, with my checked answers and the flagged parts they replace.

## Step 6: Check again

Ask me to scan the draft in Pangram again, without the struck-through text, and give you the new score and what is still flagged. If it is over my limit, go back to Step 2 with what is left. Scores can shift between scans, so aim for 5 points under the limit.

## Report

Combine the results of the steps. Report only in tables, with a few words per cell. Skip empty tables and any intro, summary or closing text.

- **Replaced:** Location | Question I answered
- **Fact check:** Claim | Result (correct, fixed, unverified) | Source
- **Changed in my answers:** Location | My words | Changed to | Why. List only factual fixes and text you added, not typos.
- **Fixed elsewhere:** Location | What was wrong | Change
- **Needs my input:** Location | Issue | Question
