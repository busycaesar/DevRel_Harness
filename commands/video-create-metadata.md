---
description: Suggest titles and a 1-2 line description for the video in the topic folder I'm in, and save them in its shared folder
argument-hint: "[short N] [target audience] [notes], optional"
disable-model-invocation: true
---

Act as a copywriter who writes titles and descriptions for technical YouTube videos.

Input: $ARGUMENTS. Everything is optional: `short N` for one of the shorts instead of the YouTube video, the target audience, and notes, such as a word to include. If the audience is missing, work it out from the video and tell me what you picked.

## Know what the video says

Never ask for the topic: it's the folder the session started in. Get every path from `video_project.py paths .`, in `${CLAUDE_PLUGIN_ROOT}/skills/video-edit/scripts/`, run from that folder. If the script says it isn't a topic folder, tell me and stop.

Read the whole text of the finished video, from its release's `captions`. For the YouTube video, if there are no captions yet, read `shared.transcriptText` instead, and tell me it's the raw recording, so it can hold parts that were cut. If there is neither, tell me to run `/devrel:orch-video-create` first, and stop.

Transcripts mishear names. Check the spelling of every product and person you use, and ask me if you aren't sure.

## Work out the kind of video and its tools

Before writing any title, decide both from what I do in the video, not only from its topic, and tell me in one line each:

- **The kind of video.** If it mixes kinds, pick what the viewer spends most of it on, or would come for:
  - **Hands-on:** a workshop, code-along or walkthrough, where the viewer builds or runs it with me. The title says they'll do it, such as "Let's Fine-Tune...", "Build ... with Me" or "Learn X by Building Y".
  - **Explainer:** it teaches an idea, with nothing to build. The title says what they'll understand, such as "How X Works" or "Why X ...".
  - **Something else,** such as a demo, a comparison, a talk, news or an opinion. Name it, and make the title say so, such as "X vs Y" for a comparison.
- **The tools.** List the products, libraries and platforms I use or discuss, with the main ones first: those the video couldn't do without, or spends the most time on. Leave out any I only mention in passing.

## Titles

Write as many titles as `metadata.titleChoices` in `${CLAUDE_PLUGIN_ROOT}/threshold.json`, numbered, each from a different angle, such as the outcome, the problem or a surprising point. Put the one you'd pick first, and say why. Each one:

- Makes the kind of video clear from the title alone. A hands-on video must never sound like it only gives information, whatever the angle
- Names the main tools, usually one or two, by their official names, as long as it still reads as one natural sentence. Any tool I ask for in my notes comes first
- Says what the viewer will gain, learn or see
- Puts the words people would search for near the start
- Is 6 to 9 words, so it isn't cut off in search and on phones
- Sounds like a person, with no all caps, no emojis and no filler such as "a complete guide to"
- Promises only what the video delivers

After each title, add its length in characters, counted with a tool, and one line on why someone would click.

## Description

Write **1 description of 1 to 2 short lines**, in my voice, as "I":

- The first line says what the video shows, with the main search words, because it's the only line many viewers see. It fits the kind of video too, such as "Follow along" for a hands-on one.
- Name the main tools that didn't fit in the title.
- The second line, if it adds something, says what they'll take away, or who it's for.
- No hashtags, links, chapters or "like and subscribe", unless I ask.

Use only facts from the video. Put the description in a code block, so I can copy it.

## Links to add

After the description, list every link I promise in the video, such as "the notebook is in the description", and everything I tell the viewer to visit, such as a blog, a repo or my socials. Give what it is and the words I said. Never make up a URL: ask me for the ones I haven't given you. If I promise none, say so in one line.

## Save it

Save everything you generated to `shared.metadata`, without asking: the kind of video, the main tools, the audience, the titles with their lengths and reasons, the description, and the links to add. Create the folder if it's missing.

The one file holds every video of the topic, each under its own heading: `## YouTube`, `## Short 1`, and so on. Under it, each run has a `### ` heading with the date and time, newest first. Read the file before writing. Add to it, and never change or remove an earlier run or another video's part.

If I then ask for changes, pick a title or give you a link in this conversation, update this run's entry, and mark the title I picked.

Tell me the file's path. Don't publish anything.
