"""Short, independent teaching cases for the public visualization gallery."""

from dataclasses import dataclass

E = "examples/scientific-plotting/"
C = "examples/comparisons/"
P = C + "proof/"
B = E + "benchmark/"
M = B + "botany/"
A = E + "atlas/"
T = A + "proofs/"
J = E + "journals/"
I = E + "iris/"
L = E + "leaves/"
G = "examples/graphical-abstract/"
V = "examples/infographic/"
S = "skills/iris/"
INPUT = S + "templates/plates/inputs/"


@dataclass(frozen=True)
class View:
    label: str
    file: str
    alt: str


@dataclass(frozen=True)
class Case:
    slug: str
    section: str
    title: str
    brief: str
    tag: str
    question: str
    views: tuple[View, ...]
    finding: str
    verify: str
    prompt: str
    resources: tuple[tuple[str, str], ...]


CASES = [
    Case(
        "iris",
        "Draw",
        "Scientific plotting",
        "Turn a data table into a figure someone can check.",
        "Darwin’s maize · 15 pairs",
        "Did the taller group win every pair?",
        (
            View(
                "Means",
                P + "means.pdf",
                "Mean heights of 51.29 and 44.64 cm for crossed and self-fertilised seedlings.",
            ),
            View(
                "Paired heights",
                M + "proof/figure.pdf",
                "The crossed seedling is taller in 13 of 15 pairs. Pot I has two positive differences but a negative mean.",
            ),
        ),
        "Two bars give the difference between the means. The rows show where it breaks down. In pot I, one difference of −21.27 cm outweighs two positive differences.",
        "Follow pair 02 in pot I from the soil line to the two leaf tips. The marked heights are 30.48 and 51.75 cm. Only the heights are measured. The plant shapes are schematic.",
        "Plot these seedling heights in centimetres. Use pot and pair together as the key. Show the original measurements, the signed differences and the effect of giving each pot equal weight. Draw one actual pair with scaled tip heights. Deliver editable code, a PDF and a caption.",
        (
            ("Study", M + "README.md"),
            ("Heights", M + "brief/maize.csv"),
            ("Code", M + "figure.py"),
            ("Editable SVG", M + "proof/figure.svg"),
        ),
    ),
    Case(
        "colorblind-friendly",
        "Draw",
        "Colorblind-friendly figures",
        "Make a figure readable without relying on color alone.",
        "Leaf development · simulated",
        "Which two plants meet at day seven?",
        (
            View(
                "Color alone",
                "examples/colorblind-friendly/color-only.pdf",
                "Four colored curves use identical circles. At day seven one circle hides another at 14 mm.",
            ),
            View(
                "With symbols",
                "examples/colorblind-friendly/with-cues.pdf",
                "A triangle inside a square identifies L3 and L2 at 14 mm. Their next measurements diverge.",
            ),
        ),
        "L2 and L3 both reach 14 mm at day seven. The original mark hides a second observation. Distinct symbols, dash patterns and direct labels let you follow each plant while keeping the same colors.",
        "Trace the triangles for L3 from day seven to day twelve. Its leaf span falls to 9 mm. Follow the squares for L2 to 18 mm. The gap at day five is a missing measurement.",
        "Make this figure colorblind-friendly. Keep the data and colors fixed. Repair overlapping symbols, label each series and preserve missing visits. Compare both exports in grayscale and three simulated color vision views.",
        (
            ("Compare all five views", "@vision/index.html"),
            ("Study", "examples/colorblind-friendly/README.md"),
            ("Observations", INPUT + "time.csv"),
            ("Editable figure", "examples/colorblind-friendly/with-cues.svg"),
            ("Source code", "examples/colorblind-friendly/render.py"),
            ("Proof tool", "skills/colorblind-friendly/scripts/figure_proof.py"),
        ),
    ),
    Case(
        "illustrate-science",
        "Draw",
        "Scientific illustration",
        "Draw a subject from its anatomy and attach labels to the right structures.",
        "Iris · Schematic",
        "Which part is a petal?",
        (
            View(
                "Construction",
                P + "construction.pdf",
                "Unfilled paths show the construction of a flower and the leader positions.",
            ),
            View(
                "Finished drawing",
                P + "flower.pdf",
                "One leader meets an upright petal and a second meets the spreading front sepal.",
            ),
        ),
        "The upright and spreading organs overlap. Layering the parts from back to front makes their attachments readable. The labels use named points on the two margins.",
        "Compare the two berry-colored dots. Their positions survive the change from construction lines to filled artwork. The geometry is schematic and has no physical scale.",
        "Draw an original iris from these botanical references. Identify an upright petal and a spreading sepal. Attach the leaders to the organ margins, group the SVG by structure and say which features are schematic.",
        (
            ("Editable SVG", P + "flower.svg"),
            ("Landmarks", P + "flower.json"),
            ("Drawing code", S + "templates/plates/iris_art.py"),
            ("Botanical sources", I + "README.md"),
        ),
    ),
    Case(
        "integrate-evidence",
        "Draw",
        "Illustrate the evidence",
        "Put a proposed explanation beside the observation that tests it.",
        "Receptor models · Simulated",
        "Which control separates the models?",
        (
            View(
                "States first",
                T + "mechanism-mechanism-89.pdf",
                "Three proposed receptor states appear before a separate response panel.",
            ),
            View(
                "Aligned rows",
                T + "mechanism-integrated-89.pdf",
                "Capped site. Seven observed responses average 16.86 percent. The two predictions are 10 and 80 percent.",
            ),
        ),
        "Two models predict the same response in the first two conditions. In the capped condition their predictions differ by 70 percentage points. The drawing and observations share a row.",
        "Find S24 in the input. The capped row has seven of eight responses. Their mean is closer to the docking prediction, but response alone cannot establish occupancy.",
        "Draw the states proposed by these two models and place their predictions beside the individual responses. Make the discriminating control easy to find. Show missing outcomes and label hypotheses explicitly.",
        (
            ("Study", A + "README.md"),
            ("Responses", INPUT + "mechanism.csv"),
            ("Settings", INPUT + "mechanism.json"),
            ("Wide SVG", T + "mechanism-integrated-183.svg"),
        ),
    ),
    Case(
        "show-individuals",
        "Draw",
        "Show individuals",
        "Reveal ties, repeated measurements and missing observations.",
        "UCI Iris · 150 flowers",
        "How many flowers are hidden by a single point?",
        (
            View(
                "Opaque points",
                P + "opaque.pdf",
                "A scatterplot of 150 iris flowers appears to have only 123 points. Shared coordinates obscure records.",
            ),
            View(
                "Split symbols",
                I + "proof/figure.pdf",
                "Split symbols show 21 pairs and three triples. A ring marks two flowers of different species sharing both lengths.",
            ),
            View(
                "Check widths",
                I + "joint/183/figure.pdf",
                "An iris, dimension keys and four marginal distributions trace the three flowers 102, 115 and 143. Two remain tied on all four measures.",
            ),
        ),
        "The 150 flowers occupy 123 positions. Twenty-one positions hold pairs and three hold triples. A split symbol keeps each piece centered on the same measured pair of lengths.",
        "Find 073 and 124. Their petal and sepal lengths coincide at 4.9 and 6.3 cm, but both widths differ. Switch to Check widths. In the record explorer, choose 102 and match by widths to see why only 115 separates.",
        "Plot petal versus sepal length for every flower. Keep both measured coordinates exact. Show ties across species, check their widths and supply a keyboard-accessible alternative to hover.",
        (
            ("Explore both plots", "@joint.html"),
            ("Interactive SVG", "@iris.svg"),
            ("Narrow PDF", I + "joint/89/figure.pdf"),
            ("Render and verify", S + "references/joint-plots.md"),
            ("Flowers", I + "iris.csv"),
            ("Study", I + "README.md"),
            ("Verifier", I + "verify.py"),
        ),
    ),
    Case(
        "compose-figure",
        "Arrange",
        "Compose a figure",
        "Fit a multipanel comparison to its real placement width.",
        "Leaf growth · Simulated",
        "Can you still see the missing visit at 89 mm?",
        (
            View(
                "183 mm",
                T + "time-183.pdf",
                "Four plant trajectories sit beside a median curve. One observation is missing on day five.",
            ),
            View(
                "89 mm",
                T + "time-89.pdf",
                "Individuals are below the median. Three plants contribute on day five. L3 declines after day seven.",
            ),
        ),
        "The narrow version moves the trajectories below the median. The gap, sample count and label for each plant have room to stay distinct.",
        "Check the gap for L2 on day five. Between days seven and ten L3 drops from 14 to 11 mm while the median rises. These previews fit your screen. Use the PDFs to compare placed sizes.",
        "Recompose this 183 mm time series for 89 mm. Preserve the gap in L2, the late decline in L3 and the observed sample count at each visit. Inspect the narrow PDF at its actual size.",
        (
            ("Study", A + "README.md"),
            ("Time series", INPUT + "time.csv"),
            ("Settings", INPUT + "time.json"),
            ("Renderer", S + "templates/plates/timeline.py"),
        ),
    ),
    Case(
        "prototype-figure",
        "Arrange",
        "Prototype a figure",
        "Try different reading orders on a fixed set of measurements.",
        "Receptor models · Simulated",
        "Where should the reader look first?",
        (
            View(
                "States first",
                T + "mechanism-mechanism-89.pdf",
                "Proposed states lead, followed by responses.",
            ),
            View(
                "Data first",
                T + "mechanism-evidence-89.pdf",
                "Observed and predicted values lead. A separate panel explains the three states.",
            ),
            View(
                "Aligned",
                T + "mechanism-integrated-89.pdf",
                "Each state is paired directly with its outcomes and predictions.",
            ),
        ),
        "The question is which control separates the models. With states and predictions on one row, a reader can follow the capped site to its seven observations without looking up the condition again.",
        "Switch between all three 89 mm layouts. In each, the response scale runs from 0 to 100 percent and the capped-site predictions are 10 and 80 percent. A different reading task could favor a different order.",
        "Make three layouts at the same width and type size. Lead with the mechanism, then the evidence, then align both in rows. Check that each uses identical records. Pick one for finding which control separates the models.",
        (
            ("Comparison guide", S + "references/art-direction.md"),
            ("Inputs", INPUT + "mechanism.csv"),
            ("Code", S + "scripts/compose.py"),
        ),
    ),
    Case(
        "figure-series",
        "Arrange",
        "Figure series",
        "Carry identities, scales and evidence across a main figure and supplement.",
        "UCI Leaf · 70 specimens",
        "Can you find the same leaf on both pages?",
        (
            View(
                "Main figure",
                L + "proof/cases/figure.pdf",
                "Two leaves per species show how much of the convex hull each fills. Seventy points sit on local scales.",
            ),
            View(
                "Companion",
                L + "proof/companion/figure.pdf",
                "Leaf 06-08 fills 81.14 percent of its hull. A matrix compares all 70 values with the table and rank diagrams show ten rank changes.",
            ),
        ),
        "A local scale reveals variation within each species. A second page places the six groups on a common scale and shows where the mask calculation differs from the published table.",
        "Trace 06-08 from the hawthorn row to the worked calculation. Divide 19,076 by 23,509 to recover 81.14%. The table gives 81.65%. Different methods can change rank.",
        "Prepare a main figure and supplement from these masks and measurements. Let me find the same leaf on both. Label local scales, show a common comparison and calculate the differences against the published table.",
        (
            ("Study", L + "README.md"),
            ("Measurements", L + "proof/measurements.csv"),
            ("Masks", S + "templates/leaf-series/input/masks.zip"),
            ("Verifier", S + "templates/leaf-series/verify.py"),
        ),
    ),
    Case(
        "graphical-abstract",
        "Explain",
        "Graphical abstract",
        "Condense a paper to one comparison and its essential qualification.",
        "Palmer penguins · 342 records",
        "When does a downward trend turn upward?",
        (
            View(
                "Pooled",
                G + "pooled.pdf",
                "The pooled correlation between bill length and depth is negative, −0.24.",
            ),
            View(
                "Data only",
                G + "data-only.pdf",
                "The slope is positive within all three species, although the overall slope is negative.",
            ),
            View(
                "Illustrated",
                G + "figure.pdf",
                "Portraits identify Adélie, chinstrap and gentoo penguins. The pooled correlation is −0.24. The three species correlations are +0.39, +0.65 and +0.64.",
            ),
        ),
        "A pooled trend gives the wrong direction for every species. Two aligned views show why the grouping belongs in the headline. The small portraits serve as identification keys.",
        "Each view includes 342 of 344 records. Four positions contain two records each. Switching between the data-only and illustrated views leaves both plots unchanged.",
        "Make a graphical abstract about the reversal between pooled and within-species bill measurements. Keep the scales identical and label the coincident observations. Include a portrait-free version with the same plots.",
        (
            ("Notes", G + "README.md"),
            ("Estimates", G + "estimates.csv"),
            ("Editable SVG", G + "figure.svg"),
            ("Source", "skills/graphical-abstract/scripts/abstract.py"),
        ),
    ),
    Case(
        "infographic",
        "Explain",
        "Scientific infographic",
        "Explain unfamiliar numbers with a drawing and a scale.",
        "Venus · NASA/JPL periods",
        "What makes a day on Venus?",
        (
            View(
                "Time spans",
                V + "periods.pdf",
                "Mean solar day 116.8 Earth days. Orbit 224.7 days. Rotation against the stars 243.0 days.",
            ),
            View(
                "Illustrated",
                V + "figure.pdf",
                "The same spot faces the Sun at day zero, faces away at day 58.4 and faces the Sun again at day 116.8. The planet spins clockwise and orbits counterclockwise in this view.",
            ),
        ),
        "A turn against distant stars takes longer than an orbit. The time from one local noon to the next is much shorter. The diagram shows how Venus’s backward spin and orbital motion combine.",
        "Follow the rose dot from right to left. Compare the gold day side at all three positions. Sizes are enlarged and the orbital model uses constant rates.",
        "Explain to museum visitors why a rotation of Venus takes 243 Earth days but local noons are about 117 days apart. Derive both the clock diagram and the zero-based bars from the supplied periods. State the simplifications.",
        (
            ("Calculation", V + "README.md"),
            ("Inputs", "skills/infographic/assets/venus.csv"),
            ("Times", V + "positions.csv"),
            ("Editable SVG", V + "figure.svg"),
        ),
    ),
    Case(
        "review-figure",
        "Check",
        "Review a figure",
        "Read a draft and prioritize the errors before making edits.",
        "Object diameters · Simulated",
        "What would a reader get wrong?",
        (
            View(
                "Faulty draft",
                C + "draft.svg",
                "Deliberately faulty draft. Tray II has four records at three visible positions and a label of five. The description claims tray II has the larger mean.",
            ),
            View(
                "Findings",
                P + "audit.pdf",
                "The audit finds a reversed accessible description, a mark at 20 instead of 19 mm, a missing value counted as observed and a hidden tie at 11 mm.",
            ),
        ),
        "An apparently tidy plot has four faults. The most consequential one is in the accessible description. It reverses which tray has the larger mean diameter.",
        "Read the SVG description and compare it with the table. Tray I averages 14 mm and tray II averages 12.25 mm. In tray II, one diameter is missing and two are 11 mm.",
        "Review the supplied SVG and table without editing either. Read the graphic first, then reconcile each ID, axis position, denominator and accessible claim. Rank your findings by how they could change the reading.",
        (
            ("Source table", C + "samples.csv"),
            ("Case notes", C + "README.md"),
            ("Review guide", S + "references/proof-review.md"),
        ),
    ),
    Case(
        "improve-figure",
        "Check",
        "Improve a figure",
        "Make a targeted revision while preserving the analysis.",
        "Acoustics · Simulated",
        "Is that dot really zero?",
        (
            View(
                "Original",
                B + "first-pass/acoustic/attenuation.pdf",
                "A housing at 125 Hz appears to sit on the zero line.",
            ),
            View(
                "Revised",
                B + "solutions/attenuation.pdf",
                "A new label identifies the near-zero value as −0.009 dB. The point remains in the same location.",
            ),
        ),
        "A housing is only 0.061 mm from the zero line on paper. Moving the mark would change the result. A direct label makes the sign legible.",
        "Look at 125 Hz. The stored value for BX-68 is −0.009411840 dB. All nine housings have negative values there. The six band means and intervals stay the same.",
        "Revise this figure so the sign of the 125 Hz observation nearest zero is clear in print. Preserve the measured coordinates and interval definitions. Verify the original and revised results and report any other changes.",
        (
            ("Study", B + "README.md"),
            ("Housing values", B + "first-pass/acoustic/housings.csv"),
            ("Revised code", B + "solutions/acoustic.py"),
        ),
    ),
    Case(
        "verify-evidence",
        "Check",
        "Verify evidence",
        "Trace a printed value back to the counts that support it.",
        "Shoreline map · Simulated",
        "Did every class reach 80% recall?",
        (
            View(
                "Faulty draft",
                B + "challenge3/draft.pdf",
                "Deliberately flawed draft. It drops abstentions and normalizes by the predicted classes, reporting 80 percent for bedrock.",
            ),
            View(
                "Corrected",
                B + "first-pass/shore/matrix.pdf",
                "The corrected matrix includes all 27 no calls. Sand and gravel reach the threshold. Bedrock recall is 24 of 44, or 54.5 percent.",
            ),
        ),
        "Only sand and gravel reached 80% recall. The draft divided by the number assigned to each class. Recall needs the number of actual reference cases, including no calls.",
        "Compare bedrock. There are 24 correct results, 30 points called bedrock, and 44 reference cases. Precision is 24/30. Recall is 24/44, or 54.5%.",
        "Check the claim that every shoreline type reached 80% recall. Use held-out resolved references and retain abstentions. Recompute one cell from the source counts, show the denominators and rebuild the matrix if needed.",
        (
            ("Audit", B + "first-pass/shore/audit.md"),
            ("Tallies", B + "challenge3/point_tallies.csv"),
            ("Corrected table", B + "first-pass/shore/matrix.csv"),
            ("Code", B + "solutions/shore.py"),
        ),
    ),
    Case(
        "stress-test-figure",
        "Check",
        "Stress-test a figure",
        "Check how plotting code handles difficult inputs.",
        "Growth rate · Simulated",
        "What happens if all 60 values tie?",
        (
            View(
                "Varied values",
                P + "typical/figure.pdf",
                "Ordinary distributions with 20 observations in each of three simulated groups.",
            ),
            View(
                "All tied",
                P + "ties/figure.pdf",
                "Every value has been set to one. Each of three counted marks represents 20 observations.",
            ),
        ),
        "On a copy, change all 60 measurements to one. With no spread, the quartiles coincide. A counted mark shows how many observations remain in each group.",
        "Each output mark must retain exactly 20 member IDs. Across the three groups the ID sets must match the unmodified input, without omissions or duplicates.",
        "Stress-test my distribution code on copies. Start with a constant value across all groups at 89 mm. Check every input ID against the exported marks, then try missing groups, exact ties and shuffled rows. Save a minimal failing case for each error.",
        (
            ("Original values", P + "typical/records.csv"),
            ("Changed input", P + "ties.csv"),
            ("Member IDs", P + "ties/marks.json"),
            ("Tests", A + "test_density.py"),
        ),
    ),
    Case(
        "journal-ready",
        "Check",
        "Journal preflight",
        "Inspect a manuscript figure at final size and flag outstanding checks.",
        "Palmer penguins · Example placements",
        "What happens at one-column width?",
        (
            View(
                "Wide proof",
                J + "bills_nature.pdf",
                "A bill schematic, fitted lines and seasonal correlations occupy a 183 mm proof.",
            ),
            View(
                "Recomposed",
                J + "bills_nature_compact.pdf",
                "An 89 mm composition stacks the same evidence. Body type remains 6.3 to 7 points.",
            ),
        ),
        "Reducing the wide figure to 89 mm would shrink the smallest text to 3.1 pt. The recomposed version keeps body text at 6.3–7 pt. The files are example placements for a Nature profile.",
        "Use the PDF page boxes to check width. Compare the 16 correlations and sample counts. Confirm current author instructions, artwork eligibility and disclosure separately before submitting.",
        "Check the attached PDF at 89 mm against the current target journal’s instructions. Measure placed type and strokes, verify units and panel labels, and separate technical fixes from editorial questions. Reflow where needed.",
        (
            ("Placement notes", J + "README.md"),
            ("Journal guidance", S + "references/journals.md"),
            ("Preflight", S + "scripts/preflight.py"),
            ("Estimates", J + "estimates.csv"),
        ),
    ),
    Case(
        "learn-figure-style",
        "Guide",
        "Learn a lab style",
        "Turn approved edits into a convention with a clear scope.",
        "Plant visits · Simulated",
        "Which changes belong in a shared style file?",
        (
            View(
                "Starting key",
                T + "paired-89.pdf",
                "Open circles identify early measurements and triangles identify late measurements.",
            ),
            View(
                "Project key",
                P + "restyled/figure.pdf",
                "The visits now read First visit and Return visit, with open circles and filled diamonds. The mean paired increase is still 2.81 mm.",
            ),
        ),
        "Suppose a lab requests visit names and a diamond for the return visit. Save those choices under the condition IDs. Keep the axis range and pairing rules local to the analysis.",
        "Rebuilding with the example style file leaves every point in place. Seven complete pairs contribute to the estimate. P7 remains incomplete.",
        "Record our approved visit labels and symbols in a project style file. Keep plot-specific limits local. Rebuild the paired plot and compare keys, values, missing records and coordinates with the original.",
        (
            ("Style file", C + "style.json"),
            ("Measurements", INPUT + "paired.csv"),
            ("Marks", P + "restyled/marks.json"),
            ("Style guide", S + "references/manuscripts.md"),
        ),
    ),
    Case(
        "ask-viz",
        "Guide",
        "Choose a skill",
        "Start with the reader’s question and get one concrete next step.",
        "Flowers, maize and oak · Field guide",
        "One observation or several linked comparisons?",
        (
            View(
                "One study",
                I + "proof/figure.pdf",
                "One study uses split symbols to recover flowers with identical measurements.",
            ),
            View(
                "Three studies",
                E + "three-studies/proof/figure.pdf",
                "A flower tie, a pair of seedlings and two oak leaves lead to different quantitative comparisons in three aligned columns.",
            ),
        ),
        "For hidden records in a scatterplot, start with Show individuals. For a page connecting three finished studies, start with Compose a figure. Each column can keep its own measurement units.",
        "These are different briefs. In the composite, follow 073 and 124 to the counts, I-02 to the negative difference, and 05-03 and 05-05 to the two crossing ranks.",
        "I have three completed studies with different units and one important exception in each. I need readers to find the exception and trace it to the data. Recommend a starting skill and write a prompt using my files.",
        (
            ("Decision guide", "skills/ask-viz/SKILL.md"),
            ("Three studies", E + "three-studies/README.md"),
            ("Records", E + "three-studies/proof/records.csv"),
        ),
    ),
]
