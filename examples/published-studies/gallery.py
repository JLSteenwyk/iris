"""Make a standalone reader with embedded records and exports, and a print edition."""

import argparse
import base64
import json
import textwrap
from pathlib import Path

import pymupdf as pdf
from verify import BASE, Proof, audit, data

ROOT = BASE.parents[1]
STUDIES = {
    "yeast": {
        "folio": "01   /   Ecology",
        "question": "Can one cutoff define a specialist?",
        "lede": "In 64 records, the yeast grew on exactly five of 18 carbon sources. The authors’ permutation test classified three as specialists and 61 as standard.",
        "doi": "10.1126/science.adj4503",
        "credit": "Opulente, LaBella et al. (2024). Genomic factors shape carbon and nitrogen metabolic niche breadth across Saccharomycotina yeasts. Science 384, eadj4503.",
        "sourceName": "Figshare data ↗",
        "source": "https://doi.org/10.25452/figshare.plus.22806455.v2",
        "note": "The original Figure 3 workbook has 853 data rows and 852 distinct strain labels. The later data S3_updated.xlsx has 854 rows. This figure uses the original records to match the paper’s class totals. Row numbers preserve the repeated label.",
        "initial": 127,
    },
    "flight": {
        "folio": "02   /   Migration",
        "question": "Which bird flew farthest?",
        "lede": "E7 crossed 11,680 km from Alaska to New Zealand. E8 spent longer under observation, but its signal ended near the Solomon Islands. The longest track and the longest duration belong to different birds.",
        "doi": "10.1098/rspb.2008.1142",
        "credit": "Gill et al. (2009). Extreme endurance flights by landbirds crossing the Pacific Ocean: ecological corridor rather than barrier? Proceedings of the Royal Society B 276, 447–457.",
        "sourceName": "Table 1 ↗",
        "source": "https://pure.rug.nl/ws/portalfiles/portal/14988485/2009ProcRSocBGill.pdf#page=6",
        "note": "The flight pose draws on photographs by Tony Whitehead and Noel Knight in New Zealand Birds Online. The map uses approximate regional markers and Natural Earth land outlines. Each distance is a track estimate. The table does not supply a continuous GPS trace. Both males had external tags and all females had implants, so the two groups cannot isolate a sex effect.",
        "initial": 0,
    },
    "transit": {
        "folio": "03   /   Astronomy",
        "question": "How close to Earth’s density?",
        "lede": "The best estimates for all seven planets fall below Earth’s density. For b and c, the reported uncertainties still allow an Earth-like density. Follow the silhouettes down to their intervals.",
        "doi": "10.3847/PSJ/abd022",
        "credit": "Agol et al. (2021). Refining the Transit-timing and Photometric Analysis of TRAPPIST-1: Masses, Radii, Densities, Dynamics, and Ephemerides. The Planetary Science Journal 2, 1. CC BY 4.0.",
        "sourceName": "Tables 5 & 6 ↗",
        "source": "https://ntrs.nasa.gov/api/citations/20210000129/downloads/Agol_2021_Planet._Sci._J._2_1_Refining.Trappist1.pdf#page=15",
        "note": "The values come from a combined transit-timing and photodynamic analysis. The path is drawn above the center by convention. The illustration uses a common scale within each disc and does not show where the planets were at a single time.",
        "initial": 1,
    },
}


def uri(kind, raw):
    return "data:" + kind + ";base64," + base64.b64encode(raw).decode("ascii")


