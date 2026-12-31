---
name: video-pick-frame
description: Select and export real stills of the speaker from a video for a thumbnail. Favor direct camera eye contact, naturally open eyes, hand gestures, and an engaged expression. Use for frame selection. Finished thumbnail design is handled by video-create-thumbnail using the supplied still.
---

# Pick a thumbnail frame

Use the requested cut or recording. If both the edit and its source are available, scan the edit first. Use the original for the same moment when it offers better quality, or search its unused footage for a better still if the request allows it. Give the timestamp for the file actually used and identify that file.

## Topic folders

When the person names a topic, or the session is in a topic folder, get its paths with `python3 ../video-edit/scripts/video_project.py paths TOPIC`, with that path resolved from this skill's folder. For the topic folder the session is in, run it from there with `.` as TOPIC. Never write a folder or file name yourself: every path comes from that JSON, which follows `video-structure.json`. If the name matches several topics or none, list the topics (`topics`) and ask.

Scan the YouTube video (`youtube.video`) first, and use the raw clips (`raw.files`) for the same moment at better quality or for unused footage. The shared table's frames (`shared.frames`) are a quick first look. Save contact sheets and candidate stills in a fresh temporary folder. The chosen still is an input for `video-create-thumbnail`, not the thumbnail itself, so don't save it as a release's thumbnail.


## Choose the expression

The person's own notes, such as "smiling" or "mouth closed", override the preferences below.

- **Where to look:** full-camera sections. Look at lively moments: greetings, explanations with the hands, emphasis, jokes, and the sign-off. The shared table's frames show one moment per sentence, so scan all the full-camera ones first. Then sample several frames around each promising moment, because gestures last only a fraction of a second.
- **Must have:** both eyes naturally open, direct lens contact, and a sharp face. Compare full-size crops of both eyes and the mouth. Check pupil direction and nearby frames for a blink in progress. A forward-facing head can still be looking at a monitor.
- **Prefer:** visible hand gestures, an engaged or expressive face, and a visible logo or print on the clothes. Talking is fine unless the mouth shape is awkward.
- **Reject:** blank stares, half-closed lids, motion blur on the face, and hands that are badly blurred or awkwardly cut off by the frame.
- **Variety:** each still needs a visibly different pose or expression, not only a different timestamp. Put the finalists side by side: if two look alike, keep the better one and search for another.
- When the user rejects a frame, search different moments using that feedback. If no frame satisfies the requested combination, say which criterion each offered frame misses, and say so plainly when the whole set is weak. Describe near-lens gaze accurately.
- Inspect the finalists at thumbnail size with their original framing. Return one strong choice by default. When asked for more, return up to the requested number of distinct moments with separate timestamps and PNGs, and fewer rather than a weak one.

## Export the still

Export a PNG directly from the source at its native aspect ratio and dimensions. Keep the original field of view and facial features. When the user requests higher resolution than the recording provides, also export a proportionally upscaled PNG and label it as an upscale. Keep the native PNG available. Use conventional resampling and preserve the eyes, mouth, and expression.

```sh
ffmpeg -v error -ss "$timestamp" -i "$video" -map 0:v:0 -frames:v 1 -update 1 "$thumbnail_png"
```

Open the exported still and verify the timing, expression, sharpness, framing, and dimensions. Show the selected stills and provide the file links. Keep working contact sheets in the working directory. Hand off the exact still the user chooses for any subsequent thumbnail design.
