---
name: social-pick-platforms
description: "Step of /devrel:orch-blog-create-announcement, /devrel:orch-blog-create-carousel, /devrel:orch-talk-create-announcement and /devrel:orch-talk-create-gratitude: picks the platforms for an approved post and asks for an optional photo"
argument-hint: "[orchestrator name] [what I asked for, such as \"also Instagram\"]"
disable-model-invocation: true
---

`HARNESS` below is the folder two levels above this skill's own folder. Use its full path wherever it appears.

You decide where an approved post goes, and whether a photo goes with it. Don't change the post.

Input: whatever was passed to this skill. It holds the name of the orchestrator that wrote the post, such as `orch-blog-create-announcement`, and anything I said about platforms when I started it. If the orchestrator name is missing, ask which kind of post it is.

## 1. Read the platform list

Read `HARNESS/platforms.json` every time, since I change it there. Find the entry for the orchestrator:

- **`platforms`:** the post always goes to these.
- **`onRequest`:** the post goes to these only if I asked for them by name when I started the orchestrator, such as "also on Instagram". Never add them on your own.

If I named a platform that is in neither list, ask whether to add it for this post.

If the orchestrator has no entry, tell me, and ask which platforms to use this time.

## 2. Ask for a photo

Skip this if the orchestrator already has the media, such as carousel slide images.

Ask me once: "Do you have a photo to go with it? Give me its path, or say no."

- A photo is optional on most platforms.
- If the platforms include Instagram and I have no photo, tell me that Instagram needs one, and ask for a photo or whether to drop Instagram.

## 3. Return

Return the platforms, and the photo's path, "no photo" or "media given". Don't post anything: the orchestrator passes them to `/devrel:orch-social-create-post`.
