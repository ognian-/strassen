# LVI · Which register widths can be worth installing?

[Weighted workload](campaign56_idleclocks.md) · [Interior prices](campaign56_interior.md) · [LV minimum widths](campaign55_seedlookup.md) · [Replay](fiftysix/narrow.py) · [Evidence](../artifacts/campaign56/narrow.json) · [Tests](../test_composition56_narrow.py)

At the two minimum widths we reduced the upper bounds and raised the lower bounds. The prices below concern total changes on the same 3,740 reporting histories at peak four, plus $\lambda$ extra copies of each conditional report $ei,el$ as in the [workload comparison](campaign56_idleclocks.md). All later physical continuations are required. The exact unrestricted totals in the first two rows remain open.

| Model | Width | Lower | Upper | Exact with LV codes through date three retained |
|---|---:|---:|---:|---:|
| Persistent seed | 8 | $12128+2\lambda$ | $12288+2\lambda$ | $12288+2\lambda$ |
| Common mask | 9 | $12101+2\lambda$ | $12322+2\lambda$ | $12322+2\lambda$ |

## Width at a separate installation price

Let $\tau\ge0$ be a fee per cell, paid once for the complete workload. Write $P_w,C_w$ for minimum total changes at fixed width and the given $\lambda$ under the two conventions. Only widths at least the minimum are available. The [interior formulas](campaign56_interior.md) and [wide optima](campaign56_idleclocks.md) imply the following conclusions even with the remaining intervals.

* With a persistent seed **nine is never optimal**. Indeed $2P_9>12288+2\lambda+P_{10}\ge P_8+P_{10}$ on every segment of the two known piecewise-linear curves, including the final unbounded segment. The two possible widths at positive fees are ten then eight, switching at $(P_8-P_{10})/2$. For uniform traffic the switch lies in $[196,276]$.
* With one code per mask **eleven is never strictly optimal**. Here $2C_{11}\ge C_{10}+C_{12}$, and $2(C_9-C_{10})>C_{10}-C_{12}$. At positive fees the transition from twelve to ten is at $\max(0,(223-3\lambda)/2)$, followed by the switch to nine in $[142+\lambda,363+\lambda]$. At a zero first threshold ten already ties twelve before any fee. At zero installation price larger widths can tie by padding.

These are two different kinds of value. The eleven-cell controller with the lowest uniform traffic for its width uses the asymmetric $hm$ omission. Once a cell fee is included, the winning ten-cell omission can instead go straight to the twelve-cell double omission. Conversely, searching only widths on that price envelope would hide the asymmetric solution.

## Repricing the old programs

Conjugate every register reading and address of the original [LV table](campaign55_seedlookup.md) by the following involutions, including the updater after all reporting dates.

* For the persistent seed exchange $99,97$ and exchange $92,94$.
* For a common mask exchange $269,261$.

On reporting histories only the fourth date changes. In the first model each seed saves eight and in the second the total saving is twenty. Since these are permutations of the whole alphabet, all old continuation identifications are preserved. In particular a code that looked free at the four reporting dates could already have been occupied off those dates. Merely overwriting one of the recorded values would not justify an implementation.

The converse keeps the old codes through date three and gives the last date every remaining freedom, even ignoring physical continuation after reporting. For the persistent seed, allow each branch to choose its own optimal arrangement independently. These two relaxed problems are isometric by the old bit exchange, complementation and gate relabelling. For a common mask use all physical fourth-date masks together. Each mask needs a different value. For every candidate last code check all paths ending there and the four-change limit, including any last transition whose address has already been used at an earlier date. The price $c_{ij}$ is the change in total flips on these paths relative to the old code. The [integer duals](fiftysix/narrow.py) verify $u_i+v_j\le c_{ij}$ with $v_j\le0$ on all legal entries. Their sums are $-8$ per branch and $-20$ jointly. Thus even a new matching on the full bit cube cannot do better without changing the prefix.

## What eight bits forbid on one arm

