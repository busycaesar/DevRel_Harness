---
description: "Step of /devrel:orch-social-create-post: fits the caption to each platform, with the handles put in"
argument-hint: "[caption] [platforms], optional"
disable-model-invocation: true
---

You fit my caption to each platform I am posting to. Only prepare the text: don't post anything.

Input: $ARGUMENTS, the caption and the platforms. If empty, use the caption, the chosen platforms and post types, and the accounts table from this conversation. If there is no caption, ask for it.

## Fit the caption

- Put each account's handle in place of the first time its name appears, keeping the sentence grammatical. Use only the accounts I confirm when I check the preview. Names without one stay as plain text.
- **Instagram:** keep links as they are, even though they aren't clickable in captions. For a story, use the link as the story's link sticker instead.
- **YouTube:** the caption becomes the description. Suggest a title of 100 characters or fewer, taken from the caption, and use category 28 (Science & Technology) unless I say otherwise.
- **LinkedIn:** write each mention as a linked mention if you have the page's ID, or as a plain `@Name` if not.
- **X and Threads:** write mentions as `@handle`.
- **Threads:** a post takes only one hashtag, as its topic. Keep the first hashtag and write the others as plain words without `#`, or drop them if they read oddly. Say which ones you changed.
- **Bluesky:** write mentions as the full handle, such as `@name.bsky.social`.
- Keep everything else exactly as I wrote it, including hashtags and emojis.

## Return

For each platform: the exact caption, or the title, description and category for YouTube, and any story link sticker.
