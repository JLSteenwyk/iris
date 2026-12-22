"""Practical answers for the gallery. Keep the data, findings and prompts in cases.py."""

from dataclasses import dataclass

from cns_gallery import PAPERS as COMPARISONS

# The corresponding transformations and licenses are documented in CREDITS.md.
MAIZE = (
    "Darwin (1876), table XCVII",
    "https://darwin-online.org.uk/converted/pdf/1876_Fertilisation_F1249.pdf#page=251",
)
FLOWERS = ("Fisher, UCI Iris (1936)", "https://doi.org/10.24432/C56C76")
LEAVES = ("Silva and Marçal, UCI Leaf (2013)", "https://doi.org/10.24432/C53C78")
PENGUINS = (
    ("Gorman and Palmer Station LTER", "https://allisonhorst.github.io/palmerpenguins/"),
    ("Gorman et al. (2014)", "https://doi.org/10.1371/journal.pone.0090081"),
)
SOURCES = {
    "cns": tuple(p.citation for p in COMPARISONS) + (FLOWERS,),
    "iris": (MAIZE,),
    "show-individuals": (FLOWERS,),
    "figure-series": (LEAVES,),
    "ask-viz": (FLOWERS, MAIZE, LEAVES),
    "graphical-abstract": PENGUINS,
    "journal-ready": PENGUINS,
    "infographic": (
        ("NASA/JPL planetary parameters", "https://ssd.jpl.nasa.gov/planets/phys_par.html"),
    ),
}


@dataclass(frozen=True)
class Method:
    title: str
    description: str
    question: str
    answer: str
    related: tuple[str, str]


