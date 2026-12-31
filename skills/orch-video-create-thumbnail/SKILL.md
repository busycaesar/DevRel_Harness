---
name: orch-video-create-thumbnail
description: Make the YouTube and vertical thumbnails for the topic folder I'm in, from a still of me that I pick out of several
argument-hint: "[title] [background image] [youtube|short, for only one version] [notes], optional"
disable-model-invocation: true
---

`HARNESS` below is the folder two levels above this skill's own folder. Use its full path wherever it appears.

You make the thumbnails for the video in the topic folder this session started in. Do no work yourself: call the two skills below in order, pass results between them, and ask me for my choices. Follow each skill's instructions.

Input: whatever was passed to this skill. Everything is optional:

- **The title,** the exact words on the thumbnail. Without it, step 2 suggests some.
- **The background image,** as a path. Without it, step 3 takes a frame from the video.
- **The version:** `youtube` or `short` for only that one. Without it, make both: landscape for YouTube and vertical for shorts.
- **Notes,** such as "smiling" or "no headphones".

Never ask for the topic: it's the folder the session started in. Get every path from `video_project.py paths .`, in `HARNESS/skills/video-edit/scripts/`, run from that folder. The `.` means that folder, so pass it wherever a step asks for a TOPIC. If the script says it isn't a topic folder, or there is no YouTube video and no raw clip, tell me and stop. Work in a fresh temporary folder.

## 1. Stills: `video-pick-frame`

Ask it for as many stills as `thumbnail.stillChoices` in `HARNESS/threshold.json`, from different moments, with visibly different expressions or poses, and pass on my notes. Read the number each time, since I change it there. If there aren't enough good ones, offer fewer and tell me why. Never fill the set with a weak still.

## 2. My choice

If I gave no title, have `video-create-thumbnail` suggest 2-3 titles, without designing anything yet.

Show me the stills, numbered, each with its timestamp, its file path and anything it misses, such as eyes slightly off the lens. Ask me to pick one, and a title if I gave none. Wait for my answer. If I want other stills, run step 1 again with my feedback, and don't show me the same moments again.

## 3. Thumbnails: `video-create-thumbnail`

Give it the exact still I picked, the title, and my background image if I gave one. Make each version from the same portrait, title and background, in the temporary folder.

Show me the versions, and ask me to approve them. If I want changes, run this step again with only those changes. If I want another still, go back to step 2.

## 4. Save and report

Once I approve, have `video-create-thumbnail` save them, asking me before it replaces an existing thumbnail. Then give me the path of every file it saved.
