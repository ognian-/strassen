# LVI · An installed offset bank on a two-visit deadline

[Forecast](fiftysix/offsettour.md) · [Offset classes](campaign56_nocolumn.md) · [Pricing](fiftysix/offsettour.py) · [Per-start archive](../artifacts/campaign56/offsettour.json) · [Literal checks](../test_composition56_offsettour.py)

## What replacing a first question costs

Keep the 2,092 signed names after erasing all ten columns. A call gives the sorted offset at its address, including absence. Permit at most two calls per name, with one public map from the first answer to the second address. As in [LV](campaign55_lastcolumn.md), install full physical entries and tie records. Price one request per name. For $r$ possible first replies spend $\lceil\log_2 r\rceil$ bits per first visit. On an unresolved response group of size $g$, the second call must identify the name so spend $\lceil\log_2 g\rceil$ bits on it. Fees for selecting addresses and coding dictionaries are separate. The first call is compulsory on the full cohort. There is no reason to make a second call on a singleton.

For a fixed first choice $j$ and one unresolved group $G$ define
$$
     D_G=\bigcap_{\{x,y\}\subseteq G}\{a:\ O_a(x)\ne O_a(y)\}.
$$
A two-visit installation must contain $j$ and hit every $D_G$. Conversely choose any installed member of each $D_G$ as its second call. Thus with this first choice both visit total and reply total are fixed, and the only remaining optimization is a hitting problem. Minimize address count and then tied slots by [the same exact pricing as the fixed table](campaign56_nocolumn.md#installation). Every adaptive distinguishing installation is also fixed-distinguishing if all installed addresses may be read. In particular it costs at least the fixed minimum. The code prices all 76 possible first choices after the full depth check in the earlier panel and removes dominated triples of installed bits, visits and reply bits.

A useful shortcut applies when every reply has multiplicity at most two. In each nonsingleton group there is one pair. Any fixed distinguishing bank containing $j$ already hits all the required sets. The deduction can fail for a triple, where three pair distinctions need a common address. In reverse it is enough for the required service that the projected offsets and absence remain readable after revealing more columns. Thus even a two-call controller optimized at **zero** survivors serves every erasure level within two visits. This loosens the original LV request of one visit whenever possible.

## A difference between equally cheap banks

The earlier fixed minimum, $1,2,7,70,103,121,143,153,167$, works with **7** as the first address. Its 1,771 replies have maximum multiplicity two, including 321 pairs. Thus all ten columns can be erased while keeping the same installed charge and a two-call deadline. The LV quick bank also works, with either 6 or 7 first. It remains at the minimum of twelve addresses if the original LV quick obligations are imposed as well, by the earlier lower bound. On the other hand the [new equally priced fixed solution](campaign56_nocolumn.md) with addresses $1,2,70,98,103,124,143,153,169$ has **no legal first question** permitting two visits. A fixed price and a fixed partition into singleton final answers can conceal distinct decision depths.

The whole nondominated frontier follows. Tie slots are exceptional entries charged at 193 bits each. Six and seven first both leave two pairs among the original eight exceptional names. At 29 the eight names need eight second visits in four pairs. Its overall visit total is still the best. This is a reversal of fitting the first probe to the previous eight exceptions alone.

| First | Addresses | Tie slots | Installed bits | Visits | Response bits | Largest remaining class |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 7 | 9 | 8 | 3,917,885 | 2,734 | 23,654 | 2 |
| 9 | 9 | 10 | 3,918,271 | 2,726 | 23,646 | 2 |
| 21 | 11 | 9 | 4,788,376 | 2,704 | 23,638 | 4 |
| 29 | 12 | 7 | 5,223,139 | 2,647 | 23,586 | 4 |

There is a strict obstruction to finding this whole frontier by adjusting linear prices. The componentwise mean of the rows at 9 and 29 is $(4,570,705,\ 2,686.5,\ 23,616)$. Every component is smaller than the corresponding one at 21. For every nonzero nonnegative linear price **at least one of the two deterministic alternatives** strictly beats 21. It is nevertheless the unique optimal first address for the visit objective under an installation cap of 4,788,376 bits. In particular a constrained search must keep it.

With one unit per installation bit and nonnegative prices $v,r$ per visit and response bit, choose 7 through $8(v+r)\le386$, then 9 through $79v+60r\le1,304,868$, then 29. At equality the two adjoining choices tie. The second boundary lies strictly beyond the first in every nonzero direction. These price regions count one traversal of the cohort, with shared first and second decision rules. They require no splitting of installations or mixing of cohorts.

The receipt gives the four comparison banks (LV fixed, LV quick, dedicated offset, new full fixed), their usable starts, the frontier and all 76 price minima. Each row gives the selected addresses, second visits per address at least-address tie breaking, total and nonsingleton first classes, maximum class size and first width, viability on each comparison bank, the nonsingleton class sizes and memberships of the old eight, and the number of reduced obligations and size of a disjoint lower packing.
