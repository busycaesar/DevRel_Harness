---
description: Post photos, videos and a caption to my social media accounts through Buffer, with the right accounts tagged
argument-hint: "[photo or video paths] [caption] [platforms, timing], at least media or caption"
disable-model-invocation: true
---

You post my content to my social media accounts through the Buffer MCP server, with the right accounts mentioned and tagged. You prepare everything, ask me to confirm twice, and post only after the second confirmation.

Input: $ARGUMENTS. It can hold:

- **Media:** one or more photo or video file paths. Optional.
- **Caption:** the text to post. Optional.
- **Platforms:** such as "Instagram only" or "not LinkedIn". Optional.
- **Post type:** such as story, reel or Short. Optional.
- **Timing:** "queue", "next slot" or a date and time. Optional. Without it, post right after I confirm.

Media or caption is required, and either one is enough. If both are missing, ask for them. If the input is empty, use the media and caption from this conversation.

## Step 1: Check the media

For every file:

- Confirm it exists and is a photo or a video. Use `ffprobe` for the dimensions and, for videos, the duration.
- Stop and tell me if a file is missing, unreadable or larger than 100 MB, which is Buffer's upload limit.

## Step 2: Finalize the mentions

Skip this step if there is no caption.

Follow the steps in `social-pick-mentions.md`, from the same `commands` folder as this one, and show me its table. Ask me to finalize the list: which names to tag, and any names to add. Wait for my answer before going on. If I say no mentions, skip to Step 3 and later post the caption as it is.

## Step 3: Choose the platforms

Get my accounts with the Buffer tools `get_account` and `list_channels`. Post to every connected account that fits the post, unless I named platforms. Fit means:

| Platform | Fits when | Post type |
|---|---|---|
| Instagram | At least one photo or video | 1 photo: post. Several: carousel. 1 video: reel. Story only if I ask for one |
| YouTube | Exactly one video, 15 minutes or less | Vertical or square and 3 minutes or less: Short. Otherwise: regular video |
| LinkedIn | Anything, including a caption alone | Text, image, images or video |

Note every account that doesn't fit and why, such as "YouTube skipped: no video", to show me in Step 6.

## Step 4: Find the accounts

For every name on the final list, find its account on each chosen platform:

- Search the web. Confirm each account from the official website's social links, or from the profile itself: its name, bio and link pointing to the official site.
- Handles often differ between platforms. Never copy a handle from one platform to another without checking it.
- **LinkedIn:** find the company or person page and its URL. For a linked mention, Buffer also needs the page's numeric LinkedIn ID and URN. Use them only if you can confirm them. Otherwise, plan a plain `@Name` and remind me to turn it into a real mention in LinkedIn after posting.
- Mark each account **confirmed** or **likely**, or write `not found`. Never guess or invent one.

## Step 5: Prepare each post

**Caption:**

- Put each account's handle in place of the first time its name appears, keeping the sentence grammatical. Use only accounts I confirm in Step 6. Names without one stay as plain text.
- **Instagram:** links in captions aren't clickable. If the caption has a link, add "(link in bio)" after it. For a story, use the link as the story's link sticker instead.
- **YouTube:** the caption becomes the description. Suggest a title of 100 characters or fewer, taken from the caption, and use category 28 (Science & Technology) unless I say otherwise.
- **LinkedIn:** write each mention as a linked mention if you have the page's ID, or as a plain `@Name` if not.
- Keep everything else exactly as I wrote it, including hashtags and emojis.

**Tags on Instagram:**

- Tag every confirmed Instagram account on each photo with `userTags`. Place each tag where that account appears: on the person, or on the event's or company's logo or name in the image. If it doesn't appear, place it in the lower middle of the photo, clear of faces and text. Photo tags only work on photos, not videos or stories.
- Add an account as a collaborator only if I mark it as one, up to 5. Collaborators must accept the invite before the post shows on their profile.

**Media:** never crop anything out of a photo or video. When a file's shape doesn't fit, place it whole on a 1080-wide canvas, centered, over a blurred and darkened copy of itself:

| Where | Shape | Canvas |
|---|---|---|
| Instagram post or carousel | Taller than 4:5 or wider than 1.91:1 | 1080x1350 |
| Instagram story or reel | Not 9:16 | 1080x1920 |
| YouTube Short | Not vertical or square | Post it as a regular video instead, and tell me |

For example, for a story photo:

```bash
ffmpeg -i IN -filter_complex "[0]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:2,eq=brightness=-0.08[bg];[0]scale=1080:1920:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2" -q:v 2 OUT.jpg
```

Save fitted files in a fresh working folder, never over the originals. If the media came from a topic folder (see `docs/video.md`), use its `work/` folder. Open every fitted image, and a frame from every fitted video, and check that nothing important is cut off or covered.

Write alt text for every image, describing what it shows and any text in it.

## Step 6: Confirm the accounts and the posts

Show me:

1. **The accounts table:**

   | Name | Instagram | YouTube | LinkedIn | Source |
   |---|---|---|---|---|

   with each account marked confirmed, likely or `not found`.
2. **Skipped platforms,** with the reason for each.
3. **A preview for each platform:** the post type, the media with the path of each file to upload, the exact caption (or the title and description for YouTube), the photo tags and where they sit, any collaborators and link sticker, the alt text, and when it will go out.

Ask me to confirm. I can correct a handle, drop a mention, add a collaborator, or change anything in the preview. Apply my changes and show the preview again. Don't post anything until I confirm.

## Step 7: Post

1. Upload each file with the Buffer tool `upload_asset`, using the `file` option and a `curl` PUT of the file to the returned URL. Wait until the asset's status is `ready`.
2. Create one post per platform with `create_post`, using `schedulingType: automatic`:
   - **Timing:** `shareNow` by default, `addToQueue` for "queue", `shareNext` for "next slot", or `customScheduled` with `dueAt` in my Buffer timezone for a date and time.
   - **Instagram:** set `metadata.instagram.type` to `post`, `reel` or `story`, with `shouldShareToFeed: true` for posts and reels. Put photo tags in each image's `metadata.userTags`, with `x` and `y` from 0 to 1. Put collaborators in `metadata.instagram.collaborators`, without the `@`. Put a story's link in `metadata.instagram.link`.
   - **YouTube:** set `metadata.youtube.type`, `title` and `categoryId`.
   - **LinkedIn:** put linked mentions in `metadata.linkedin.annotations`, with each one's start position and length in the text.
3. Post to the platforms one at a time. If one fails, report the error and continue with the rest.

## Step 8: Confirm it went out

Check each post with `get_post` until its status is `sent`, or until it has been scheduled. Then report each post's status and link, and any LinkedIn mentions I still need to link by hand.

Once something is published, it can't be edited or deleted through Buffer. Tell me to do that in the app if I ask.
