# Four menus suffice at 21 steps

[Forecast](fiftyseven/menuwidth.md) · [Site maps](fiftyseven/symfaces.py) · [Enumeration](fiftyseven/_symfaces.cpp) · [Count archive](../artifacts/campaign57/symfaces.json) · [Menus and direct controls](fiftyseven/sevenbank.py) · [Assignment](fiftyseven/_sevenbank.cpp) · [Readings](../artifacts/campaign57/sevenbank.json) · [Tests](../test_composition57_sevenbank.py)

Use the [two readout conventions](campaign57_threefold.md) with seven copies of each displacement. All four menus use 108 sites among the 216 sites through layer six. The sender knows the directed count table and sends the index of the first menu that will work for both the based walk and the spatial necklace. Each mode receives its own corresponding ray reading. This works on **all 399,072,960 walks**. Duplicating the chosen sites provides the version with one reported copy loss at twice the allowance. The three-menu lower bound from [the two-message test](campaign55_motionsummary.md#why-one-bit-cannot-suffice) still applies.

## Which constraints actually affect the action?

Numbers in the first four columns count tables by the *first* eligible action in the final menu order. All 25,038,096 tables with only one walk take the first menu.

| Reading requirement | First | Second | Third | Fourth |
|---|---:|---:|---:|---:|
| All individually compulsory sites | 70,389,512 | 4,446,185 | 1,784,932 | 254,509 |
| Free | 69,561,723 | 4,999,876 | 2,038,865 | 274,674 |
| Based | 69,561,103 | 5,000,466 | 2,038,895 | 274,674 |
| Both | 69,561,103 | 5,000,466 | 2,038,895 | 274,674 |
| Both, weighted by walks | 357,756,315 | 30,072,020 | 10,275,904 | 968,721 |

**828,409 tables** pass the first individual-site test yet require switching to another menu. A smaller effect remains even with all the free-mode constraints. The first free choice is premature on 620 tables already at the first menu. On each table the based choice comes no later than the combined one. Equality of the histograms therefore proves that taking the first based choice always works for both modes on this bank. This does not imply the same for an arbitrary bank.

An example with all six possible walks in its class has individually compulsory sites $99,149,154$. The first menu contains them all. The two words below have the same directed counts, different spatial necklaces, and the same reduced ray reading there even with a base point.
```
NNDNDDNNEDEENDEENDEED
NNDNDENDDNNEDEEENDEED
```
The second menu works on all six. To reconstruct this control, enumerate every Euler circuit from the origin of the directed multiset specified by the first word. Read the actual ordered rays. Deleting any one letter type from the full-site reading and reducing again tests individual necessity. The archive includes the circuits, the conflicting indices per action and the result of each such deletion test. Here $E=(1,0),N=(0,1),D=(-1,-1)$.

## Two discarded proposals

A rotating three-menu proposal misses 2,898 tables containing 6,174 walks. For example, the following two walks have the same count table. They require both sites 26 and 27. No single menu in that proposal includes both.
```
EEEEEENDNEDNDNDNDDNDN
EEEEENEDENDNDNDNDDNDN
```

An early four-menu proposal misses just 15 tables containing 86 walks. One failure arises from four walks requiring $10,64,65,66$. In that example a different pair collides depending on the action. Seven substitutions fix the full test.

| Menu | Out | In |
|---|---|---|
| First | 20, 31, 160, 209, 210 | 55, 66, 67, 115, 116 |
| Second | 15 | 55 |
| Third | None | None |
| Fourth | 202 | 252 |

The proposals came from local swaps scored on sets of individually compulsory sites. The proof of sufficiency uses the complete [bounded-face obligations](campaign57_threefold.md#all-bounded-faces) after the swaps. For both discarded banks, the number of tables with no menu at all agrees with the individual-site test. Thus the forecast that larger faces might defeat a whole bank is still stronger than these examples. They defeat a selection rule inside a sufficient bank.

## Checking the symmetry reduction

Permute the three unprojected coordinates. In addition one can negate the positions and reverse the walk together. This gives twelve actions on the directed edges, on the punctures and on count tables. Reversal exchanges the ends of each edge as well as the order of the edges. An invertible linear change of coordinates, possibly with time reversal, preserves equality of based homotopy classes and equality of free homotopy classes. The ray words may change. The face deletion tests transport under exactly these maps. Every image keeps its sites in the same radial layers.

Keep a walk if its additive bucket number is minimal among the twelve images. At a tie choose the least *full sorted spatial edge multiset*. This retains a full count class, since the decision depends only on the multiset. Compute the stabilizer by exact multiset equality. Apply one group element per coset to every obstruction before comparing to menus in the original coordinates. The last twenty ternary digits suffice to store a walk because their sum determines the missing first letter by balance.

| Quantity | Value |
|---|---:|
| Walks before resolving bucket ties and stabilizers | 33,370,029 |
| Table orbits with six images | 9,705 |
| Table orbits with twelve images | 6,401,409 |
| Expanded tables | 76,875,138 |
| Expanded based-ambiguous tables | 51,837,042 |
| Walks on those tables | 374,034,864 |

The two mode-specific obstruction histograms in the count archive count **one per orbit**. The assignment tables above count **all images**. As controls, expanded totals agree with direct enumerations from 9 through 18 steps. On the eighteen-step bank even the full first-action histograms in each mode agree with the direct replay. At 21 steps the Python control regenerates actual circuits and verifies the recorded collisions on the physical panels, independently of the face tests.
