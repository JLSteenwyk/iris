# Small experiments in figure design

Run `python examples/comparisons/render.py --out new-proofs` from the repository root after installing [the plotting dependencies](../../skills/scientific-plotting/requirements.txt). The [source](render.py) uses fixed public or synthetic inputs. Inspect these examples alongside the [full studies](../scientific-plotting/).

| Question | Start | Inspect |
|---|---|---|
| What can a pair of means hide? | [Two bars](proof/means.pdf) | [Darwin's paired seedlings](../scientific-plotting/benchmark/botany/) show two exceptions among 15 pairs. The mean of the crossed column exceeds the other mean by 6.65 cm. Weighting each pot equally gives a 5.80 cm difference. |
| How many flowers occupy a point? | [Opaque scatter](proof/opaque.pdf) | [An interactive iris](../scientific-plotting/iris/) separates flowers at identical lengths. Both versions use the same 150 rows. |
| Are the leaders still attached? | [Construction lines](proof/construction.pdf) | [Editable flower](proof/flower.svg) and [landmarks in mm](proof/flower.json) use the same [anatomy](../../skills/scientific-plotting/templates/plates/iris_art.py). These are two renderings of one drawing. |
| Can you find all four errors? | [Intentionally faulty SVG](draft.svg) and [simulated table](samples.csv) | [Audit](proof/audit.pdf). The original trial used the same draft without the visible warning. Its embedded description is deliberately incorrect. |
| Does a key survive a name change? | [Early and late](../scientific-plotting/atlas/proofs/paired-89.pdf) | [Named visits](proof/restyled/figure.pdf) use [a scoped style](style.json). The renderer checks the two sets of keys, values and positions for equality. |
| What if all values are equal? | [Ordinary simulation](proof/typical/figure.pdf) | Set every value to one in [a copy](proof/ties.csv). The [stress proof](proof/ties/figure.pdf) groups 20 IDs under each of three marks. Inspect [the membership list](proof/ties/marks.json). |

The visit names and symbol change illustrate a hypothetical project convention. The final two examples use simulated observations. The stress test deliberately changes the values while retaining the IDs. A preview and its redesign need not be comparable treatments in a reading experiment.

Iris data adapted from [Fisher, UCI Iris](https://doi.org/10.24432/C56C76), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [historical maize transcription](../scientific-plotting/benchmark/botany/brief/) uses Darwin (1876), Table XCVII. See [credits and methods](../../CREDITS.md).
