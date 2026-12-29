"""Build a portable study kit from the current committed version in a Git checkout."""

import argparse
import io
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from memory_privacy import check_archive

ATLAS = Path("examples/scientific-plotting/atlas")
SCRIPTS = Path("skills/iris/scripts")
SOURCES = (
    "brand",
    "skills",
    ".claude-plugin",
    "examples",
    "docs",
    "tools",
    "tests",
    "LICENSE",
    "CREDITS.md",
    "CONTRIBUTING.md",
    "CITATION.cff",
    "README.md",
)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def build(dest):
    dest = dest.absolute()
    if dest.suffix.lower() != ".zip" or dest.exists() or dest.is_symlink():
        raise ValueError("Choose an unused .zip output path.")
    if not dest.parent.is_dir():
        raise ValueError("Choose an existing parent folder.")
    # Package only the named repository trees at a specific revision. Never collect
    # a workspace recursively or include untracked studies, local caches or .git.
    if git("rev-parse", "--show-prefix").strip():
        raise ValueError("Run from a checkout of the Iris repository.")
    commit = git("rev-parse", "--verify", "HEAD").decode("ascii").strip()
    print("Building from committed files at", commit, flush=True)
    with tempfile.TemporaryDirectory(dir=dest.parent, prefix=".studio-") as temp:
        tmp = Path(temp)
        kit = tmp / "Iris"
        with zipfile.ZipFile(
            io.BytesIO(git("archive", "--format=zip", commit, "--", *SOURCES))
        ) as source:
            source.extractall(kit)

        def run(script, *options):
            subprocess.run([sys.executable, "-B", script, *options], cwd=kit, check=True)

        run(ATLAS / "render.py", tmp / "gallery")
        run(ATLAS / "check_projects.py", tmp / "gallery")
        shutil.copyfile(tmp / "gallery/index.html", kit / "Gallery.html")
        demo = Path("examples/memory/demo.py")
        if (kit / demo).is_file():
            run(demo, "--out", "memory")
        run(SCRIPTS / "paper.py", "init", "study")
        run(SCRIPTS / "paper.py", "build", "study/paper.json", "--out", "manuscript")
        run(SCRIPTS / "paper.py", "audit", "manuscript", "--project", "study/paper.json")
        run(
            SCRIPTS / "compose.py", "--journal", "nature", "--width-mm", "89", "--out", "comparison"
        )
        run(SCRIPTS / "paper.py", "audit", "comparison")
        run(ATLAS.parent / "benchmark/author/seal.py")
        run(
            ATLAS.parent / "benchmark/botany/answers/check.py",
            ATLAS.parent / "benchmark/botany/proof/differences.csv",
        )
        run(
            ATLAS.parent / "benchmark/botany/verify.py",
            ATLAS.parent / "benchmark/botany/brief/maize.csv",
            ATLAS.parent / "benchmark/botany/proof",
        )
        run(ATLAS.parent / "iris/verify.py")
        for width in ("89", "183"):
            run(SCRIPTS.parent / "templates/joint/verify.py", ATLAS.parent / "iris/joint" / width)
        run(SCRIPTS.parent / "templates/leaf-series/verify.py", ATLAS.parent / "leaves/proof")
        run(ATLAS.parent / "three-studies/check.py")
        run(Path("tests/test_exports.py"))
        run(Path("tests/test_joint.py"))
        run(Path("tests/test_colors.py"))
        landing = kit / "Start-here.html"
        shutil.copyfile(kit / ATLAS / "start.html.in", landing)
        for url in re.findall(r'(?:href|src)="([^"]+)"', landing.read_text(encoding="utf-8")):
            path, _, anchor = url.partition("#")
            destination = kit / path
            if not destination.is_file() or (
                anchor and f'id="{anchor}"' not in destination.read_text(encoding="utf-8")
            ):
                raise ValueError(f"Missing startup file {url}.")
        (kit / "REVISION.txt").write_text(
            f"JLSteenwyk/iris\n{commit}\n", encoding="utf-8"
        )
        packed = tmp / "ready.zip"
        with zipfile.ZipFile(packed, "w", compression=zipfile.ZIP_DEFLATED) as z:
            for p in sorted(kit.rglob("*")):
                if p.is_file():
                    z.write(p, p.relative_to(tmp))
        with zipfile.ZipFile(packed) as z:
            check_archive(z)
            if z.testzip() is not None:
                raise ValueError("Archive validation failed.")
        with dest.open("xb") as file, packed.open("rb") as data:
            shutil.copyfileobj(data, file)
    print("Unzip", dest, "and open Iris/Start-here.html.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New .zip file in an existing folder")
    try:
        build(parser.parse_args().output)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error)) from error
