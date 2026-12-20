# Three papers, redrawn with Iris

These original figures answer one question each with published records. Each PDF is a 178 × 149 mm vector plate. Each SVG has editable text and stable identifiers for its data marks. The PNGs are 360 ppi. Captions and plain-language descriptions are in `figures/`. The examples use the Iris plotting, scientific illustration, figure series and evidence verification workflows.

## 01 · Is five enough to be a specialist?

[Figure](figures/yeast.pdf) · [Editable SVG](figures/yeast.svg) · [Worksheet extract](data/yeast.csv)

[Opulente, LaBella et al. (2024), *Science* 384, eadj4503](https://doi.org/10.1126/science.adj4503). Genomic factors shape carbon and nitrogen metabolic niche breadth across Saccharomycotina yeasts. See Figure 3A, the accompanying class definitions and the discussion of the 64 records at five sources on article page 6.

The [Figure 3 deposit, version 2](https://doi.org/10.25452/figshare.plus.22806455.v2) by Dana Opulente is CC0. The [classification archive](https://ndownloader.figshare.com/files/41164340) contains the original workbook. The extract keeps Sheet1 rows 2–854, columns A, B, C and E. Species labels were trimmed. Use the worksheet row as the key. The 853 records have 852 distinct strain labels. Rows 832 and 833 both read yHAB162. The separate [updated data S3 file](https://ndownloader.figshare.com/files/54122423) contains 854 data rows. Mixing the files changes the denominator. This panel preserves the original workbook and does not adjudicate strain identity.

The authors assigned classes using a permutation analysis. The three specialist records at breadth five are rows 129, 379 and 822. The remaining 61 have a standard classification. Each vertical stack preserves every row. Its height only separates symbols, with up to four per level. Each median strip counts occupied slots and does not encode particular substrates. The cell is a schematic of budding with a neck and prior bud scars, guided by the [Saccharomyces Genome Database](https://wiki.yeastgenome.org/index.php/What_are_yeast%3F). This is a descriptive comparison of carbon breadth. It does not reproduce the paper’s evolutionary analyses.

## 02 · Which bird flew farthest?

[Figure](figures/flight.pdf) · [Editable SVG](figures/flight.svg) · [Track summaries](data/flight.csv)

[Gill et al. (2009), *Proceedings of the Royal Society B* 276, 447–457](https://doi.org/10.1098/rspb.2008.1142). Extreme endurance flights by landbirds crossing the Pacific Ocean: ecological corridor rather than barrier? [Published PDF, Table 1, page 451](https://pure.rug.nl/ws/portalfiles/portal/14988485/2009ProcRSocBGill.pdf#page=6).

The CSV records factual measurements from all nine tracks, with dates standardized and endpoint names shortened. Table 1 uses Ø in two flag IDs. Section 3 distinguishes six landfalls and three tracks ending with a lost signal. The text places two lost transmissions near the Solomon Islands at distances over 8,000 and 10,000 km. The correspondence to BØ and E8 is inferred from the locations and distances. E8’s table entry names Pavuvu. Treat that as a region. Z7 was later sighted in New Zealand. Travel times are estimates from intermittent satellite data. The different transmitters on males and females confound a comparison between sexes.

The regional markers use approximate locations for the southern Yukon–Kuskokwim Delta and Piako estuary. This map does not interpolate a route or calculate the reported distances. Coastlines are from [Natural Earth, 1:110m land](https://www.naturalearthdata.com/downloads/110m-physical-vectors/110m-land/) in the public domain, reprojected orthographically. The original flight profile is schematic. It depicts the species in flight and cannot establish the appearance of E7. The drawing uses the [New Zealand Birds Online gallery](https://www.nzbirdsonline.org.nz/species/bar-tailed-godwit) for pose and anatomy. Tony Whitehead’s [October 2009 side view at Miranda](https://www.nzbirdsonline.org.nz/assets/95597/1691445859-godwit-d300-3423.jpg?auto=format&fit=max&w=940) shows the tucked feet extending just past the folded, barred tail. His ventral view from January 2010 and Noel Knight’s [Kidds Beach flight view](https://www.nzbirdsonline.org.nz/assets/95597/1691445873-imgp5133.jpg?auto=format&fit=max&w=940) help distinguish feet from feathers. The [Cornell Lab field account](https://www.allaboutbirds.org/guide/Bar-tailed_Godwit/id) describes the bill and plumage. The photographs are credited for visual reference only. No photograph is included, and no pose measurements enter the track analysis.

## 03 · How close to Earth’s density?

[Figure](figures/transit.pdf) · [Editable SVG](figures/transit.svg) · [Planet parameters](data/transit.csv)

[Agol et al. (2021), *The Planetary Science Journal* 2, 1](https://doi.org/10.3847/PSJ/abd022). Refining the Transit-timing and Photometric Analysis of TRAPPIST-1: Masses, Radii, Densities, Dynamics, and Ephemerides. [Published PDF, Tables 5 and 6, pages 15 and 18](https://ntrs.nasa.gov/api/citations/20210000129/downloads/Agol_2021_Planet._Sci._J._2_1_Refining.Trappist1.pdf). Adapted under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The extract reorganizes the fitted values and uncertainties by planet. Both panels are new.

Table 5 supplies the radius ratio, transit depth in percent, duration in minutes and unsigned impact parameter. A silhouette is centered above each disc center by the fitted impact parameter in stellar radii. Each chord is a straight-line approximation. The stellar shading is illustrative. Transit depth in the paper is 100 times the squared radius ratio. The timed interval extends from first to fourth contact. The silhouettes are separate events.

Table 6 provides density in Earth units and asymmetric uncertainty magnitudes. Whiskers run from the central value minus the lower error to the value plus the upper error. No confidence level was assigned beyond the table’s description. The comparison uses bulk density, with Mars at 0.713 of Earth’s density from section 6. The original analysis fits transit timing and photometry. An interior composition cannot be inferred uniquely from these plots.

## Rebuild and verify

From the Iris root, or the root of the source kit, activate Python 3.12 or newer and run

```sh
python -m pip install -r skills/iris/requirements.txt
python examples/published-studies/render.py
python examples/published-studies/verify.py
python examples/published-studies/gallery.py --out gallery
```

Open `gallery/Iris-studies.html` locally. All figure downloads and data are embedded. Article links require internet access. Use the record selector or click a mark to trace it to the source. The next and previous buttons follow worksheet order, descending distance or planet order. An orange ring indicates the selection only in the reader.

The optional comparison against the original sources needs openpyxl. Save the unchanged classification archive as `class.zip`, the Groningen PDF as `flight.pdf` and the NASA PDF as `transit.pdf` in one directory. Run `python examples/published-studies/verify.py --sources PATH`. It checks file versions, workbook values, track fields and all 84 numeric planetary entries. Endpoint interpretation and anatomy require a separate reading. The independent export reader also compares SVG geometry against the PDF and the source extracts. A changed dataset requires editorial review of the fixed study questions, captions and limits before reuse.

The figures use Iris’s physical canvas, the pypubfigs 1.2.0 simple theme with the contrast_three, deep_three and ink_pine_teal palettes ([Steenwyk & Rokas, 2021](https://doi.org/10.1128/MRA.00871-21)) and [Matplotlib](https://doi.org/10.1109/MCSE.2007.55) 3.11.2. The plotting and drawing code and prose were prepared with AI assistance. All illustrations are new vector drawings. The original papers and their artwork are not distributed. Data and attribution terms above remain separate from the Iris MIT license. The reader embeds DM Sans and Newsreader with their SIL Open Font License notices. These studies have not undergone author, editorial or human comprehension review.
