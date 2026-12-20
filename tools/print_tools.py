"""Static examples and optional browser controls for checking artwork at placement."""

import json

from colorspacious.cvd import machado_et_al_2009_matrix


def calculator(img, source, case):
    wide, narrow = case.views
    return f"""
<div class="heading measure-heading"><span class="eyebrow">Print tools &nbsp; / &nbsp; Type and resolution</span>
<h1>Figure size calculator</h1>
<p>How large will the labels be on the printed page? Enter the width of your exported figure and the width it will occupy in the manuscript.</p></div>
<section class="size-tool" id="type-size" aria-label="Calculate final type size">
<div class="size-inputs">
<div class="size-row"><span class="eyebrow">Your figure</span><button type="button" class="reset">Reset example</button></div>
<label>Original width <span><input name="original" type="number" value="183" min="0.01" max="5000" step="any" required>mm</span></label>
<label>Placed width <span><input name="placed" type="number" value="89" min="0.01" max="5000" step="any" required>mm</span></label>
<label>Original type <span><input name="type" type="number" value="6.4" min="0.01" max="500" step="any" required>pt</span></label>
<label>Target type <span><input name="target" type="number" value="6.4" min="0.01" max="500" step="any" required>pt</span></label>
<p>Use the smallest label you want to check. Choose a target from your journal’s current instructions. These defaults are a worked example.</p>
</div>
<div class="size-output" role="status" aria-atomic="true">
<div class="eyebrow">Type at final size</div><strong>3.1 pt</strong>
<p>48.6% of the original size</p>
<p>For 6.4 pt at 89 mm, start with about 13.2 pt at 183 mm or recompose the panels at the final width.</p></div>
</section>
<p class="equation"><strong>Final type size</strong> = original type size × placed width ÷ original width. This assumes uniform scaling, including the labels.</p>
<noscript>Enable JavaScript to change the examples. The formulas and proofs below work offline.</noscript>
<section class="measure-example" id="example"><span class="eyebrow">Worked example &nbsp; / &nbsp; Palmer penguins</span>
<h2>Two ways to fit one column</h2>
<p>Reducing a 183 mm figure to 89 mm shrinks its 6.4 pt labels to about 3.1 pt. The second layout moves the drawing above the plot, keeping the same 342 penguins and 16 correlations. Screen sizes vary. Check each PDF at its intended print width.</p>
<div class="proof-pair">
<figure><a class="enlarge" aria-label="Enlarge wide figure" data-label="Scaled down" href="images/bills_nature-1640.webp">{img(wide, lazy=True)}<span aria-hidden="true">⤢</span></a>
<figcaption><strong>Scaled down · 3.1 pt</strong>The drawing and data share a row. Shrinking the page also shrinks the labels under the correlations. {source(wide.file, "Wide PDF")}</figcaption></figure>
<figure><a class="enlarge" aria-label="Enlarge recomposed figure" data-label="Recomposed" href="images/bills_nature_compact-1640.webp">{img(narrow, lazy=True)}<span aria-hidden="true">⤢</span></a>
<figcaption><strong>Recomposed · 6.3–7 pt</strong>Stacking the drawing and scatterplot leaves more width for each label. {source(narrow.file, "Single-column PDF")}</figcaption></figure>
</div>
<div class="resources"><a href="journal-ready.html#example">Check the journal proofs</a><a href="compose-figure.html#method">Plan a multipanel figure</a><a href="atlas.html">Explore editable layouts</a></div></section>
<section class="measure-example" id="resolution">
<span class="eyebrow">Raster images</span><h2>Image resolution calculator</h2>
<p>Use the pixel width of the cropped image and its own print width. For a photo in a multipanel figure, measure the photo alone.</p>
<div class="size-tool">
<div class="size-inputs">
<div class="size-row"><span class="eyebrow">Your image</span><button type="button" class="reset">Reset example</button></div>
<label>Pixel width <span><input name="pixels" type="number" value="1200" min="1" max="1000000" step="1" required>px</span></label>
<label>Print width <span><input name="width" type="number" value="89" min="0.01" max="5000" step="any" required>mm</span></label>
<label>Target resolution <span><input name="ppi" type="number" value="300" min="1" max="20000" step="any" required>ppi</span></label>
</div>
<div class="size-output" role="status" aria-atomic="true">
<div class="eyebrow">Effective resolution</div><strong>342.5 ppi</strong><p>Minimum width for 300 ppi at 89 mm is 1,052 pixels.</p>
<p>This image meets the chosen target.</p></div>
</div>
<p class="equation"><strong>Pixels per inch</strong> = pixel width × 25.4 ÷ print width in millimeters. Vector paths scale independently. Upsampling cannot recover missing detail.</p>
<p class="citations">Penguin data from <a href="https://allisonhorst.github.io/palmerpenguins/">Gorman and Palmer Station LTER</a> · CC0 · <a href="https://doi.org/10.1371/journal.pone.0090081">Gorman et al. (2014)</a></p></section>
<script src="size.js" defer></script>"""


def simulator():
    matrices = {
        mode: machado_et_al_2009_matrix(mode, 100).tolist()
        for mode in ("protanomaly", "deuteranomaly", "tritanomaly")
    }
    return f"""
<section id="simulator" class="install notes">
<div><span class="eyebrow kicker">Check your own work</span><h2>Color vision simulator</h2>
<p>Choose a PNG, JPEG or WebP. Your browser processes the image locally, on white, without uploading it. The preview fits within 1,600 pixels per side.</p>
<a href="vision/" data-local="vision/index.html">Compare the five example views</a></div>
<div>
<p>Can you follow a line through a crossing? Try grayscale and three simulations. These approximate differences in color perception using the <a href="https://doi.org/10.1109/TVCG.2009.113">Machado model</a> at severity 100. Test the final artwork with readers too.</p>
<noscript>Enable JavaScript for local image previews or open the <a href="vision/after-gray.png">grayscale example</a>.</noscript>
<div id="vision-tool" hidden>
<label for="local-figure">Select an image</label>
<input id="local-figure" type="file" accept="image/png,image/jpeg,image/webp">
<p id="image-state" role="status"></p>
<div id="vision-preview" hidden>
<div class="switch" role="group" aria-label="Simulate color vision">
<button type="button" data-model="original" aria-pressed="true">Original</button>
<button type="button" data-model="gray" aria-pressed="false">Grayscale</button>
<button type="button" data-model="protanomaly" aria-pressed="false">Protan</button>
<button type="button" data-model="deuteranomaly" aria-pressed="false">Deutan</button>
<button type="button" data-model="tritanomaly" aria-pressed="false">Tritan</button></div>
<canvas role="img" aria-label="Local figure preview"></canvas>
<button type="button" class="reset">Clear image</button>
</div></div>
<div class="resources"><a href="https://github.com/JLSteenwyk/iris/blob/main/skills/colorblind-friendly/scripts/color_metrics.py" data-local="../skills/colorblind-friendly/scripts/color_metrics.py">Model in Python</a>
<a href="figure-size.html#resolution">Check image resolution</a></div></div></section>
<script type="application/json" id="cvd-matrices">{json.dumps(matrices)}</script>
<script src="simulate.js" defer></script>"""
