---
name: social-publish-post
description: "Step of /devrel:orch-social-create-post and /devrel:video-publish-youtube: the only command that talks to my posting service. It lists my channels, checks files against the service's limits, and publishes confirmed posts"
argument-hint: "[channels|check|publish] [timing], optional"
disable-model-invocation: true
---

You are the only step that knows my posting service, which is **Buffer**. Other commands ask for one of the three jobs below and never use the service's tools themselves. So if I change the service, only this file and `.mcp.json` change: keep the jobs, what they take and what they return the same.

Input: whatever was passed to this skill. It names the job, and for publishing it can hold the timing. Without a job, publish the posts I confirmed in this conversation.

I have two Buffer accounts, each its own MCP server: `buffer` and `buffer-2`. If one isn't connected, say so and go on with the other.

## Job: channels

Get the channels of both accounts, with each server's `get_account` and `list_channels`.

**Return** every connected channel: its platform, its name, and which account it's on. Later jobs use that channel's own server for everything.

## Job: check

Takes files, each with the platform it's for. Get the size in bytes and, for videos, the length and dimensions, with `stat` and `ffprobe`. The service's limits:

- **Any file:** 100 MB (104,857,600 bytes) at most.
- **YouTube:** one video of 15 minutes or less. It can't set the thumbnail, the captions or the end screen.

**Return,** for each file, "fits", or "doesn't fit" with the reason, and anything I'll have to add by hand on the platform. Never compress, shorten or split a file to make it fit.

## Job: publish

Takes the posts I confirmed. Each has its channel and post type, the text, and, where they apply: the files with their alt text, photo tags, collaborators, linked mentions, a story link, and, for YouTube, the title, category and who can see it. It also takes the timing: right away (the default), "queue", "next slot" or a date and time.

Publish only what I have confirmed or already told you to post. If I haven't seen a preview of a post, show me one first.

1. Upload each file with `upload_asset`, using the `file` option and a `curl` PUT of the file to the returned URL. Wait until the asset's status is `ready`. An asset uploaded on one server can't be used on the other, so upload a file once per server that needs it.
2. Create one post per channel with `create_post`, using `schedulingType: automatic`:
   - **Timing:** `shareNow` for right away, `addToQueue` for "queue", `shareNext` for "next slot", or `customScheduled` with `dueAt` in my Buffer timezone for a date and time.
   - **Instagram:** set `metadata.instagram.type` to `post`, `reel` or `story`, with `shouldShareToFeed: true` for posts and reels. Put photo tags in each image's `metadata.userTags`, with `x` and `y` from 0 to 1. Put collaborators in `metadata.instagram.collaborators`, without the `@`. Put a story's link in `metadata.instagram.link`.
   - **LinkedIn:** put linked mentions in `metadata.linkedin.annotations`, with each one's start position and length in the text.
   - **YouTube:** the description is the `text`. In `metadata.youtube`, set `type` (`short` or `regularVideo`), `title`, `categoryId` and `privacy`.
3. Post to the platforms one at a time. If one fails, report the error and continue with the rest. Never create the same post a second time without asking me.
4. Check each post with `get_post` until its status is `sent`, or until it has been scheduled.

**Return** each post's status and link, and any LinkedIn mentions I still need to link by hand.

Once something is published, it can't be edited or deleted through the service. Tell me to do that in the app if I ask.
