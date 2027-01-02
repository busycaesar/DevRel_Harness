---
name: video-create-thumbnail
description: Create or revise a finished YouTube thumbnail or Shorts cover from a user-supplied portrait still, in my brand's cover style.
---

Design the thumbnail with the `brand-create-cover` skill: read `../brand-create-cover/SKILL.md`, resolved from this skill's folder, and follow it. It owns the look. This skill only adds what a video needs.

## What to give it

- **The size:** 1920 × 1080 for the YouTube thumbnail, the default, and 1080 × 1920 for a Short.
- **The portrait:** the exact still the user passes in. A source video and an exact timestamp chosen by the user also identify one. Without one, use the topic's saved still and cutout, `shared.thumbnailStill` and `shared.thumbnailCutout`. If there are none, ask for a still. Never use the brand's saved portrait or its placeholder here, and use `video-pick-frame` only when the user asks for frame selection. For a revision, reuse the approved still.
- **The title:** exactly as supplied. When asked for title options, suggest 2-3 of one or two specific words, from what the video covers, and wait for the choice before designing.
- **The topic image:** the background the user gave, or else the topic's saved one, `shared.thumbnailBackground`. If there is none, use a frame or screenshot that shows the core subject of the whole topic. Blur and dim it only in the thumbnail, never in the saved file.

## Topic folders

When the person names a topic, or the session is in a topic folder, get its paths with `python3 ../video-edit/scripts/video_project.py paths TOPIC`, with that path resolved from this skill's folder. For the topic folder the session is in, run it from there with `.` as TOPIC. Never write a folder or file name yourself: every path comes from that JSON, which follows `video-structure.json`. If the name matches several topics or none, list the topics (`topics`) and ask.

Save the thumbnail in the release of the video it's for, as its `thumbnail` if one exists, otherwise as `thumbnailNew`: `youtube`, or the short's own entry in `shorts.items`. Each video has its own thumbnail, with its own title. Never copy one to another video, and never create a short's folder for it. Ask before replacing an existing thumbnail, unless the caller says how.

All thumbnails of a topic share the same person and background. When `shared.thumbnailStill`, `shared.thumbnailCutout` or `shared.thumbnailBackground` is missing, save the one you used there, and create the folder if needed. Replace a saved one only when the user asks for a new photo or background. Keep drafts in a fresh temporary folder.
