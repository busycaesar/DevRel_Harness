#!/usr/bin/env python3
"""Find and lay out video topic folders under the configured videos directory.

Config: $XDG_CONFIG_HOME/video-editing-skills/config.json (default ~/.config/...),
or the file named by $VIDEO_EDITING_CONFIG:

  {"videosDir": "~/Videos/OBS"}

Each topic is one folder under videosDir:

  <topic>/
    raw/            1.mp4, 2.mov, ... recorded clips, joined in numeric order
    youtube/        video.mp4 (upload) and thumbnail.<ext>
    shorts/1/       video.mp4 (reel cut from youtube/video.mp4) and thumbnail.<ext> (vertical)
    shorts/2/ ...
    work/           transcripts, specs, contact sheets and other intermediate files

Usage:
  python3 video_project.py topics               list topics
  python3 video_project.py paths TOPIC          print every path for TOPIC as JSON
  python3 video_project.py init TOPIC           create the folders for TOPIC
  python3 video_project.py join-raw TOPIC       join raw clips into work/raw-joined.mp4 (one clip: print its path)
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


def config_path() -> Path:
    if os.environ.get("VIDEO_EDITING_CONFIG"):
        return Path(os.environ["VIDEO_EDITING_CONFIG"]).expanduser()
    base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return base / "video-editing-skills" / "config.json"


def videos_dir() -> Path:
    path = config_path()
    if not path.exists():
        sys.exit(f"No config at {path}. Create it with: {{\"videosDir\": \"/path/to/videos\"}}")
    root = Path(json.loads(path.read_text())["videosDir"]).expanduser()
    if not root.is_dir():
        sys.exit(f"videosDir does not exist: {root}")
    return root


def child(parent: Path, name: str) -> Path:
    """Existing child matched case-insensitively (Raw, YouTube), else the lowercase name."""
    if parent.is_dir():
        for entry in parent.iterdir():
            if entry.name.lower() == name:
                return entry
    return parent / name


def number_key(path: Path) -> tuple:
    match = re.match(r"\d+", path.stem)
    return (int(match.group()) if match else float("inf"), path.name)


def find_image(folder: Path, stem: str) -> str | None:
    if folder.is_dir():
        for entry in sorted(folder.iterdir()):
            if entry.stem.lower() == stem and entry.suffix.lower() in IMAGE_EXTS:
                return str(entry)
    return None


def topic_dir(name: str) -> Path:
    root = videos_dir()
    direct = root / name if (root / name).is_dir() else child(root, name.lower())
    if direct.is_dir():
        return direct
    wanted = re.sub(r"[^a-z0-9]", "", name.lower())
    matches = [d for d in root.iterdir() if d.is_dir() and wanted in re.sub(r"[^a-z0-9]", "", d.name.lower())]
    if len(matches) == 1:
        return matches[0]
    if matches:
        sys.exit(f"'{name}' matches several topics: {', '.join(d.name for d in matches)}")
    return root / name


def paths(name: str) -> dict:
    topic = topic_dir(name)
    raw, youtube, shorts = child(topic, "raw"), child(topic, "youtube"), child(topic, "shorts")
    raw_clips = sorted((p for p in raw.iterdir() if p.suffix.lower() in VIDEO_EXTS), key=number_key) if raw.is_dir() else []
    short_dirs = sorted((d for d in shorts.iterdir() if d.is_dir() and d.name.isdigit()), key=lambda d: int(d.name)) if shorts.is_dir() else []
    next_short = (int(short_dirs[-1].name) + 1) if short_dirs else 1
    return {
        "videosDir": str(topic.parent),
        "topic": topic.name,
        "topicDir": str(topic),
        "exists": topic.is_dir(),
        "rawDir": str(raw),
        "rawClips": [str(p) for p in raw_clips],
        "youtubeDir": str(youtube),
        "youtubeVideo": str(youtube / "video.mp4"),
        "youtubeVideoExists": (youtube / "video.mp4").exists(),
        "youtubeThumbnail": find_image(youtube, "thumbnail"),
        "shortsDir": str(shorts),
        "shorts": [
            {
                "number": int(d.name),
                "dir": str(d),
                "video": str(d / "video.mp4"),
                "videoExists": (d / "video.mp4").exists(),
                "thumbnail": find_image(d, "thumbnail"),
            }
            for d in short_dirs
        ],
        "nextShortDir": str(shorts / str(next_short)),
        "workDir": str(child(topic, "work")),
    }


def init(name: str) -> dict:
    info = paths(name)
    for key in ("rawDir", "youtubeDir", "shortsDir", "workDir"):
        Path(info[key]).mkdir(parents=True, exist_ok=True)
    return paths(name)


def join_raw(name: str) -> str:
    info = paths(name)
    clips = info["rawClips"]
    if not clips:
        sys.exit(f"No video clips in {info['rawDir']}")
    if len(clips) == 1:
        return clips[0]
    ffmpeg = shutil.which("ffmpeg") or sys.exit("ffmpeg is required")
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
         "-of", "json", clips[0]], capture_output=True, text=True, check=True)
    stream = json.loads(probe.stdout)["streams"][0]
    width, height, fps = stream["width"], stream["height"], stream["r_frame_rate"]
    work = Path(info["workDir"])
    work.mkdir(parents=True, exist_ok=True)
    out = work / "raw-joined.mp4"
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
         "-c:a", "aac", "-b:a", "192k", str(out)], check=True)
    return str(out)


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] in {"-h", "--help"}:
        sys.exit(__doc__)
    command = sys.argv[1]
    if command == "topics":
        root = videos_dir()
        print(json.dumps(sorted(d.name for d in root.iterdir() if d.is_dir() and not d.name.startswith(".")), indent=2))
        return
    if len(sys.argv) < 3:
        sys.exit(f"{command} needs a TOPIC")
    name = sys.argv[2]
    if command == "paths":
        print(json.dumps(paths(name), indent=2))
    elif command == "init":
        print(json.dumps(init(name), indent=2))
    elif command == "join-raw":
        print(join_raw(name))
    else:
        sys.exit(f"Unknown command: {command}")


if __name__ == "__main__":
    main()
