"""Build a portable, offline view of one or two paired-profile proofs."""

import base64
import json
from pathlib import Path
from xml.etree import ElementTree as ET

TEMPLATE = Path(__file__).resolve().parents[1] / "assets/profile.html"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def image(data, kind="svg+xml"):
    return f"data:image/{kind};base64," + base64.b64encode(data).decode("ascii")


def models(folder):
    """Isolate each calibrated path group using its exact tip and margin landmarks."""
    root = ET.parse(folder / "figure.svg")
    src = []
    for part in read(folder / "art.json"):
        if part["component"] != "organ":
            continue
        group = root.find(f".//*[@id='{part['svg_id']}']")
        for node in group.iter():
            node.attrib.pop("clip-path", None)
        points = part["landmarks_mm"]
        x, y = points["base"][0], points["top"][1]
        bounds = x, y, points["tip"][0] - x, points["bottom"][1] - y
        box = " ".join(str(v * 72 / 25.4) for v in bounds)
        svg = ET.Element(
            "{http://www.w3.org/2000/svg}svg", viewBox=box, preserveAspectRatio="none"
        )
        svg.append(group)
        src.append(image(ET.tostring(svg)))
    return src[::-1]  # field order


def build(folder, cfg, rows):
    opt = cfg["paired_profile"]
    book = read(folder / "manifest.json")
    images = []
    for path in (folder, folder / "alternate"):
        if not path.is_dir():
            continue
        proof = read(path / "manifest.json")
        images.append(
            {
                "w": proof["width_mm"],
                "h": proof["height_mm"],
                "src": image((path / "figure.svg").read_bytes()),
                "marks": [
                    [m["x_mm"], m["y_mm"], m["key"]] for m in read(path / "marks.json")
                ],
            }
        )
    key = cfg["id"]
    flowers = "iris_widths" in cfg and book["role"] == "hybrid"
    data = {
        "logo": image((TEMPLATE.parent / "iris.png").read_bytes(), "png"),
        "question": cfg.get("question", f"{opt['measure']} by {opt['group']}"),
        "source": cfg["source"],
        "simulated": cfg.get("simulated", False),
        "caption": (folder / "figure.caption.txt")
        .read_text(encoding="utf-8")
        .removesuffix("\n")
        .removesuffix(cfg["source"])
        .strip(),
        "alt": (folder / "figure.alt.txt").read_text(encoding="utf-8").strip(),
        "focus": book.get("focus"),
        "italic": opt.get("italic", False),
        "models": models(folder) if flowers else [],
        "profiles": images,
        "labels": opt["labels"],
        "unit": opt["unit"],
        "subject": "Flower" if flowers else key,
        "rows": [
            [
                row[key],
                row[opt["group"]],
                *[row[f] for f in opt["fields"]],
                *([row[f] for f in cfg["iris_widths"]] if flowers else []),
            ]
            for row in rows
        ],
        "diff": {
            m["key"]: m["value"]
            for m in read(folder / "marks.json")
            if m["series"] == 2
        },
    }
    # User input is text, even when a field contains markup or a closing script tag.
    encoded = json.dumps(data, ensure_ascii=True, allow_nan=False).replace(
        "<", r"\u003c"
    )
    text = TEMPLATE.read_text(encoding="utf-8").replace("__IRIS_PROOF__", encoded)
    (folder / "index.html").write_text(text, encoding="utf-8")
    return [TEMPLATE, TEMPLATE.parent / "iris.png", Path(__file__)]
