"""Inspect an explicitly chosen proof without retaining its pixels, paths, or labels."""

import hashlib
import io
import math
import re
from pathlib import Path
from urllib.parse import urlsplit

from . import store
from .policy import TASKS, require, schema

STRUCTURES = (
    "paired",
    "nested",
    "longitudinal",
    "groups",
    "matrix",
    "intervals",
    "diagram",
    "mixed",
)
AUDIENCES = ("specialist", "general", "teaching")
FEATURES = {
    "reading": ("across", "down", "parallel"),
    "density": ("open", "balanced", "dense"),
    "labeling": ("key", "direct", "mixed"),
    "illustration": ("above", "below", "beside", "inset", "integrated", "none"),
    "hierarchy": ("evidence", "subject", "even"),
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def alias(name):
    require(
        isinstance(name, str) and re.fullmatch("[a-zA-Z0-9][a-zA-Z0-9_-]{0,39}", name),
        "Use a short, non-sensitive reference alias.",
    )


def context(task, structure, audience, width):
    require(
        isinstance(task, str)
        and task in TASKS
        and structure in STRUCTURES
        and audience in AUDIENCES
        and type(width) in (int, float)
        and 10 <= width <= 2000,
        "Check task, structure, audience and final width in mm.",
    )


def link(value):
    require(
        isinstance(value, str)
        and 10 <= len(value) <= 512
        and re.fullmatch(r"https://[A-Za-z0-9.-]+/[A-Za-z0-9._~()/+,;:-]+", value)
        and re.fullmatch(
            r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}",
            urlsplit(value).netloc.lower(),
        )
        and not urlsplit(value).netloc.lower().endswith((".local", ".localhost", ".internal"))
        and ".." not in value,
        "Use a public HTTPS paper or figure link without credentials, queries or fragments.",
    )
    return digest(value.encode())


def validate_reference(uid, ref):
    schema(ref, ("name", "task", "structure", "audience", "width_mm", "features", "source"))
    alias(ref["name"])
    context(ref["task"], ref["structure"], ref["audience"], ref["width_mm"])
    source = ref["source"]
    schema(source, ("kind", "digest", "url"))
    require(
        source["kind"] in ("paper", "proof", "image")
        and isinstance(source["digest"], str)
        and re.fullmatch("[a-f0-9]{64}", source["digest"])
        and uid == "ref-" + source["digest"][:16],
        "Invalid reference identity.",
    )
    if source["kind"] == "paper":
        require(link(source["url"]) == source["digest"], "Reference link changed.")
    elif source["url"] is not None:
        link(source["url"])  # Optional public citation supplied alongside a local preview.
    require(isinstance(ref["features"], dict), "Invalid features.")
    for key, entry in ref["features"].items():
        schema(entry, ("value", "basis"))
        require(
            key in FEATURES
            and entry["value"] in FEATURES[key]
            and entry["basis"] in ("user", "estimate", "recipe", "geometry"),
            "Invalid design feature.",
        )


def annotate(features, pairs):
    seen = set()
    for pair in pairs:
        key, _, value = pair.partition("=")
        require(key in FEATURES and key not in seen, "Specify each listed feature at most once.")
        seen.add(key)
        if value == "unknown":
            features.pop(key, None)
        else:
            require(value in FEATURES[key], f"Choose {key} from {FEATURES[key]}.")
            features[key] = {"value": value, "basis": "user"}


def thumbnail(path):
    """Bound decoding to a static raster. Flatten on white and discard all metadata."""
    from PIL import Image

    require(
        path.is_file() and not path.is_symlink() and path.stat().st_size <= 32_000_000,
        "Select one PNG or JPEG up to 32 MB.",
    )
    with path.open("rb") as src:
        data = src.read(32_000_001)
    require(len(data) <= 32_000_000, "Select one PNG or JPEG up to 32 MB.")
    try:
        with Image.open(io.BytesIO(data), formats=("PNG", "JPEG")) as image:
            require(
                image.width * image.height <= 24_000_000 and image.n_frames == 1,
                "Use a single image up to 24 megapixels.",
            )
            image.thumbnail((840, 560))
            rgba = image.convert("RGBA")
            clean = Image.new("RGB", image.size, "white")
            clean.paste(rgba, mask=rgba.getchannel("A"))
    except (OSError, Image.DecompressionBombError) as exc:
        raise ValueError("Unsupported raster. Export a static PNG or JPEG.") from exc
    return digest(data), clean


