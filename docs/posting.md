# Posting

With the Buffer MCP server connected (see [Setup](setup.md#mcp-servers)), Claude can publish to the channels connected to your Buffer account, such as Instagram, YouTube and LinkedIn.

## Usage

Ask in plain words:

```txt
Post this banner on Instagram with this caption: ...
Upload the harness short to YouTube as a Short.
```

Claude uploads the media to Buffer and creates the post. Posts go into your Buffer queue unless you ask to post now. Once a post is sent, it can't be unsent, so ask to see it first if you want to check it.

## Limits

- **Instagram** needs an image or video. A single video posts as a reel. Links in captions aren't clickable, so point to your bio instead.
- **YouTube** takes videos only, not images or community posts. A vertical or square video of 3 minutes or less posts as a Short.
- **@mentions** are plain text in the caption. Check that each handle exists on that platform, since handles often differ between X, LinkedIn and Instagram.
