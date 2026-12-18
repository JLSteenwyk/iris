---
name: illustrate-science
description: "Draw or refine bespoke biological anatomy, a specimen, scientific apparatus, a process diagram or a hypothesized mechanism. Use when the drawing itself is the deliverable, including editable vector schematics and measurement callouts."
---

# Scientific illustration

Start with the view a reader needs. A face-on drawing can expose the positions of floral organs. A section can show their attachments. If the decisive feature is hidden, use another view or a keyed detail. Preserve chirality, viewing direction and anatomical continuity when changing views.

## Turn the reference into geometry

- Identify organism, stage, orientation, structure and omission risks. Inspect supplied imagery first. Verify uncertain anatomy against an appropriate primary source, collection or field guide. Record which features each source supports. Draw original paths unless the user has supplied or authorized a specific asset for reuse.
- Name at least the outer boundary, the attachment or junction that distinguishes the subject, and the landmark needed by the label or measurement. Make these named points or curves in local coordinates. Return their transformed positions from the drawing routine. Connect downstream arrows, brackets and labels to those returned positions.
- Build the silhouette, then overlapping structures in anatomical order. Join components at shared endpoints. Reduce secondary texture before losing a diagnostic bend, branch, joint, pore, orientation or cut boundary. A miniaturized organism key may need a separate drawing.
- Keep genuinely measured geometry separate from illustrative shape. Two measured flower dimensions can constrain a contour's maximum length and width while the curvature remains schematic. An isotropic transformation preserves aspect ratio. State when drawings are independently normalized. Omit physical scale bars on uncalibrated drawings.
- Encode uncertainty at the uncertain feature. A dashed transition can mean “proposed” if defined nearby. Arrowheads express a named operation or direction. Use plain leaders for labels. Never synthesize microscopy, gel bands or observations as measured evidence.

## Finish the artwork

Use the requested medium. For editable schematics prefer named SVG groups or a vector-capable drawing script with live labels and a separate leader layer. Respect an existing palette. Default to `ggpubfigs` in R or `pypubfigs` in Python, starting with `contrast_three` and neutral context. Reuse the same outline for a measurement and its enlargement.

Inspect the saved artifact at intended size and in monochrome. Follow every leader from the text to its visible endpoint. Confirm silhouette recognition without the label, closed fills, overlap order, number and placement of parts, and any calibrated distances. Distinguish the reference, the reconstruction and the unmeasured conventions in the caption. Include source credits and editable artwork. For publication check the venue's illustration and AI rules before producing final art.

With the full collection consult `../scientific-plotting/references/illustration.md` and `../scientific-plotting/templates/plates/art.py` for drawing primitives and landmark examples. The iris example uses one set of anchors for the frontal view and separate scaled outlines for the two measured widths.
