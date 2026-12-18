# Two clocks on Venus

[![The same point on Venus faces the Sun, faces away and faces the Sun again in 116.8 Earth days. One complete spin relative to the stars takes 243.0 Earth days.](figure.png)](figure.pdf)

[PDF](figure.pdf) · [Editable SVG](figure.svg) · [Timing bars alone](periods.pdf) · [Caption](figure.caption.txt) · [Alt text](figure.alt.txt) · [Inputs](../../skills/infographic/assets/venus.csv) · [Coordinates and times](positions.csv)

**Try it.** Follow the rose dot from the right side of the diagram. At step 2, why is it midnight? The spot is on the night side. By step 3 Venus has completed just over half an orbit and just under half a turn on its axis. The two motions are in opposite directions. Together they bring the Sun back to the same meridian.

## Check the numbers

[NASA/JPL Solar System Dynamics](https://ssd.jpl.nasa.gov/planets/phys_par.html) gives the sidereal rotation and orbital periods. Sidereal means measured against distant stars. With a Julian year of 365.25 days, the calculation is

```text
Rotation period    S = −243.018 Earth days
Orbital period     O = 0.61519726 × 365.25 = 224.700799215 Earth days
Noon to noon       D = 1 / (1/O − 1/S) ≈ 116.75036 Earth days
Midnight             = D/2 ≈ 58.37518 Earth days after the first noon
```

The negative sign records the backward rotation. Bar lengths show positive durations, anchored at zero. The drawings use one simplified circular orbit with zero tilt and uniform rates. In radians measured counterclockwise from the right, the planet lies at `2πt/O` and the spot at `π + 2πt/S` relative to the planet center. Each gold half faces the Sun. Diameters are enlarged. Cloud bands are illustrative. Times are means, unsuitable for predicting a particular local noon. [NASA's Venus overview](https://science.nasa.gov/venus/venus-facts/) offers broader context.

## Rebuild

Run from the repository root with Python 3.12 or later and an unused destination.

```sh
python -m pip install -r skills/scientific-plotting/requirements.txt
python skills/infographic/scripts/venus.py --out venus-poster
```

The [script](../../skills/infographic/scripts/venus.py) generates both the illustrated poster and the plain chart. [The export tests](../../tests/test_exports.py) measure the SVG bar lengths, locate the illuminated hemispheres, trace the arrows, and check the spot against the source periods. The diagram was drawn from geometry. No NASA artwork is included. See the [software and artwork credits](../../CREDITS.md).
