# Campaign LIV · Which common basis is worth moving?

[LIV scope](campaign54_plan.md) · [Binary pairs](campaign53_pairing.md) · [Height](campaign54_height.md) · [Write counts](../artifacts/campaign54/writecensus.json) · [Move lists](../artifacts/campaign54/writeroutes.json) · [Prices and multiplicities](campaign54_discounts.md)

**Six scalar writes** suffice and are necessary to separate the [connected twelve products](campaign53_pairing.md#4-counting-and-detecting-inseparable-product-lists). **Four pairs** are the first size at which moving the whole intact basis can reduce the cheapest write bill for a free split. Restricting a move to selected groups changes the boundary to **three pairs**, with exactly 24 exceptional classes among 13,492,928,512 for three equal corners. Requiring products to return to the supplied block coordinates is a different task. In that case the order of common and local moves can change the price by as many as 58 writes on three pairs.

## Operations and final conditions

The products start as binary factors in the [equality classification](campaign53_pairing.md). Charge one per long scalar entry **changed**, counting repeated writes. Reordering the product list is free. Read costs, addresses of the arithmetic circuit evaluating the products, and the number of additions at run time are outside this metric. No operation changes the tensor being calculated.

* A local addition between products $i,j$ with the same short label replaces $w_i$ by $w_i+w_j$ and $b_j$ by $b_j+b_i$. It costs $|w_j|+|b_i|$, with $|\cdot|$ counting nonzero entries.
* A common addition on intact coordinates $i,j$ adds coordinate $j$ to $i$ on every output and $i$ to $j$ on every input, for both bits. Pay for every source one in these additions. It acts on the left of the intact frame $X$. Reordering intact coordinates while indexing states is a symmetry reduction. It is not a physical move.
* In the **selective** experiment one may apply the same common addition to a subset of short groups only if the resulting full array is unchanged. The price counts exactly the chosen writes.

The variables are the row basis $X$ on the intact blocks and the column basis $p_s$ of each label, in the coordinates of the original pairs. They are recovered from the actual factors as in LIII. A local move changes only $p_s$. In the ordinary model a common move changes only $X$. The [tables](fiftyfour/_writecost.py) sort each basis in increasing order of its binary column masks, or row masks on $X$. The inverse on the input side is compulsory.

* **Free split** permits any decomposition into individual pairs in a common block basis. Exactly as in LIII, the $p_s$ must be the restrictions $z_s$ of **one** choice of lines $z$ within each edited type. The final $X$ is free.
* **Origin split** requires all $p_s$ to return to the coordinate axes. The intact frame is still free.
* **Physical split** also requires $X$ to be a permutation. Each pair uses one named edited block and one original intact block. Any matching is allowed. A two-pair control additionally requires the original specified matching.

A common block action alone preserves the contraction graph, so it cannot split a connected list with several pairs. The issue is whether inserting such moves in a program of legal local additions saves writes.

### Exact write prices through three pairs

Let $D_{x,s}(u,v)$ be the minimum cost of local additions between the two bases in label $s$ at intact frame $x$. Compute these small distances by summing the actual changed entries on each edge. At a fixed $x$, the free price is

$$
 V(x,p)=\min_z\sum_s D_{x,s}(p_s,z_s).
$$

Each minimum is attained by concatenating the independent label paths to that **same** split. Minimizing separately over the final splits of different labels could accept an inseparable list at zero cost. The [weighted proof](campaign54_discounts.md) shows that the formula remains exact with arbitrary common moves through three pairs.

The following entries are maxima over the indicated corner type. The last three columns are maximum **differences on the same input**. The first is the loss from requiring all common moves first for physical return. The second is the extra bill for synchronizing the intact moves instead of permitting an independent path of frames for each label to the physical target. The last is the loss from requiring every common move to act on all labels when returning to the physical target.

| Corners | Free | Origin | Physical | Order loss | Synchronization | Whole move loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 00 | 26 | 42 | 58 | 0 | 0 | 4 |
| 01, 02 | 11 | 11 | 27 | 0 | 0 | 0 |
| 03 | 24 | 24 | 40 | 0 | 0 | 0 |
| 000 | 83 | 126 | 167 | 58 | 30 | 16 |
| 001, 002 | 57 | 76 | 134 | 22 | 16 | 4 |
| 003 | 107 | 114 | 186 | 14 | 16 | 4 |
| 012 | 60 | 60 | 133 | 10 | 18 | 0 |

For $000$, the same list can cost 198 writes when the common phase must come first and 140 with interleaving. On a different list, independently changing coordinates while planning each label gives 109, whereas the legal common program costs 139. These are [actual routes](../artifacts/campaign54/writeroutes.json) on the legal side. The [independent calculation](fiftyfour/projectbills.py) is a lower bound obtained by projecting each legal path onto $(x,p_s)$, taking a shortest path there and dropping the requirement of one common word. Such savings are generally unavailable to a physical implementation. The selective experiment below retains full legality and still obtains strict savings.

Matching original terms directly to their final positions gives another lower bound for fixed-frame paths. Even with optimal permutations of the product list within each label and choice of split, this misses up to 41 writes in $000$. The example costs 72, against a final Hamming bill of 31. Legality is already visible within one frame.

### The twelve products

In the integer example, number products from zero. Subtract input 6 from input 0 and add output 0 to output 6. The two sources have three nonzero entries each. This returns the signed pairs at height one. For the lower bound reduce modulo two. The [entry-level search](fiftyfour/rawpairs.py) reaches the same minimum even permitting legal subsets and any final split. Any integer route of the given kinds projects to a binary route of no greater cost. In particular redundant writes to even coefficients cannot undercut the bound.

The [independent search](../artifacts/campaign54/rawpairs.json) keeps both intact addresses, forms every actual local move and tests every subset of affected labels by the XOR of its tensor changes. It detects a free split by connected components of the contraction graph and the other targets by their coordinates. The two-pair histograms recover the counts of the main calculation with a factor of two for the retained intact order. For repeated corners, assigning the matching in advance can cost an extra 64 writes. The largest ordinary addressed bill is 90, compared with 58 when the matching is free.

## Exactly which groups may move independently?

Let $A=I+e_i e_j^\top$ act on the intact blocks and put $u=X^{-1}e_i,\ r=e_j^\top X$. Then $ru=0$. Consider any subset of short groups on which this addition is attempted. If the result is legal, the triple extractions of the new frame and inverse give

$$
 X'=X(I+ur\Delta),\qquad (X')^{-1}=(I+\Delta ur)X^{-1},
