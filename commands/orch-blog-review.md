---
description: Run all the blog draft reviews, fix the issues, and give one report
argument-hint: [draft or section, optional]
disable-model-invocation: true
---

Run a full review of my blog draft. Scope: $ARGUMENTS (if empty, the whole draft we are working on; if it is unclear which draft, ask). Use this scope for every review below.

Read each of these files, from `${CLAUDE_PLUGIN_ROOT}/commands/`, and follow its instructions. Finish one review, including its fixes, before starting the next, so each works on the updated draft. Where one of those files says `CLAUDE_PLUGIN_ROOT`, it means `${CLAUDE_PLUGIN_ROOT}`.

1. `blog-review-structure.md`
2. `blog-review-accuracy.md`
3. `blog-review-code.md`
4. `blog-review-redundancy.md`
5. `blog-review-style.md`
6. `blog-review-terms.md`
7. `blog-review-grammar.md`
8. `orch-blog-review-ai-score.md`

If a file is missing, tell me instead of guessing its checks.

## Report

Wait until all the reviews are done, then give me one report with each review's tables under its name, in the order above. Combine the "Needs my input" tables into one at the end.
