---
description: "Step of /devrel:orch-video-create: reviews an edit plan before it's rendered, for leftover retakes, broken flow, lost content and on-screen navigation that was cut"
argument-hint: "[youtube|short N] [script link] [notes], optional"
disable-model-invocation: true
---

Review an edit plan: did we choose the right parts? Find the problems and say how to fix each one. Don't change the edit file, and don't render anything.

Input: $ARGUMENTS, or what the orchestrator passes: the edit file, the video its times refer to, the table, the folder of the plan (`render.py --plan`), and the script, if I gave one. Everything is optional.

The scripts are in `${CLAUDE_PLUGIN_ROOT}/skills/video-edit/scripts/`. Call that folder `SCRIPTS`. Work in a fresh temporary folder, `TMP`.

## When I run this on its own

Review the saved edit of the release I name: `youtube`, the default, or `short N`. Never ask for the topic: it's the folder the session started in. Get every path from `python3 SCRIPTS/video_project.py paths .`, run from that folder. If the script says it isn't a topic folder, or the release has no edit file, tell me and stop.

The video is the one in the edit file's `made_from`: the raw clips, as printed by `video_project.py join-raw .`, or the YouTube video for a short cut from it. The table is `shared.table`, or, for a short cut from the YouTube video, the one `video-create-table` converts to that video's time. Then make the plan:

```bash
python3 SCRIPTS/render.py EDIT --video VIDEO --out TMP/plan --plan
```

## 1. Measure the plan

```bash
python3 SCRIPTS/check_plan.py EDIT PLAN/manifest.json --video VIDEO --table TABLE_JSON --out TMP/review
```

It only looks at the parts that were cut, but a long recording still takes several minutes, so run it in the background. If it's stopped, run it again with the same folder: it goes on from where it was. It writes:

- **`planned.md`:** only what the viewer will hear, with the time in the finished video.
- **`facts.md`:** sentences that share wording, the words that were cut, the cuts where the screen changed, and the silent parts that stay.
- **`cuts/NNN.jpg`:** for each cut where the screen changed a lot, frames from just before, during and just after it.

The facts say where to look. They don't say what is wrong.

## 2. Read it as a viewer

Give `planned.md` to a fresh subagent, and nothing else: no edit file, no facts, no reasons. Whoever made the cuts reads past their mistakes. Ask it to read the text as someone watching the video for the first time, and to list, with the time and the exact words:

- **Retakes:** something said twice, a sentence started over, or a sentence that stops halfway
- **Edit cues:** a remark to the editor, such as "cut that"
- **Flow:** a "this", "it" or "as I showed you" that refers to something the viewer hasn't met, a step that's missing, or a jump to another topic with no lead-in

Words misheard by the transcriber aren't problems. If you can't start a subagent, read `planned.md` yourself before you open any other file, and say so in the report.

## 3. Check the words and playback audio

Follow `${CLAUDE_PLUGIN_ROOT}/skills/video-edit/references/repeat-review.md`. For every plan, including a YouTube video, use a fresh `PLAN_REVIEW` folder. Use the same Python environment for both commands.

```bash
python3 SCRIPTS/review_repeats.py scan plan --video VIDEO --edit EDIT --manifest PLAN/manifest.json --out PLAN_REVIEW
python3 SCRIPTS/review_repeats.py probe plan --video VIDEO --edit EDIT --manifest PLAN/manifest.json --out PLAN_REVIEW
```

Read every item in `cut_conflicts` in the manifest. Report the source time, word index and reason to step 2. Check every repeat and record its decision before checking clearance. The renderer verifies this exact review on the next render.

Compare what it found with `facts.md`, and drop anything the table or the recording explains, such as "this" pointing at something on screen. Then check:

- **Retakes it missed:** read every pair of sentences that share wording. A phrase used twice for different points is fine.
- **Lost content:** for each row that was cut, find where the viewer still hears its point. Report it when the point, an example or a warning is nowhere else. Skip this for a short, since I picked its rows.
- **Script order:** with a script, and only for YouTube, compare the order of the sections with the script's, by meaning.

## 4. Check the screen

Nobody speaks while I click, scroll or type, so the editor can cut it as a pause. Then the screen jumps, and the viewer never sees how I got there. Open the picture of every silent cut in "Cuts where the screen changed", then of every cut with words where the viewer may miss a step. For the cuts with only small movement, take frames when the words around them are about typing or changing something.

Decide what each one is:

| What was cut | What to do |
|---|---|
| **Navigation the viewer needs:** I open a menu, a page, a file or a setting, run something, or type something they have to copy or that is talked about later | Keep it |
| **Scrolling far or switching** to another page, tab or file, so nothing from before the cut is still on screen, and my next words don't say where we are | Keep it |
| **Scrolling a little** on the same page, to the thing I name next | Leave it cut |
| **A wait,** such as an install, a download or a training run | Leave it cut, if the viewer still sees it start and sees the result. The most that may stay is `youtube.maxWaitSeconds` in `${CLAUDE_PLUGIN_ROOT}/threshold.json` |
| **Nothing useful:** only my camera is on screen, the cursor wanders, I look for something, go to the wrong place and come back, or repeat what was already shown | Leave it cut |
| **Not sure** | Keep it, and list it under "Kept, for you to decide" |

- **Joins:** where the plan moves parts, check that the screen after each join makes sense, such as no output showing before its cell is run.
- **Private things:** never suggest keeping a part that shows a password, a key, a message or personal details. Look for them in the parts that already stay too: in the pictures, and in the table's frames of the rows around words such as key, token, password, login and account. Report each one first in the list, with when it's on screen, even if I say in the video that I'll delete it. Never write the secret itself.
- **Waits left in:** in "Silent parts that stay", look at each one longer than `youtube.maxWaitSeconds`, and report the ones that are only a wait.

To keep a part, give a `keep` range in seconds, in the recording's time, from just before the movement starts until the screen has settled. Leave out idle time at either end. **A `keep` range brings the sound back too,** so it must never touch a word that was cut: for a cut with words, keep only its silent part.

## Check clearance

```bash
python3 SCRIPTS/review_repeats.py require plan --video VIDEO --edit EDIT --manifest PLAN/manifest.json --out PLAN_REVIEW
```

Return PLAN_REVIEW to the caller. Report blocked removals, proposed cuts and unresolved repeats even if other checks passed.

## Report

Lead with the number of problems, or say ready to render only after all checks pass. Include counts of flags, keeps, proposed cuts and unresolved findings. Then only tables, with a few words per cell, and no empty ones. Give times in the finished video, and the recording's time where a fix needs it.

- **Fix:** Time | Problem | Row or recording time | Suggested fix. Most serious first. Mark the ones that change what I say, since those need my approval.
- **Navigation to keep:** Time | What I do on screen | `keep` range | Seconds added
- **Kept, for you to decide:** Time | What's on screen | `keep` range | Why you weren't sure
- **Not checked:** anything you couldn't check, and why

Say how many cuts you looked at, and how much longer the video gets with every `keep` range.