METHODS = {
    "iris": Method(
        "Scientific plotting with Claude Code, Codex and OpenCode",
        "Build a scientific figure from paired data with Iris. Compare means with 15 pairs of maize seedlings, inspect the Python code and download the editable SVG.",
        "How should I plot paired measurements?",
        "Keep one identifier for each pair and define the direction of subtraction in the caption. "
        "Show both measurements beside their signed difference. If pair numbers restart in each pot, "
        "join by pot and pair together. Check whether weighting each pot equally changes the estimate.",
        ("show-individuals", "integrate-evidence"),
    ),
    "colorblind-friendly": Method(
        "How to make scientific figures colorblind-friendly",
        "Compare color alone with symbols, line patterns and labels on the same growth curves. Test a figure in grayscale and three simulated color vision views.",
        "How do I check a plot without changing its colors?",
        "Choose a task that requires following one series through a crossing. Give each line a distinct "
        "pattern, repeat its symbol at measured visits and label its endpoint. Try the task at print size "
        "in grayscale and in each simulated view. A simulation can reveal a conflict. Ask readers to "
        "check whether they can follow the line.",
        ("show-individuals", "journal-ready"),
    ),
    "illustrate-science": Method(
        "Scientific illustration with labeled botanical anatomy",
        "See how to draw a botanical diagram in layers. Compare construction lines with the finished iris and check where petal and sepal labels touch the flower.",
        "How do I label overlapping anatomy?",
        "Start with the attachment points. Draw the far structures first, then let the nearer ones "
        "cover the correct edges. Anchor each leader to a named point on the visible contour and check "
        "it again after adding fills. Say which dimensions, if any, represent measurements.",
        ("integrate-evidence", "graphical-abstract"),
    ),
    "integrate-evidence": Method(
        "How to combine scientific diagrams and data plots",
        "Align a mechanism diagram, predictions and observations by condition. Compare two simulated models and find the control that distinguishes them.",
        "How do I separate a proposed mechanism from evidence?",
        "Give each condition a row. Label the drawing as a model, put its prediction on the same "
        "scale as the measured response and show the number observed. Identify a condition where "
        "predictions diverge. State which part of the model the response cannot test directly.",
        ("illustrate-science", "prototype-figure"),
    ),
    "show-individuals": Method(
        "How to show overlapping points in a scatterplot",
        "Explore 150 flowers at 123 positions in the UCI Iris dataset. Compare split symbols with opaque points and trace records without shifting measured values.",
        "How can I reveal exact ties without jitter?",
        "Count records at each coordinate pair before plotting. Split a symbol into one segment per "
        "record for small ties, or use a count label for larger groups. Keep the center at the measured "
        "position. Here, 99 singles, 21 pairs and 3 triples account for all 150 flowers.",
        ("stress-test-figure", "colorblind-friendly"),
    ),
    "compose-figure": Method(
        "Multipanel figure layout for one or two columns",
        "Compare a time series at 183 mm and 89 mm. Reflow panels, keep scales aligned and check that missing visits remain visible at the final print width.",
        "How do I fit a wide figure into one column?",
        "Set the target page width before arranging panels. Move the individual trajectories below "
        "the summary and align the time axes. Print the PDF at actual size and follow a single plant "
        "across the panels. Check that a line never bridges an unobserved visit.",
        ("prototype-figure", "journal-ready"),
    ),
    "prototype-figure": Method(
        "Compare scientific figure layouts on the same data",
        "Test three layouts at 89 mm using the same simulated observations. See how the reading order affects the comparison between two model predictions.",
        "How do I choose between figure layouts?",
        "Give a reader one question with a checkable answer. Keep the observations, scales and page "
        "width fixed, then change the order of the panels. Record where the reader has to look back "
        "to recover a label. Choose the arrangement that keeps the decisive comparison together.",
        ("compose-figure", "integrate-evidence"),
    ),
    "figure-series": Method(
        "Link a main figure to supplementary figures",
        "Trace 70 leaf specimens across two figures. Compare local and shared scales and reproduce a mask calculation against the published UCI Leaf table.",
        "How do I keep a supplement consistent with the main figure?",
        "Carry the same specimen identifiers and units through both pages. Use a common scale for "
        "between-group comparisons and label any enlarged local view. Pick one specimen and reconstruct "
        "its value from the source. Document any change in measurement method beside the comparison.",
        ("verify-evidence", "learn-figure-style"),
    ),
    "graphical-abstract": Method(
        "How to make a graphical abstract for a research paper",
        "Explore Simpson’s paradox in 342 Palmer penguins. Compare pooled and species-level trends, trace a record and see what illustration adds to the abstract.",
        "What belongs in a graphical abstract?",
        "Keep the main comparison and the qualification that changes its meaning. In this example of "
        "Simpson’s paradox, bill length and depth are negatively associated overall and positively "
        "associated within each species. Use the same axes and records in both plots. Use portraits "
        "as species keys so readers can connect each drawing to its observations.",
        ("illustrate-science", "infographic"),
    ),
    "infographic": Method(
        "How to design a scientific infographic",
        "Compare a chart and an illustrated timeline of Venus’s rotation, orbit and solar day. Use a marked location to explain why two definitions of a day differ.",
        "How can a drawing explain a number?",
        "Define the event that starts and ends each interval. Track one marked spot from noon to the "
        "next noon and compare that path with a turn relative to the stars. Give durations a shared "
        "unit and say which distances or sizes in the drawing are schematic.",
        ("graphical-abstract", "illustrate-science"),
    ),
    "review-figure": Method(
        "Scientific figure review and alt text checks",
        "Find four deliberate errors in a draft figure. Compare the SVG description with the source table and prioritize corrections by their effect on interpretation.",
        "What should I check first in a figure review?",
        "Write down the conclusion you get from the plot, then read the caption and alt text separately. "
        "Recalculate the comparison from the source, keeping missing observations out of the mean. "
        "Flag any reversal of the result before addressing label spacing or typography.",
        ("verify-evidence", "improve-figure"),
    ),
    "improve-figure": Method(
        "Revise a scientific plot without changing the data",
        "See how to label a point just below zero in a simulated acoustics plot. Compare both exports and verify that the estimates and intervals stay fixed.",
        "How do I make a near-zero value legible?",
        "Read the unrounded value in the table. If the mark overlaps the zero line at the intended "
        "size, add a signed label with a leader. Check the revised export against the original coordinates "
        "and summary statistics. Keep enough decimal places to preserve the sign.",
        ("review-figure", "journal-ready"),
    ),
    "verify-evidence": Method(
        "Verify precision and recall in a scientific figure",
        "Check a simulated shoreline classification against its reference counts. See why 24 correct predictions can mean 80% precision and 54.5% recall.",
        "Which denominator belongs in a recall plot?",
        "Divide correct classifications by all reference cases in that class, including any that "
        "received no prediction. Precision divides the same numerator by all predictions of that "
        "class. Print the numerator and denominator together so the reader can recover each percentage.",
        ("review-figure", "figure-series"),
    ),
    "stress-test-figure": Method(
        "Test plotting code for ties and constant values",
        "Stress-test a distribution plot with 60 identical values. Inspect the counts and verify that every original record survives when quartiles coincide.",
        "How do I test whether a plot drops observations?",
        "Work on a copy of the table. Keep group and record identifiers fixed while setting all values "
        "to a constant. Compare the list of IDs behind the rendered marks with the original list, "
        "including multiplicity. A matching total alone can hide a duplicate and an omission.",
        ("show-individuals", "verify-evidence"),
    ),
    "journal-ready": Method(
        "Journal figure checklist for PDF size, fonts and layout",
        "Check a manuscript figure at its intended print size. Compare two Palmer penguin PDFs at one-column width and inspect type, panel placement and sample counts.",
        "How do I check a figure before journal submission?",
        "Measure the PDF page box and calculate the smallest type size after placement. Inspect font "
        "embedding, raster resolution at that width, labels and sample counts. Confirm the journal’s "
        "current artwork, permissions and disclosure requirements separately. The widths here are examples.",
        ("compose-figure", "colorblind-friendly"),
    ),
    "learn-figure-style": Method(
        "Build a reusable figure style for a research lab",
        "Turn approved edits into a reusable style file. Compare visit labels and symbols while checking that the data, pairing rules and estimates stay intact.",
        "Which plotting choices can a lab reuse?",
        "Save approved names, symbols and line styles under stable condition IDs. Reorder the input "
        "and check that the same visit keeps its symbol. Define exclusions, transformations and "
        "axis limits for each analysis so a style update cannot silently change the comparison.",
        ("figure-series", "stress-test-figure"),
    ),
    "ask-viz": Method(
        "Which Iris skill should I use for my figure?",
        "Choose a scientific visualization skill for Claude Code, Codex or OpenCode. Start with a data table, an illustration brief or a draft figure that needs checking.",
        "Where should I start with Iris?",
        "For a raw table, start with Scientific plotting and name the comparison the reader should "
        "make. For a drawing, supply a reference and identify the structures that matter. For an "
        "existing draft, start with Review a figure and supply the source table, caption and intended width.",
        ("iris", "review-figure"),
    ),
}
