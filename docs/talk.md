# Talk

Two commands write and post the social posts for a speaking session. They're written as a record of the engagement, such as for ambassador program applications, so they must be factually complete.

| Command | When | What it writes |
|---|---|---|
| `/devrel:orch-talk-create-announcement` | Before the talk | A post announcing the upcoming talk |
| `/devrel:orch-talk-create-gratitude` | After the talk | A thank-you post |

Both are orchestrators. Each one writes the post, asks for your approval, asks if you have a photo, and posts it through `/devrel:orch-social-create-post`. They run these steps, which also run on their own:

| Step | Used by | What it does |
|---|---|---|
| `/devrel:talk-pick-details` | Both | Pulls the event facts from the event page and your details, and asks for anything essential that's missing |
| `/devrel:talk-create-announcement-post` | `/devrel:orch-talk-create-announcement` | Writes the announcement post from those facts |
| `/devrel:talk-create-gratitude-post` | `/devrel:orch-talk-create-gratitude` | Writes the gratitude post from those facts |
| `/devrel:social-pick-platforms` | Both | Picks the platforms from `platforms.json` and asks for an optional photo |
| `/devrel:orch-social-create-post` | Both | Posts it, with its own mention and preview questions |

## Usage

Give each one the event page link, plus anything extra in the same line:

```txt
/devrel:orch-talk-create-announcement https://developerweek.com/... tone: excited, also Instagram
/devrel:orch-talk-create-gratitude slides: https://... highlight: great questions on LoRA rank
```

Without a link, each command uses the event details already in the conversation. The gratitude post can reuse an earlier announcement.

Both post to the platforms listed for them in [`platforms.json`](../platforms.json): LinkedIn and X. Add "also Instagram" when you run one to post there too.

## What they need

Both commands collect:

- Event name, date and location or format
- Talk title
- Technologies covered
- Organizers and sponsors, if known
- Registration link (announcement) or slides, recording or repo link (gratitude post), if any
- Hashtags, inferred from the event and topic if not given
- Tone: announcement defaults to professional, gratitude post to grateful

If the talk title, date, technologies or location can't be found, they ask before writing anything.

## Post rules

Each command writes one post. It:

- Is exactly 4 to 5 lines, with a line break between each.
- Names the talk title in quotes, every technology, and the event name, date and location.
- Has a line thanking the organizers, one thanking the sponsors and one thanking the audience. If organizers or sponsors aren't known, it leaves `[ORGANIZER NAME]` or `[SPONSOR NAME]` for you to fill in.
- Ends with a call to action and hashtags. The gratitude post's call to action is the slides, recording or repo link when there is one.

Under the post, each command lists any placeholder still left. The announcement also lists each fact it took from the event page, so you can check them.

To post them, see [Social](social.md).
