#!/usr/bin/env python3
"""Update the devrel plugin in Codex from this repo. Run it after a change, then restart Codex.

    python3 scripts/update_codex.py                  # build the copy and install it in Codex
    python3 scripts/update_codex.py --build FOLDER   # only build the copy, in a new folder

Codex runs skills, and can't use the commands as they are. So this makes a copy of the repo in which every command is also a
skill, and installs that copy. The repo itself doesn't change. Only files that git tracks are
copied, so a .env never is. Standard library only.
"""
import argparse, os, shutil, subprocess, sys, tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
NAME = "devrel"
HEADER = ("`HARNESS` below is the folder two levels above this skill's own folder. Use its full path wherever it "
          "appears, also in the files this skill tells you to read. `/devrel:NAME` means the skill `$NAME`.\n")
POLICY = "policy:\n  allow_implicit_invocation: false\n"  # runs only when asked for by name, as in Claude Code


def for_codex(text):
    """A command's text without the two things only Claude Code fills in."""
    text = text.replace("${CLAUDE_PLUGIN_ROOT}/commands/", "HARNESS/steps/")
    return text.replace("${CLAUDE_PLUGIN_ROOT}", "HARNESS").replace("$ARGUMENTS", "whatever was passed to this skill")


def build(out):
    """Write the Codex copy of the repo to the folder `out`. Returns the names of all its skills."""
    listed = subprocess.run(["git", "-C", str(REPO), "ls-files", "-z"], capture_output=True, text=True, check=True)
    for name in filter(None, listed.stdout.split("\0")):
        if (REPO / name).is_file():
            (out / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO / name, out / name)
    # Once a command has no $ARGUMENTS, Codex can turn it into a skill itself, which lists it twice. So the
    # folder gets another name. The orchestrators still read their steps from it.
    (out / "commands").rename(out / "steps")
    for command in sorted((out / "steps").glob("*.md")):
        text = for_codex(command.read_text(encoding="utf-8"))
        command.write_text(text, encoding="utf-8")
        start, head, body = text.split("---\n", 2)
        skill = out / "skills" / command.stem
        if start or skill.exists():
            sys.exit(f"{command.name}: " + ("a skill has the same name" if skill.exists() else "no header at the top"))
        (skill / "agents").mkdir(parents=True)
        (skill / "SKILL.md").write_text(f"---\nname: {command.stem}\n{head}---\n\n{HEADER}{body}", encoding="utf-8")
        (skill / "agents" / "openai.yaml").write_text(POLICY, encoding="utf-8")
    return sorted(p.parent.name for p in (out / "skills").glob("*/SKILL.md"))


def codex(*args):
    done = subprocess.run(["codex", "plugin", *args], capture_output=True, text=True, timeout=120)
    if done.returncode:
        sys.exit(f"codex plugin {' '.join(args)} failed:\n{done.stderr or done.stdout}")
    return done.stdout


def install(home):
    target = home / "local-plugins" / NAME
    if target.exists() and not (target / ".claude-plugin" / "plugin.json").is_file():
        sys.exit(f"{target} isn't a copy of this plugin, so it wasn't replaced")
    target.parent.mkdir(parents=True, exist_ok=True)
    # built next to the old copy and swapped in whole, so a failure leaves the old one in place
    with tempfile.TemporaryDirectory(dir=target.parent, prefix=".new-") as tmp:
        new, old = Path(tmp) / "new", Path(tmp) / "old"
        new.mkdir()
        skills = build(new)
        if target.exists():
            target.rename(old)
        new.rename(target)
    known = [line.split(None, 1) for line in codex("marketplace", "list").splitlines()]
    root = next((row[1].strip() for row in known if len(row) == 2 and row[0] == NAME), None)
    if root and Path(root).resolve() != target.resolve():
        codex("marketplace", "remove", NAME)
        root = None
    if not root:
        codex("marketplace", "add", str(target))
    codex("add", f"{NAME}@{NAME}")
    return target, skills


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--build", metavar="FOLDER", help="only build the copy, in this new folder")
    a = ap.parse_args()
    if a.build:
        out = Path(a.build)
        out.mkdir(parents=True)
        print(f"{len(build(out))} skills in {out}")
        return
    if not shutil.which("codex"):
        sys.exit("codex isn't installed")
    target, skills = install(Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex"))
    print(f"Codex now has {len(skills)} {NAME} skills, from {target}. Restart Codex to use them.")


if __name__ == "__main__":
    main()
