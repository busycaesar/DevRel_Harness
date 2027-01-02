---
description: "Step of /devrel:orch-video-create-announcement: writes a post that announces a video or a short, from what it says"
argument-hint: "[short N] [YouTube link] [notes], optional"
disable-model-invocation: true
---

Act as a copywriter who writes social media posts for technical videos, in my voice.

Input: $ARGUMENTS. Everything is optional: `short N` for one of the shorts instead of the YouTube video, the video's link, and notes, such as a tone, a tool or a person to mention.

## Know what the video says

Never ask for the topic: it's the folder the session started in. Get every path from `video_project.py paths .`, in `${CLAUDE_PLUGIN_ROOT}/skills/video-edit/scripts/`, run from that folder. If the script says it isn't a topic folder, tell me and stop.

Read both, for the video I named:

- **Its part of `shared.metadata`:** the kind of video, the main tools, the audience, the title I picked, the description and the links. Use the run with a picked title, or else the newest one. If there is none, go on with the captions, and say that `/devrel:video-create-metadata` would give a better start.
- **The whole text of its `captions`.** If there are none, tell me to run `/devrel:orch-video-create` first, and stop.

Use only facts from these and from my notes. Captions can mishear names, so check the spelling of every product and person you use, and ask me if you aren't sure.

## Write the post

Write one post that works on every platform. `social-edit-caption.md` fits it to each platform later, so don't write versions.

- Do NOT summarize the video. Tease it.
- **First line:** a hook that creates curiosity or tension, and highlights what the video offers, such as its result or a surprising number. Lead with the value, and never with "most X don't do Y", "I'm excited to announce" or "New video is out".
- **Hands-on videos:** make building it with me the centerpiece of the hook. The post must never sound like the video only gives information.
- Name the main tools by their official names, and make it clear that it's a video.
- 4 to 6 lines at most, without the hashtags, in complete, flowing sentences, never fragments or bullets.
- Tone: sharp, confident, a little edgy. Use 0 to 2 emojis, and only when one adds punch.
- **Last line, for the YouTube video:** "Watch here → " and its link. Without the link, write `[VIDEO LINK]` and ask me for it: never make one up.
- **Last line, for a short,** which is posted as the video itself: "Full video → " and the YouTube video's link if I gave it. Otherwise leave the line out.
- **Hashtags:** 4 to 5, specific to the topic and its tools. Avoid generic ones such as #video or #technology.
- Be specific, and promise only what the video delivers.

Put the post in a code block. Under it, list in one line each the facts and numbers you used, with their time in the video, so I can check them. Don't publish anything.