$$

where $\Delta$ selects the types whose triple was moved. Multiplication in this order forces $ur\Delta=\Delta ur$. The rectangle $\operatorname{supp}(u)\times\operatorname{supp}(r)$ is nonempty, so both supports must lie entirely inside the selected types or entirely outside them. The frame is exactly $AX$ or $X$.

Every label deviating from this whole choice must have invariant grouped matrix. Within such a label the output change must therefore be an invertible basis change, with inverse on the input. Except at label 15 at least one of the edited restrictions has full rank on the label, and is untouched. Thus the group basis change must be identity on those labels. Skipping them would save no writes.

For 15, after removal of the intact frame, the two output bits give the selectors for the two missing rows. The input bits give the selectors for missing columns. Invariance requires $G=X^{-1}AX=I+ur$ to commute with all these selectors, equivalently to preserve every corner type. The support rectangle must be in **one** type. Conversely this suffices. There are then two additional useful choices.

* Act on 15 alone. This is a legal local change of its column basis $p_{15}\mapsto Gp_{15}$, costing the actual intact writes on this label.
* Skip 15 in the common move. This changes $X$ to $AX$ and also sends $p_{15}$ to $Gp_{15}$ in the new coordinates, since $G$ is its own inverse. Pay the common bill less the entire label-15 share.

This characterization works at every size. The [checks](fiftyfour/selective.py) verify it on the actual factors through three pairs. In the enhanced local metric include the first option. A whole move at an eligible state is the composition of the two options at the same total price.

### Twenty-four cases out of more than thirteen billion

For a free split at $000$, the enhanced local metric alone improves on the ordinary optimum on 2,665,881,102 classes, by at most four writes. Allow common moves as well. A further improvement is possible on exactly 24 classes, each by one write. For example $x=6$, with the local basis indices $24,14,6,5,11,20$ in label order $14,12,2,4,15,10$, costs 67 in the enhanced local metric and 66 with the common move. All 24 [attaining paths](../artifacts/campaign54/writeroutes.json) check the actual tensor after each operation.

A [shorter check](fiftyfour/onerow.py) verifies this rarity independently of the large census. On every possible common move, choose the final split after the move. To beat the static value, the proposed cost must be below the local sum for **every** initial split. Enumerate the initial bases one group at a time. For each competing split, maximize the remaining advantage separately per unassigned label. Cut the branch as soon as any of these upper bounds is nonpositive. This is an exact intersection test. The [survivors](../artifacts/campaign54/onerow.json) are just the 24 cases above, each with advantage one. Lower the proposed price by one there. This can only introduce new triangle failures on moves entering a discounted vertex. All 4,176 checks on incident local distances and common edges pass. The corrected value is attainable and satisfies every lower-bound inequality, hence is the exact unrestricted price.

