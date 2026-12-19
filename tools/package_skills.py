"""Make a compact skills archive from committed sources, with versioned example links."""

import argparse
import io
import re
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = "JLSteenwyk/scientific-visualization-skills"
PREFIX = "Scientific-visualization-skills/"
FILES = (
    "brand",
    "skills",
    ".claude-plugin",
    "LICENSE",
    "CITATION.cff",
    "CREDITS.md",
    "tools/skills-readme.md",
)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def build(path):
    if path.suffix.lower() != ".zip" or path.is_symlink() or path.exists():
        raise ValueError("Choose an unused .zip output path.")
    if git("rev-parse", "--show-prefix").strip():
        raise ValueError("Build from the scientific-visualization-skills checkout.")
    commit = git("rev-parse", "--verify", "HEAD").decode().strip()
    source = io.BytesIO(git("archive", "--format=zip", commit, "--", *FILES))
    result = io.BytesIO()
    with zipfile.ZipFile(source) as src, zipfile.ZipFile(result, "w") as dst:
        for info in src.infolist():
            if info.is_dir():
                continue
            data = src.read(info)
            name = info.filename
            if name == "CREDITS.md":
                # The compact package omits the gallery and studies. Keep credit links usable.
                data = re.sub(
                    r"\]\((examples|docs|tools)/",
                    rf"](https://github.com/{REPO}/tree/{commit}/\1/",
                    data.decode("utf-8"),
                ).encode("utf-8")
            if name == "tools/skills-readme.md":
                name = "README.md"
            info.filename = PREFIX + name
            dst.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
        revision = zipfile.ZipInfo(PREFIX + "REVISION.txt", info.date_time)
        dst.writestr(revision, f"{REPO}\n{commit}\n")
    with zipfile.ZipFile(result) as final:
        if final.testzip() is not None:
            raise ValueError("Archive failed its integrity check.")
        for name in ("LICENSE", "README.md", "CREDITS.md", ".claude-plugin/plugin.json"):
            final.getinfo(PREFIX + name)
        count = sum(name.endswith("/SKILL.md") for name in final.namelist())
        if count < 1:
            raise ValueError("No skills found.")
    with path.open("xb") as out:
        out.write(result.getbuffer())
    print(f"Packaged {count} skills from {commit} into {path}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New .zip file in an existing folder")
    try:
        build(parser.parse_args().output)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error)) from error
