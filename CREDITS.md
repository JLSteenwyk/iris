# Sources, licensing and authorship

[MIT](LICENSE) covers the original code and skill instructions by Jacob L. Steenwyk. Data, reprinted materials and software dependencies retain their own terms. Keep the relevant attribution with adapted examples and downloaded figures. Nothing here implies endorsement by a data provider, journal or the authors of a cited study.

## Figures from published studies

These are original visualizations. See the [source notes](examples/published-studies/README.md) for exact files, transformations, attribution and limitations.

- [Opulente, LaBella et al. (2024)](https://doi.org/10.1126/science.adj4503). The [CC0 Figure 3 deposit](https://doi.org/10.25452/figshare.plus.22806455.v2) supplies the original 853 yeast records.
- [Gill et al. (2009)](https://doi.org/10.1098/rspb.2008.1142). Track summaries use reported values from Table 1 and endpoint information in the text. Natural Earth supplied public-domain land outlines. The new flight drawing used [Tony Whitehead and Noel Knight’s photographs](https://www.nzbirdsonline.org.nz/species/bar-tailed-godwit) for anatomical reference. Photographs remain with their owners.
- [Agol et al. (2021)](https://doi.org/10.3847/PSJ/abd022). Fitted quantities and uncertainties from Tables 5 and 6 are reorganized by planet and plotted in original panels under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Cell, Nature and Science comparisons

The [panel comparisons](examples/cns/papers/README.md) contain cropped excerpts of the original PDFs, table extracts and AI-assisted replots. These materials retain [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) attribution. Each source link gives the full authorship. Keep that credit, license and the description of changes with any copy.

- [Hansen et al., Cell (2026), Fig. 3C](https://doi.org/10.1016/j.cell.2026.06.016). Ten printed error rates are paired by assembly.
- [Kosakamoto et al., Nature (2026), Fig. 1d,e](https://doi.org/10.1038/s41586-026-11031-3). © The Author(s) 2026. All 180 source weights are plotted with recomputed means and standard errors.
- [Cook et al., Science (2025), Fig. 6D](https://doi.org/10.1126/science.adx2143). Data S7 is grouped by adjacency conservation and the authors’ classifications.

## Data and drawings

| Material | Source and terms | Changes |
|---|---|---|
| Palmer penguins | Kristen Gorman and Palmer Station LTER, [palmerpenguins](https://allisonhorst.github.io/palmerpenguins/) under [CC0](https://creativecommons.org/publicdomain/zero/1.0/). [Gorman, Williams and Fraser (2014)](https://doi.org/10.1371/journal.pone.0090081). | Six-column extract with all 344 records. The [project](skills/iris/references/palmer-study.md) explains omissions, labels and extraction. The [species portraits](examples/graphical-abstract/) are original schematics. |
| Iris | R. Fisher (1936), [UCI Iris](https://doi.org/10.24432/C56C76), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). | Reformatted the corrected table, assigned row IDs and standardized names. [Source selection and botanical references](examples/scientific-plotting/iris/). |
| Leaf | P. Silva and A. Marçal (2013), [UCI Leaf](https://doi.org/10.24432/C53C78), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). | Selected six classes. Retained the 70 binary masks with shorter names. Added labels and checksums, derived outlines and recomputed hull measurements. [Methods and differences](examples/scientific-plotting/leaves/). |
| Maize heights | Charles Darwin (1876), [The Effects of Cross and Self Fertilisation in the Vegetable Kingdom](https://darwin-online.org.uk/converted/pdf/1876_Fertilisation_F1249.pdf#page=251), Table XCVII, p. 234. | Transcribed 15 pairs in eighths of an inch, converted to cm and illustrated a pair. [Methods](examples/scientific-plotting/benchmark/botany/). The scan is not redistributed. |
| Venus | [NASA/JPL Solar System Dynamics, Planetary Physical Parameters](https://ssd.jpl.nasa.gov/planets/phys_par.html). | Two numerical periods. Computed a mean solar day and drew a new [geometric model](examples/infographic/). No NASA logo, photograph or rendering is included. |
| Teaching fixtures | [Illustrated atlas](examples/scientific-plotting/atlas/), [benchmarks](examples/scientific-plotting/benchmark/) and [design comparisons](examples/comparisons/). | The example trees, simulated observations, synthetic validation cases and deliberately faulty drafts are teaching material. Historical maize is identified separately. |

The UCI sources also apply to their appearances in the three-study composition, example comparisons and gallery previews. [Additional software and data citations](skills/iris/references.bib) are available in BibTeX. Retain DOIs, data licenses and changes in a caption or accompanying notes.

## Design and software

[AgentFigureGallery](https://github.com/Dsadd4/AgentFigureGallery) and its [human preference workflow](https://github.com/Dsadd4/AgentFigureGallery/blob/main/docs/HUMAN_PREFERENCE_LOOP.md) inspired the distinction between selecting a figure, voting on a feature and saving a convention. Iris implements its own scoped decisions, evidence checks, reference ranking and local review. No upstream gallery assets or scripts are bundled. The [Iris Memory examples](examples/memory/) document the simulated lessons and the sources behind each held-out figure.

The plotting core and research examples originated in [science-skills](https://github.com/JLSteenwyk/science-skills/tree/7c85b404b90856a88b720db7fe705d4550b6e433). The illustrated case layout draws on the visual reading tasks in [Yoon et al., bioRxiv v1](https://www.biorxiv.org/content/10.64898/2026.12.17.774882v1.full.pdf). The [reference notes](skills/iris/references/illustrated-series.md) identify those choices. The composition, source files and artwork here are independent. [Emil Kowalski’s skills collection](https://github.com/emilkowalski/skills) inspired the task-based organization and worked skill pages.

The [paired plot notes](skills/iris/references/joint-plots.md#design-references) credit the Arc Institute collaborations that informed the illustrated axes, counts and linked views. The drawings are original. The `deep_three` palette is a local design. The `ink_pine_teal` palette uses entries 4, 6 and 12 of `glasbey_twelve`. The color proofs use the [Machado, Oliveira and Fernandes model](https://doi.org/10.1109/TVCG.2009.113) through Colorspacious.

The original palettes and themes come from [ggpubfigs](https://github.com/JLSteenwyk/ggpubfigs) and [pypubfigs](https://github.com/JLSteenwyk/pypubfigs). Cite [Steenwyk and Rokas (2021)](https://doi.org/10.1128/MRA.00871-21) when using them, alongside the plotting libraries and datasets actually used. The new illustrated examples use Python 3.12.9, Matplotlib 3.11.2 and pypubfigs 1.2.0. The R starters use ggplot2 and ggpubfigs. Gallery previews are lossless WebP renders of the saved PDF or SVG files. The interactive iris SVG retains its original embedded credit.

The [official iris logo](brand/) is an original vector drawing inspired by the flower in the iris study. Its gold center is a decorative detail. The simplified drawing keeps the three upright petals and three spreading sepals legible at icon size.

The [landing page engraving](tools/frontispiece.py) uses original schematic iris geometry. The dial is decorative. The plotted coordinates are petal and sepal lengths in centimetres from the credited UCI table above. One point represents each distinct length pair. The lens lists all row IDs at that position. Newsreader by the Newsreader Project Authors and DM Sans by the DM Sans Project Authors are self-hosted Latin subsets from Fontsource, each under the SIL Open Font License 1.1. See the [Newsreader license](docs/fonts/newsreader-LICENSE.txt) and the [DM Sans license](docs/fonts/dm-sans-LICENSE.txt).

OpenAI Codex assisted with skill authoring, implementation, vector illustration, scientific calculations, layout and evaluation. The exercises and software tests do not establish human comprehension, peer review, physical print quality, or eligibility at any journal. For a new study, verify the data, artwork, accessibility, permissions and current venue rules. Disclose the actual assistance used on that study.

### Iris Memory demonstration

The [film](docs/memory/demo.mp4) combines scripted prompts with Iris exports from the [worked example](examples/memory/). Sapling measurements are simulated. The maize pairs come from Charles Darwin (1876), Table XCVII. The botanical inset uses the Fisher iris data credited above. Original instrumental music was generated with Sound.
