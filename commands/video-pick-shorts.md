---
description: Suggest which shorts or reels to make from the video in the topic folder I'm in, with their times, lengths and the command to make them
argument-hint: "[how many] [notes], optional"
disable-model-invocation: true
---

You read my finished video and suggest the shorts worth making from it. You only suggest: don't cut, render or save anything.

Input: $ARGUMENTS. Everything is optional: how many I want, and notes, such as "for beginners" or "nothing about setup". Without a number, suggest as many as are strong on their own.

## Read the video

Never ask for the topic: it's the folder the session started in. Get every path from `video_project.py paths .`, in `${CLAUDE_PLUGIN_ROOT}/skills/video-edit/scripts/`, run from that folder. If the script says it isn't a topic folder, tell me and stop.

Read the whole text of the finished YouTube video with its times, from `youtube.captions`. If there are none, read `shared.transcript` instead, and tell me the times are from the raw recording, so some parts may be retakes. If there is neither, tell me to run `/devrel:orch-video-create` first, and stop.

Also read, if they exist:

- **`shared.metadata`:** the kind of video, its audience and its main tools.
- **The captions of every short in `shorts.items`:** never suggest one I've already made.

## Choose

A good short:

- **Makes one point,** and makes sense to someone who hasn't seen the video. Nothing in it leans on "as I said" or on something shown earlier, unless that part can be added.
- **Opens with a hook,** a result, a surprise, a question or a common mistake, in its first sentence or two.
- **Pays off:** it ends on an answer or a result, not halfway.
- **Fits the limit,** `shorts.maxSeconds`. Work out the length from the times of the sentences you would keep, not of the whole section, divided by `shorts.speed`. Both are in `${CLAUDE_PLUGIN_ROOT}/threshold.json`. It can join parts from different places, such as a before and an after.
- **Shows something worth watching.** For a part that depends on the screen, look at frames from the video to check it's readable when cropped to vertical.

Leave out setup steps, sign-ups and installs, which only help someone following the full video, and any part where a password, key or other private thing is on screen. Don't suggest two shorts that make the same point. Never fill the list with weak ones: if I asked for more than there are, give fewer and say why.

## Report

Keep it short. Start with how many you'd make. Then a numbered list, strongest first, with for each one:

- **Its topic,** in a few words
- **The times** of its parts in the video, and the length you expect, in seconds
- **The hook,** the words I say that it would open with
- **Why it works,** in one line, and what has to be trimmed, if it's over the limit

List the weaker ones apart, as "Maybe", and say in one line what you left out and why.

End with the commands that make the strong ones. Each run makes one short, so give one command per short, each on a single line in its own code block: `/devrel:orch-video-create short --from youtube`, followed by its topic as the note, or `--from raw` if there is no YouTube video.
