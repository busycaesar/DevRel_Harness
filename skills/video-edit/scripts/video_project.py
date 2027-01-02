#!/usr/bin/env python3
"""Resolve video topic folders from video-structure.json, the one file that describes the layout.

Skills never hard-code a folder or file name. They ask this script for paths by name, so a change
to video-structure.json changes every skill at once.

The structure file is found at $VIDEO_STRUCTURE, or else in the first parent folder of this script
that has a video-structure.json (the harness repo root). $VIDEO_ROOT overrides its "root". The
thresholds, such as the longest a short may be, come from threshold.json next to it ($HARNESS_THRESHOLD
overrides that path), and are added to the paths as "maxSeconds".

Usage:
  python3 video_project.py topics                  list topics
  python3 video_project.py paths TOPIC             every path for TOPIC as JSON
  python3 video_project.py release TOPIC youtube   the paths of one release (video, thumbnail, edit ...)
  python3 video_project.py release TOPIC short N   ... of short N, or "next" for a new short
  python3 video_project.py init TOPIC              create the folders for TOPIC
  python3 video_project.py join-raw TOPIC          join the raw clips in order into the shared video,
                                                   and print its path (one clip: print the clip)

TOPIC is a topic's name, or "." for the topic folder you are in (or in a subfolder of).
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v", ".mts", ".flv"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def structure_path() -> Path:
    if os.environ.get("VIDEO_STRUCTURE"):
        return Path(os.environ["VIDEO_STRUCTURE"]).expanduser()
    for parent in Path(__file__).resolve().parents:
        if (parent / "video-structure.json").is_file():
            return parent / "video-structure.json"
    sys.exit("video-structure.json not found. Set $VIDEO_STRUCTURE to its path.")


def structure() -> dict:
    return json.loads(structure_path().read_text(encoding="utf-8"))


def thresholds() -> dict:
    path = Path(os.environ["HARNESS_THRESHOLD"]).expanduser() if os.environ.get("HARNESS_THRESHOLD") \
        else structure_path().parent / "threshold.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def root_dir() -> Path:
    root = Path(os.environ.get("VIDEO_ROOT") or structure()["root"]).expanduser()
    if not root.is_dir():
        sys.exit(f"The videos folder does not exist: {root}. Set \"root\" in {structure_path()}.")
    return root


def child(parent: Path, rel: str) -> Path:
    """Each part of rel matched case-insensitively to an existing folder (Raw, YouTube), else as written."""
    path = parent
    for part in Path(rel).parts:
        found = None
        if path.is_dir():
            found = next((e for e in sorted(path.iterdir()) if e.name.lower() == part.lower()), None)
        path = found or path / part
    return path


def number_key(path: Path) -> tuple:
    match = re.match(r"\d+", path.stem)
    return (int(match.group()) if match else float("inf"), path.name)


def find_file(folder: Path, pattern: str) -> str | None:
    """The file matching a name such as "thumbnail.{image}" or "video.mp4", if it exists."""
    stem, _, ext = pattern.rpartition(".")
    exts = IMAGE_EXTS if ext == "{image}" else VIDEO_EXTS if ext == "{video}" else {"." + ext.lower()}
    if folder.is_dir():
        for entry in sorted(folder.iterdir()):
            if entry.stem.lower() == stem.lower() and entry.suffix.lower() in exts:
                return str(entry)
    return None


def current_topic() -> Path:
    """The topic folder that holds the current folder: directly under the root, or, for a topic kept
    elsewhere, the nearest folder with a raw clips folder."""
    here, root = Path.cwd().resolve(), root_dir().resolve()
    if root in here.parents:
        return root / here.relative_to(root).parts[0]
    raw = structure()["folders"]["raw"]["path"]
    for folder in (here, *here.parents):
        if folder != root and child(folder, raw).is_dir():
            return folder
    sys.exit(f"Not in a topic folder: {here}. Start in a folder of {root}, or give the topic's name.")


def topic_dir(name: str) -> Path:
    if name == ".":
        return current_topic()
    root = root_dir()
    direct = child(root, name)
    if direct.is_dir():
        return direct
    wanted = re.sub(r"[^a-z0-9]", "", name.lower())
    matches = [d for d in sorted(root.iterdir()) if d.is_dir() and wanted in re.sub(r"[^a-z0-9]", "", d.name.lower())]
    if len(matches) == 1:
        return matches[0]
    if matches:
        sys.exit(f"'{name}' matches several topics: {', '.join(d.name for d in matches)}")
    return root / name


def release_paths(folder: Path, kind: dict) -> dict:
    """Paths of every file a release has. A file that may have any extension is null until it exists."""
    out = {"dir": str(folder), "exists": folder.is_dir()}
    for key, pattern in kind.items():
        if key == "description":
            continue
        found = find_file(folder, pattern)
        out[key] = found if "{" in pattern else str(folder / pattern)
        out[key + "Exists"] = found is not None
        if "{" in pattern:  # where a new one goes, such as thumbnail.png
            out[key + "New"] = str(folder / pattern.replace("{image}", "png").replace("{video}", "mp4"))
    return out


def folder_paths(topic: Path, key: str, spec: dict, types: dict) -> dict:
    rel = spec["path"]
    if "{n}" in rel:  # numbered folders, such as shorts/1, shorts/2
        parent_rel, _, leaf = rel.partition("{n}")
        parent = child(topic, parent_rel.rstrip("/")) if parent_rel.strip("/") else topic
        numbered = sorted((d for d in parent.iterdir() if d.is_dir() and d.name.isdigit()),
                          key=lambda d: int(d.name)) if parent.is_dir() else []
        kind = types.get(spec.get("type", ""), {})
        items = [dict(release_paths(d / leaf.strip("/") if leaf.strip("/") else d, kind), number=int(d.name))
                 for d in numbered]
        nxt = int(numbered[-1].name) + 1 if numbered else 1
        out = {"dir": str(parent), "items": items,
               "next": dict(release_paths(parent / str(nxt), kind), number=nxt)}
    else:
        folder = child(topic, rel)
        if spec.get("type"):
            out = release_paths(folder, types[spec["type"]])
        else:
            out = {"dir": str(folder), "exists": folder.is_dir()}
    files = spec.get("files")
    if isinstance(files, dict):
        for name, rel_file in files.items():
            out[name] = str(Path(out["dir"]) / rel_file)
            out[name + "Exists"] = (Path(out["dir"]) / rel_file).exists()
    elif isinstance(files, str):  # numbered files, such as raw/1.mp4, raw/2.mov
        stem, _, ext = files.rpartition(".")
        exts = VIDEO_EXTS if ext == "{video}" else IMAGE_EXTS if ext == "{image}" else {"." + ext.lower()}
        folder = Path(out["dir"])
        out["files"] = [str(p) for p in sorted(folder.iterdir(), key=number_key)
                        if p.suffix.lower() in exts and (stem != "{n}" or p.stem.isdigit())] if folder.is_dir() else []
    for name in ("maxSeconds", "speed"):
        if thresholds().get(key, {}).get(name):
            out[name] = thresholds()[key][name]
    return out


def paths(name: str) -> dict:
    s = structure()
    topic = topic_dir(name)
    out = {"structure": str(structure_path()), "root": str(root_dir()), "topic": topic.name,
           "topicDir": str(topic), "exists": topic.is_dir()}
    for key, spec in s["folders"].items():
        out[key] = folder_paths(topic, key, spec, s.get("types", {}))
    return out


def release(name: str, which: str, number: str | None) -> dict:
    info = paths(name)
    if which == "youtube":
        return info["youtube"]
    if which in ("short", "shorts"):
        shorts = info["shorts"]
        if number in (None, "next"):
            return shorts["next"] | {"maxSeconds": shorts.get("maxSeconds"), "speed": shorts.get("speed")}
        for item in shorts["items"]:
            if item["number"] == int(number):
                return item | {"maxSeconds": shorts.get("maxSeconds"), "speed": shorts.get("speed")}
        sys.exit(f"Short {number} does not exist; the next one is {shorts['next']['number']}")
    sys.exit(f"Unknown release: {which} (youtube or short)")


def init(name: str) -> dict:
    s = structure()
    topic = topic_dir(name)
    for spec in s["folders"].values():
        rel = spec["path"].partition("{n}")[0].rstrip("/") if "{n}" in spec["path"] else spec["path"]
        child(topic, rel).mkdir(parents=True, exist_ok=True)
    return paths(name)


def join_raw(name: str) -> str:
    info = paths(name)
    clips = info["raw"]["files"]
    if not clips:
        sys.exit(f"No video clips in {info['raw']['dir']}")
    if len(clips) == 1:
        return clips[0]
    out = Path(info["shared"]["video"])
    if out.exists() and out.stat().st_mtime > max(Path(c).stat().st_mtime for c in clips):
        return str(out)
    ffmpeg = shutil.which("ffmpeg") or sys.exit("ffmpeg is required")
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
         "-of", "json", clips[0]], capture_output=True, text=True, check=True)
    stream = json.loads(probe.stdout)["streams"][0]
    width, height, fps = stream["width"], stream["height"], stream["r_frame_rate"]
    out.parent.mkdir(parents=True, exist_ok=True)
    inputs, filters = [], []
    for index, clip in enumerate(clips):
        inputs += ["-i", clip]
        filters.append(
            f"[{index}:v:0]scale={width}:{height}:force_original_aspect_ratio=decrease,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={fps},format=yuv420p[v{index}];"
            f"[{index}:a:0]aresample=48000,aformat=channel_layouts=stereo[a{index}]")
    concat = "".join(f"[v{i}][a{i}]" for i in range(len(clips))) + f"concat=n={len(clips)}:v=1:a=1[v][a]"
    subprocess.run(
        [ffmpeg, "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filters) + ";" + concat,
         "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
         "-c:a", "aac", "-b:a", "192k", "-map_metadata", "-1", "-fflags", "+bitexact",
         "-flags:v", "+bitexact", "-flags:a", "+bitexact", str(out)], check=True)
    return str(out)


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] in {"-h", "--help"}:
        sys.exit(__doc__)
    command = sys.argv[1]
    if command == "topics":
        root = root_dir()
        print(json.dumps(sorted(d.name for d in root.iterdir() if d.is_dir() and not d.name.startswith(".")), indent=2))
        return
    if len(sys.argv) < 3:
        sys.exit(f"{command} needs a TOPIC")
    name = sys.argv[2]
    if command == "paths":
        print(json.dumps(paths(name), indent=2))
    elif command == "release":
        if len(sys.argv) < 4:
            sys.exit("release needs TOPIC and youtube or short")
        print(json.dumps(release(name, sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None), indent=2))
    elif command == "init":
        print(json.dumps(init(name), indent=2))
    elif command == "join-raw":
        print(join_raw(name))
    else:
        sys.exit(f"Unknown command: {command}")


if __name__ == "__main__":
    main()