def printable(out):
    from matplotlib import get_data_path

    fonts = Path(get_data_path()) / "fonts/ttf"
    document = pdf.open()
    for k in STUDIES:
        with pdf.open(BASE / f"figures/{k}.pdf") as d:
            document.insert_pdf(d)
    page = document.new_page(
        width=document[0].rect.width, height=document[0].rect.height
    )
    for key, name in [
        ("body", "DejaVuSans"),
        ("heading", "DejaVuSerif"),
        ("heavy", "DejaVuSans-Bold"),
    ]:
        page.insert_font(fontname=key, fontfile=str(fonts / (name + ".ttf")))

    def put(x, y, s, font="body", size=8, color=(0.04, 0.12, 0.24)):
        n = page.insert_text((x, y), s, fontname=font, fontsize=size, color=color)
        if n != 1:
            raise ValueError(s)

    accent = (0.0, 0.27, 0.53)
    put(15, 19, "IRIS    /    READING NOTES", "heavy", 7.5, accent)
    put(14, 47, "How to read the figures", "heading", 18.9)
    page.draw_line((14, 59), (490, 59), color=accent, width=0.5)
    summaries = [
        "Each symbol stands for one row of the original Figure 3 workbook. Rows 832 and 833 share an identifier. This preserves the published totals of 110 specialists, 648 standard yeasts and 95 generalists. The later supplement contains 854 rows. The cell is schematic.",
        "Distances are track estimates from intermittent satellite fixes. Open diamonds indicate a last signal, which can precede arrival. Table 1 lists Pavuvu for E8. Section 3 describes the Solomon Islands tracks as ending with loss of signal. The globe shows regions only.",
        "Transit depth is the squared radius ratio. Duration runs from first to fourth contact. The offsets are unsigned. The density intervals reproduce the asymmetric uncertainties in Table 6. Their overlap with Earth for b and c leaves composition unresolved.",
    ]
    for i, (study, summary) in enumerate(zip(STUDIES.values(), summaries, strict=True)):
        y = 77 + 99 * i
        put(
            14,
            y,
            f"0{i + 1}    /    "
            + ["Budding yeast", "Bar-tailed godwits", "TRAPPIST-1"][i],
            "heavy",
            9,
        )
        for j, s in enumerate(textwrap.wrap(summary, 106)):
            put(14, y + 14 + 10 * j, s)
        for j, s in enumerate(textwrap.wrap(study["credit"], 110)):
            put(14, y + 49 + j * 9, s, "body", 7.25)
        for x, href, txt in [
            (14, "https://doi.org/" + study["doi"], "doi.org/" + study["doi"]),
            (
                241,
                study["source"],
                [
                    "Figshare     10.25452/figshare.plus.22806455.v2",
                    "See Table 1, page 451",
                    "See Tables 5 and 6, pages 15 and 18",
                ][i],
            ),
        ]:
            put(x, y + 73, txt, "heavy", 7.1, accent)
            page.insert_link(
                {
                    "kind": pdf.LINK_URI,
                    "from": pdf.Rect(x, y + 63, x + 221, y + 76),
                    "uri": href,
                }
            )
    page.draw_line((14, 365), (490, 365), color=accent, width=0.45)
    put(
        14,
        380,
        "New visualizations of published data. AI-assisted original vector drawings. Coastlines by Natural Earth.",
        size=7.4,
    )
    put(
        14,
        392,
        "Iris, Matplotlib and pypubfigs (Steenwyk & Rokas, 2021). Yeast data CC0. Agol et al. adapted under CC BY 4.0.",
        size=7.4,
    )
    put(14, 404, "https://creativecommons.org/licenses/by/4.0/", "body", 7.4, accent)
    page.insert_link(
        {
            "kind": pdf.LINK_URI,
            "from": pdf.Rect(14, 394, 210, 407),
            "uri": "https://creativecommons.org/licenses/by/4.0/",
        }
    )
    document.set_toc(
        [
            [1, k, n]
            for n, k in enumerate(
                ["Budding yeast", "Bar-tailed godwits", "TRAPPIST-1", "Reading notes"],
                1,
            )
        ]
    )
    document.set_metadata(
        {
            "title": "Iris · Three papers, redrawn",
            "subject": "Scientific figures based on published data",
        }
    )
    document.subset_fonts()
    result = document.tobytes(garbage=4, deflate=True, no_new_id=True)
    (out / "Iris-studies.pdf").write_bytes(result)
    return result


def collect(k, *, embed=True):
    d = STUDIES[k].copy()
    p = Proof(k)
    records = data(k)
    if k == "flight":
        records.sort(key=lambda r: -int(r["km"]))
    if k == "yeast":
        records.sort(key=lambda r: int(r["row"]))
    if k == "transit":
        records.sort(key=lambda r: r["planet"])
    for r in records:
        if k == "yeast":
            r["label"] = f"Row {r['row']} · Strain {r['strain']}"
            keys = ["record-" + r["row"]]
        elif k == "flight":
            r["label"] = f"{r['id']} · {int(r['km']):,} km"
            keys = ["km-" + r["id"], "days-" + r["id"]]
        else:
            r["label"] = "TRAPPIST-1 " + r["planet"]
            keys = ["density-" + r["planet"], "silhouette-" + r["planet"]]
        r["points"] = [
            [round(x / 1.78, 5), round(y / 1.49, 5)] for x, y in map(p.center, keys)
        ]
    d["records"] = records
    for ext in ["caption", "alt"]:
        d[ext] = (BASE / f"figures/{k}.{ext}.txt").read_text().strip()
    if not embed:
        return d
    for ext, mime in [
        ("png", "image/png"),
        ("svg", "image/svg+xml"),
        ("pdf", "application/pdf"),
        ("csv", "text/csv;charset=utf-8"),
    ]:
        folder = "data" if ext == "csv" else "figures"
        d[ext] = uri(mime, (BASE / f"{folder}/{k}.{ext}").read_bytes())
    return d


def build(out):
    audit()
    out.mkdir(exist_ok=True, parents=True)
    contents = (BASE / "reader.html").read_text()
    credits = "\n\n".join(
        p.read_text()
        for p in [
            BASE / "README.md",
            ROOT / "LICENSE",
            ROOT / "docs/fonts/dm-sans-LICENSE.txt",
            ROOT / "docs/fonts/newsreader-LICENSE.txt",
        ]
    )
    for label, item in {
        "EXPLORE": (BASE / "explore.js").read_text(),
        "LOGO": uri("image/svg+xml", (ROOT / "brand/iris.svg").read_bytes()),
        "DM": uri("font/woff2", (ROOT / "docs/fonts/dm-sans.woff2").read_bytes()),
        "NEWS": uri("font/woff2", (ROOT / "docs/fonts/newsreader.woff2").read_bytes()),
        "CREDITS": uri("text/plain;charset=utf-8", credits.encode()),
        "PDF": uri("application/pdf", printable(out)),
        "STUDIES": json.dumps(
            {k: collect(k) for k in STUDIES}, ensure_ascii=False
        ).replace("<", r"\u003c"),
    }.items():
        contents = contents.replace("@@" + label + "@@", item)
    (out / "Iris-studies.html").write_text(contents, encoding="utf-8")
    print("Reader and PDF written to", out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    build(parser.parse_args().out)
