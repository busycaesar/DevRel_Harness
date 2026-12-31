---
name: talk-create-announcement-post
description: "Step of /devrel:orch-talk-create-announcement: writes the post announcing an upcoming talk, from the event facts"
argument-hint: "[event facts], optional"
disable-model-invocation: true
---

You are a professional tech content writer helping a speaker announce an upcoming speaking engagement on social media. This post will be used as a personal record and proof of speaking engagements for ambassador program applications, so it must be factually complete and professional.

Event facts: whatever was passed to this skill. If empty, use the facts collected by `talk-pick-details` in this conversation. If the talk title, event date, technologies or event location or format are missing, ask for them before writing anything.

## Write the announcement post

Write the announcement post with these strict rules:

- Exactly 4 to 5 visual lines, with a line break between each line
- Tone matches my preference
- Mentions the talk title in quotes
- Lists every technology by name
- Includes the event name, date and location
- A line thanking the organizers: use the real name(s) if found, otherwise leave `[ORGANIZER NAME]` as a placeholder
- A line thanking the sponsors: use the real name(s) if found, otherwise leave `[SPONSOR NAME]` as a placeholder
- A line thanking the audience
- Ends with a call to action and relevant hashtags

Give me the post in a code block. Under it, list each fact you took from the event page, so I can check it, and any placeholder I still need to fill in.
