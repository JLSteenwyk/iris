# Iris · Three papers, redrawn

Open [the interactive reader](Iris-studies.html) in a browser. Select a mark to trace it to a record. The figures, data and PDFs are available offline.

See [the three studies](examples/published-studies/README.md) for citations, data decisions and reproduction instructions. [Individual figures](examples/published-studies/figures) include PDFs, SVGs with editable labels, high-resolution PNGs, captions and alt text. [Data](examples/published-studies/data) includes the tables behind each figure.

The reader and combined PDF can be regenerated locally with the bundled Python sources. Run the commands in the studies README from this folder. All inputs needed for rendering are here. Original article PDFs and the Figshare workbook are optional for an independent source check.

The included Iris files are the rendering, print-check and branding components used in this project, from the Iris repository. For the complete skills visit https://github.com/JLSteenwyk/iris. Source data, typefaces and Iris code have separate terms as listed in the studies README and accompanying licenses.

## Review the flight illustration

Open [the comparison](examples/published-studies/review/comparison.html) to see the two drawings, the pose-matched photo credits and the landmark overlay. The [illustration workflow](skills/illustrate-science/references/pose-review.md) and helper are included. To generate another report from this folder, run

```sh
python skills/illustrate-science/scripts/landmarks.py examples/published-studies/review/godwit.json --out review.html
```

The two PNGs are matched crops of the earlier and revised flight PDFs. Both were rendered at 360 dpi using the same crop rectangle in PDF points, measured from the top left, from (10, 80) to (223, 173). The landmarks were placed by inspecting the crops and the credited reference. The comparison is a snapshot. After future drawing edits, replace the affected proof and recheck its coordinates before running the comparison.
