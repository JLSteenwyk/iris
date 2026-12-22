"""Add a readable first view and data sources to the three hosted readers."""

import html
import json
from pathlib import Path

from cns_gallery import FLOWER, LICENSE
from methods import FLOWERS

ROOT = Path(__file__).resolve().parents[1]
IRIS_CSV = ROOT / "skills/iris/templates/joint/iris.csv"
READERS = {
    "flowers.html": (
        "iris",
        "Sepal and petal length in 150 iris flowers",
        "In the UCI Iris dataset, sepal length exceeds petal length in all 150 flowers. Explore the paired differences, measured outlines and two print widths.",
    ),
    "joint.html": (
        "show-individuals",
        "Overlapping points in the UCI Iris dataset",
        "Trace 150 flowers at 123 distinct length pairs and 98 width pairs. Check how the second scatterplot separates ties and download the measurements.",
    ),
    "vision/": (
        "colorblind-friendly",
        "Color vision simulation for scientific line charts",
        "Compare simulated growth curves with and without redundant symbols. Follow two plants through a tie in grayscale and three color vision simulations.",
    ),
}
PLOTS = {
    "flowers.html": [("images/flowers-1640.webp", FLOWER.alt)],
    "joint.html": [
        (
            "images/183-figure-1640.webp",
            "Linked plots show 150 flowers at 123 length pairs and 98 width pairs.",
        )
    ],
    "vision/": [
        (
            "vision/before-original.png",
            "Four simulated growth curves rely on color alone. Two plants overlap at day seven.",
        ),
        (
            "vision/after-original.png",
            "A square and a triangle identify L2 and L3 at their shared 14 mm measurement.",
        ),
    ],
}


def iris_data(base):
    """A single extract and dataset identity are shared by both interactive views."""
    url = base + "flowers.html#measurements"
    return {
        "@type": "Dataset",
        "@id": url,
        "url": url,
        "name": "UCI Iris measurements for 150 individual flowers",
        "description": "Corrected sepal and petal lengths and widths in centimetres for three species, with assigned record IDs and standardized species names.",
        "license": LICENSE,
        "isBasedOn": FLOWERS[1],
        "creditText": FLOWERS[0],
        "variableMeasured": [
            "Sepal length (cm)",
            "Sepal width (cm)",
            "Petal length (cm)",
            "Petal width (cm)",
            "Species",
        ],
        "distribution": {
            "@type": "DataDownload",
            "encodingFormat": "text/csv",
            "contentUrl": base + "iris.csv",
        },
    }


def hosted_view(path, original, parent):
    """Do not introduce network dependencies into the standalone HTML exports."""
    styles = ""
    footer = f'<p><a href="{parent.path}">Read the Iris study · {html.escape(parent.title.removesuffix(" | Iris"))}</a></p>'
    if path == "vision/":
        styles = "nav{display:none!important}"
        first, second = PLOTS[path]
        original = original.replace(
            'alt="Input figure in original color"', f'alt="{first[1]}"'
        ).replace(
            '<a><img alt="Revised figure">',
            f'<a href="after-original.png"><img src="after-original.png" alt="{second[1]}">',
        )
        footer = """<p>In this simulated example, L2 and L3 both reach 14 mm on day seven. By day twelve L2 reaches 18 mm and L3 falls to 9 mm. Follow the square and triangle in the <a href="after-gray.png">grayscale revision</a>.</p>
<p><a href="../colorblind-friendly.html#method">How to check a line chart</a> · <a href="../colorblind-friendly.html#simulator">Simulate color vision with your own image</a></p>"""
    else:
        src, alt = PLOTS[path][0]
        if path == "flowers.html":
            start = original.index('<script id="data" type="application/json">')
            data = json.loads(
                original[start:].split(">", 1)[1].split("</script>", 1)[0]
            )
            for field in ("question", "source", "caption"):
                original = original.replace(
                    f'id="{field}">', f'id="{field}">{html.escape(data[field])}', 1
                )
            original = (
                original.replace("document.title='Iris · '+d.question;", "")
                .replace(
                    '<img id="plot" alt=""', f'<img id="plot" src="{src}" alt="{alt}"'
                )
                .replace('<img id="logo"', '<img id="logo" src="emblem.svg"')
            )
            # Allow self-hosted previews and the site's existing analytics only on the website.
            original = original.replace(
                "img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline';",
                "img-src data: 'self' https://*.google-analytics.com; style-src 'unsafe-inline'; "
                "script-src 'unsafe-inline' 'self' https://www.googletagmanager.com; "
                "connect-src https://*.google-analytics.com https://*.analytics.google.com https://*.googletagmanager.com;",
            )
            styles = (
                "aside,#mobile,#widths,figcaption{display:none!important}"
                "article{display:block!important;max-width:1050px;margin:auto}#stage{cursor:auto}"
                "@media(max-width:650px){#frame{display:none}}"
                "@media(min-width:651px){.narrow-proof{display:none}}"
            )
            original = original.replace(
                '<div id="frame">',
                f'<noscript><img class="narrow-proof" src="images/flowers-89-1640.webp" alt="{alt}" style="width:100%;height:auto"></noscript><div id="frame">',
            )
            footer = '<p><a href="joint.html">Trace the same flowers across two scatterplots</a> · <a href="cns.html#flowers">Iris CNS collection</a></p>'
        else:
            original = original.replace(
                '<p id="summary"></p>', f'<p id="summary">{READERS[path][2]}</p>'
            ).replace(
                '<div id="plots">',
                f'<noscript><picture><source media="(max-width:650px)" srcset="images/89-figure-1640.webp"><img src="{src}" alt="{alt}" style="display:block;width:100%;height:auto"></picture></noscript><div id="plots">',
            )
            styles = ".controls,#plots,.scroll,#legend,#status,details,section~p{display:none!important}"
            original = original.replace(
                '<div class="controls">',
                '<noscript><p>Flowers 102, 115 and 143 share both lengths. Only 102 and 143 also share both widths. Use the CSV below to compare the four measurements.</p></noscript><div class="controls">',
                1,
            )
            footer += '<p><a href="flowers.html">Compare sepal and petal length within each flower</a></p>'
        footer = (
            f"""<p id="measurements"><a href="iris.csv" download>Download 150 flower records (CSV)</a> · <a href="{FLOWERS[1]}">{FLOWERS[0]}</a> · <a href="{LICENSE}">CC BY 4.0</a></p>"""
            + footer
        )
    return original.replace(
        "</style>", f"</style>\n<noscript><style>{styles}</style></noscript>", 1
    ).replace("</footer>", footer + "</footer>", 1)
