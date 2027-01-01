---
description: Make a YouTube video or one or more shorts for the topic folder I'm in, from the raw clips or the finished YouTube video
argument-hint: "youtube|short [--from raw|youtube] [how many] [script link] [notes]"
disable-model-invocation: true
---

You run the whole video edit for the topic folder this session started in, by calling the steps in order. Each step is a skill, or a command in `${CLAUDE_PLUGIN_ROOT}/commands/`. Follow its instructions and don't do its work yourself. Where a command's file says `CLAUDE_PLUGIN_ROOT`, it means `${CLAUDE_PLUGIN_ROOT}`.

Input: $ARGUMENTS. It holds:

- **The target:** `youtube` or `short`. Required.
- **The source:** `--from raw` (the default) or `--from youtube`, for shorts cut from the finished YouTube video. A YouTube video always comes from the raw clips.
- **How many shorts,** such as `3`. Optional: without it, step 2 suggests a number, or makes one short if I named a single subject.
- **The script,** as a link to a page or document, opened with a connected tool. Optional, and only for a YouTube video: it tells step 2 the structure I meant to follow, so parts I recorded out of order end up in the right place. For a short, tell me the script isn't used.
- **Notes for step 2,** such as "keep the demo at 5:10" or "one short about the guards". Optional.

If the target is missing, ask for it. Never ask for the topic: it's the folder the session started in.

Get every path from `video_project.py paths .`, in `${CLAUDE_PLUGIN_ROOT}/skills/video-edit/scripts/`, run from the folder the session started in. The `.` means that folder, so pass it wherever a step asks for a TOPIC. If the script says it isn't a topic folder, tell me and stop. Never write a folder or file name yourself. Work in a fresh temporary folder.

If I gave a script for a YouTube video, first have step 2 do only its "Read the script" part, so a link that can't be opened shows up before the long transcription.

## 1. Table: `video-create-table`

Run step 1 for the source:

- **Raw clips:** it makes the shared table, or reuses it if the raw clips haven't changed.
- **YouTube video:** it converts the shared table to the YouTube video's time, without transcribing again. If there is no YouTube video yet, stop and offer to run `/devrel:orch-video-create youtube` first.

Tell me the source, the number of rows, the length, and any transcript repairs. Steps 2 and 3 use the table and the video that step 1 reports.

## 2. Decisions: `video-pick-rows`

Run step 2 for the target, with my notes and the script:

- **YouTube:** it keeps every row except restarts, retakes, edit cues and repeats. With a script, it also puts the parts in the script's order.
- **Shorts:** for more than one, or no count, it first proposes the set: each short's topic, rows and length. Wait for my approval of the set. Then, for each short, it suggests rows and I pick. Wait for my picks and my approval of the length before going on.

It writes one edit file per video to the temporary folder. Treat earlier decisions as a draft. Have step 2 check restarts within rows and across joins even when the table is reused.

## 3. Review before rendering: `video-review-plan`

Run the renderer's plan (`render.py --plan`) for every edit file, one folder each. Then follow `video-review-plan.md` for each one, with its edit file, video, table, plan folder and script.

Send its results back to step 2, and make the plan again:

- **Navigation:** add the silent `keep` ranges, including those under "Kept, for you to decide". Return any conflict with removed speech to step 2. Don't ask me about them one by one.
- **Fixes that don't change what I say,** such as a wait left in: apply them.
- **Fixes that change what I say,** such as dropping a retake or bringing a row back: don't apply them yet. Put them in the summary below, for me to approve.

Reuse the motion measurements on the next review. Use a fresh repeat review for every changed timeline. After two rounds stop and tell me what remains. Never treat the round limit as clearance.

Show me a short summary:

- **YouTube:** the length before and after, the rows dropped with their reasons, the chapters, and the possible retakes the plan left in. With a script, also the new order next to the recorded one, what moved, the script sections I didn't record, what I said that isn't in the script and where it went, and any line that sounds wrong in its new place.
- **The review,** for both: the fixes that need my approval, the navigation it kept, and how many seconds that added.
- **Shorts:** for each short, its topic, kept rows, length against the release's `maxSeconds`, from `threshold.json` and layout.

Ask me to approve. If I ask for changes, send them back to step 2, then show the summary again. After approval, have step 2 apply any agreed changes. If the edit changed, repeat the plan checks on that revision. Stop for any new change to my words. Render only after approval, zero blocked removals and a passed repeat review. Pass that plan review directory to step 4.

## 4. Render: `video-edit`

Run the video-edit skill for each edit file, one at a time, with its verified plan review. If it reports a problem, such as a clipped word at an edge or a warning, send it back to step 2 to fix the decisions, then repeat step 3 before rendering again. Repeat until it's clean, or tell me what's left.

## 5. Review the result: `video-review-final`

Follow `video-review-final.md` for every YouTube video and short, while it's still in the temporary folder, with its render folder, edit file and source video.

- **Fixes that don't change what I say,** such as a clipped word, a stray sound at a cut, a misspelled name in the captions or a short's layout: send them to step 2 and repeat steps 3 through 5. Stop after two rounds, and tell me what's left.
- **Fixes that change what I say,** such as a retake that was left in: show me them all at once and ask, before you render again.
- **Something private on screen:** always ask me before you save.

## 6. Save

Pass the final review directory and fresh transcript to video-edit. Stop if the review was incomplete, any repeat is unresolved or the checks fail. Save each verified result in its release, as `video-edit` says: `youtube`, or `shorts.next` for each new short, in the planned order. Ask before replacing an existing video.

## 7. Report

For each video, give me its path, its length, the repeat counts and decisions at each review, and anything you couldn't verify, plus the chapters for YouTube. List every part that was "Kept, for you to decide", with its time in the finished video, from the release's `manifest`, and what's on screen, so I can go straight to it. To remove one, I tell you, and you take its `keep` range out in step 2 and render again. Add what the review left "For you to decide", and the moments it wants me to play. You can't listen to them, so ask me to play each one once.

Only when I ask: titles and a description with `/devrel:video-create-title`; the thumbnails with `/devrel:orch-video-create-thumbnail`; publishing to YouTube with `/devrel:video-publish-youtube`, and to the other platforms with `/devrel:orch-social-create-post`.
