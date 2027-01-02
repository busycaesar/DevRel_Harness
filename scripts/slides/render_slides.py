#!/usr/bin/env python3
"""Render carousel slides as PNG images, mechanically.

    render_slides.py SLIDES.json --out DIR [--style slides.json]

SLIDES.json:
    {"cover": "Blog title (optional)", "slides": ["Slide 1 text", "Slide 2 text", ...]}

Writes DIR/01.png, DIR/02.png, ... (the cover, if any, is 01.png) and prints their paths
as JSON. The layout comes from brand/slides.json, and the colors, fonts and
handle it names from brand/brand.json. The same input, style and brand always give byte-identical images: no AI, no randomness, no timestamps in the files.

The most slides allowed is carousel.maxSlides in threshold.json at the repo root; over it,
the script stops with an error.

Run with Pillow, e.g.: uv run --no-project --python 3.12 --with pillow python -I render_slides.py ...
"""
import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def max_slides() -> int | None:
    path = REPO / "threshold.json"
    if not path.is_file():
        return None
    return load_json(path).get("carousel", {}).get("maxSlides")


def with_brand(style: dict, style_dir: Path) -> dict:
    """The style with the brand's colors and font files in place of their names.

    A color can also be a hex value, and a font a file next to the style, for a one-off style.
    """
    folder = REPO / "brand"
    brand = load_json(folder / "brand.json")

    def color(value: str) -> str:
        if value in brand["colors"]:
            return brand["colors"][value]
        if value.startswith("#"):
            return value
        sys.exit(f"{value!r} isn't a color in brand/brand.json, or a hex value.")

    def font_file(value: str) -> str:
        path = folder / brand["fonts"][value] if value in brand["fonts"] else style_dir / value
        if not path.is_file():
            sys.exit(f"Font {value!r} not found: {path}")
        return str(path)

    out = {**style, "background": color(style["background"])}
    for key, part in style.items():
        if isinstance(part, dict):
            out[key] = {**part}
            if "color" in part:
                out[key]["color"] = color(part["color"])
            if "font" in part:
                out[key]["font"] = font_file(part["font"])
            if "line" in part:
                out[key]["line"] = {**part["line"], "color": color(part["line"]["color"])}
    if "handle" in out:
        out["handle"]["text"] = brand.get("handle", "") if out["handle"].get("show", True) else ""
    return out


def font(spec: dict, size: int, style_dir: Path) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(style_dir / spec["font"]), size)


def wrap(draw: ImageDraw.ImageDraw, text: str, fnt, width: int) -> list[str]:
    lines: list[str] = []
    for para in text.split("\n"):
        words, line = para.split(), ""
        for word in words:
            trial = f"{line} {word}".strip()
            if draw.textlength(trial, font=fnt) <= width or not line:
                line = trial
            else:
                lines.append(line)
                line = word
        lines.append(line)
    return lines


def fit(draw, text: str, spec: dict, base: dict, style_dir: Path, box_w: int, box_h: int):
    """Largest font size, from maxSize down to minSize, at which the text fits the box."""
    spacing = base.get("lineSpacing", 1.2)
    for size in range(spec["maxSize"], spec["minSize"] - 1, -2):
        fnt = font(spec, size, style_dir)
        lines = wrap(draw, text, fnt, box_w)
        height = round(size * spacing) * len(lines)
        widest = max(draw.textlength(l, font=fnt) for l in lines)
        if height <= box_h and widest <= box_w:
            return fnt, lines, size
    raise SystemExit(f"Text does not fit even at {spec['minSize']}px: {text[:60]!r}")


def render(text: str, spec: dict, style: dict, style_dir: Path, index: int, total: int) -> Image.Image:
    w, h = style["width"], style["height"]
    base = style["text"]
    margin = base["margin"]
    img = Image.new("RGB", (w, h), style["background"])
    draw = ImageDraw.Draw(img)

    rule = spec.get("line")  # a short line under the text, such as on the cover
    extra = rule["gap"] + rule["height"] if rule else 0
    fnt, lines, size = fit(draw, text, spec, base, style_dir, w - 2 * margin, h - 2 * margin - extra)
    step = round(size * base.get("lineSpacing", 1.2))
    y = (h - step * len(lines) - extra) // 2
    for line in lines:
        lw = draw.textlength(line, font=fnt)
        x = {"left": margin, "right": w - margin - lw}.get(base.get("align"), (w - lw) / 2)
        draw.text((round(x), y), line, font=fnt, fill=spec.get("color", base["color"]))
        y += step
    if rule:
        x = {"left": margin, "right": w - margin - rule["width"]}.get(base.get("align"), (w - rule["width"]) // 2)
        y += rule["gap"]
        draw.rectangle([x, y, x + rule["width"] - 1, y + rule["height"] - 1], fill=rule["color"])

    foot_y = h - margin // 2
    num = style.get("number", {})
    if num.get("show"):
        nf = font(num, num["size"], style_dir)
        label = f"{index}/{total}"
        draw.text((w - margin, foot_y), label, font=nf, fill=num["color"], anchor="rs")
    handle = style.get("handle", {})
    if handle.get("text"):
        hf = font(handle, handle["size"], style_dir)
        draw.text((margin, foot_y), handle["text"], font=hf, fill=handle["color"], anchor="ls")
    return img


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slides")
    ap.add_argument("--out", required=True)
    ap.add_argument("--style", default=str(REPO / "brand" / "slides.json"))
    args = ap.parse_args()

    data = load_json(Path(args.slides))
    style_path = Path(args.style).resolve()
    style = with_brand(load_json(style_path), style_path.parent)
    texts = ([data["cover"]] if data.get("cover") else []) + list(data.get("slides", []))
    if not texts:
        sys.exit("No slides given.")
    limit = max_slides()
    if limit and len(texts) > limit:
        sys.exit(f"{len(texts)} slides is over carousel.maxSlides ({limit}) in threshold.json.")

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    paths = []
    for i, text in enumerate(texts, 1):
        spec = style["cover"] if (i == 1 and data.get("cover")) else style["text"]
        img = render(text.strip(), spec, style, style_path.parent, i, len(texts))
        path = out / f"{i:02d}.png"
        img.save(path, format="PNG", optimize=False, compress_level=9)
        paths.append(str(path.resolve()))
    print(json.dumps({"slides": paths, "width": style["width"], "height": style["height"]}, indent=2))


if __name__ == "__main__":
    main()
