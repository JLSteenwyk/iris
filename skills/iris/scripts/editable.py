"""Optional native PowerPoint export for Iris's single-axis vector canvas.

Convert the same transformed paths as the print figure to DrawingML. Do not
silently flatten unsupported artists. The PDF remains the print reference.
"""

from matplotlib.colors import to_hex, to_rgba
from matplotlib.lines import Line2D
from matplotlib.path import Path
from matplotlib.text import Text
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Mm, Pt


def rgb(color):
    return RGBColor.from_string(to_hex(color)[1:].upper())


def text_box(slide, canvas, item):
    if item.get_rotation():
        raise ValueError("PowerPoint needs horizontal text in this template.")
    x, y = item.get_position()
    size = item.get_fontsize()
    align = item.get_ha()
    extent = item.get_window_extent(canvas.fig.canvas.get_renderer())
    w = extent.width / canvas.fig.dpi * 25.4 + 1
    h = size * 25.4 / 72 * 1.15 * len(item.get_text().splitlines())
    left = x - {"left": 0, "center": w / 2, "right": w}[align]
    box = slide.shapes.add_textbox(Mm(left), Mm(y - h / 2), Mm(w), Mm(h))
    tf = box.text_frame
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.word_wrap = False
    tf.margin_top = tf.margin_bottom = tf.margin_left = tf.margin_right = 0
    tf.text = item.get_text()
    for para in tf.paragraphs:
        para.alignment = {
            "center": PP_ALIGN.CENTER,
            "right": PP_ALIGN.RIGHT,
            "left": PP_ALIGN.LEFT,
        }[align]
        para.space_after = para.space_before = Pt(0)
        for run in para.runs:
            f = run.font
            f.size = Pt(size)
            f.name = canvas.s.font
            f.bold = item.get_weight() == "bold"
            f.italic = item.get_style() == "italic"
            f.color.rgb = rgb(item.get_color())
    return box


def node(parent, kind, **attrs):
    child = OxmlElement("a:" + kind)
    for k, v in attrs.items():
        child.set(k, str(v))
    parent.append(child)
    return child


def vector(slide, canvas, item):
    line = isinstance(item, Line2D)
    if line and item.get_marker() not in (None, "None", ""):
        raise ValueError("Export a marker as a vector patch.")
    stroke = to_rgba(item.get_color() if line else item.get_edgecolor())
    fill = to_rgba("none" if line else item.get_facecolor())
    if any(c[3] not in (0, 1) for c in [stroke, fill]):
        raise ValueError("Use opaque strokes and fills in the editable master.")
    # Resolve artist transforms first, including ellipse rotation and Bézier control points.
    path = (
        item.get_path()
        .transformed(item.get_transform())
        .transformed(canvas.ax.transData.inverted())
    )
    bounds = path.get_extents()
    w, h = max(1, Mm(bounds.width)), max(1, Mm(bounds.height))
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Mm(bounds.x0), Mm(bounds.y0), w, h
    )
    pr = shape._element.spPr
    geom = OxmlElement("a:custGeom")
    pr.replace(pr.find(qn("a:prstGeom")), geom)
    shape._element.remove(shape._element.find(qn("p:style")))
    for name in ["avLst", "gdLst", "ahLst", "cxnLst"]:
        node(geom, name)
    node(geom, "rect", l="l", t="t", r="r", b="b")
    commands = node(
        node(geom, "pathLst"), "path", w=w, h=h, fill="norm" if fill[3] else "none"
    )
    names = {
        Path.MOVETO: "moveTo",
        Path.LINETO: "lnTo",
        Path.CURVE3: "quadBezTo",
        Path.CURVE4: "cubicBezTo",
    }
    for coords, code in path.iter_segments(simplify=False, curves=True):
        if code == Path.CLOSEPOLY:
            node(commands, "close")
        else:
            part = node(commands, names[code])
            for x, y in coords.reshape(-1, 2):
                node(part, "pt", x=Mm(x - bounds.x0), y=Mm(y - bounds.y0))
    if fill[3]:
        shape.fill.solid()
        shape.fill.fore_color.rgb = rgb(fill)
    else:
        shape.fill.background()
    if stroke[3] and item.get_linewidth():
        shape.line.color.rgb = rgb(stroke)
        shape.line.width = Pt(item.get_linewidth())
        if line and item.is_dashed():
            shape.line.dash_style = MSO_LINE_DASH_STYLE.DASH
        node(pr.find(qn("a:ln")), "round")
    else:
        shape.line.fill.background()
    return shape


def save(p, dest, *, caption="", alt=""):
    doc = Presentation()
    if min(p.w, p.h) < 25.4:
        raise ValueError("Native slides need ≥25.4 mm on both axes.")
    if p.ax.images or p.ax.collections:
        raise ValueError("Use the PDF/SVG for raster or collection layers.")
    doc.slide_width, doc.slide_height = Mm(p.w), Mm(p.h)
    slide = doc.slides.add_slide(doc.slide_layouts[6])
    # Keep the scientific context with the slide even when it leaves the project folder.
    if caption or alt:
        notes = [caption, "Alt text\n" + alt if alt else ""]
        slide.notes_slide.notes_text_frame.text = "\n\n".join(filter(None, notes))
    pending = []
    names = []
    texts = []

    def group():
        if pending:
            slide.shapes.add_group_shape(pending).name = title
            pending.clear()

    title = "Row labels"
    items = [*p.ax.lines, *p.ax.patches, *p.ax.texts]
    for item in sorted(items, key=lambda obj: obj.get_zorder()):
        gid = item.get_gid() or ""
        if gid.startswith("row-keys-"):
            group()
            title = "Row labels " + gid.rsplit("-", 1)[-1]
        if gid.startswith("panel-"):
            group()
            title = "Panel " + gid[6:]
        if isinstance(item, Text):
            obj = text_box(slide, p, item)
            texts.append(item.get_text())
            name = gid or item.get_text()
        else:
            obj = vector(slide, p, item)
            name = gid or f"Path {len(names) + 1}"
        obj.name = name
        pending.append(obj)
        names.append(name)
    group()
    doc.save(dest)
    # Reopen the saved package, including the nested shapes, before returning it.
    read = Presentation(dest)
    saved = [
        child for group_shape in read.slides[0].shapes for child in group_shape.shapes
    ]
    if [s.name for s in saved] != names or [
        s.text for s in saved if s.has_text_frame and s.text
    ] != texts:
        raise ValueError("PowerPoint object or label round trip failed.")
    return {
        "text_boxes": len(texts),
        "paths": len(names) - len(texts),
        "groups": len(read.slides[0].shapes),
    }
