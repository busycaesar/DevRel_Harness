---
name: orch-blog-review-ai-score
description: Score a blog draft for AI-generated text and mark the flagged sentences
argument-hint: [draft or section, optional]
disable-model-invocation: true
---

`HARNESS` below is the folder two levels above this skill's own folder. Use its full path wherever it appears.

Score my blog draft for AI-generated text. Scope: whatever was passed to this skill (if empty, the whole draft we are working on; if it is unclear which draft, ask). Use this scope for every step below.

Find the parts that read as AI-written and give a score. Never rewrite the text. AI rewrites usually get flagged again, so I rewrite flagged parts myself.

This combines four free sources:

- **Detector script** from [avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing) (MIT): a pattern and statistics engine that returns a 0 to 100 score. It is in `HARNESS/scripts/ai-score/`.
- **Pattern catalog** from [blader/humanizer](https://github.com/blader/humanizer), based on Wikipedia's "Signs of AI writing".
- **Statistical signals and vocabulary tiers** from [brandonwise/humanizer](https://github.com/brandonwise/humanizer).
- **Rule-based plus judge scoring** from [TerminalSkills ai-content-detection](https://github.com/TerminalSkills/skills).

The score is a signal, not proof of who wrote the text. It will not match Pangram. Pangram uses a trained model, and this command uses patterns.

## Steps

Read each of these skills, from `HARNESS/skills/<name>/SKILL.md`, and follow its instructions. Keep each one's result for the score below, and don't report it on its own.

1. `blog-review-ai-detector`: the detector script's score, or that it did not run.
2. `blog-review-ai-checklist`: each sentence's signals and label.
3. `blog-review-ai-smoothness`: the smooth paragraphs and the smoothness score.

If one is missing, tell me instead of guessing its checks.

## Score

1. **Sentence label:** start from each sentence's label from the checklist. In a smooth paragraph, label every Human sentence as **Likely AI** unless it has a human signal.
2. **Checklist score:** the share of words in sentences labelled AI or Likely AI, as a percentage.
3. **Smoothness score:** from the smoothness check.
4. **Final score:** the average of the detector script score, the checklist score and the smoothness score. If the detector script did not run, the average of the other two.

## Mark the draft

Add a light red background to every sentence labelled AI or Likely AI. Do not mark headings or code. Do not add, remove or reword any text. This is a mark only, so the blog-track-changes rules do not apply to it.

## Report

Report only in tables, with a few words per cell. Skip empty tables and any intro, summary or closing text. If the detector script did not run because Node is not available, say so in its row.

- **Score:** Source | Score. Rows: Detector script, Checklist, Smoothness, Final.
- **Flagged:** Location | Start of sentence | Label | Signals (write "smooth paragraph" when that is the reason)
