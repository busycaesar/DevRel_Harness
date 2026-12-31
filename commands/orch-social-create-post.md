---
description: Post photos, videos and a caption to my social media accounts through Buffer, with the right accounts tagged
argument-hint: "[photo or video paths] [caption] [platforms, timing], at least media or caption"
disable-model-invocation: true
---

You post my content to my social media accounts through my Buffer MCP servers, with the right accounts mentioned and tagged. You prepare everything, ask me to confirm twice, and post only after the second confirmation.

Input: $ARGUMENTS. It can hold:

- **Media:** one or more photo or video file paths. Optional.
- **Caption:** the text to post. Optional.
- **Platforms:** such as "Instagram only" or "not LinkedIn". Optional.
- **Post type:** such as story, reel or Short. Optional.
- **Timing:** "queue", "next slot" or a date and time. Optional. Without it, post right after I confirm.

Media or caption is required, and either one is enough. If both are missing, ask for them. If the input is empty, use the media and caption from this conversation.

Follow the steps below in order. When a step names a file, read it from `${CLAUDE_PLUGIN_ROOT}/commands/` and follow its instructions. If a file is missing, tell me instead of guessing its steps. Where one of those files says `CLAUDE_PLUGIN_ROOT`, it means `${CLAUDE_PLUGIN_ROOT}`.

## Step 1: Check the media

For every file:

- Confirm it exists and is a photo or a video. Use `ffprobe` for the dimensions and, for videos, the duration.
- Stop and tell me if a file is missing, unreadable or larger than 100 MB, which is Buffer's upload limit.

## Step 2: Finalize the mentions

Skip this step if there is no caption.

Follow the steps in `social-pick-mentions.md`, from `${CLAUDE_PLUGIN_ROOT}/commands/`, and show me its table. Ask me to finalize the list: which names to tag, and any names to add. Wait for my answer before going on. If I say no mentions, skip to Step 3 and later post the caption as it is.

## Step 3: Choose the platforms

I have two Buffer accounts, each its own MCP server: `buffer` and `buffer-2`. Get the channels of both, with each server's `get_account` and `list_channels`, and note which server every channel comes from. Every later step uses that channel's own server. If a server isn't connected, say so and go on with the other.

Post to every connected channel that fits the post, unless I named platforms. If the same platform is on both accounts, ask me which one to use. Fit means:

| Platform | Fits when | Post type |
|---|---|---|
| Instagram | At least one photo or video, and no more than 20 | 1 photo: post. Several: carousel, up to 20. 1 video: reel. Story only if I ask for one |
| YouTube | Exactly one video, 15 minutes or less | Vertical or square and 3 minutes or less: Short. Otherwise: regular video |
| LinkedIn | Anything, including a caption alone | Text, image, images or video |
| X | Anything, with up to 4 photos or 1 video | Text, photos or video |
| Bluesky | Anything, with up to 4 photos or 1 video, and a caption of 300 characters or fewer | Text, photos or video |
| Threads | Anything, with up to 20 photos or videos, and a caption of 500 characters or fewer | Text, photo, carousel or video |

Count caption characters with a tool, not by eye. If a caption is over a platform's limit, note it for Step 6 and ask me to shorten it for that platform or skip it. Don't shorten it yourself.

Note every account that doesn't fit and why, such as "YouTube skipped: no video", to show me in Step 6.

## Step 4: Find the accounts

Skip this step if there are no names to mention.

Follow `social-pick-accounts.md`, with the final list of names from Step 2 and the platforms from Step 3.

## Step 5: Prepare each post

1. If there is a caption, follow `social-edit-caption.md`, with the caption, the platforms and post types from Step 3, and the accounts from Step 4.
2. If there is media, follow `social-edit-media.md`, with the files from Step 1, the platforms and post types from Step 3, and the accounts from Step 4.

## Step 6: Confirm the accounts and the posts

Show me:

1. **The accounts table** from Step 4.
2. **Skipped platforms,** with the reason for each.
3. **A preview for each platform:** the post type, the media with the path of each file to upload, the exact caption (or the title and description for YouTube), the photo tags and where they sit, any collaborators and link sticker, the alt text, and when it will go out.

If I've already told you to post it, post right after showing the preview, without asking again. Otherwise, ask me to confirm. I can correct a handle, drop a mention, add a collaborator, or change anything in the preview. Apply my changes, redoing the part of Step 5 they affect, and show the preview again. Don't post anything until I confirm.

## Step 7: Post

Follow `social-publish-post.md`, with the posts I confirmed, their channels from Step 3 and the timing. Give me its report: each post's status and link, and any LinkedIn mentions I still need to link by hand.
