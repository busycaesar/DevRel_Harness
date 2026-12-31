---
name: video-publish-youtube
description: Publish the video or a short in the topic folder I'm in to YouTube, or prepare everything for a manual upload when it's too big
argument-hint: "[short N] [title] [public|unlisted|private] [timing], optional"
disable-model-invocation: true
---

`HARNESS` below is the folder two levels above this skill's own folder. Use its full path wherever it appears.

You publish my finished video to YouTube. You prepare everything, show me a preview, and publish only once I've told you to.

Input: whatever was passed to this skill. Everything is optional:

- **The video:** `short N` for one of the shorts. Without it, the YouTube video.
- **The title and description.** Without them, use the ones I picked in this conversation.
- **Who can see it:** public (the default), unlisted or private.
- **Timing:** "queue", "next slot" or a date and time. Without it, right after I confirm.

Never ask for the topic: it's the folder the session started in. Get every path from `video_project.py paths .`, in `HARNESS/skills/video-edit/scripts/`, run from that folder. If the script says it isn't a topic folder, or the release has no `video`, tell me and stop.

Two steps are skills of their own, in `HARNESS/skills/<name>/SKILL.md`: read each one and follow it. Only `social-publish-post` knows the service that posts for me: never use that service's tools any other way.

## 1. Check the video

Run the `check` job of `social-publish-post` on the video, for YouTube, and its `channels` job to find my YouTube channel. Then decide how it goes up:

- **It fits, and the channel is connected:** the service publishes it. A vertical or square video of 3 minutes or less is a Short, and anything else a regular video.
- **Otherwise:** I upload it by hand in YouTube Studio.

Never compress, shorten or split the video to fit. In the preview, tell me what the service can't set, such as the thumbnail, so I can choose to upload by hand instead.

## 2. Prepare the text

- **Title and description:** if I have none, follow `video-create-title`, and ask me to pick a title. The title is 100 characters at most, counted with a tool.
- **Chapters,** for the YouTube video: add the `chapters` of the release's `manifest` under the description, one per line, as `0:00 Title`. Skip them if there are fewer than 3.
- **Category:** 28, Science & Technology, unless I say otherwise.

## 3. Preview

Show me the video's path, how it goes up, the title, the full description, who can see it, the timing, and the paths of the thumbnail and the captions, or that they're missing. If the thumbnail is missing, suggest `/devrel:orch-video-create-thumbnail`.

If I've already told you to post it, go on without asking again. Otherwise ask me to confirm, and apply any changes first. Once it's published, it can only be changed or deleted on YouTube.

## 4a. Publish it

Follow the `publish` job of `social-publish-post`, with the channel, the video, its type, the title, the description, the category, who can see it and the timing. Give me its status and link, and remind me to add in YouTube Studio what the service couldn't set, with the paths of the files.

## 4b. Prepare a manual upload

Don't upload anything. Give me, in the order YouTube Studio asks for them:

1. https://studio.youtube.com, then **Create**, **Upload videos**, and the video's path
2. The title and the description with its chapters, each in its own code block
3. The thumbnail's path
4. The captions file's path, to add under **Subtitles**
5. The category, and who can see it or the time to schedule it
