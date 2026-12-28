"""Check cross-repository entry points and optionally the static release on GitHub Pages."""

import argparse
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen

BASE = "https://jlsteenwyk.com/iris/"
LEGACY = "scientific-visualization-skills"
ENTRY_POINTS = (
    "README.md",
    "scientific-plotting/SKILL.md",
    "examples/scientific-plotting/README.md",
)


def check_links(root, sibling):
    docs = root / "docs"
    issues = []
    entries = [(p, p.parent.name + ".html#example") for p in (root / "skills").glob("*/SKILL.md")]
    if not entries:
        raise ValueError("Run from the Iris checkout, or supply --iris PATH.")
    if sibling:
        entries.extend((sibling / name, None) for name in ENTRY_POINTS)
    for path, expected in entries:
        if not path.is_file():
            issues.append(f"Missing entry point {path}")
            continue
        text = path.read_text(encoding="utf-8")
        links = re.findall(r"\]\((https://[^)\s]+)\)", text)
        if expected and BASE + expected not in links:
            issues.append(f"{path} needs {BASE}{expected}")
        for url in links:
            target = urlsplit(url)
            if (
                target.hostname in ("jlsteenwyk.com", "www.jlsteenwyk.com", "github.com")
                and LEGACY in target.path.lower()
            ):
                issues.append(f"{path} still points to {url}")
            if url.startswith(BASE):
                rel = target.path.removeprefix("/iris/")
                file = (docs / (rel or ".")).resolve()
                if file.is_dir():
                    file /= "index.html"
                if not file.is_relative_to(docs.resolve()) or not file.is_file():
                    issues.append(f"{path} has no destination for {url}")
                elif (
                    target.fragment
                    and file.suffix == ".html"
                    and f'id="{target.fragment}"' not in file.read_text(encoding="utf-8")
                ):
                    issues.append(f"{path} has a missing anchor in {url}")
    return issues


def check_public(file, docs):
    rel = file.relative_to(docs).as_posix().removesuffix("index.html")
    url = BASE + rel
    try:
        with urlopen(url, timeout=20) as response:
            if response.status != 200 or response.url != url:
                return f"{url} returned {response.status} at {response.url}"
            if response.read(file.stat().st_size + 1) != file.read_bytes():
                return f"{url} differs from the local release"
    except OSError as error:
        return f"{url} could not be verified ({error})"
    return None


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--iris", type=Path, default=Path.cwd())
    cli.add_argument("--science-skills", type=Path)
    cli.add_argument("--live", action="store_true", help="Also fetch the published Iris site.")
    args = cli.parse_args()
    issues = check_links(args.iris, args.science_skills)
    print("Checked skill links" + (" and science-skills" if args.science_skills else " only"))
    if args.live:
        docs = args.iris / "docs"
        files = [
            p
            for p in docs.rglob("*")
            if p.is_file()
            and p.suffix
            in {
                ".html",
                ".webp",
                ".mp4",
                ".vtt",
                ".jpg",
                ".png",
                ".js",
                ".css",
                ".xml",
                ".txt",
                ".zip",
                ".pdf",
                ".pptx",
                ".csv",
                ".svg",
                ".json",
                ".woff2",
            }
        ]
        with ThreadPoolExecutor(4) as pool:
            results = list(pool.map(lambda file: check_public(file, docs), files))
        print(f"{results.count(None)} of {len(files)} public files matched.")
        issues += [message for message in results if message]
    for issue in issues:
        print(issue, file=sys.stderr)
    return int(bool(issues))


if __name__ == "__main__":
    sys.exit(main())
