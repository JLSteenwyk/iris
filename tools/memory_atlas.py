"""The optional, local Iris Memory exercise in the static Atlas."""

from base64 import b64encode
from pathlib import Path

from cases import View


def memory_html(img, proof, source):
    def plate(name, title, alt, width=1200):
        base = "memory/iris-" + name
        path = "docs/" + base + ".pdf"
        preview = img(View(title, path, alt), width, True)
        return f"""<a class="enlarge" href="{proof(path, width)[0]}" data-label="{title}" aria-label="Enlarge {title}">
{preview}<span aria-hidden="true">⤢</span></a>
<figcaption><span>{title}</span>
<a href="{base}.pdf" aria-label="{title} PDF">PDF</a>
<a download href="{base}.svg" aria-label="Download {title} editable SVG">SVG ↓</a></figcaption>"""

    def choice(letter, value, name, title, alt):
        return f"""<div class="mem-card">
<label><span class="mem-letter">{letter}</span>{title}
<input type="radio" name="memory-style" value="{value}" aria-label="{title}" hidden></label>
<figure data-memory="{name}">{plate(name, title + " · 89 mm", alt)}</figure></div>"""

    key = choice(
        "A",
        "key",
        "lesson",
        "Shared key",
        "A circle marks early length and a triangle marks late length. S3 drops from 15 to 11 mm. S4 stays at 13 mm. S5 has no late value.",
    )
    direct = choice(
        "B",
        "direct",
        "labels",
        "Direct labels",
        "Early and Late are printed by each point. S3 drops from 15 to 11 mm. At S4 the tied marks are stacked. Only the early value is present for S5.",
    )
    transfer = ""
    for slug, name, desc in (
        ("baseline", "Default", "A key identifies crossed and selfed plants."),
        (
            "remembered",
            "With memory",
            "Group names sit by each pot mean and the connecting lines are lighter.",
        ),
    ):
        transfer += f"""<figure class="mem-transfer" id="maize-{slug}" data-memory="{slug}">
{
            plate(
                slug,
                name + " · 183 mm",
                "Darwin’s maize data. "
                + desc
                + " The matrix shows 15 paired differences. Pot I is the only one with a negative mean. The last panel shows the full ranges.",
                1960,
            )
        }
</figure>"""

    return f"""
<section id="memory" aria-labelledby="memory-title">
<div class="mem-intro">
<div><span class="eyebrow">Iris Memory &nbsp; / &nbsp; 01</span>
<h2 id="memory-title">Where do you look <em>first?</em></h2></div>
<p>Find the sapling that lost 4 mm. Which labeling style made it easier?
Both proofs use the same 11 observations from six simulated saplings. Every point stays in place.</p></div>
<fieldset class="mem-comparison"><legend class="sr">Choose a labeling style for paired measurements</legend>
<div class="mem-pair">{key}{direct}</div></fieldset>
<div class="mem-tools" hidden>
<div class="mem-options">
<label>Apply to <select id="mem-scope">
<option value="personal">My paired figures</option>
<option value="lab">A lab</option>
<option value="manuscript">A manuscript</option>
</select></label>
<label>Reason <select id="mem-reason"><option value="preference">Optional</option>
<option value="fewer-lookups">Fewer lookups</option><option value="less-clutter">Less clutter</option>
<option value="readability">Readability</option><option value="consistency">Consistency</option>
<option value="hierarchy">Visual hierarchy</option></select></label>
<button type="button" id="mem-undo" disabled>Undo</button></div>
<div class="mem-decisions" role="group" aria-label="How should Iris use this choice?">
<button type="button" data-decision="once">Use this once</button>
<button type="button" data-decision="prefer">Prefer for similar figures</button>
<button type="button" data-decision="avoid">Avoid this style</button>
<button type="button" data-decision="both">Both work</button>
<button type="button" data-decision="skip">Skip</button>
</div>
<div class="mem-receipt"><div>
<p id="mem-summary" role="status" aria-live="polite">Choose A or B, then decide when Iris should use it.</p>
<p class="mem-local">This page keeps nothing after reload. Only a reviewed import can change your local profile.</p>
</div><button type="button" id="mem-download" hidden>Save decision ↓</button></div>
<details id="mem-transfer"><summary>Use a decision with your assistant or preview a guide</summary>
<p>Save the decision, then give the file to <a href="learn-figure-style.html">learn-figure-style</a>.
Ask it to preview the change and show conflicts. For a lab or manuscript, specify the destination.
A one-time choice stays with one figure. To avoid a style in this two-option exercise, Iris proposes the other one.</p>
<label for="mem-upload">Preview a guide exported by Iris with one paired labeling rule</label>
<input id="mem-upload" type="file" accept=".json,application/json">
<p id="mem-upload-status" role="status"></p></details></div>
<noscript><p>The comparison works on paper. To select or export a preference, enable JavaScript or ask Iris to remember the labeling you prefer.</p></noscript>
<div class="mem-intro mem-next"><div><span class="eyebrow">A new dataset &nbsp; / &nbsp; 02</span>
<h2>From leaves to <em>maize</em></h2></div>
<p>In this worked example, the researcher asked for direct labels and lighter lines. A fresh session applied both choices to Darwin’s 15 maize pairs. Can you find the only pot with a negative mean difference?</p></div>
<div class="mem-switch" role="group" aria-label="Compare the maize proofs" hidden>
<button type="button" aria-controls="maize-baseline" aria-pressed="false">Default</button>
<button type="button" aria-controls="maize-remembered" aria-pressed="true">With memory</button>
</div>
{transfer}
<div class="mem-source"><p>Pot I averaged −1.1 cm. The intervals show the full observed ranges.
All 15 pairs, four pots and five unused slots agree across the exports. The drawings are schematic.</p>
<p>Charles Darwin (1876), <cite>The Effects of Cross and Self Fertilisation in the Vegetable Kingdom</cite>, Table XCVII, p. 234. Measured in eighths of an inch and converted to centimeters.</p></div>
<nav class="resources" aria-label="Iris Memory example files">
{source("examples/memory/visits.csv", "Simulated visits")}
{source("skills/iris/templates/plates/inputs/darwin-maize.csv", "Original measurements")}
{source("examples/memory/demo.py", "Reproduce the example")}
<a href="memory.html">Watch Iris Memory</a>
{source("skills/iris/references/memory.md", "Memory guide")}</nav>
</section>"""


