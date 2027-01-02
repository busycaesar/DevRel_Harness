---
description: Make one YouTube video or short for the topic folder I'm in, from the raw clips or the finished YouTube video, with its thumbnail
argument-hint: "youtube|short [--from raw|youtube] [script link] [notes]"
disable-model-invocation: true
---

You make one video, with its thumbnail, for the topic folder this session started in, by calling the steps in order. Each step is a skill, or a command in `${CLAUDE_PLUGIN_ROOT}/commands/`. Follow its instructions and don't do its work yourself. Where a command's file says `CLAUDE_PLUGIN_ROOT`, it means `${CLAUDE_PLUGIN_ROOT}`.

Input: $ARGUMENTS. It holds:

- **The target:** `youtube` or `short`. Required.
- **The source:** `--from raw` (the default) or `--from youtube`, for a short cut from the finished YouTube video. A YouTube video always comes from the raw clips.
- **The script,** as a link to a page or document, opened with a connected tool. Optional, and only for a YouTube video: it tells step 2 the structure I meant to follow, so parts I recorded out of order end up in the right place. For a short, tell me the script isn't used.
- **Notes for step 2,** such as "keep the demo at 5:10" or "make it about the guards". Optional.

One run makes one video. If I ask for several shorts, make only the first one I named, or the strongest, and end the report with the command for each of the others.

If the target is missing, ask for it. Never ask for the topic: it's the folder the session started in.

**Never wait for me after that,** for a YouTube video or a short, apart from my pick of a still in step 8, the first time in a topic. Run every step to the saved video without asking for an approval, a pick or a decision. Where a step says to ask me, to wait, or that something needs my approval, decide with that step's own rules, go on, and put the decision in the report. When you can't tell whether something I said should go, leave it in. If I want a change, I'll ask for it. Stop only when you can't go on, such as a missing recording or a check that still fails after the rounds below, and tell me why.

Get every path from `video_project.py paths .`, in `${CLAUDE_PLUGIN_ROOT}/skills/video-edit/scripts/`, run from the folder the session started in. The `.` means that folder, so pass it wherever a step asks for a TOPIC. If the script says it isn't a topic folder, tell me and stop. Never write a folder or file name yourself. Work in a fresh temporary folder.

If I gave a script for a YouTube video, first have step 2 do only its "Read the script" part, so a link that can't be opened shows up before the long transcription. If it can't be opened, tell me right away and go on in the recorded order.

## 1. Table: `video-create-table`

Run step 1 for the source:

- **Raw clips:** it makes the shared table, or reuses it if the raw clips haven't changed.
- **YouTube video:** it converts the shared table to the YouTube video's time, without transcribing again. If there is no YouTube video yet, stop and offer to run `/devrel:orch-video-create youtube` first.

Tell me the source, the number of rows, the length, and any transcript repairs. Steps 2 and 3 use the table and the video that step 1 reports.

## 2. Decisions: `video-pick-rows`

Run step 2 for the target, with my notes and the script:

- **YouTube:** it keeps every row except restarts, retakes, edit cues and repeats. With a script, it also puts the parts in the script's order.
- **Short:** it makes one short about one subject, and picks its rows itself, within the release's `maxSeconds`. My notes come first: a subject, a row or a line I named is in. Without a subject, it picks the strongest one that no earlier short covers.

It writes the edit file to the temporary folder. Treat earlier decisions as a draft. Have step 2 check restarts within rows and across joins even when the table is reused.

## 3. Review before rendering: `video-review-plan`

Run the renderer's plan (`render.py --plan`) for the edit file. Then follow `video-review-plan.md`, with the edit file, video, table, plan folder and script.

Send its results back to step 2, and make the plan again:

- **Navigation:** add the silent `keep` ranges, including those under "Kept, for you to decide". Return any conflict with removed speech to step 2.
- **Fixes that don't change what I say,** such as a wait left in: apply them.
- **Fixes that change what I say,** such as dropping a retake or bringing a row back: apply the ones that step 2's rules clearly cover and the recording confirms. Leave the rest as it is, and list it in the report.

Reuse the motion measurements on the next review. Use a fresh repeat review for every changed timeline. After two rounds, leave any words still in doubt in the video, record that decision as `${CLAUDE_PLUGIN_ROOT}/skills/video-edit/references/repeat-review.md` says, and list them in the report. Never treat the round limit as clearance.

Post a short summary, then go straight on to step 4:

- **YouTube:** the length before and after, the rows dropped with their reasons, the chapters, and the possible retakes the plan left in. With a script, also the new order next to the recorded one, what moved, the script sections I didn't record, what I said that isn't in the script and where it went, and any line that sounds wrong in its new place.
- **The review,** for both: the fixes that changed what I say, what was left in because it wasn't clear, the navigation it kept, and how many seconds that added.
- **Short:** its topic, kept rows, length against the release's `maxSeconds`, from `threshold.json` and layout.

If I ask for a change at any point, send it back to step 2, and repeat the plan checks on that revision. Render only with zero blocked removals and a passed repeat review. Pass that plan review directory to step 4.

## 4. Render: `video-edit`

Run the video-edit skill for the edit file, with its verified plan review. If it reports a problem, such as a clipped word at an edge or a warning, send it back to step 2 to fix the decisions, then repeat step 3 before rendering again. Repeat until it's clean, or tell me what's left.

## 5. Review the result: `video-review-final`

Follow `video-review-final.md`, for a YouTube video and a short alike, while the video is still in the temporary folder, with its render folder, edit file and source video.

- **Fixes that don't change what I say,** such as a clipped word, a stray sound at a cut, a misspelled name in the captions or a short's layout: send them to step 2 and repeat steps 3 through 5.
- **Fixes that change what I say,** such as a retake that was left in: do the same when two checks agree on it. Otherwise leave it in, and list it in the report.
- **Something private on screen:** save the video, since it stays on my computer, and put this first in the report, with the times and a warning not to publish it yet. Never write the secret itself.

After two rounds, leave what's still in doubt as it is, and list it in the report.

## 6. Save

Pass the final review directory and fresh transcript to video-edit. Stop and tell me if the review was incomplete, any repeat has no decision or the checks fail. Save the verified result in its release, as `video-edit` says: `youtube`, or `shorts.next` for a short. If the release already has a video, don't ask and don't delete it: first move its video, captions, manifest and edit file into a new folder `previous/<date and time>` inside the release, and give me that path in the report.

## 7. Report

Start with anything private on screen. Give me the video's path, its length, the decisions you made for me that changed what I say, with their times, the repeat counts and decisions at each review, and anything you couldn't verify, plus the chapters for YouTube. List every part that was "Kept, for you to decide", with its time in the finished video, from the release's `manifest`, and what's on screen, so I can go straight to it. To remove one, I tell you, and you take its `keep` range out in step 2 and render again. Add what the review left "For you to decide", and the moments it wants me to play. You can't listen to them, so ask me to play each one once. Don't wait for it: go straight on to step 8.

## 8. Thumbnail: `orch-video-create-thumbnail`

Follow `orch-video-create-thumbnail.md` for the video you just saved: `youtube`, or `short` with its number. Tell it that this command runs it, so it picks the title and saves the thumbnail without asking. The first time in a topic, it asks me to pick a still of me. After that, it reuses the saved pictures and asks nothing.

If I don't answer, or it fails, the video stays saved. Say that only the thumbnail is missing, and that `/devrel:orch-video-create-thumbnail` makes it.

Only when I ask: titles and a description with `/devrel:video-create-metadata`; publishing to YouTube with `/devrel:video-publish-youtube`, and to the other platforms with `/devrel:orch-social-create-post`.
