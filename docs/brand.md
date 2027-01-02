# Brand

Everything that gives your work its look is in [`brand/`](../brand/), and set in [`brand.json`](../brand/brand.json). Change it there, and everything you make afterwards follows.

| Setting | What uses it |
|---|---|
| `colors.text` | All text: covers, slides and captions. Also the glow around you |
| `colors.background` | Behind covers, slides and shorts, and the outline of captions |
| `colors.accent` | Your brand's orange, for one thing per image: the block behind one word of a cover's title, or the line under the title of a carousel. Never for text |
| `fonts.heading` | Titles on covers, the text of slides and the captions on shorts |
| `fonts.body` | Small text on slides |
| `glow`, `accentBlock` | How far the glow on covers reaches, and the space around the word on the orange block |
| `handle` | The bottom of every slide, once you fill it in |
| `logo` | Used only when you ask for it. It has a black background of its own |
| `portrait` | Your photo, for blog banners and other covers without one of their own |
| `coverReference` | The approved cover that new ones are compared with |

There is one font, Open Sans: bold for `heading` and regular for `body`. To use another, put both files in `brand/fonts/` and name them in `brand.json`. The sizes and layout of carousel slides are in [`brand/slides.json`](../brand/slides.json).

The Claude Code plugin reads the copy from GitHub, so push and [update](setup.md) after a change. Rendering an old video again uses the brand as it is now.

## Your photo

Save one good photo as `~/.claude/devrel-portrait.png`, or change `portrait` in `brand.json`. It stays on your computer and out of the repo. Until it's there, covers that need it show a gray placeholder and are marked as drafts. Video thumbnails never use it: they always use a still from the video.

## Covers

The [`brand-create-cover`](../skills/brand-create-cover/) skill owns the cover style: you cut out with a tight glow, a short bold title with one word on an orange block, and a blurred picture of the topic behind it. Two others use it:

| Command | What it adds |
|---|---|
| [`video-create-thumbnail`](../skills/video-create-thumbnail/) | 1920x1080 and 1080x1920, a still from the video, and saving in the topic's folder |
| `/devrel:blog-create-banner` | 1000x420, your photo, and the title and topic image from the draft |

Use it directly for anything else, such as a cover for a talk: "Use brand-create-cover for a 1200x630 cover titled 'Agent Memory'."
