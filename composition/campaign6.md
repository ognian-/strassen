# Gadget composition VI · Local replacements and exact circuits

**18 December 2026** · [Plan](campaign6_plan.md) · [Campaign V](campaign5.md) · [Walsh circuits and box search](campaign6_walsh.md) · [Prime polynomials, EML and constraints](campaign6_arithmetic.md)

**A 22-product scheme would have to change at least nine products of each starting scheme.** Over $\mathbb F_2$ we excluded every shortening of size two through eight on four specified 23-product schemes for $3\times3$ multiplication. The result also holds over the integers. This leaves larger changes, other starting schemes and rational constructions with even denominators open.

The compiler improved three of the four addition counts. The strongest absolute circuit in the panel is still Laderman at 23 products and 62 additions. The Walsh experiment explains a different saving. Across 48 difficult residuals the same signed linear forms occur in many candidate boxes. Sharing them reduces the addition count from 392,822 to 187,078 with the best fixed axis order per residual and to 183,676 with local choices. If only a maximizing witness is required, a simple upper bound eliminates all but 199 of 27,584 transforms.

The arithmetic result below works at **any chosen binary digit**. The three matrix unfoldings all have rank four. Rank five fails to lift because one product of three covectors detects every possible presentation at once.

| Line | Result and location |
|---|---|
| VI-A | [Fixed outside products](#1-the-23-to-22-search) and [actual first choices](campaign6_walsh.md#3-overlapping-requests) |
| VI-B | [Common obstruction and arbitrary precision](#2-a-rank-jump-at-any-binary-digit) |
| VI-C | [Internal cancellation and transposition](#3-compiling-with-internal-cancellation) |
| VI-D | [Information retained by Pascal faces](#4-what-the-pascal-coefficients-remember) |
| VI-E | [Matched box scoring](campaign6_walsh.md#4-what-overlap-predicts) and [conditional prime comparisons](campaign6_arithmetic.md#2-do-intersections-help-at-fixed-margins) |
| VI-F | [Shared wire forms and angles](#5-which-angles-change) |
| VI-G | [Actual schedules and Work2 attachments](#6-which-rewrite-loops-survive) |
| VI-H, I, J | [Polynomial yields, stateful graphs and width-aware planning](campaign6_arithmetic.md) |
| VI-K | [Exact transform search, published controls, tensor powers and execution](campaign6_walsh.md) |

Use zero-based indices for slots, coordinates and axes. The low bit comes first in a mask. Circuit references start at one with a free sign unless otherwise indicated. All product equalities use the full ordered coefficient tensor. We make no priority claims.

## 1. The 23-to-22 search

Write a host as $\sum_{i=0}^{22} a_i\otimes b_i\otimes c_i$. Keep the complement of a set $S$ fixed. The remaining target is exactly the sum on $S$, including unwanted cells that must cancel elsewhere. To get down to 22 we need at most $k-1$ products for that residual, where $k=|S|$. A one-slot deletion is impossible since every product is nonzero modulo two.

[The search](six/matrix.py) checks the original integer tensor and then relaxes the replacement to unrestricted binary factors. For each cut the 23 companion matrices $M_i=b_ic_i^\top$ in cyclic notation are independent, verified by elimination. We can work in their slot coordinates for **all** windows. In particular the cut rank on a window equals the rank of the corresponding vectors $a_i$. Below, $r$ is the largest of the three ranks and $W$ the row space in a maximizing cut.

1. If $r=k$, the unfolding alone settles the window.
2. If $r=k-1$, a shortening needs a basis of rank-one points in $W$. Once per host and cut, enumerate the $511^2$ binary nonzero outer products in the ambient matrix space and store those expressible in the companion basis. Intersect these coordinates with $W$ and check their span.
3. If $r=k-2$, a shortening forces $W$ to be spanned by matrices of rank at most two. Indeed, it would be either a space with a rank-one basis or a hyperplane in such a space. In those basis coordinates a hyperplane imposes one parity equation. The unused coordinates and the pair sums joining one selected coordinate to each of the others in the equation generate the kernel.
4. For everything left use [minimum-basis enumeration](search.py) in the active spaces, through the actual slack $k-1-r\le3$. At minimum, any dependence among companions allows absorption and deletion. Thus the factors belong to the active column spaces, and a basis for a possible extension determines the missing factor coordinates. The solver exhausts the allowed extensions. A surviving binary solution would stop the experiment for sign and integer replay.

| Original host | Cut | Rank-one span | Rank-at-most-two span | Extension search | Total |
|---|---:|---:|---:|---:|---:|
| Courtois–Bard–Hulme | 724,801 | 154,552 | 185 | 1,408 | 880,946 |
| Laderman | 737,152 | 141,970 | 72 | 1,752 | 880,946 |
| Oh–Kim–Moon | 711,172 | 167,460 | 193 | 2,121 | 880,946 |
| Smirnov | 691,826 | 186,290 | 301 | 2,529 | 880,946 |
| **Excluded** | **2,864,951** | **650,272** | **751** | **7,810** | **3,523,784** |

Counts are disjoint by first successful test. The [window report](../artifacts/campaign6/matrix.json) includes the companion coordinates, sizes and sample residuals. Every integer shortening would reduce modulo two, even if some products disappeared. The same argument applies to coefficients in any ring mapping to $\mathbb F_2$. The conclusion concerns **the original four hosts**. A sequence of rank-preserving edits can move outside their eight-slot neighborhoods.

## 2. A rank jump at any binary digit

### A search across presentations

[contact.py](six/contact.py) draws 8,192 five-term binary sums of shape $(4,4,4)$ with seed 55. Retain all cuts of rank four, binary minimum five with 2 to 12 unordered presentations and derivative nullity at most 14 for each. The 1,314 retained draws are a filtered convenience sample. For each, use its zero-one coefficient tensor as the integer target. Enumerate the normalized lifts modulo four and try the next digit by solving the full derivative equations, including originally zero entries.

In **17** draws at least one lift exists modulo four but all fail modulo eight. In **13** of these we find a shared primitive product covector by the following stronger, termwise test. Given a term $(a,b,c)$ at precision $m$, require
$$
2^{m+1}\mid \gcd(2^m,u a)\gcd(2^m,v b)\gcd(2^m,w c).
$$
Every possible extension then reads zero at the next digit. Demand that the actual target read nonzero there. At least two factors must pair evenly on each term, so binary masks prune the search. Normalize the first odd entry of each covector to one and enumerate the other entries modulo $2^m$. Changing the covectors by multiples of $2^m$ preserves the target reading modulo $2^{m+1}$ because the target agrees with a lift through $m$ and each term has a second even pairing. Draws 2275, 4519, 5045 and 6213 fail the lift without a probe of this form. This filter can miss cancellations between terms.

### A family with a short proof

This family uses the **integer sum** $F$ of the following five triples of zero-one vectors, displayed as bit masks. It comes from draw index 4. In general $F$ differs from the zero-one representative used above.
$$
(14,15,7),\quad (5,6,6),\quad (10,4,4),\quad (8,3,14),\quad (3,4,5).
$$
For each $m\ge1$ put
$$
T_m=F+2^m e_0\otimes e_1\otimes e_2.
$$

**Claim.** Its tensor rank over $\mathbb Z/2^m$ is five and over $\mathbb Z/2^{m+1}$ is six. Over $\mathbb Z$ it is six as well. This is a family indexed by the precision. The perturbation changes with $m$.

**Binary certificate.** [The exact record](../artifacts/campaign6/contact.json) lists the three binary minima. They can also be found by taking one cut of rank four, enumerating each possible one-dimensional extension by an active rank-one point and taking all rank-one bases. The cut space itself has no rank-one basis. [A separate test](../test_composition6.py) enumerates all 225 nonzero binary outer products on the companion side, checks that the only three five-element bases in those extensions are the reported witnesses, and rebuilds all 60 derivative columns by single-factor substitutions. All minima keep terms 0, 1 and 3. The other two have the common middle factor $b=e_2$. Suppress it and denote terms 4 and 2 by $ac^\top$ and $xz^\top$. Alongside this pair, the two alternatives have integral realizations
$$
a(c-z)^\top+(x+a)z^\top,\qquad
(a+x)c^\top+x(z-c)^\top .
$$

**All higher lifts of $F$.** The derivative of the five-product sum has 60 columns, one per factor entry, and binary rank 48 in each minimum. Normalize the first odd coordinate of each first and second factor to one by unit rescaling, compensating in the third factor. This removes ten independent directions. Given any normalized lift through digit $s$, its next digit solves an affine system with the same derivative modulo two, hence has at most four normalized choices. The finite inputs to this argument, including the normalized nullities, are checked by [the tower replay](six/contact.py).

All four choices are attained. Write the two varying terms as $AC^\top$ on their outer legs. Change $A$ to $AP$ and $C$ to $CP^{-\top}$. Take
$$
P=I+2^s\begin{pmatrix}0&i\\j&0\end{pmatrix},\qquad i,j\in\{0,1\}.
$$
These are invertible at every binary precision. Start with one of the three exact realizations, take the indicated changes and normalize again. The two left columns are independent modulo two, so each off-diagonal change alters the corresponding projective column even after rescaling. This supplies four distinct lifts and proves by induction that every lift is obtained by such basis changes and units. Slot order is fixed by the distinct binary terms. No extra vanishing term can occur in a five-product solution since the binary minimum is five.

**Read the next digit.** Take
$$
u=(1,1,1,1),\qquad v=(1,1,0,0),\qquad w=(0,1,-1,0).
$$
For the fixed three terms the last pairing vanishes and at least one other pairing is even. For the mixed pair the middle pairing vanishes and both original left columns pair evenly with $u$. These properties persist under the allowed changes. Consequently any extension of any lift of $F$ through $m$ has all five products reading zero modulo $2^{m+1}$. But $T_m$ reads $-2^m$. The perturbation itself supplies the sixth product. This proves the claim, including the lower bound over the integers by reduction. The computation checks $1,4,16,64,256$ normalized lifts per binary minimum through modulus 32 and rejects all 768 extensions for $T_5$ modulo 64. Each unfolding already has full possible rank four at the binary level.

## 3. Compiling with internal cancellation

[The optimizer](six/overlap.py) uses a finite alphabet for each axis. Take every nonempty restriction of each signed demanded row to a subset of its support, up to sign. Admit every binary sum or difference of two distinct letters that lands back in the alphabet. An intermediate may feed any later gate, including another cancellation. Signs and fan-out are free. The class includes the [Campaign V terminal compiler](campaign5.md#4-compiling-through-cancellation), whose witness initializes the upper bound. Forms with other sign patterns or larger coefficients remain open.

For a proposed set of letters, start at the inputs and repeatedly mark every gate computable from marked parents. Only this least fixed point is usable. A rule cycle alone supplies no values. If an unavailable letter lacks a parent pair in the proposed set, branch over all its possible missing-parent sets. Disjoint families of required parents give additive lower bounds. If all unavailable letters have formal parents inside the set, branch on the first unavailable letter that a live completion computes. Its two parents avoid every currently unavailable letter in the set. This covers all live completions. A repeated form can be shared, so counting distinct noninput letters is exact. All searches terminated below the state cap, which raises an error if reached.

| Host | V base | VI base | VI best including one edit | Best new two-edit endpoint | Endpoints at distances one and two |
|---|---:|---:|---:|---:|---:|
| Courtois–Bard–Hulme | 77 | 73 | 71 | 72 | 6, 10 |
| Laderman | 62 | 62 | 62 | — | 0, 0 |
| Oh–Kim–Moon | 72 | 71 | **70** | 70 | 12, 57 |
| Smirnov | 68 | 66 | 66 | 66 | 16, 110 |

As in V, edits are signed shears. Two-step endpoints are deduplicated up to slot order and gauge, excluding earlier levels. For each of the 215 presentations we check every ordered coefficient, every stage, its transpose and all 81 pairs of matrix units. The output stage is optimized in the dual orientation. Each reversed live circuit costs $g+23-9$ for $g$ forward gates by counting uses. This proves optimality within the specified orientation and alphabet for each fixed product list.

On Oh–Kim–Moon, edit slots $(7,19)$ and use $(22,17,31)$ additions. In the stored output dual, reference 24 equals $-r_{16}+r_{23}$, then reference 26 equals $-r_6+r_{24}$. Both gates cancel an input. The [saved programs](../artifacts/campaign6/compiler.json) are directly executable without any external data.

~~~python
import json
from pathlib import Path
from composition.cancellation import execute

report = json.loads(Path("artifacts/campaign6/compiler.json").read_text())
stages = report["oh-kim-moon"]["winners"][0]["stages"]
identity = (1,0,0,0,1,0,0,0,1)
assert execute(stages, identity, tuple(range(9))) == tuple(range(9))
~~~

Every circuit in this table still uses 23 products. Recursively using any one of them gives a multiplication exponent bound $\log_3 23$ in the usual arithmetic model. The change in additions affects the constant in that recursion.

## 4. What the Pascal coefficients remember

Represent each item by the set $R$ of tests rejecting it. The finite-inventory Pascal polynomial is
$$
P(z)=\sum_{\text{items }i}\prod_{j\in R_i}(1+z_j).
$$
A coefficient $p_S$ counts intersections of the labelled tests in $S$. Boolean inversion gives the number of items with **exact** rejection set $R$,
$$
n_R=\sum_{S\supseteq R}(-1)^{|S|-|R|}p_S.
$$
This suffices to price every fixed order with a unit charge per test. An item pays up to and including its first rejecting test or pays for all tests. It also suffices for shared work independent of item values, since the paid nodes depend only on the prefix set. The [width experiment](campaign6_arithmetic.md#4-transfer-of-the-fourteen-constraint-schedule) needs extra information about each item.

[The inversion experiment](six/geometry.py) covers all $\binom{19}{4}=3,876$ multisets of four rows on four tests, with empty and repeated rows allowed. All 24 orders are priced for each. An ambiguous class contains two different vectors of order costs. Regret is the total excess test count when the best common order in each class is used, weighting each multiset once.

| Retained data | Classes | Ambiguous classes | Regret |
|---|---:|---:|---:|
| Row multiplicity histogram | 70 | 65 | 7,895 |
| Four labelled marginal counts | 625 | 513 | 889 |
| Both | 1,878 | 573 | 889 |
| Both and six pair intersections | 3,870 | 6 | 0 |
| All labelled faces | 3,876 | 0 | 0 |

Zero regret in the fourth row fails on a small extension. Start with one colliding pair and append rows 4 and 8 to both. The resulting bit-mask lists are $(1,6,10,13,4,8)$ and $(2,5,9,14,4,8)$. Both have marginal counts $(2,2,3,3)$, pair intersections $(0,1,1,1,1,1)$ in lexicographic order and multiplicity histogram $(0,3,2,1,0)$. Both optima cost ten. They must test 2 and 3 first in either order. The first list then needs $(0,1)$, the second $(1,0)$.

Even full $P$ forgets **which positions** paid for a test. Reverse $(1,3,6,12)$ to get the same polynomial. First-rejection owner masks for order $(0,1,2,3)$ change from $(3,4,8,0)$ to $(12,2,1,0)$. Giving the summand of position $i$ a tag $t^i$ restores the ordered rows. The coefficient of $t^i z_j$ alone recovers each membership bit. This is the same loss of labels that matters when passing from signed gadget occurrences to a summary of their supports.

## 5. Which angles change?

Use [the shared Gamma law](gamma_geometry.py) on the wire forms of the base and each cheapest one-step edit or tie. For coordinate $i$ count distinct signed forms up to overall sign that contain it, including inputs. Let their counts be $\alpha_i,\beta_i$ and their intersection size $c_i$. A form shared at that coordinate contributes a common unit-shape Gamma variable. Other contributions are independent, all at rate one. These are counts of distinct forms, so two references to one wire contribute once.

Use the union of the two reciprocal support graphs at each output. For each pair of fundamental cycles $z,w$ and each compiler axis, form the squared cosine for the marked forms $(\sum_i X_i)^{h-2} X^\top Z U$ and its analogue for $W$, with skew matrices from the cycles. Append 0, 3 or 9 unused coordinates of shape one on both sides, fully shared. They enter the height factor while the marked edges stay fixed. If the three degree contributions are $C_2,C_3,C_4$, the unnormalized inner product is
$$
\sum_{d=2}^4 C_d\left(\sum_i\alpha_i+d\right)^{\overline{2h-4}} .
$$
Thus the dimension intervention has no effect at height two. The [exact observations](../artifacts/campaign6/geometry.json) include the independent comparison at the original dimension and undefined angles for zero norms.

Only Oh–Kim–Moon supplies cycle pairs among these winners. Of 12 axis and pair observations, four are degenerate and eight vary with height. For output 0, first two chords, left compiler, the cross coefficients are $(180,58,6)$. With common components removed, the squared cosine is $5929/19825$ throughout. With the actual sharing it behaves as follows.

| Dimension | Height 2 | Height 4 | Height 8 |
|---|---:|---:|---:|
| 9 | 3721/4950 | 328298161/447044773 | 71995225/102827319 |
| 12 | 3721/4950 | 316092841/430043956 | 40505185081/57694144596 |
| 18 | 3721/4950 | 1823723167/2477248654 | 13465745764/19086951345 |

A useful control comes from **swapping adjacent Walsh axes**. At $N=4,8,16$ every input belongs to $2N-1$ distinct forms. Exchanging stages $k,k+1$ loses exactly $2^{k+1}$ shared forms per input, the single changed intermediate layer. Every later partial transform agrees up to signs and order. The oriented triangles $(0,1,2)$ and $(0,1,3)$ have squared cosine $1/9$ in all six swaps at every tested height and extension. On the active coordinates the law is exchangeable. In an invariant pairing of oriented edges, disjoint edges pair to zero by a transposition, and adjacent edge pairings differ only by orientation. On circulations the adjacent contribution reduces to a multiple of the ordinary edge dot product by summing the zero vertex divergences. The two triangles share one of three edges. Changing the amount of uniform sharing can change the scale without moving this angle.

## 6. Which rewrite loops survive?

The vertices are the 24 orders of four physical butterfly axes on $H_{16}$. Every one was compiled and checked. Adjacent exchanges of stages give 36 undirected edges. A square interchanges two independent swaps. A hexagon compares the two sequences of swaps reversing three consecutive stages. We use [the existing oriented boundaries](exchanges.py) and [explicit word elimination](six/geometry.py).

We distinguish equality of the final transform from permission to fill a loop of rewrites. We tested the full relations and two explicit locality policies. All swaps and square relations remain legal. A braid disk requires its three axes to vary within an aligned contiguous tile of width $2^b$, so all their bit positions must be below $b$. This is an experimental choice of available proof steps. It imposes no claim about physical memory performance.

| Tile | Squares | Braid disks | Free generators after filling |
|---:|---:|---:|---:|
| 4 | 6 | 0 | 7 |
| 8 | 6 | 2 | 5 |
| 16 | 6 | 8 | 0 |

After contraction of the graph tree there are 13 letters. The non-tree edges form a dual spanning tree on the 14 faces, each with opposite occurrences in two faces. For a proper subset of faces repeatedly solve for an edge occurring in only one remaining relation, substitute the word in all boundary images and discard that relation. The remaining group is free, so its abelianization is free of the same rank. With all faces present eliminate 13 and check that the last word reduces to the identity. The fully filled sphere retains its degree-two class.

The [Work2 replay](route_words.py) verifies the archived tree, chord paths and actual relative boundaries in the read-only continuation. We reuse V's chosen matching of the fourteen based generators to the oriented polygons. With width eight the nontrivial images come from generators 3, 4, 6, 8, 9 and 11, numbered from one. Five independent homology classes remain. The first two surviving boundary words also have a commutator with zero linear term and eight nonzero quadratic Magnus coefficients after elimination. With all braid disks it dies. The map from the Work2 **graph** extends over the corresponding filled disks. A Work2 disk whose boundary still has nonzero image obstructs extension of the all-disks map under a restricted policy. The matching is chosen, and the surviving ranks belong to the target rewrite model.

## 7. Reproduction

Use Python 3.11 or later at the repository root. Set `COMPOSITION_CACHE` to the [verified Campaign I corpus](README.md#7-reproduce-the-campaign). The optional evidence flag points at the read-only continuation. Omitting it uses the compact Work2 reconstruction with `verified=false`. No panel fetches data. The [runner](campaign6.py) prints one report at a time. Use a fresh directory so the dependent panels read newly computed inputs.

~~~sh
export COMPOSITION_WORK2="$HOME/poly_complex/poly_complex/evidence"
out=$(mktemp -d)
for panel in matrix compiler contact geometry boxes walsh polynomials transfer
do
    python -B -m composition.campaign6 "$panel" --cache "$COMPOSITION_CACHE" \
        --evidence "$COMPOSITION_WORK2" --inputs "$out" \
        --seconds "$out/$panel-seconds.json" > "$out/$panel.json" || exit 1
    diff -u "artifacts/campaign6/$panel.json" "$out/$panel.json" || exit 1
done
python -B -m unittest -v test_composition6
~~~

[The tests](../test_composition6.py) work from saved circuits without a host cache. The full window census and all two-edit optimizations are separate runner steps. Timings are illustrative observations under concurrent CPU load. Compare the deterministic reports separately. JSON stores exact rational observations as strings. All source data from `poly_complex` remained read-only.

## 8. Next experiments

* **Matrix rank.** Search size-nine windows with a larger catalogue of necessary low-rank generators. For slack $s$ a basis of the kernel of $s$ parity equations can be chosen with coordinate weights at most $s+1$ by pivoting. Thus $W$ must be spanned by matrices of rank at most $s+1$. Also test hosts after shear paths consuming at least nine original slots. Preserve the reference to original slots so escaping the excluded neighborhood can be checked.
* **Arithmetic.** For the four failed termwise probes, allow the sum of evaluations across terms to cancel. Check whether changes of basis account for the full lifting fibre before enumerating higher digits.
* **Compilation.** Search around the 62-addition host using transformations beyond the present shears. For Walsh, vary the available partial sums and the common output scale together. The 19-addition result prices a restricted family. An eight-point block below 20 charged operations up to scale or a 16-point block at 53 or below would improve the tensor-power rate of this reference construction.
* **Measurement.** Preserve row labels where predictor comparisons need them. Compare schedule reuse with the cost of rebuilding the plan on new weights and batches. The two companion reports identify where this already changes the conclusion.
