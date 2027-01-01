---
description: "Step of /devrel:orch-video-create: reviews a finished video, by transcribing it again and checking for clipped words, leftover retakes, wrong captions, and sound or picture problems"
argument-hint: "[youtube|short N] [notes], optional"
disable-model-invocation: true
---

Review a finished video: did it come out right? Listen to it and look at it as it is now, and don't trust the plan. Find the problems and say how to fix each one. Don't change the video, the edit file or the captions.

Input: $ARGUMENTS, or what the orchestrator passes: the folder of the render, its edit file, and the video its times refer to. Everything is optional.

The scripts are in `${CLAUDE_PLUGIN_ROOT}/skills/video-edit/scripts/`. Call that folder `SCRIPTS`. Work in a fresh temporary folder, `TMP`.

## When I run this on its own

Review the release I name: `youtube`, the default, or `short N`. Never ask for the topic: it's the folder the session started in. Get every path from `python3 SCRIPTS/video_project.py paths .`, run from that folder. If the script says it isn't a topic folder, or the release has no video, tell me and stop.

The release has the `video`, `edit`, `manifest` and `captions`. Without the edit file or the manifest, do only what the video alone allows: make the transcript, read it (step 2), look at frames, and list the rest under "Not checked".

## 1. Transcribe and measure

Transcribe the finished video in short pieces. A normal transcript, like the recording's, tidies up what I say: "we will pass, we will pass" comes out once. `--pieces` can recover some repeats. It can also miss them. Use the `small` model, since the recording's `small.en` would repeat its own mistakes:

```bash
python3 SCRIPTS/transcribe.py VIDEO --engine local --model small --pieces --terms "NAMES" --out TMP/transcript
```

`NAMES` are the products and people in the video, such as the corrected names in the edit file's `replace`. If `python3` lacks the packages, run it with `uv run --no-project --python 3.12 --with faster-whisper python -I SCRIPTS/transcribe.py ...`. It's always local, so the audio never leaves the machine. It takes a fifth to half of the video's length, so run it in the background. Speech models use a lot of memory, so review one video at a time. Then:

```bash
python3 SCRIPTS/check_video.py VIDEO --edit EDIT --manifest MANIFEST --captions CAPTIONS --transcript TMP/transcript/transcript.json --out TMP/review
```

It writes:

- **`heard.md`:** what the new transcript hears, with the time.
- **`facts.md`:** the problems numbers can prove, things said twice that the first transcript missed, other words that differ from what was meant, the captions that differ, fillers, sentences that share wording, silences and chapters.
- **`frames-N.jpg`:** the start, the end, each chapter, and the moments where I talk about a key, a token or a password. For a short, also both sides of every cut.

The facts say where to look. Apart from "Problems the numbers show", they don't say what is wrong.

## 2. Listen as a viewer

Give `heard.md` to a fresh subagent, and nothing else. Ask it to read the text as someone watching the video for the first time, and to list, with the time and the exact words:

- **Retakes:** something said twice, a sentence started over, or a sentence that stops halfway
- **Edit cues:** a remark to the editor, such as "cut that"
- **Flow:** a jump to another topic, or a "this" or "as I showed you" about something the viewer hasn't met

Words misheard by the transcriber aren't problems. If you can't start a subagent, read `heard.md` yourself before you open `facts.md`, and say so in the report.

## 3. Check what it heard

Follow `${CLAUDE_PLUGIN_ROOT}/skills/video-edit/references/repeat-review.md`. Use a fresh `FINAL_REVIEW` directory and the new transcript from step 1. Scan the **entire actual export** on both YouTube and shorts, including the parts far from cuts.

```bash
python3 SCRIPTS/review_repeats.py scan final --video VIDEO --edit EDIT --manifest MANIFEST --transcript TMP/transcript/transcript.json --out FINAL_REVIEW
python3 SCRIPTS/review_repeats.py probe final --video VIDEO --edit EDIT --manifest MANIFEST --transcript TMP/transcript/transcript.json --out FINAL_REVIEW
```

Record each verdict independently of the plan. Include findings from the fresh reader and the checks below.

- **Said twice:** both transcripts can miss a restart. Listen to each one again with `SCRIPTS/probe_words.py VIDEO START-END`, from about 2 seconds before to 2 seconds after. Run it once for all of them, with the words that differ close to a cut, and with `--model small.en` as the second opinion. It needs the same `uv run` as the transcriber. Check whether the two occurrences have distinct times and whether the speaker meant both. The fix is an `exact_cut` of the first try, in the recording's time. Leave a repeat I make on purpose, and list one that can't be cut cleanly, with no quiet moment around it, under "For you to decide".
- **Clipped words:** run `SCRIPTS/check_edges.py RECORDING MANIFEST --transcript TRANSCRIPT`, which measures where the voice still sounds just outside a cut. `RECORDING` is the video the edit file's times refer to, and `TRANSCRIPT` its transcript. Trust this over the new transcript, which often writes a clipped word in full. An edge is a problem when the sound belongs to a word that stays. It's fine when it belongs to a filler or a word that was cut on purpose.
- **Words that differ, close to a cut:** listen again in the same way. Something heard that wasn't meant can be a piece of a word that was cut.
- When two checks don't agree on a problem, list it under "For you to decide".
- **Words that differ, away from a cut:** read through them for a pattern. A name that differs is a sign that the captions have it wrong. The rest is usually one of the transcripts mishearing.
- **Retakes and fillers:** confirm each retake from step 2 by listening again too. A few fillers are normal speech. Report only the ones a viewer would notice, such as one alone at a cut.
- **Captions:** names and terms are spelled right, and nothing in them was said differently. For a wrong name, the fix is a `replace`.
- **Chapters:** the first words heard at each chapter belong to its title.
- **Silences:** look at the frames of each one. A silence is fine when something useful happens on screen.

## 4. Look at it

Open every `frames-N.jpg`.

- **Picture:** no black, frozen or half-changed picture at the start, the end or a cut.
- **Private things:** a password, a key, a message or personal details that can be read on screen. Take more frames around it to find when it appears and disappears. Report it first, even if I say in the video that I'll delete it, and never write the secret itself.
- **Shorts:** the whole head is in frame, captions never touch the face or the screen, the screen text is readable on a phone, and names are spelled right.

## Check clearance

```bash
python3 SCRIPTS/review_repeats.py require final --video VIDEO --edit EDIT --manifest MANIFEST --transcript TMP/transcript/transcript.json --out FINAL_REVIEW
```

Return the review directory and the fresh transcript to the caller. A saved video from before these checks can be scanned and reported on, but cannot receive clearance without a reviewed plan. When files are missing, give a partial report only.

## Report

Give the number of problems and repeat decisions. Say ready to publish only after both reviews pass and all findings are resolved. Then only tables, with a few words per cell, and no empty ones. Give times in the finished video.

- **Fix:** Time | Problem | How I know | Suggested fix in the edit file. Most serious first. Mark the ones that change what I say, since those need my approval.
- **For you to decide:** Time | What to listen or look for | Why you aren't sure
- **Not checked:** anything you couldn't check, and why

You can't hear how it sounds, such as an unnatural jump in tone, so end with the three to five moments I should play myself.
