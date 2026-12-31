# Social

Commands and tools for posting to social media.

| Command | What it does |
|---|---|
| `/devrel:orch-social-create-post` | Posts photos, videos and a caption to your accounts through Buffer, with the right accounts mentioned and tagged |

`/devrel:orch-social-create-post` is an orchestrator: it checks the media, chooses the platforms and asks for your OK, and leaves the rest of the work to these steps. Each step also runs on its own.

| Step | What it does |
|---|---|
| `/devrel:social-pick-mentions` | Identifies the names in the caption that could be @mentions |
| `/devrel:social-pick-accounts` | Finds and verifies each name's account on every chosen platform |
| `/devrel:social-edit-caption` | Fits the caption to each platform, with the handles put in |
| `/devrel:social-edit-media` | Fits photos and videos to each platform's shape without cropping, writes alt text, and places the Instagram tags |
| `/devrel:social-publish-post` | Lists your channels, checks files against the posting service's limits, publishes the posts, and confirms they went out. It's the only command that uses Buffer |

The orchestrators that write a post, such as `/devrel:orch-blog-create-announcement`, hand it to `/devrel:orch-social-create-post` once you approve it. Before that, `/devrel:social-pick-platforms` picks their platforms from [`platforms.json`](../platforms.json) and asks for an optional photo. In that file, `platforms` always get the post, and `onRequest` only when you ask for them by name.

YouTube isn't part of this. Your videos and shorts go there with [`/devrel:video-publish-youtube`](video.md#publish-to-youtube).

## Create a post

Give it the media, the caption, or both:

```txt
/devrel:orch-social-create-post ~/Downloads/banner.jpg I am speaking at DeveloperWeek 2027 ...
/devrel:orch-social-create-post ~/Videos/OBS/harness/shorts/1/video.mp4 Instagram only, queue
```

It:

1. Checks each file's type, size and dimensions.
2. Runs `/devrel:social-pick-mentions` on the caption, and you finalize which names to tag.
3. Picks every connected account the post fits, unless you name platforms. Instagram needs a photo or video, and LinkedIn takes anything, including a caption alone.
4. Runs `/devrel:social-pick-accounts` to look up each name's account on each of those platforms, confirmed from the official website or the profile. It never guesses one.
5. Prepares each post:
   - **Caption:** `/devrel:social-edit-caption` puts the handles in.
   - **Media:** `/devrel:social-edit-media` fits it to each platform without cropping, and writes alt text.
   - **Instagram tags:** `/devrel:social-edit-media` also tags every confirmed account on the photo, and adds collaborators only when you mark them.
6. Shows you the accounts it found, the platforms it skipped, and a preview of each post, and waits for your OK.
7. Runs `/devrel:social-publish-post`, which posts right away, unless you say "queue", "next slot" or a date and time.
8. Confirms each post went out and gives you the links.

LinkedIn mentions only link properly when the page's LinkedIn ID can be found. When it can't, the post uses a plain `@Name`, and you're reminded to turn it into a real mention in LinkedIn.

## Identify mentions

Give it the caption:

```txt
/devrel:social-pick-mentions I am speaking at DeveloperWeek 2027 ... Huge thanks to the organizers at DeveloperNetwork ...
```

It picks out the events, organizers, companies, products, people and venues that could have their own account. In the example above, that's DeveloperWeek and DeveloperNetwork, plus Gemma, Keras and Google Colab. It skips cities, generic words and existing @mentions.

You get a table of each name as written, its type and why it's worth mentioning, with the strongest candidates marked. It only identifies them. It doesn't look up handles, change the caption or post anything.

## Post through Buffer

Only `/devrel:social-publish-post` knows about Buffer. To use another service, change that command and `.mcp.json`, and keep its three jobs: `channels`, `check` and `publish`.

With the Buffer MCP servers connected (see [Setup](setup.md#mcp-servers)), Claude can publish to the channels in your two Buffer accounts: `buffer` has Instagram, YouTube and LinkedIn, and `buffer-2` has X, Bluesky and Threads. `/devrel:orch-social-create-post` checks both and posts each channel through its own account, except YouTube. Use `/devrel:orch-social-create-post`, or ask in plain words, such as "post this banner on Instagram with this caption: ...". When you ask in plain words, posts go into your Buffer queue unless you ask to post now.

Everything is set when the post is created: the caption, photo tags, collaborators and mentions. A queued post can still be edited or deleted. Once it's published, it can't be changed or unsent, so ask to see it first if you want to check it.

## What each platform supports

| | Instagram | YouTube | LinkedIn | X | Bluesky | Threads |
|---|---|---|---|---|---|---|
| Post types | Photo or carousel post, reel, story | Short (vertical, 3 min or less), regular video (up to 15 min) | Text, image, video, PDF document, link preview card | Text, up to 4 photos, video | Text, up to 4 photos, video | Text, photo, carousel up to 20, video |
| Tagging | Photo tags, up to 5 collaborators, `@handle` mentions in the caption | `@handle` mentions in the description | Linked mentions of people and pages | `@handle` | `@name.bsky.social` | `@handle` |
| Extras | Location, reel music, link sticker on stories, first comment (paid) | Title, category, privacy, notify subscribers, made for kids | First comment (paid) | | | |

## Limits

- **Instagram:** links in captions aren't clickable, but they're kept as they are. A single video posts as a reel. A carousel holds up to 20 photos or videos.
- **YouTube:** videos only, up to 100 MB and 15 minutes, with no thumbnail or captions. Only `/devrel:video-publish-youtube` posts there.
- **Threads:** a post takes one hashtag. `/devrel:social-edit-caption` keeps the first and turns the rest into plain words.
- **Bluesky:** captions are 300 characters at most, and **Threads** 500. Over that, `/devrel:orch-social-create-post` asks you to shorten the caption for that platform or skip it.
- **@mentions:** Instagram links a `@handle` in the caption when the account exists. Handles often differ between X, LinkedIn and Instagram, so `/devrel:orch-social-create-post` looks each one up on every platform.
- **Not possible through Buffer:** editing or deleting a published post, changing a bio or profile link, replying to comments or DMs, and resharing a post to your story. Do those in the app.
