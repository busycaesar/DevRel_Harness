---
description: Make the thumbnail for one video in the topic folder I'm in, with my photo and background from the topic's first thumbnail
argument-hint: "[youtube|short N] [title] [new photo] [new background|image path] [notes], optional"
disable-model-invocation: true
---

You make the thumbnail for one video of the topic folder this session started in. Do no work yourself: follow the steps below in order, and pass results between them. Follow each skill's instructions.

Every thumbnail of a topic shows the same photo of me and the same background. I pick the photo once, the first time, and only the title changes from video to video.

Input: $ARGUMENTS. Everything is optional:

- **The video:** `youtube`, the default, for a landscape thumbnail, or `short N` for a vertical one.
- **The title,** the exact words on the thumbnail.
- **`new photo`:** let me pick another still, in place of the saved one.
- **`new background`,** or the path of an image: replace the saved background.
- **Notes,** such as "smiling" or "no headphones". They only matter when there's a still to pick.

Never ask for the topic: it's the folder the session started in. Get every path from `video_project.py paths .`, in `${CLAUDE_PLUGIN_ROOT}/skills/video-edit/scripts/`, run from that folder. The `.` means that folder, so pass it wherever a step asks for a TOPIC. If the script says it isn't a topic folder, the short doesn't exist, or there is no YouTube video and no raw clip, tell me and stop. Work in a fresh temporary folder.

**When `/devrel:orch-video-create` runs this,** ask me nothing but the still in step 1, and only when there's none saved. Pick the title yourself, and save without my approval. I ask for changes if I want any.

## 1. My photo: `video-pick-frame`

If `shared.thumbnailStill` and `shared.thumbnailCutout` exist, and I didn't ask for a new photo, use them and go to step 2. Don't look for stills. If only the cutout is missing, have step 4 make it again from the saved still.

Otherwise, ask it for as many stills as `thumbnail.stillChoices` in `${CLAUDE_PLUGIN_ROOT}/threshold.json`, from different moments, with visibly different expressions or poses, and pass on my notes. Read the number each time, since I change it there. If there aren't enough good ones, offer fewer and tell me why. Never fill the set with a weak still.

Show me the stills, numbered, each with its timestamp, its file path and anything it misses, such as eyes slightly off the lens. Ask me to pick one, and wait for my answer. If I want other stills, search again with my feedback, and don't show me the same moments again.

Copy the one I pick to `shared.thumbnailStill` right away, so I never have to pick it twice.

## 2. The background

If `shared.thumbnailBackground` exists, and I didn't ask for a new one or give an image, use it and go to step 3.

Otherwise, use the image I gave, or choose a frame yourself. Every later thumbnail of the topic reuses it, so it must show **the core subject of the whole topic,** not of one short or one step:

- Work out the core subject from the whole YouTube video, or from the raw recording if there's none, even when this thumbnail is for a short.
- Choose a full-screen frame that says it at a glance, still recognizable when blurred and dimmed, such as the product's main page, the finished result or the main diagram. Never a menu, a login, an install log or a plain wall of text.
- It must still work behind a title, cropped both wide and tall.
- Never one with a password, a key, a message or personal details on it, even though it gets blurred.

Save it to `shared.thumbnailBackground` as a clean, sharp picture: without browser edges and the webcam overlay, and not blurred or dimmed, since that depends on the shape of each thumbnail. Tell me which moment it's from.

## 3. The title

Use the title I gave. Otherwise, write one for **this video**, so a short's title is about that short. Read its part of `shared.metadata`, if there is one, and its captions. It's one to three words that fit the kind of video and its main tools: a short version of the video's title, never the whole title. Don't repeat the title of another thumbnail of the topic.

- **Run by `/devrel:orch-video-create`:** pick the best one yourself. Go on without the metadata if there's none.
- **On its own:** if this video has no metadata yet, offer to run `/devrel:video-create-metadata` first, and go on without it if I say no. For yes, follow `${CLAUDE_PLUGIN_ROOT}/commands/video-create-metadata.md`. Then suggest 2-3 titles, and wait for my pick.

## 4. The thumbnail: `video-create-thumbnail`

Give it the video, the title, the still, the cutout if there is one, and the background. If it makes a new cutout, save that to `shared.thumbnailCutout`.

On its own, show me the thumbnail and ask me to approve it. If I want changes, run this step again with only those.

## 5. Save and report

Have `video-create-thumbnail` save it in the video's release. If there's already a thumbnail, ask me before replacing it. When `/devrel:orch-video-create` runs this, don't ask: move the old one to a `previous/<date and time>` folder inside the release first, the same one as the old video if it made one.

Show me the thumbnail, and give me its path and its title. The first time, also say that the photo and the background are saved for the topic's next videos, and that `new photo` or `new background` changes them.
