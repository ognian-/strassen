# Three menus cost 110 sites each at the first new failure

[Question](fiftyseven/menuwidth.md) · [Prediction](fiftyseven/corethree.md) · [Circuit seeds](fiftyseven/_seeds7.py) · [Physical checks](fiftyseven/coregraph.py) · [Incidences](../artifacts/campaign57/coregraph.json) · [Integer inequalities](fiftyseven/_threeprices.py) · [Weights](fiftyseven/_coreprices.json) · [Verifier](fiftyseven/coreprice.py) · [Exclusions](../artifacts/campaign57/coreprice.json) · [Upper construction](fiftyseven/sevenplus.py) · [Readings](../artifacts/campaign57/sevenplus.json) · [Tests](../test_composition57_coreprice.py)

At 21 steps **three menus for the based walk require at least 110 sites on the largest menu**. Three rotations of the same 110-site menu serve both the based and the free mode when the index must be sent before learning the mode. Hence the joint price is also exactly 110. At the half-size allowance of 108 the [four-menu construction](campaign57_sevenbank.md) is optimal. After [three sufficed at fifteen](campaign56_jointreader.md) and [eighteen](campaign57_threefold.md) steps, this is the first new failure. In a fixed-width message alphabet, three and four indices still both cost two bits.

With $e$ reported copy losses after installing one menu the based and joint three-menu prices are exactly $110(e+1)$ copies. For the upper bound repeat each site. For the lower bound retain only sites with at least $e+1$ copies on a menu. Each compulsory site must still be retained on the menu selected for its table, since losing every copy of it alone causes confusion. The entire lower proof below only uses simultaneous individual necessities. Loss of a location with all its copies is a different contract.

## Upper bound

The [first menu](fiftyseven/sevenplus.py) is a union of integer intervals in the original site labels. The other two are its successive rotations by $120^\circ$. The proposal came from a rotating integer assignment constrained by compulsory pairs, followed by adding uncovered triple constraints. The verification returns to [every bounded-face requirement](campaign57_sevenbank.md#checking-the-symmetry-reduction) on the original count tables. The same run checks the original three trial banks as controls.

| First admissible menu | First | Second | Third | Missed |
|---|---:|---:|---:|---:|
| Based and joint tables | 64,065,628 | 10,092,364 | 2,717,146 | 0 |
| Free tables | 64,098,325 | 10,059,727 | 2,717,086 | 0 |
| Joint walks | 300,802,056 | 82,603,531 | 15,667,373 | 0 |

## Lower bound from actual circuits

For each of 101 directed count tables the verifier regenerates all Euler circuits from the origin. There are 1,074 such circuits before applying the twelve symmetries. On each one, read the full ordered ray word. For a single site, delete its generators and reduce. A collision now means the site is compulsory even if the menu may contain **every other site**. Thus every set of individually compulsory sites on one table must be contained in one menu. Transporting by the twelve physical symmetries gives 5,532 distinct required pairs and 10,272 distinct required triples from these tables. This step uses no optimization and does not require the full population census. All required sites lie on the first six layers. Adding other locations cannot remove a compulsory pair.

Number the sites in each of the six sectors from 0 through 35 in their original order, leaving out the outermost layer of the full seven-layer hexagon. The first 25 in each sector form its core. Two vertices are adjacent when a required pair contains both. Write $D_i$ for the closed neighborhood of $i$. The direct checks give two important properties.

* Every core is a clique.
* The innermost site of every sector is adjacent or equal to **every core site**. Call the six innermost sites the hubs.

A site private to menu $j$ forces every vertex of $D_i$ onto that menu. Thus the private core sites of a sector can carry at most one label. If such a site exists, label the sector by its menu, otherwise write zero. A nonzero label forces the entire core and all six hubs onto that menu. The circular sector order in the original numbering is $0,1,4,5,3,2$. Rotations and reversals of this order are induced by actual symmetries, which the verifier checks. With renaming of the three menus there are 95 patterns on $\{0,1,2,3\}^6$. The test independently expands them to all 4,096 words without overlap.

### Necessary conditions for a given pattern

Let $x_{ij}$ indicate site membership, $p_{ij}$ indicate that $i$ is private to $j$, and $T$ bound all three loads. For each site and menu use
\[
 \sum_j x_{ij}\ge1,\quad \sum_j (x_{ij}+p_{ij})\ge2,\quad
 x_{ij}+\sum_{h\ne j}p_{ih}\le1,\quad
 p_{ij}+\sum_{h\ne j}x_{ih}\ge1,\quad
 p_{ij}\le x_{vj}\quad(v\in D_i).
\]
Every site occurs in a required pair. On a labelled sector require at least one private site of the given label in its core. On a zero sector forbid all private core sites. Let $F_j$ contain all sites fixed on menu $j$ by the pattern or by a temporary hypothesis that a particular site is private. Reject $|F_j|>109$. Forbid privacy on another fixed menu's sites and when $|F_j\cup D_i|>109$. When $|F_j\cup D_i\cup D_h|>109$, also impose $p_{ij}+p_{hj}\le1$. Finally $\sum_i x_{ij}\le T$.

For a required triple $a,b,c$, add any ordering of the valid inequality
\[
             x_{a1}+x_{b2}+x_{c3}\ge1 .
\]
Indeed whichever menu takes the whole triple supplies one term. This is stronger than asking every pair to have a shared menu. It is exactly the [joint decision problem](campaign57_jointorders.md) for a particular obligation.

### Checking the lower certificates

An early row of a pattern's certificate assumes one additional private membership. After excluding it, exclude all its images under the stabilizer of the pattern. Every elimination uses the previously excluded orbits, so this step respects symmetry. The last row, marked $-1$, has no additional hypothesis. The verifier regenerates each system, checks all named triples against a single-table requirement, and applies the supplied nonnegative integer multipliers.

Write the weighted sum of the inequalities as $w\cdot u-gT\le b$, where $u$ comprises the unfixed membership and privacy entries. Every surviving numerical certificate has $g>0$ and
\[
                    \sum_\ell\min(0,w_\ell)-b>109g.
\]
This follows using $0\le u_\ell\le1$ for each entry, even without integrality. The computation of the two integers on the two sides is the check. Floating point optimization served only to propose the weights. A lower value derived using exclusions at 109 cannot be extrapolated to a higher cap without checking those exclusions again.

Of 124 checks, 109 use integer combinations with 60,086 nonzero weights altogether. The remaining 15 encounter a direct overload or a sector with no possible private site. The last two difficult patterns use 22 and 75 triple inequalities respectively. At $112233$ the final weighted inequality gives $T\ge108970/999>109$, after five conditional eliminations. At $011022$ it gives $T\ge109163/1001>109$, after three. Thus even a pattern with entire sectors lacking a private core site cannot fit.

In the [weight file](fiftyseven/_coreprices.json) each pattern lists triples of fields. The first field is $3i+j$ with label $j$ zero-based, or $-1$ for the terminal check. The second gives any required three-term inequalities as variable indices. The last is either a direct contradiction or pairs of zero-based inequality index and positive integer weight in the order of [the system generator](fiftyseven/_threeprices.py). Run `coregraph`, `sevenplus` and `coreprice` in the campaign driver to rebuild the checks. The integer proof needs only the physical circuit tests, the weight file and the elementary inequalities.
