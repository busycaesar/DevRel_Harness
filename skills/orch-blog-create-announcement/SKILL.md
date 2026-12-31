---
name: orch-blog-create-announcement
description: Write a post announcing a blog, and post it to my platforms once I approve it
argument-hint: "[blog link] [platforms to add, such as \"also Instagram\"], optional"
disable-model-invocation: true
---

`HARNESS` below is the folder two levels above this skill's own folder. Use its full path wherever it appears.

You announce my blog on social media, from writing the post to publishing it. Do no work yourself: call the steps below in order, pass results between them, and ask me for approvals.

Input: whatever was passed to this skill. It can hold the blog link, and any platform I want this time on top of the usual ones, such as "also Instagram". Use the draft we are working on, unless I name another one.

Read each of these skills, from `HARNESS/skills/<name>/SKILL.md`, and follow its instructions, in order. If one is missing, tell me instead of guessing its steps.

1. **Write the post:** `blog-create-announcement`, with the blog link.
2. **My approval:** show me the post and ask me to approve it. If I ask for changes, send them back to step 1, and show me the new post. Don't go on until I approve it.
3. **Platforms and photo:** `social-pick-platforms`, for `orch-blog-create-announcement`, with any platform I asked for.
4. **Post it:** `orch-social-create-post`, with the approved post as the caption, the photo if there is one, and the platforms from step 3 as the only platforms to use. It asks me its own questions, such as which names to tag, and shows me a preview before anything goes out.

At the end, give me the links to the posts from step 4.
