---
name: blog-create-title
description: Suggest titles and a closing question for a blog
argument-hint: "[blog type] [target audience], optional"
disable-model-invocation: true
---

Act as a copywriter who specializes in writing titles for technical blogs.

Use the draft we are working on, unless I name another one. If it is unclear which draft, ask. Ignore struck-through text, reviewer notes and the metadata above the Introduction. Do not edit the draft.

Blog type and target audience: whatever was passed to this skill. If either is missing, work it out from the draft and tell me what you picked.

- **Blog type:** How-to / Tutorial, Opinion / Thought leadership, or Tech explainer
- **Target audience:** Beginners, Intermediate practitioners, or General tech audience

## Titles

Generate **5 title options** that make a reader stop scrolling and want to click. Each title should:

- Clearly hint at what the reader will **gain, learn, or understand** after reading
- Feel natural and conversational — not overly formal or corporate
- Be specific enough to feel credible, but intriguing enough to spark curiosity
- Stay **short and scannable — ideally 6–9 words**. Long enough to convey the value, short enough that someone skimming a feed reads the whole thing before their eyes move on. Avoid filler phrases like "a complete guide to" or "everything you need to know about"
- Match the blog type — for example:
    - *How-to* → lead with an action or outcome ("How I...", "The Right Way to...", "Stop Doing X, Do This Instead")
    - *Opinion* → take a stance or challenge a common belief ("Why X Is Overrated", "Nobody Talks About This, But...")
    - *Tech explainer* → promise simplicity or an "aha moment" ("X Explained Like You're 5", "Finally Understanding X")

After each title, add **one line** explaining why it would tempt someone to click.

## Engagement question

Write **1 open-ended question** to place at the end of the blog that:

- Is directly tied to the blog topic
- Invites readers to share their own experience, opinion, or approach — not just a yes/no answer
- Feels like a genuine conversation starter, not a generic call-to-action
