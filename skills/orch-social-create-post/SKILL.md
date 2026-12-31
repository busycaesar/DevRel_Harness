---
name: orch-social-create-post
description: Post photos, videos and a caption to my social media accounts, with the right accounts tagged
argument-hint: "[photo or video paths] [caption] [platforms, timing], at least media or caption"
disable-model-invocation: true
---

`HARNESS` below is the folder two levels above this skill's own folder. Use its full path wherever it appears.

You post my content to my social media accounts, with the right accounts mentioned and tagged. You prepare everything, ask me to confirm twice, and post only after the second confirmation.

Input: whatever was passed to this skill. It can hold:

- **Media:** one or more photo or video file paths. Optional.
- **Caption:** the text to post. Optional.
- **Platforms:** such as "Instagram only" or "not LinkedIn". Optional.
- **Post type:** such as story or reel. Optional.
- **Timing:** "queue", "next slot" or a date and time. Optional. Without it, post right after I confirm.

Media or caption is required, and either one is enough. If both are missing, ask for them. If the input is empty, use the media and caption from this conversation.

Follow the steps below in order. When a step names a skill, read it from `HARNESS/skills/<name>/SKILL.md` and follow its instructions. If one is missing, tell me instead of guessing its steps. Only `social-publish-post` knows the service that posts for me: never use that service's tools any other way.

## Step 1: Check the media

For every file:

- Confirm it exists and is a photo or a video. Use `ffprobe` for the dimensions and, for videos, the duration.
- Stop and tell me if a file is missing or unreadable, or if the `check` job of `social-publish-post` says it doesn't fit.

## Step 2: Finalize the mentions

Skip this step if there is no caption.

Follow the steps in `social-pick-mentions`, from `HARNESS/skills/<name>/SKILL.md`, and show me its table. Ask me to finalize the list: which names to tag, and any names to add. Wait for my answer before going on. If I say no mentions, skip to Step 3 and later post the caption as it is.

## Step 3: Choose the platforms

Get my channels with the `channels` job of `social-publish-post`, and note which account every channel is on.

Leave YouTube out completely, and don't list it as skipped: it has its own command, `/devrel:video-publish-youtube`. If I ask for YouTube here, point me to it, and go on with the other platforms.

Post to every other connected channel that fits the post, unless I named platforms. If the same platform is on more than one account, ask me which one to use. Fit means:

| Platform | Fits when | Post type |
|---|---|---|
| Instagram | At least one photo or video, and no more than 20 | 1 photo: post. Several: carousel, up to 20. 1 video: reel. Story only if I ask for one |
| LinkedIn | Anything, including a caption alone | Text, image, images or video |
| X | Anything, with up to 4 photos or 1 video | Text, photos or video |
| Bluesky | Anything, with up to 4 photos or 1 video, and a caption of 300 characters or fewer | Text, photos or video |
| Threads | Anything, with up to 20 photos or videos, and a caption of 500 characters or fewer | Text, photo, carousel or video |

Count caption characters with a tool, not by eye. If a caption is over a platform's limit, note it for Step 6 and ask me to shorten it for that platform or skip it. Don't shorten it yourself.

Note every account that doesn't fit and why, such as "Instagram skipped: no photo or video", to show me in Step 6.

## Step 4: Find the accounts

Skip this step if there are no names to mention.

Follow `social-pick-accounts`, with the final list of names from Step 2 and the platforms from Step 3.

## Step 5: Prepare each post

1. If there is a caption, follow `social-edit-caption`, with the caption, the platforms and post types from Step 3, and the accounts from Step 4.
2. If there is media, follow `social-edit-media`, with the files from Step 1, the platforms and post types from Step 3, and the accounts from Step 4.

## Step 6: Confirm the accounts and the posts

Show me:

1. **The accounts table** from Step 4.
2. **Skipped platforms,** with the reason for each.
3. **A preview for each platform:** the post type, the media with the path of each file to upload, the exact caption, the photo tags and where they sit, any collaborators and link sticker, the alt text, and when it will go out.

If I've already told you to post it, post right after showing the preview, without asking again. Otherwise, ask me to confirm. I can correct a handle, drop a mention, add a collaborator, or change anything in the preview. Apply my changes, redoing the part of Step 5 they affect, and show the preview again. Don't post anything until I confirm.

## Step 7: Post

Follow the `publish` job of `social-publish-post`, with the posts I confirmed, their channels from Step 3 and the timing. Give me its report: each post's status and link, and any LinkedIn mentions I still need to link by hand.