Continue the notation $F,z,p,q,S$ of the [interior argument](campaign56_interior.md#prices-on-a-single-branch). A double omission on that branch requires ten cells. So after suppressing $z$ the child $p$ changes the register initially. Other first choices, including no omission, already cost at least 6,148 on this branch. We analyze $z=e,h,k$.

**At eight cells $S$ must be empty.** First strengthen steps 1–5 of the [width-nine lemma](campaign56_interior.md#nine-cells-force-at-most-three-free-contexts) to $|S|=1$. The argument excluding a zero pair still applies. When an ordinary triple with child returns a first unit $x$, the old argument excluded every member of $S$ except possibly the other root $t$ in the triple. Write that triple $txy$ in legal order. This notation allows $y$ to be a child of $x$ or of both roots. If $S=\{t\}$, continue the returned unit by $zp$. This gives $C_x$. But executing $ztp$ first and then $xy$ gives $F(txy)=x$. The two five-step paths reach the same physical mask, forcing $x\in S$, impossible. The [panel](fiftysix/narrow.py) checks all these paths on both seeds.

Thus all four fresh-axis requirements still hold when $S$ is nonempty. The two simple children of the two other roots among $e,h,k$ use distinct fresh axes. Both $g,j$ have to reuse them. If both reuse the same one, each of $dfg,bfj$ already requires a return when the corresponding simple parent is added. A further return at $dfgb$ or $bfjd$ would repeat one of those date-four codes. Without it the two extensions have the same XOR. Hence $g,j$ reuse **different** simple axes, forcing two returns. The excluded roots in step 5 now include $b,d,f$ and both simple parents, leaving $S=\{a\}$.

Since $q$ is reached by date two and can reach $a$ on date three, $q=\alpha$ or $q=a+\alpha$ for one of the two fresh unit axes $\alpha$. Ordinary root units and pairs are already occupied on date two. Let $x$ be the parent of the simple child using $\alpha$. The required code $C_x$ must satisfy
$$
 t=\max\{1+|x\oplus C_x|,\ |q|+|q\oplus C_x|\}\le3,\qquad
 t+|C_x\oplus a\oplus x|\le4
$$
where bars denote Hamming weight. The last condition is forced by the free insertion at $a$. The only possibilities, directly checked on all 256 words, are $0,x,a,x+\alpha,a+x+\alpha$. Zero adding $a$ would give $a$ instead of $a+x$. The unit $x$ would belong to $S$. The three remaining values are occupied on date three, by $C_a$ and by the simple child with either $z$ or $a$ added. This excludes every nonempty $S$.

### A stronger bill for empty $S$

With no free context, ordinary roots and their two simple children give **no saving** from the one-change baseline. The only possible exception in the earlier bound arose from $C_x=q$ with unit $q$. On adding any independent root $y$ the final code has to be $C_y$ by propagating that equality. Since two histories through $C_x$ have already paid three, and $C_y\ne C_x$, the last step must change exactly once, giving even parity. Thus the group ending in $p$ pays four per path, since $C_y\ne F(xy)$ by date-three distinctness. This covers the other groups' possible savings. If $y$ is a simple child of $x$, the same even parity is forced when the last step changes. It may also be idle. If idle, the three through $C_x$ have paid seven and the three ending in $p$ at least nine. This allows a saving of two on this single child, addressed next.

If $C_x=q$ with unit $q$, the paths to $zpx$ itself spend seven instead of six. Moreover for **each** independent $y$ the six paths ending in $p$ spend 24 and the three through $C_x$ spend ten. The three through $C_y$ have already spent at least six. Their combined bill of at least forty exceeds the baseline of 36 by four, enough to offset even the possible two-unit saving above. For nonunit $q$ the exceptional route never costs just one, so the parity estimate in the interior argument suffices directly.

For $h$ the further saving is at most 25 from $n$, hence at least 6,104 is paid. For $k$ at least 6,150 is paid. For $e$, if $F(eal)\ne a$, the earlier estimates still give at most four per $eaxl$ and at most seven on $eail$. Otherwise $F(eal)=a$ forces $F(eaxl)=F(ax)$, saving two on $eal$ and eight each on the five $eaxl$. On $eail$ the last code is $C_a$, different from $a$. The two paths through $eal$ each pay at least two and the three through $eai$ together at least six. The entire saving is at most $2+5\cdot8+5=47$. Thus the minimum lower bound on one seed is $6111-47=6064$.

## Nine common cells exclude two nonempty context sets

Using just the single-arm width-nine argument, each seed costs at least 6,033. A branch without a first omission in $e,h,k$ then gives a sufficient bound with its own 6,148. Otherwise both omissions must be of the same $z$ by the earlier $ac$ comparison. Normalize the starts to 0 and 3, with shared first code 1. Suppose $S$ is nonempty on each side.

All six ordinary roots, two simple children and two joint children now obey the fresh-axis and return rules on each branch. Call the shared ordinary axes and the two special axes the seven reserved ones. There are just two further axes.

* A common simple child cannot use the opposite special axis. The other branch would have to return to its parent on adjoining the special root, which the five-step test excluded. Comparing the mask shared after adding that root therefore identifies the simple increment on both sides.
* For $z=h,k$ the two different simple children $i,l$ of $e$ cannot use the opposite special axis either. Suppose the first does. Then $acei$ has the code for the second seed's $e$. A nonspecial $x\in S$ on the second side gives a collision with its $ezp$ if $x=e$ or with $ezpx$ after adding $x$ otherwise. If the second side has only its special root in $S$, continue both codes by $zp$. The $acei$ side keeps its value since $zp$ can be inserted for free at the special root. This again identifies $acei$ with the second side's $ezp$.
* If $g$ takes the opposite special axis on the first branch, it cannot do so on the other, since then the two $dfg$ masks already coincide in code. The other branch must therefore use an axis of one of its simple children. It must return to the code of $df$ when adjoining that simple parent. But on the shared $acdfg$ it must also return to the same $df$ code. Indeed relative to the first start the shared code has to be either $df$ or $3\oplus df$. For the other branch to give $df$ by the XOR extension would require the opposite special axis there. The second return is a collision. The same test applies to $j$.

For $h,k$ both arms now have just two fresh axes, with one occupied by the common simple child. Thus $i,l$ would share the remaining axis, identifying $acei$ with $acel$. For $e$ the two simple increments are common. The two-fresh-axis argument already proved that any nonempty $S$ then consists only of the special root. This would give both $acei$ and $acel$ the code of $ac$.

Consequently at least one branch has empty $S$. On $e$ this gives $6064+6037=12101$. On $h$ it gives at least $6104+6033$, and the $k$ case is higher still. On either width in this study both conditional reports pay at least one change, since a two-step omission requires ten cells even on one arm. The two conjugated tables attain exactly one on each report.

A next test is to let the third date vary and exchange small sets of occupied predecessor codes, keeping the terminal matching free. Crossing a fixed-prefix bound would require an actual new implementation. The [unseeded three-location gain](campaign56_relay.md) explains why that qualification matters. Conversely the equality of the two narrow duals with whole-program permutations supplies a test of a search that discards codes needed only after the last reporting date.