def memory_feature(heading="h2"):
    track = Path(__file__).resolve().parents[1] / "docs/memory/demo.vtt"
    captions = b64encode(track.read_bytes()).decode("ascii")
    return f"""<section class="memory-feature" id="iris-memory" aria-labelledby="memory-heading">
<div><span class="eyebrow kicker">Personalized scientific figures</span>
<{heading} id="memory-heading">Iris <em>Memory</em></{heading}>
<p>Tell Iris how you like paired plots. With your approval, it saves that choice locally and applies it to the next dataset, even in a fresh session.</p>
<div class="memory-actions"><a class="primary" href="atlas.html#memory">Compare two plots →</a>
{'<a href="memory.html">How it works</a>' if heading == 'h2' else '<a href="#try-memory">Try the prompt</a>'}</div></div>
<div class="memory-screen">
<video controls playsinline preload="none" width="1920" height="1080" poster="memory/poster.jpg" aria-label="Teach Iris once. A paired plot demonstration.">
<source src="memory/demo.mp4" type="video/mp4">
<track kind="captions" src="memory/demo.vtt" data-offline="{captions}" srclang="en" label="English">
<a href="memory/demo.mp4">Watch the Iris Memory demonstration</a></video>
<div><span>Teach Iris once · 48 seconds</span><a href="memory/transcript.txt">Transcript</a></div>
</div></section>"""


def memory_page(copybox, source, view, img):
    prompt = "For paired measurements, label the groups directly and keep the connecting lines light. Remember this for me."
    return memory_feature("h1") + f"""
<section class="memory-guide" id="try-memory">
<div><span class="eyebrow kicker">01 &nbsp; / &nbsp; Save a preference</span>
<h2>Which edits should Iris remember?</h2></div>
<div><p>Start with <a href="./#install">the iris skill</a> in a <a href="./#agents">compatible assistant</a>. Use a session that can run Python and write to the same local profile each time. An ordinary correction applies to one figure. Ask Iris to remember a choice to reuse it across sessions.</p>
{copybox(prompt, "paired measurement prompt", "wide")}
<p>With a direct install, start with <code>/iris</code> in Claude Code, <code>$iris</code> in Codex or “Use the iris skill” in OpenCode, Cursor, GitHub Copilot, Gemini CLI and other skill-aware clients. The Claude Code plugin uses <code>/iris:iris</code>.</p>
<p>In a fresh session using the same local profile, ask “Draw Darwin’s maize example. Why did you use those labels?”</p></div></section>
<section class="memory-guide" id="paired">
<div><span class="eyebrow kicker">02 &nbsp; / &nbsp; Check the evidence</span>
<h2>From leaves to <em>maize</em></h2>
<p>The film uses scripted prompts and real Iris exports. In the simulated leaf study, S3 shrinks from 15 to 11 mm. S4 stays at 13 mm. S5 has no second reading.</p>
<p>On Darwin’s 15 maize pairs in four pots, look at panel c. Only pot I has a lower crossed mean. Changing the labels leaves all the values in place.</p>
<a href="atlas.html#memory">Compare the original and revised plots →</a></div>
<div><a href="memory/iris-remembered.pdf">{img(view, 1640, True)}</a>
<p>Darwin (1876), Table XCVII, p. 234. Heights in cm. Plants are schematic. Panel d shows the observed range of paired differences.</p>
<div class="resources"><a href="memory/iris-remembered.svg">Editable SVG</a>
{source("skills/iris/templates/plates/inputs/darwin-maize.csv", "Maize data")}
{source("examples/memory/demo.py", "Reproduce the demo")}</div></div></section>
<section class="memory-guide" id="controls">
<div><span class="eyebrow kicker">03 &nbsp; / &nbsp; Keep control</span>
<h2>What happens when you change your mind?</h2></div>
<div><h3>Make an exception</h3><p>Say “Use a key just this once.” The next paired plot uses the saved labels again. A manuscript can have its own convention. Scientific accuracy and journal requirements take priority.</p>
<h3>Share one convention</h3><p>Ask Iris to export just the labeling rule for your lab. Each collaborator previews the guide and approves it locally. The Atlas can download a proposed decision but cannot change a profile.</p>
<h3>Forget a preference</h3><p>Say “Forget my paired label and line preferences.” New figures return to the defaults. A saved project keeps its original settings so it can be rebuilt with the same data, layout and renderer. Previously exported copies stay separate.</p>
<h3>Where is it stored?</h3><p>Iris stores approved choices in local plaintext files under <code>~/.iris/memory/</code>. Use <code>IRIS_MEMORY_DIR</code> to choose a private directory. The memory tool saves structured choices and leaves chat history out. Ask Iris to inspect, disable or reset memory.</p>
<div class="resources">{source("skills/iris/references/memory.md", "Memory controls")}
{source("skills/iris/references/memory-gallery.md", "References and sharing")}
<a href="learn-figure-style.html">Build a lab guide</a></div></div></section>"""
