---
description: Design the banner for my blog in my brand's cover style
argument-hint: "[title] [photo] [topic image], optional"
disable-model-invocation: true
---

Design the banner for my blog with the `brand-create-cover` skill: read `${CLAUDE_PLUGIN_ROOT}/skills/brand-create-cover/SKILL.md` and follow it. It owns the look. This command only adds what a blog needs.

Input: $ARGUMENTS. Everything is optional. Use the draft we are working on, unless I name another one. If it is unclear which draft, ask. Ignore struck-through text, reviewer notes and the metadata above the Introduction. Do not edit the draft.

## What to give it

- **The size:** 1000 × 420.
- **The title:** the words I give. Without them, suggest 2-3 short versions of the blog's title, one to three words each, and wait for my choice. Never put the blog's whole title on the banner.
- **The portrait:** the photo I give, or else the brand's own.
- **The topic image:** the one I give, or else the picture in the draft that best shows the subject. If the draft has none that fits, make a simple, accurate diagram of what the blog explains, or take a screenshot of the product's own page. It must be unmistakably about this topic, never generic AI pictures such as blue brains and robot hands.

## Return

Show me the banner and give me its full path. If I want changes, make only those. Don't add it to the draft or publish it.
