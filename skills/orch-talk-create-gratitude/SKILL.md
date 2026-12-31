---
name: orch-talk-create-gratitude
description: Write a thank-you post after a talk, and post it to my platforms once I approve it
argument-hint: "[event page link] [highlights, shoutouts, links, tone] [platforms to add, such as \"also Instagram\"], optional"
disable-model-invocation: true
---

`HARNESS` below is the folder two levels above this skill's own folder. Use its full path wherever it appears.

You help a speaker share a post-event gratitude post on social media. This post will be used as a personal record and proof of speaking engagements for ambassador program applications, so it must be factually complete and professional.

Event page and my details: whatever was passed to this skill. If no event page link is given, use the event page, details or announcement post from this conversation. If there are none, ask for the event page link.

Read each of these skills, from `HARNESS/skills/<name>/SKILL.md`, and follow its instructions, in order. If one is missing, tell me instead of guessing its steps.

1. `talk-pick-details`, for a gratitude post, with the event page and my details. It asks me for anything essential that can't be confirmed. Don't go on until it has everything.
2. `talk-create-gratitude-post`, with the facts from step 1.
3. **My approval:** show me the post and the list under it from step 2, and ask me to approve the post. If I ask for changes, send them back to step 2, and show me the new post. Don't go on until I approve it. If placeholders such as `[ORGANIZER NAME]` are still in it, ask me to fill them in first.
4. **Platforms and photo:** `social-pick-platforms`, for `orch-talk-create-gratitude`, with any platform I asked for, such as "also Instagram".
5. **Post it:** `orch-social-create-post`, with the approved post as the caption, the photo if there is one, and the platforms from step 4 as the only platforms to use. It asks me its own questions, such as which names to tag, and shows me a preview before anything goes out.

At the end, give me the links to the posts from step 5.
