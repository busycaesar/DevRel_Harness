---
name: blog-create-slides
description: "Step of /devrel:orch-blog-create-carousel: turns carousel slide text into slide images"
argument-hint: "[slide text or file] [output folder], optional"
disable-model-invocation: true
---

`HARNESS` below is the folder two levels above this skill's own folder. Use its full path wherever it appears.

Turn my carousel slides into images. This step is mechanical: a script draws every slide from a fixed style, and you never design, restyle or reword anything.

Input: whatever was passed to this skill. It can hold the slide text, or a file with it, and an output folder. If there is no slide text, use the approved slides from `/devrel:blog-create-carousel` in this conversation. If there are none, ask for them. Without an output folder, use a fresh temporary folder.

## 1. Write the slides file

Write a JSON file in the temporary folder, with the slide text exactly as approved, in order:

```json
{"cover": "Blog title", "slides": ["Slide 1 text", "Slide 2 text"]}
```

- **Cover:** the blog's title. Leave it out if I say no cover.
- **Slides:** one string per slide, without the slide numbers.

## 2. Render

Run:

```bash
uv run --no-project --python 3.12 --with pillow python -I HARNESS/scripts/slides/render_slides.py SLIDES.json --out OUTPUT_FOLDER
```

It prints the image paths. If it stops because there are more slides than `carousel.maxSlides` in `threshold.json`, or because a slide's text doesn't fit, tell me which slides and suggest which to merge or shorten. Don't change the text yourself.

The look comes from `HARNESS/scripts/slides/style.json`. To change it, I edit that file. Don't pass another style unless I ask.

## 3. Return

Show me every slide image, in order, and give me their full paths.
