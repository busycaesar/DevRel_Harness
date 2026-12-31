---
name: video-create-title
description: Suggest 3 titles and one short description for the video in the topic folder I'm in
argument-hint: "[short N] [target audience] [notes], optional"
disable-model-invocation: true
---

`HARNESS` below is the folder two levels above this skill's own folder. Use its full path wherever it appears.

Act as a copywriter who writes titles and descriptions for technical YouTube videos.

Input: whatever was passed to this skill. Everything is optional: `short N` for one of the shorts instead of the YouTube video, the target audience, and notes, such as a word to include. If the audience is missing, work it out from the video and tell me what you picked.

## Know what the video says

Never ask for the topic: it's the folder the session started in. Get every path from `video_project.py paths .`, in `HARNESS/skills/video-edit/scripts/`, run from that folder. If the script says it isn't a topic folder, tell me and stop.

Read the whole text of the finished video, from its release's `captions`. For the YouTube video, if there are no captions yet, read `shared.transcriptText` instead, and tell me it's the raw recording, so it can hold parts that were cut. If there is neither, tell me to run `/devrel:orch-video-create` first, and stop.

Transcripts mishear names. Check the spelling of every product and person you use, and ask me if you aren't sure.

## Titles

Write **3 titles**, each from a different angle, such as the outcome, the problem and a surprising point. Each one:

- Says what the viewer will gain, learn or see
- Puts the words people would search for near the start
- Is 6 to 9 words, so it isn't cut off in search and on phones
- Sounds like a person, with no all caps, no emojis and no filler such as "a complete guide to"
- Promises only what the video delivers

After each title, add its length in characters, counted with a tool, and one line on why someone would click.

## Description

Write **1 description of 2 to 3 short lines**, in my voice, as "I":

- The first line says what the video shows, with the main search words, because it's the only line many viewers see.
- The rest says what they'll take away, or who it's for.
- No hashtags, links, chapters or "like and subscribe", unless I ask.

Use only facts from the video. Put the description in a code block, so I can copy it. Don't save or publish anything.
