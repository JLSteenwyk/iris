"""Build the website and independently installable skill icons from the two iris drawings."""

from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
BRAND = ROOT / "brand"
DARK = {"#214cc3": "#bbccff", "#153995": "#849ffc", "#ed9515": "#ffc052"}


def output(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_bytes() != data:
        path.write_bytes(data)


def png(source, size, *, tile=False):
    """Rasterize the paths at the final resolution, with safe space for app masks."""
    if tile:
        flower = source.split(">", 1)[1].split("</svg>")[0]
        source = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="150" height="150" viewBox="0 0 150 150">'
            '<rect width="150" height="150" fill="#faf9f4"/>'
            f'<g transform="translate(15 15)">{flower}</g></svg>'
        )
    with pymupdf.open(stream=source.encode(), filetype="svg") as doc:
        page = doc[0]
        scale = size / page.rect.width
        pix = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=not tile)
        assert pix.width == pix.height == size
        return pix.tobytes("png")


def build():
    full = (BRAND / "iris.svg").read_text(encoding="utf-8")
    small = (BRAND / "iris-small.svg").read_text(encoding="utf-8")
    reverse = full
    rules = []
    for light, dark in DARK.items():
        reverse = reverse.replace(light, dark)
        rules.append(f'[fill="{light}"]{{fill:{dark}}}')
    media = "<style>@media (prefers-color-scheme:dark){" + "".join(rules) + "}</style>"
    tiny = small.replace(">", ">\n  " + media, 1).encode()
    output(BRAND / "iris-dark.svg", reverse.encode())
    output(BRAND / "iris.png", png(full, 1024))
    output(ROOT / ".claude-plugin/icon.png", png(full, 1024, tile=True))
    output(ROOT / "docs/iris-logo.svg", full.encode())
    output(ROOT / "docs/emblem.svg", tiny)
    output(ROOT / "docs/icon.png", png(full, 192, tile=True))
    # A single skill can be installed without the repository or any of its siblings.
    large = png(full, 256, tile=True)
    for skill in sorted((ROOT / "skills").glob("*/SKILL.md")):
        output(skill.parent / "assets/iris-small.svg", tiny)
        output(skill.parent / "assets/iris.png", large)


if __name__ == "__main__":
    build()
