# Three papers, redrawn with Iris

[Compare the original panels and Iris redraws](https://jlsteenwyk.com/iris/cns.html) · [CNS workflow](../../../skills/iris/references/cns.md) · [Additional print proofs](../README.md)

These are examples of editorial choices. The left image in each pair is a rectangular excerpt of the cited PDF, rendered without retouching. The right figure is an independent replot from the stated evidence using AI-assisted Python code and the Iris CNS canvas, journal profiles, mark tracking, editable export and print checks. These examples make no claim of publisher endorsement or submission approval.

## Cell · Figure 3C

[Hansen et al. (2026), A complete diploid human genome benchmark for personalized genomics](https://doi.org/10.1016/j.cell.2026.06.016) · [Original](source/cell-original.png) · [Data](source/cell.csv) · [Redraw](proof/cell/figure.pdf) · [PowerPoint](proof/cell/figure.pptx)

The [PMC manuscript](https://pmc.ncbi.nlm.nih.gov/articles/PMC13456413/#F3) shows five assemblies on PDF page 91. We hand-transcribed the ten **printed rates** against HG002v1.1 with their original one-decimal precision. No individual sequence records or additional precision can be recovered from these labels. The 85 mm redraw uses assembly names from the horizontal axis and years from the key. Each line connects the insertion and deletion rates for one assembly. The last pair reverses order. This is an illustrative width for Cell.

## Nature · Figure 1d,e

[Kosakamoto et al. (2026), Lsp2 links early-life diet to adult translation and lifespan in Drosophila](https://doi.org/10.1038/s41586-026-11031-3) · [Original](source/nature-original.png) · [Data](source/nature.csv) · [Redraw](proof/nature/figure.pdf) · [PowerPoint](proof/nature/figure.pptx)

[Article, PDF page 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC13645648/#Fig1) · [Source Data Fig. 1 workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC13645648.1/41586_2026_11031_MOESM10_ESM.xlsx). © The Author(s) 2026.

The extract preserves all cells A3:C32 in sheets `Fig.1d` and `Fig.1e`. Each sheet has 30 observations per column at 8%, 2% and 1% larval yeast. Row numbers do not pair flies across diets. The 89 mm redraw uses a common mass scale and spreads marks only in the perpendicular direction. Black markers above each group show the arithmetic mean and sample standard deviation divided by √30. The four P values are copied from the original Dunnett comparisons after one-way ANOVA. We did not rerun the tests.

## Science · Figure 6D

[Cook et al. (2025), Comparative connectomics of two distantly related nematode species reveals patterns of nervous system evolution](https://doi.org/10.1126/science.adx2143) · [Original](source/science-original.png) · [Data](source/science.csv) · [Redraw](proof/science/figure.pdf) · [PowerPoint](proof/science/figure.pptx)

[PMC manuscript, PDF page 25](https://pmc.ncbi.nlm.nih.gov/articles/PMC12330220/#F6) · [Data S7](https://pmc-oa-opendata.s3.amazonaws.com/PMC12330220.1/NIHMS2101571-supplement-Data_S7.csv). The extract keeps the original row key, pair labels, 11 series and the authors’ `conserved` and `specific_adj` fields. All 2,219 rows count, including repeated class names. Each row’s number of positive entries matches its conservation score. The 121 mm redraw groups by that score and splits by the supplied specificity classification. “Shared” denotes `core` and “Variable” denotes `not specific`. Adjacency is a spatial relationship. A pair need not form a synapse.

## Reproduce and verify

From the repository root with Python 3.12 or newer, use fresh destination paths. Rendering from the committed extracts and running the checks work offline after installation.

```sh
python -m pip install -r skills/iris/requirements.txt 'python-pptx>=1.0.2' openpyxl
python examples/cns/papers/render.py my-redraws
python tests/test_papers.py
IRIS_REDRAWS=my-redraws python tests/test_papers.py
```

Each folder contains a PDF, SVG, editable native PowerPoint slide, PNG, caption, alt text, mark identifiers, data records, hashes and print report. The tests measure plotted geometry in the saved PDF against the table. Attribution travels in the PDF, SVG and PNG descriptions and in the slide notes. Keep the caption and source attribution with exported files. Use the PDF as the print reference and check font substitution on other systems.

To independently retrieve the pinned source files, run `python examples/cns/papers/sources.py my-sources`. This downloads three article PDFs and two supplements from the public PMC archive, checks their SHA-256 digests and extracts the panels and tables. Pass `--cache DIRECTORY` for local copies with the original filenames. Cell’s transcription is in `sources.py` and should be checked visually against Figure 3C. Compare CSVs byte for byte. PDF rendering versions can produce minor differences in the raster excerpts.

The paper excerpts and associated adaptations here are credited to the cited authors under [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). Retain the citation, license link and change description when redistributing them. Iris’s MIT license covers its original code and instructions. See [credits](../../../CREDITS.md).
