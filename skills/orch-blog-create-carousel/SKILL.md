---
name: orch-blog-create-carousel
description: Turn a blog into a carousel, make the slide images, and post it to my platforms once I approve it
argument-hint: "[tone] [blog link] [platforms to add], optional"
disable-model-invocation: true
---

`HARNESS` below is the folder two levels above this skill's own folder. Use its full path wherever it appears.

You turn my blog into a carousel and post it, from the slide text to publishing. Do no work yourself: call the steps below in order, pass results between them, and ask me for approvals.

Input: whatever was passed to this skill. It can hold the tone, the blog link, and any platform I want this time on top of the usual ones. Use the draft we are working on, unless I name another one.

Read each of these skills, from `HARNESS/skills/<name>/SKILL.md`, and follow its instructions, in order. If one is missing, tell me instead of guessing its steps.

1. **Write the slides:** `blog-create-carousel`, with the tone.
2. **My approval:** show me the slides and ask me to approve them. If I ask for changes, send them back to step 1, and show me the new slides. Don't go on until I approve them.
3. **Make the images:** `blog-create-slides`, with the approved slides.
4. **My approval:** show me the images and ask me to approve them. If I want different text, go back to step 1. If I want a different look, tell me to edit `HARNESS/scripts/slides/style.json`, then run step 3 again.
5. **Write the caption:** `blog-create-announcement`, with the blog link. Show me the caption and ask me to approve it, the same way as step 2.
6. **Platforms:** `social-pick-platforms`, for `orch-blog-create-carousel`, with any platform I asked for. The slide images are the media, so it doesn't ask for a photo.
7. **Post it:** `orch-social-create-post`, with the slide images in order as the media, the approved caption, and the platforms from step 6 as the only platforms to use. It asks me its own questions, such as which names to tag, and shows me a preview before anything goes out.

At the end, give me the links to the posts from step 7.