## Why the finite menus give global minima

Fix a word of common moves and a final split. At a given frame $x$ keep the continuation cost as a sum of functions of the individual label bases. At the end these functions are the local distances to the final target. For a common transition $a$ followed by fees $f_s$, pull each function back independently by

$$
  p\longmapsto\min_q\{D_{x,s}(p,q)+C_{x,a,s}(q)+f_s(\pi_{x,a,s}q)\}.
$$

Here $C$ charges the writes on that label, and $\pi$ is identity except for the eligible skipped label. For the common-first comparison restrict $q=p$ before the common moves. Independent paths realizing the minima are legal because, between successive common moves, they affect disjoint product groups.

For two menus $f,g$ a single sufficient and exact pointwise comparison of those two words is $\sum_s\max_p(f_s(p)-g_s(p))\le0$. Use it to discard $g$. [Saved words](../artifacts/campaign54/writeplans.json) provide upper bounds by replay. The [closure check](fiftyfour/wordclosure.py) verifies that every admissible stop is covered and that pulling back any retained continuation one step gives a function covered by some retained word. Induction covers arbitrary finite routes. This argument makes no prior length cutoff. For $000$ at most two common moves are needed for origin return, four for physical return and two for a free selective solution. These are sufficient lengths for the verified menus.

The [census](fiftyfour/writecensus.py) evaluates minima on the entire product of choices of $p_s$. Simultaneous permutations of equal-type edited blocks preserve every bill, including origin return, and permute the intact frame columns accordingly. This gives seven intact frame representatives for $000$. The [compiled loop](fiftyfour/writecensus.cpp) varies two basis coordinates at a time, keeping integer totals, marginal histograms and an attaining list for every maximum. Counts retain edited addresses by multiplying by the actual orbit sizes. The [witness replay](fiftyfour/writeroutes.py) recovers the basis indices at each actual position, so changes in indexing cost no physical writes. Its move types 0, 1, 2 and 3 denote local, whole, 15 alone and whole except 15. The last entry of each move is its write bill.

## A whole common move first helps a free split at four pairs

For $0123$ the type bases are fixed axes. For each of 840 possible intact frames and each of twelve additions the [calculation](fiftyfour/squareprices.py) maximizes $V(x,p)-V(y,p)-C(x,p)$ by independent choices on the labels. The maximum over all classes is $-14$. Even here a discount can matter. The exact [break-even price](../artifacts/campaign54/squareprices.json) per common write is $3/5$.

For $0000$ use frame number 714 and label bases $(359,777,149,149,524,558)$ in the same order as for $000$. The enumeration of basis masks is the same as the [four-corner height catalogue](../artifacts/campaign54/fourbases.json). Local-only recovery costs 125, even after minimizing over all 840 common splits. A local move, one common addition costing 29, and further local moves cost **123**. Both routes finish at split 149.

To certify the optimum, on a specified common prefix keep for each label the least bill to reach every local basis. A common move adds its local tolls. Run shortest paths from the resulting initial costs in each new label graph. The checker verifies each potential by the exact Bellman equations with positive edge costs. At a stop, sum these prices on the common target and minimize over that target.

For a lower bound independent of future frames replace every nonzero transformed intact vector or covector in a local toll by weight one. Keep the actual edited weights. Future common changes leave these edited coordinates fixed. Summing the intact multiplicities also gives at least sixteen writes per common step. After any first move, even with arbitrary local preparation, the relaxed local completion costs at least 94 including that move. At least three common moves would therefore cost at least $94+2\cdot16=126$. All twelve one-move choices and all 144 two-move choices are [covered](../artifacts/campaign54/fourwrites.json). The relaxed bill alone excludes 131 of the two-move choices. Checking the other thirteen gives a lower bound of 124 over the entire two-move layer.

This is a selected example. Initial trials maximizing the saving at a given exit split lost the advantage when all exit splits were admitted. A second trial allowing whole labels to stay at the proposed exit also missed. Varying one input label at a time against the cheapest competing split found the displayed input. The [exact calculation](fiftyfour/fourwrites.py) proves the minimum on this list. Together with the through-three theorem it proves the first size, without assuming any frequency for $0000$ or adjudicating all other four-pair corner patterns.
