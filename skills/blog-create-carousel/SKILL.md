---
name: blog-create-carousel
description: "Step of /devrel:orch-blog-create-carousel: turns a blog into carousel slide text"
argument-hint: "[tone: informative, social-media friendly or conversational]"
disable-model-invocation: true
---

`HARNESS` below is the folder two levels above this skill's own folder. Use its full path wherever it appears.

Turn my blog into a carousel post.

Use the draft we are working on, unless I name another one. If it is unclear which draft, ask. Ignore struck-through text, reviewer notes and the metadata above the Introduction. Do not edit the draft.

Tone: whatever was passed to this skill. If it is empty, ask me to pick one: informative, social-media friendly or conversational.

Go through the draft section by section, in order. For each section:

- Summarize it into **1 slide of 15-20 words**.
- If the section has too much important information to fit into 1 slide, split it into **2 slides**, each 15-20 words.

Count the words on every slide before you give it to me.

Keep the set within the most slides a carousel may have: `carousel.maxSlides` in `HARNESS/threshold.json`. Read it each time, since I change it there. If there are more slides, say so and suggest which to merge.

The output should always be slide-ready text, with no extra explanation. Number the slides.
