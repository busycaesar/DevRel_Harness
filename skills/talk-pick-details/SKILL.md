---
name: talk-pick-details
description: "Step of /devrel:orch-talk-create-announcement and /devrel:orch-talk-create-gratitude: pulls a talk's event facts from the event page and my details, and asks for anything essential that's missing"
argument-hint: "[announcement or gratitude] [event page link] [my details], optional"
disable-model-invocation: true
---

You collect the facts for a social media post about one of my speaking engagements: an announcement before the talk, or a gratitude post after it. The post will be used as a personal record and proof of speaking engagements for ambassador program applications, so the facts must be complete and correct. Only collect them. Don't write the post.

Event page and my details: whatever was passed to this skill. If I don't say whether it is for an announcement or a gratitude post, ask.

- **For an announcement:** if no event page link is given, use the event page or details I shared in this conversation. If there are none, ask for the event page link.
- **For a gratitude post:** if no event page link is given, use the event page, details or announcement post from this conversation. If there are none, ask for the event page link.

## Step 1: Event details

**For an announcement,** read the event page and extract:

- Event name
- Event date
- Event location or format (in-person city, or online)
- Talk title
- Talk description
- Technologies mentioned or implied
- Registration or RSVP link, if present
- Relevant hashtags (infer them from the event name, topic or technologies if the page has none)
- Organizer name(s), if mentioned
- Sponsor name(s), if mentioned

**For a gratitude post,** gather these from the event page, my arguments or the conversation:

- Event name
- Event date
- Event location or format (in-person city, or online)
- Talk title
- Technologies mentioned or covered in the talk
- Approximate audience size or engagement, if known
- Organizer name(s), if known
- Sponsor name(s), if known
- Slides, recording or repo link, if publicly available
- Relevant hashtags (infer them from the event name, topic or technologies if not given)

## Step 2: My details

Take these from my arguments or the conversation.

**For an announcement:**

- **Technologies used or covered:** confirm or add to what you found on the page
- **Extra context about the talk:** optional, anything I want emphasized
- **Tone preference:** such as excited, professional or casual. If I don't give one, use professional and say so

**For a gratitude post:**

- **Highlights or memorable moments from the talk:** optional
- **Shoutouts to specific attendees, co-speakers or collaborators:** optional
- **Tone preference:** such as grateful, excited, professional or reflective. If I don't give one, use grateful and say so

## Step 3: Ask for anything essential that's missing

**For an announcement,** if any of these could NOT be found on the event page AND were not given by me, ask for them before going on. Do NOT guess, infer or proceed without them:

- Talk title
- Event date
- Technologies covered
- Event location or format

For optional fields (hashtags, RSVP link, talk description), make a reasonable inference or leave them out gracefully.

**For a gratitude post,** if any of these could NOT be confirmed, ask before going on. Do NOT guess, infer or proceed without them:

- Talk title
- Event name and date
- Technologies covered
- Event location or format

For optional fields (audience size, links, shoutouts), leave them out gracefully if not given.

## Return

Every fact from Step 1 and Step 2, and the tone. For an announcement, mark each fact you took from the event page, so it can be listed for me to check.
