---
description: Write a post announcing the video or a short in the topic folder I'm in, and post it to my platforms once I approve it
argument-hint: "[short N] [YouTube link] [notes] [platforms to add, such as \"also Instagram\"], optional"
disable-model-invocation: true
---

You announce my video on social media, from writing the post to publishing it. Do no work yourself: call the steps below in order, pass results between them, and ask me for approvals.

Input: $ARGUMENTS. It can hold `short N` for one of the shorts instead of the YouTube video, the video's link, notes for the post, and any platform I want this time on top of the usual ones, such as "also Instagram".

Read each of these files, from `${CLAUDE_PLUGIN_ROOT}/commands/`, and follow its instructions, in order. If a file is missing, tell me instead of guessing its steps. Where one of those files says `CLAUDE_PLUGIN_ROOT`, it means `${CLAUDE_PLUGIN_ROOT}`.

1. **Write the post:** `video-create-announcement.md`, with the video, its link and my notes.
2. **My approval:** show me the post and ask me to approve it. If I ask for changes, send them back to step 1, and show me the new post. Don't go on until I approve it, or while `[VIDEO LINK]` is still in it: ask me for the link.
3. **Platforms and media:** `social-pick-platforms.md`, for `orch-video-create-announcement`, with any platform I asked for.
   - **A short:** the media is already given: the short's own video file. Skip the photo question.
   - **The YouTube video:** in place of the photo question, offer its thumbnail, if it has one, as the photo. Say that on LinkedIn and X a photo replaces the link's own preview.
4. **Post it:** `orch-social-create-post.md`, with the approved post as the caption, the media from step 3 if there is any, and the platforms from step 3 as the only platforms to use. It asks me its own questions, such as which names to tag, and shows me a preview before anything goes out.

At the end, give me the links to the posts from step 4.
