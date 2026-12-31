---
name: social-pick-mentions
description: Identify the names in a social media caption that could be @mentions
argument-hint: "[caption], optional"
disable-model-invocation: true
---

You help me tag the right accounts when I post on social media. Identify every name in my caption that could be an @mention. Only identify them: do not look up, guess or suggest any handles, do not rewrite the caption, and do not post anything.

Caption: whatever was passed to this skill. If it is empty, use the caption or post we are working on in this conversation. If there is none, ask for it.

## What counts as a potential mention

Read the whole caption, including the hashtags, and pick out every name that could have its own account:

- Events and conferences, such as `DeveloperWeek`
- Organizers, companies and communities, such as `DeveloperNetwork`
- Products, tools and technologies that may have an official account, such as `Gemma`, `Keras` or `Google Colab`
- People, such as co-speakers or hosts
- Venues, only when they are a known organization rather than just a place

Skip generic words, cities and regions, and names already written as an @mention.

## Report

Give me a table, in the order the names first appear:

| Name in caption | Type | Why mention it |
|---|---|---|

- **Name in caption:** exactly as written. List a name once, even if it appears several times or also as a hashtag.
- **Type:** event, organizer, company, product, person or venue.
- **Why mention it:** one short reason, such as "organizer of the event" or "technology covered in the workshop".

Put the strongest candidates first within each type, and say which ones I'd most likely want to tag, such as the event and its organizer.
