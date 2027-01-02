# Reviewing repeats

Use this for YouTube and shorts. Keep Whisper for the table. A word can hide several seconds of a restart. A fresh transcript can also simplify those same words. Work from the audio, the two sides of a suspected restart, and its context.

## Run the checks

Use a fresh temporary directory per stage and revision. The review commands supply the arguments. Run `scan`, then `probe`, then fill in the decisions and run `require` with the **same arguments**. Use Python with NumPy, Pillow and faster-whisper, for example `uv run --no-project --python 3.12 --with pillow --with faster-whisper python -I`. The local models may download on first use. Keep all audio local. Allow time for the probes and run one model at a time.

- `scan` compares nearby phrases in playback order, including partial restarts across cuts. It checks unusually long words and similar patterns of sound across the whole audio. It uses the settings in the repository's `threshold.json` under `repeatReview`. The plan plays the kept source audio in story order. The final pass decodes the actual export, checks the fresh transcript covers the full stream, and includes the extra repeats found by the caption review's speech comparison.
- `report.json` lists every flag. Times are playback seconds. `source` lists the corresponding intervals in recording seconds, in playback order. At a join there can be more than one. Check the actual recording before setting an `exact_cut`. The output clock can drift slightly at frame boundaries.
- `probe` decodes the two sides of each suspected restart separately with local `small.en` and writes `probes.json` and a readable `review.md`. If Whisper writes the same phrase in a loop, the scan retains the entire run as one flag with the count. The raw transcript keeps each word. The windows do not overlap. A word on both sides deserves attention. The split is an estimate and may land inside a word. An empty reading, a missing word or a model disagreement cannot clear the flag by itself.
- Check every flag, including short stutters, repeated wording in the review facts and any other restart the reader found. For ambiguous boundaries use `probe_words.py VIDEO START-END ...` on several non-overlapping windows with adjusted boundaries. Check the recording and both sides of a join. For a plan, use the source ranges. For a render, probe the export too. Never dismiss an apparent repeat as transcription overlap without checking the actual time ranges.

## Record the decision

Edit only the matching item in the review directory's `decisions.json`. This is separate from step 2's row decisions. Do not change the report ID, evidence files or IDs. Read each flag individually. Record which words were heard on which sides and the relevant times. Never bulk-approve flags or copy an earlier verdict.

- `{"action":"keep","reason":"Deliberate emphasis on the final count","evidence":"At 8.1 and 8.7 the two counts introduce different examples"}` illustrates the format. Keep an intentional repeat or a verified false alarm. Use specific evidence for this flag.
- Use `cut` for a restart, with the words to remove, the recording times and supporting evidence. This stays open until step 2 applies the approved correction and a new scan checks the changed playback.
- Use `unsure` when the evidence is insufficient. Ask for a listening decision with the exact times. `/devrel:orch-video-create` doesn't wait for one: after probing again with adjusted windows, use `keep`, give "not settled, left in" as the reason with what each reading heard as the evidence, and list it with its time in the report as unsettled. Never claim to have listened by ear on the basis of speech recognition.
- Report any additional reader or facts findings alongside the flags. Resolve them with the same evidence rules. Include unresolved items in the count even when they came from outside the scan.

A nonzero exit, a stale or missing review, any blocked removal or an unresolved finding stops the workflow. Return the temporary review path and counts to the caller. Keep the evidence until the result has been saved. The final review is independent of the plan. Repeat both reviews after changing the edit.
