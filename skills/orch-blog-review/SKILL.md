---
name: orch-blog-review
description: Run all the blog draft reviews, fix the issues, and give one report
argument-hint: [draft or section, optional]
disable-model-invocation: true
---

`HARNESS` below is the folder two levels above this skill's own folder. Use its full path wherever it appears.

Run a full review of my blog draft. Scope: whatever was passed to this skill (if empty, the whole draft we are working on; if it is unclear which draft, ask). Use this scope for every review below.

Read each of these skills, from `HARNESS/skills/<name>/SKILL.md`, and follow its instructions. Finish one review, including its fixes, before starting the next, so each works on the updated draft.

1. `blog-review-structure`
2. `blog-review-accuracy`
3. `blog-review-code`
4. `blog-review-redundancy`
5. `blog-review-style`
6. `blog-review-terms`
7. `blog-review-grammar`
8. `orch-blog-review-ai-score`

If one is missing, tell me instead of guessing its checks.

## Report

Wait until all the reviews are done, then give me one report with each review's tables under its name, in the order above. Combine the "Needs my input" tables into one at the end.
