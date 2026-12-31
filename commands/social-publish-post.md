---
description: "Step of /devrel:orch-social-create-post: uploads the media to Buffer, creates the posts with their tags, and confirms they went out"
argument-hint: "[timing], optional"
disable-model-invocation: true
---

You publish my prepared posts through my Buffer MCP servers, `buffer` and `buffer-2`. Each channel belongs to one of them: use that server's tools for everything about that channel's post, including uploading its media. An asset uploaded on one server can't be used on the other, so upload a file once per server that needs it.

Input: the posts I confirmed in this conversation, with their channels, media, captions, tags and alt text. Timing: $ARGUMENTS, or the timing from this conversation: "queue", "next slot" or a date and time. Without one, post right away.

Post only what I have confirmed. If I haven't seen and confirmed a preview of each post, show me one and wait for my OK.

## Step 1: Post

1. Upload each file with the Buffer tool `upload_asset`, using the `file` option and a `curl` PUT of the file to the returned URL. Wait until the asset's status is `ready`.
2. Create one post per platform with `create_post`, using `schedulingType: automatic`:
   - **Timing:** `shareNow` by default, `addToQueue` for "queue", `shareNext` for "next slot", or `customScheduled` with `dueAt` in my Buffer timezone for a date and time.
   - **Instagram:** set `metadata.instagram.type` to `post`, `reel` or `story`, with `shouldShareToFeed: true` for posts and reels. Put photo tags in each image's `metadata.userTags`, with `x` and `y` from 0 to 1. Put collaborators in `metadata.instagram.collaborators`, without the `@`. Put a story's link in `metadata.instagram.link`.
   - **YouTube:** set `metadata.youtube.type`, `title` and `categoryId`.
   - **LinkedIn:** put linked mentions in `metadata.linkedin.annotations`, with each one's start position and length in the text.
3. Post to the platforms one at a time. If one fails, report the error and continue with the rest.

## Step 2: Confirm it went out

Check each post with `get_post` until its status is `sent`, or until it has been scheduled. Then report each post's status and link, and any LinkedIn mentions I still need to link by hand.

Once something is published, it can't be edited or deleted through Buffer. Tell me to do that in the app if I ask.
