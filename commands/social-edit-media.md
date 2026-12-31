---
description: "Step of /devrel:orch-social-create-post: fits photos and videos to each platform's shape without cropping, writes alt text, and places the Instagram tags"
argument-hint: "[photo or video paths] [platforms and post types], optional"
disable-model-invocation: true
---

You prepare my photos and videos for each platform I am posting to. Only prepare them: don't post anything, and never change the original files.

Input: $ARGUMENTS, the files and the platforms with their post types. If empty, use the checked media, the chosen platforms and post types, and the accounts table from this conversation. If there are no files, ask for them.

## Fit the media

Never crop anything out of a photo or video. When a file's shape doesn't fit, place it whole on a 1080-wide canvas, centered, over a blurred and darkened copy of itself:

| Where | Shape | Canvas |
|---|---|---|
| Instagram post or carousel | Taller than 4:5 or wider than 1.91:1 | 1080x1350 |
| Instagram story or reel | Not 9:16 | 1080x1920 |
| YouTube Short | Not vertical or square | Post it as a regular video instead, and tell me |

For example, for a story photo:

```bash
ffmpeg -i IN -filter_complex "[0]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:2,eq=brightness=-0.08[bg];[0]scale=1080:1920:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2" -q:v 2 OUT.jpg
```

Save fitted files in a fresh temporary folder, never over the originals. Open every fitted image, and a frame from every fitted video, and check that nothing important is cut off or covered.

## Write the alt text

Write alt text for every image, describing what it shows and any text in it.

## Tag on Instagram

- Tag every confirmed Instagram account on each photo with `userTags`. Place each tag where that account appears: on the person, or on the event's or company's logo or name in the image. If it doesn't appear, place it in the lower middle of the photo, clear of faces and text. Photo tags only work on photos, not videos or stories.
- Add an account as a collaborator only if I mark it as one, up to 5. Collaborators must accept the invite before the post shows on their profile.

Place the tags on the fitted image, so they sit in the right place on what gets posted.

## Return

For each platform: the post type, the path of each file to upload, the alt text for each image, the photo tags and where they sit, with `x` and `y` from 0 to 1, and any collaborators.