def estimated(image):
    # These are weak composition hints. Never classify an organism, group or value.
    gray = image.convert("L").resize((80, 80))
    ink = sum(gray.histogram()[:225]) / 6400
    return {
        "density": "open" if ink < 0.075 else "balanced" if ink < 0.20 else "dense",
        "reading": "across" if image.width > image.height * 1.2 else "down",
    }


def arrangement(art, marks):
    """Use disjoint spans of landmark and mark centers. Abstain on ambiguous geometry."""
    require(isinstance(art, list) and isinstance(marks, list), "Invalid proof geometry.")
    anchors = []
    for part in art:
        require(
            isinstance(part, dict) and isinstance(part.get("landmarks_mm"), dict),
            "Invalid drawing landmarks.",
        )
        # A map feature can have an intentionally absent directional endpoint.
        anchors.extend(xy for xy in part["landmarks_mm"].values() if xy is not None)
    points = [[m["x_mm"], m["y_mm"]] for m in marks]
    if not anchors or not points:
        return None
    for xy in anchors + points:
        require(
            isinstance(xy, list)
            and len(xy) == 2
            and all(type(v) in (float, int) and 0 <= v <= 10000 and math.isfinite(v) for v in xy),
            "Invalid landmark or observation coordinate.",
        )
    ax, ay = zip(*anchors, strict=True)
    mx, my = zip(*points, strict=True)
    above, below = max(ay) < min(my), min(ay) > max(my)
    side = max(ax) < min(mx) or min(ax) > max(mx)
    if side and (above or below):
        return None  # A diagonal offset alone doesn't establish a reading order.
    if side:
        return "beside"
    if above or below:
        return "above" if above else "below"
    return None


def from_proof(path, fingerprint):
    manifest = store.read_json(path / "manifest.json")
    require(
        isinstance(manifest, dict)
        and isinstance(manifest.get("files"), dict)
        and manifest["files"].get("figure.png") == fingerprint,
        "The selected PNG does not match its proof manifest.",
    )
    files = manifest["files"]

    def checked(name, limit=store.MAX_BYTES):
        require(isinstance(files[name], str), "Missing proof descriptor digest.")
        return store.read_json(path / name, limit, expected=files[name])

    hints = {}
    if {"art.json", "marks.json"} <= files.keys():
        position = arrangement(checked("art.json"), checked("marks.json"))
        if position:
            hints["illustration"] = {"value": position, "basis": "geometry"}
            hints["reading"] = {
                "value": "across" if position == "beside" else "down",
                "basis": "estimate",
            }
    if manifest.get("family") == "mechanism":
        order = manifest.get("design")
        if order in ("evidence", "mechanism", "integrated"):
            hierarchy = {
                "integrated": "even",
                "mechanism": "subject",
                "evidence": "evidence",
            }[order]
            hints["hierarchy"] = {"value": hierarchy, "basis": "recipe"}
    if manifest.get("role") == "results":
        hints["hierarchy"] = {"value": "evidence", "basis": "recipe"}
        if "art.json" not in files:
            hints["illustration"] = {"value": "none", "basis": "recipe"}
    if "appearance.json" in files:
        from .render import replay

        snapshot = checked("appearance.json", 8192)
        require(
            isinstance(snapshot, dict) and manifest.get("appearance", snapshot) == snapshot,
            "Appearance does not match the proof manifest.",
        )
        choices = replay(snapshot, snapshot["task"], manifest["journal"])["choices"]
        if "labels" in choices:
            hints["labeling"] = {"value": choices["labels"], "basis": "recipe"}
    return hints


def candidate(args):
    context(args.task, args.structure, args.audience, args.width_mm)
    features = {}
    if args.input.startswith("https://"):
        require(not args.citation, "Use one public link for a paper reference.")
        source = {"kind": "paper", "digest": link(args.input), "url": args.input}
    else:
        path = Path(args.input)
        require(not path.is_symlink(), "Choose a regular local image or proof directory.")
        proof = path.is_dir()
        fingerprint, image = thumbnail(path / "figure.png" if proof else path)
        source = {
            "kind": "proof" if proof else "image",
            "digest": fingerprint,
            "url": args.citation,
        }
        for key, value in estimated(image).items():
            features[key] = {"value": value, "basis": "estimate"}
        if proof:
            features.update(from_proof(path, fingerprint))
    annotate(features, args.feature)
    uid = "ref-" + source["digest"][:16]
    ref = {
        "name": args.name,
        "task": args.task,
        "structure": args.structure,
        "audience": args.audience,
        "width_mm": args.width_mm,
        "features": features,
        "source": source,
    }
    validate_reference(uid, ref)
    return uid, ref
