---
name: brand-create-cover
description: Create or revise a cover image in my brand's style, at any size - my photo cut out with a tight glow, a short bold title, and a softly blurred topic image. Use for a cover that isn't a video thumbnail or a blog banner, such as one for a talk. For those two, use video-create-thumbnail or blog-create-banner, which run this with the right size and place to save.
---

# Create a cover

This skill owns the look of every cover. `video-create-thumbnail` and `blog-create-banner` bring the sizes, the title, the pictures and where to save.

## The brand

Read `../../brand/brand.json`, resolved from this skill's folder, every time, since I change it there. Its files are relative to its own folder, or start with `~`. Take every color and font from it, and never write your own:

- `colors.text`, `colors.background` and `colors.accent`. Use no other color, apart from those in the photo and the topic image.
- `fonts.heading`, for the title
- `glow`: how far the glow reaches. Its color is `colors.text`.
- `accentBlock`: the padding of the block behind one word of the title, and its gap to the other lines
- `logo`: only when I ask for it. Place the logo as it is, never redrawn, recolored or stretched. It has a black background, which has to blend into the cover's.
- `coverReference`: an approved cover. Look at it for the spacing, the type and the glow only. Never copy its subject, title or portrait.

## Inputs

- **The size or sizes,** in pixels. If missing, ask.
- **The title:** a few words, exactly as supplied. If there is none, suggest 2-3 options of one or two specific words that identify the topic, and wait for the choice before designing.
- **The portrait:** the exact photo or still supplied. Without one, use the brand's `portrait`, unless the caller says which portrait it needs. If that file doesn't exist, use `portraitPlaceholder` in its place, say that the cover is a **draft**, and give the path where the photo goes. Never use a placeholder in a finished cover, and never generate a person. If a finished cutout of the portrait is supplied too, use it as it is, and don't cut it out or retouch it again.
- **The topic image:** a picture of the actual subject.

For a revision, reuse the approved portrait, title and topic image, change only what was asked, and save a separate version.

## Composition

Use a plain canvas in the brand's background color. Keep the title crisp, the topic image softly out of focus, and the person clearly separated from the background.

- **Wide** (wider than tall). Center the title over the topic image in the left half. Place the person on the right, flush with the bottom, with the face roughly four-fifths of the way across. The right edge may clip a little of the shoulder. Keep the entire head, headphones, and visible length of the shirt in frame. On a very wide canvas, scale the person to the height, so the head still fits.
- **Tall.** Center the title and topic image in the upper portion. Anchor the person at the bottom center. Keep the face and title clear of interface overlays.

## Title and background

Set the title in the heading font and the text color, massive and solid. Use title case, preserve brand capitalization, and center the lines with tight, comfortable spacing. Split a two-word title across two lines when that improves readability.

For a website, capture the page with its distinctive header and content. Remove browser chrome, webcam overlays, and unrelated desktop elements. If the topic calls for a diagram, use one that is accurate.

Place the topic image directly behind the title, extending above and below it. Soften the details, dim bright areas, and fade the outer edges into the background. Keep the subject recognizable at a small size. Let the image show continuously between words, between lines, and inside letters such as “e” and “d.” Use no backing, outline, or opaque shadow behind the text, apart from the accent block below.

Put a solid, sharp-cornered block in the accent color behind **one word** of the title, the one that says what is special about this cover, with that word on a line of its own. The word stays in the text color. Take the padding and the gap from `accentBlock`, and measure them from the real letters, including a “g” or a “p,” so the block never touches another line. With a one-word title, the block goes behind that word. This is the only accent on a cover. Never use the accent color for text.

## Portrait and glow

Build the portrait layer from the supplied still. Preserve the expression and gaze captured in that frame.

- Isolate the original person with a clean transparency mask. Remove the room and chair. Keep hair, facial hair, clothing, accessories, and any foreground microphone. Preserve everything visible down to the source frame’s bottom edge, including partial shirt graphics. Scale the cutout proportionally.
- Composite the real photo as a separate layer. Never regenerate, reshape, smooth, or invent facial details. Preserve identity, skin texture, expression, mouth, and gaze. **Leave both eyes untouched**, including during lighting and sharpening. Use only the normal resizing needed for placement.
- Gently lift harsh shadows under the cap and balance facial brightness. Apply mild sharpening only where it improves real detail. Avoid grain, artificial skin texture, and harsh edges.
- Match the reference’s **tight, luminous halo**, in the brand’s text color. Follow the silhouette around the head, headphones, and shoulders. Keep the glow brightest immediately outside the cutout and fade quickly into the background. Start with the silhouette expanded and blurred by the brand’s `glow.expand` and `glow.blur`, which are pixels at 1920 × 1080. Scale proportionally for other sizes. Avoid a hard stroke or a wide haze.

## Check and deliver

Inspect the result at full size and phone size. Check the cutout edges, eye fidelity, title readability, and visibility of the background through the lettering. Check the exact pixel size with a tool.

Export the cover as a PNG in a fresh temporary folder, unless the caller names a place. Also save the full cutout, at the still's own size and with its retouching, as a transparent PNG without the glow, title, or background. Show the preview, and give the paths of both files.

**Example:** for “Website Redesign,” stack “Website” above “Redesign” over the blurred new homepage.
