# Talk

Two commands write the social posts for a speaking session. They're written as a record of the engagement, such as for ambassador program applications, so they must be factually complete.

| Command | When | What it writes |
|---|---|---|
| `/talk-create-announcement` | Before the talk | A post announcing the upcoming talk |
| `/talk-create-recap` | After the talk | A thank-you recap post |

## Usage

Give each one the event page link, plus anything extra in the same line:

```txt
/talk-create-announcement https://developerweek.com/... tone: excited
/talk-create-recap slides: https://... highlight: great questions on LoRA rank
```

Without a link, each command uses the event details already in the conversation. The recap can reuse an earlier announcement.

## What they need

Both commands collect:

- Event name, date and location or format
- Talk title
- Technologies covered
- Organizers and sponsors, if known
- Registration link (announcement) or slides, recording or repo link (recap), if any
- Hashtags, inferred from the event and topic if not given
- Tone: announcement defaults to professional, recap to grateful

If the talk title, date, technologies or location can't be found, they ask before writing anything.

## Post rules

Each post:

- Is exactly 4 to 5 lines, with a line break between each, and works on LinkedIn, X or anywhere else.
- Names the talk title in quotes, every technology, and the event name, date and location.
- Has a line thanking the organizers, one thanking the sponsors and one thanking the audience. If organizers or sponsors aren't known, it leaves `[ORGANIZER NAME]` or `[SPONSOR NAME]` for you to fill in.
- Ends with a call to action and hashtags. The recap's call to action is the slides, recording or repo link when there is one.

Under the post, each command lists any placeholder still left. The announcement also lists each fact it took from the event page, so you can check them.

To post them, see [Posting](posting.md).
