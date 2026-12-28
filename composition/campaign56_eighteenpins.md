# LVI · Eighteen pins, and two patterns at equality

[Question](campaign56_plan.md) · [Prediction](fiftysix/carry_forecasts.md) · [Calculation](fiftysix/eighteenpins.py) · [Supports and physical decoder](../artifacts/campaign56/eighteenpins.json) · [Independent ranks and cut calculation](../test_composition56_eighteenpins.py)

Keep the [allowance-two contract](campaign55_forced.md) with independent alphabets and strictly increasing positive label prices. A pin prescribes a word on one label of a minimum-price decoder. Count only feasible prescriptions. Exclude alphabet products containing a fourteen-word carry circuit, equivalently allow at most six nonsingleton coordinates per block word by [LIV](campaign54_wirecarry.md#fourteen-words-and-the-three-binary-patterns).

**The first possible prescription forcing a carry has 18 pins.** For a feasible prescription of at most 18 the necessary and sufficient condition is that it pins one of the two patterns below to the last label in a single block word. Each pattern uses all six positions with letter counts $2,2,2,3,3,3$. This is a minimum across the allowed alphabets. A specific product can require more, or admit no carry. The [prediction](fiftysix/carry_forecasts.md) that equality in the unary rank bound would fail was wrong.

## The equality classification

Let $z$ be a dependence on the ordinary rows (constant, unary and pair indicators modulo seven) which detects some divided affine row on its support $S$. Use the [isotropy argument](campaign54_wirecarry.md#fourteen-words-and-the-three-binary-patterns) to get $|S|\ge 2d$, where $d$ is the unary rank including the constant. Indeed the bilinear form with diagonal $z$ is nondegenerate there and the unary space pairs to zero with itself.

Choose a basis of the unary space containing the constant. Some relation expressing one more indicator in this basis must be detected after division by seven. The elementary relations span all affine relations, and changing lifts adds ordinary rows. Group the at most $d$ indicators by original coordinate. Disjoint letter indicators give one new letter per indicator plus a default letter. The induced word map is injective on the support if we include all the basis indicators. For the detection alone we can also merge equal coefficient residues within a position. Push $z$ down by summing over each fibre. Ordinary rows pull back, and the same divided row up to ordinary terms still detects the pushforward.

On the reduced alphabet the sum of letter counts minus one per position is at most $d$. Among the [minimal carry shapes](campaign54_wirecarry.md#the-alphabet-boundary) fitting six positions it is at least nine. Equality forces $2,2,2,3,3,3$. Thus $|S|\ge18$, and at equality all nine indicators are needed with distinct residues within each position. The selected indicators include the entire unary basis apart from the constant. We may therefore recover $S$ before undoing any grouped letters.

Enumerate the six residue sets, an offset, and the entire zero set of their sum minus that offset modulo seven. Quotient by translation in each coordinate, permutations of equal sizes and a common nonzero multiplier, adjusting the offset. Use least representatives for taking the divided row. For each of 574 trials compute the kernel of the ordinary columns and normalize the detecting vectors to pair to one with the divided row. Only six trials detect a carry, of kernel dimensions one in five trials and two in one. Their normalized support sizes are recorded in the archive. Exactly three normalized vectors attain 18. The two in the same trial differ by exchanging the last two positions. This gives the following representatives, with the 18 words and nonzero coefficients in the first two entries of the archive's hit list.

| Residues by position | Offset | Size of zero set | Ordinary rank on support |
|---|---:|---:|---:|
| 01, 01, 02, 013, 015, 024 | 5 | 32 | 17 |
| 01, 01, 02, 024, 024, 024 | 1 | 30 | 17 |

Both ordinary dependences are circuits. Each has a unique affine relation up to scaling, since the unary rank is nine among ten rows. The number of ternary coefficient sets forming three-term arithmetic progressions is one or three, so the two patterns are inequivalent. Further letters cannot refine these supports. Removing **any** one letter's entire fibre leaves unary rank eight in all three trials. Therefore the subspace supported on that fibre has dimension one and consists of multiples of the fibre indicator. Every extra indicator in a refinement would belong to the same unary space, so no proper nonempty split exists.

## Why recolouring does not lower 18

Write $N=ar+m$ for product size, ordinary rank $r$ and remainder $0\le m<r$. The [load and room bounds](campaign55_forced.md#a-large-class-with-a-carry-must-leave-room) give $b=a+1\ge5$, $m\ge18$ and $r-m\ge v$ whenever a minimum-price allocation requires a divided row. Here $v$ is the sum of alphabet sizes minus one per coordinate. Only the last class can need that row. For $r(A)$ the ordinary rank on a set $A$, we claim
$$
          b\,r(A)-|A|\ge17
          \quad\text{if}\quad |A|\ge7,\quad r(A)<m.
$$

First let $r-m\ge16$. Repeat the [down-set reduction](campaign55_forced.md#a-cut-gap), minimizing $f(A)=b\,r(A)-|A|$ over all proper sets of size at least seven, breaking ties by size. If $f(A)\le16$ then $|A|\ge7b-16\ge19$. A different translate by letter permutations meets this minimizer in at most six words. Otherwise submodularity contradicts the tie rule, using $f(E)=r-m\ge16$ on the whole product $E$. Use a minimizer closed under replacing letters by the default. Two nondefault slices in a position must coincide since their interchange fixes at least a third of all words in the minimizer. If they differ from the default slice and are nonempty, transposing one with the default gives at most six common words. Deleting all nondefault slices then costs at most five words and drops at least one rank, a contradiction. This argument also applies with only one nondefault slice.

A proper subproduct remains. On it let $e'$ be the number of degree-two monomials. With at most two free positions the rank equals its size. Otherwise the same monotonicity of product size divided by quadratic rank gives $f(A)>b e'/2$, by restoring even one binary position. This suffices at $e'\ge7$. The remaining possibilities are three bits, two bits with a ternary, or four bits. Direct substitution with $b\ge5$ suffices for all three.

### The exceptional cut

Enumerate sorted shapes at $v\le16$ containing a minimal positive shape, with $m\ge18$ and $v\le r-m\le16$. Only $2,2,2,2,4,6$ has $r-m<16$, with $N=384,\ r=66,\ b=6,\ m=54$. Here the minimum gap on ranks 7 through 53 is actually **34**.

To reproduce it first replace any set by a down-set of the same size and rank by the [monomial construction](campaign55_forced.md#a-cut-gap). View active nondefault letters as vertices, and allowed pairs as edges. Rank is one plus vertices plus edges. Words are cliques including the empty clique. Taking every clique attains the largest size for the fixed graph.

Keep $a'$ active binary vertices, at most four. Shift edges from a later binary vertex $j$ to an earlier $i$ if the other endpoint is distinct from $i$ and lacks an edge to $i$. Perform all these shifts for that pair at once. The number of cliques cannot decrease. A lost clique must contain $j$ and omit $i$, and replacing $j$ by $i$ injects these cliques into newly created ones. The procedure terminates by the sum of endpoint indices. There is no alphabet conflict between different binary vertices. The resulting binary graph is closed under decreasing either ordered endpoint while preserving distinctness. Each active letter of either larger alphabet sees a prefix of the binary vertices.

Let $c_j$ count binary cliques on the first $j$ vertices. For prefix lengths $R,S$ on the other two alphabets, start with
$$
 c_{a'} + \sum_{x\in R} c_x + \sum_{y\in S} c_y.
$$
Each optional edge between these two alphabets contributes $c_{\min(x,y)}$ independently. Take the largest increments first. The panel tries all binary graphs after shifting and all multisets of prefix lengths of sizes up to three and five. The independent test admits **all** binary graphs and computes the same envelope by counting threshold intersections.

### All extensions

Now contract each pinned set $T_i$ of a label, assuming these sets ordinarily independent. The [partition criterion](campaign55_forced.md#extending-all-partial-labels) requires $|A|+\sum_i |T_i|\le \sum_i\min(c_i,r(A\cup T_i))$ for every unpinned set $A$, with capacities $c_i=r$ except for the last $m$. At rank at least $m$ the feasible physical allocation suffices since the full classes are ordinary. On at most six words the incremental capacities are at least $\min(|A|,(7-|T_i|)_+)$ by seven-column independence. Their sum suffices since $7b-18\ge17$. Otherwise if any pinned word is outside the span of $A$, the right side is at least $b\,r(A)+1$ and the new gap suffices. With every pin in that span the whole union has size at most $(N/r)r(A)$ by averaging its intersection with a translated ordinary basis.

Thus ordinary extension fails exactly when a pinned set is dependent. A feasible augmented class restricts to any subset by restricting the same valid divided rows. Consequently such a dependent set at 18 pins must be one of the two circuits found above, and all pins have gone to this one class.

## A physical witness

Use the six Theory 150 partitions $P,P,P,Q,Q,R$ where $P=(2,2,2)$, $Q=(3,3)$, $R=(4,2)$ in each six-letter strip. On the first block word of size 288 use five full labels of 51 words and one of 33. Pin the first pattern to the last label. Extend its final residue list to 0240. Greedily add fifteen words where the divided row is legal and augmented rank increases. The final ordinary rank is 32. The same allocation works in every block of this shape. The other shape $2,2,2,3,3,2$ uses ordinary rows only. The record lists every label, all correction pivots and the full price profile. The implementation checks the original integer indicator and level maps and $49I$ with the $7^6$ corrections for each label, keeping the sites separate as in [LIV](campaign54_wirecarry.md#four-integer-readbacks).

This experiment gives a reverse use of clique geometry for the wire search. The carry calculation supplies a rank budget on allowed pairs. Independent additions of mixed edges solve the exceptional cut, which the translation estimate alone leaves open. A test on three larger alphabets should compare the same descending marginal choice with exact clique counts. A triangle using three mixed edges would invalidate additivity and require pricing their interaction.
