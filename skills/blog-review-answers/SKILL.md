---
name: blog-review-answers
description: "Step of /devrel:orch-blog-fix-ai-flags: fact-checks my answers to its questions before they go in the blog draft"
argument-hint: [my answers, optional]
disable-model-invocation: true
---

`HARNESS` below is the folder two levels above this skill's own folder. Use its full path wherever it appears.

Fact-check my answers before they go in my blog draft. Answers: whatever was passed to this skill (if empty, my answers to the questions in this conversation; if there are none, ask for them).

Check every claim in my answers with the checklist in `blog-review-accuracy`, from `HARNESS/skills/<name>/SKILL.md`. Do not assume I am right because I wrote it, or that the draft is right because it was there first. Unlike that review, don't fix things silently and don't write its report: follow these rules instead.

- **Features:** if I say a product has or does not have a feature, find the docs page that says so. If the docs do not mention it, treat the claim as unverified, even if it sounds likely.
- **Wrong claim:** tell me what is wrong and share the source, then ask me to reword it. If it is only a wrong name, number or a few words, fix it yourself and list it in what you return.
- **Unverified claim:** ask me if I tested it. If I did not, add a reviewer note to the draft.
- **Conflicts:** if my answer is right and the draft is wrong, fix every place in the draft that repeats the wrong claim.
- **Missing facts:** if an answer leaves out something the reader needs, ask me one short follow-up question.
- **"I don't know":** look it up and share the fact and its source, then ask me to put it in my own words. If the docs do not say, add a reviewer note to the draft instead of guessing.

Finish only when every claim is verified, reworded or has a reviewer note. Return each claim with its result (correct, fixed, unverified) and source, each fix you made to my words, each place you fixed elsewhere in the draft, and anything that still needs my input.
