# Campaign LIV · Erasing a cyclic reading on actual words

[Meridian model and notation](campaign54_meridians.md) · [Shortest paths](../artifacts/campaign54/basingmoves.json) · [Closure audit](../artifacts/campaign54/basingaudit.json) · [Degree eight](../artifacts/campaign54/eighthreturns.json) · [Primitive generator words](campaign54_slides.md)

## A shortest collision

Take $p=(1,2,0)$ and stems $(s,t,1)$, with the six ordered punctures $h,b_0,b_1,b_2,s,t$. Both original words have the same cubic $D$. Their anonymous seventh difference is $6A$. For brevity let $J_{ij}$ be the change of that seventh reading under a positive full turn on labels $i,j$ numbered from zero. On this one cubic,
$$
 6A=2J_{01}+J_{04}-J_{12}-J_{13}+2J_{24}.
$$
Applying this change to $Y$ erases every anonymous difference through degree seven. Thus even a nonlinear comparison of these arrays, with the entire named cubic disclosed, need not distinguish the returns. [LIII's identity](campaign53_returns.md#5-when-presentations-can-change-independently) used six turns as terms of a linear relation involving several different cubics. The replay keeps that identity and the disjoint-letter vanishing as separate controls.

| Allowed unit change | Least number | Shortest words |
| --- | ---: | ---: |
| One meridian conjugated by one other letter, either sign | 5 | 240 |
| Full turn on any pair, either sign | 7 | 80,640 |
| Adjacent half twists with final permutation fixed to identity | 14 | 13,316 |
| Adjacent half twists on $Y$ alone, endpoint free | 11 | 516 |
| Adjacent half twists on $X$ alone, endpoint free | 13 | 14,430 |
| Independent adjacent half twists, both endpoints free | 8 | 30 pairs |

The first three rows act on $Y$ with $X$ fixed. The same minima hold for total cost if split across the two sides under the respective restrictions. Counts are spelled words, with no quotient by braid relations. In the last row there are five choices on $X$ and six on $Y$, each of length four. Count $30\binom84$ if the two streams of operations must be interleaved. The underlying six labels stay fixed at input. Relabeling for free between paid adjacent crossings would change the distance.

### How the distances are certified

A positive half twist sends the adjacent pair of free meridians $(l,r)$ to $(lrl^{-1},l)$, with the inverse for the negative crossing. Keep the permutation of the original labels currently in the slots. When adjacent labels $a,b$ exchange, the two choices add $\partial_{ab}U$ or $-\partial_{ba}U$ in restored names. The cubic is unchanged in these names. Every pure word crosses each pair equally often in the two orders. Its contribution for that pair is an integer times $J_{ab}$, using at least twice the absolute multiplier in adjacent crossings. Conversely conjugate the adjacent double crossing by the intervening exchanges to realize a turn on any requested pair. This proves the claimed pure model and the lower bound fourteen. The shortest word in the archive attains it.

The [search](fiftyfour/basingmoves.py) uses the six injective coordinates proved in the companion note. Each partial or full turn is an additive vector. Breadth-first layers certify distances and count all shortest spellings. In the adjacent case also retain the permutation. Signed radix 1,024 is injective on the explored increments, with a separate low digit for the 720 permutations. Each coordinate of a single half-step has absolute value at most 12. Search to distance nine from the identity. For a prescribed final reading with no permutation constraint, reverse search up to four from all 720 permutations. A shortest word of length at least nine must pass through the ninth layer. For pure paths meet at seven on each side with the same intermediate permutation. For two unrestricted paths compare all splits of total length at most eight, projecting away their final permutations. At a first collision each segment is shortest to its state. Summing products of predecessor counts at a fixed split counts each spelling once.

**Physical verification.** The [replay](fiftyfour/basingaudit.py) substitutes directly on the words. Independently, it builds the traveler's point-pushing braid, conjugates the stationary strands and solves the closure relators with either starting side of the traveler and both signs of stabilization. It follows every occurrence of the traveler. The 40 stabilized tests agree on the words. In the seven-turn case the new word has 364 letters. The named seventh difference still has 1,438 entries. On the four-plus-four witness the common stem color retains the required six. The narrower pure-turn hub and single-stem readings give four and twelve, in place of six and eighteen. For changes of free basing outside the braid model we test direct substitutions. We make no identification of these arbitrary partial conjugations with pure disk braids.


## What one more degree recovers

Use $W=\langle E^2+2DF\rangle$, including the fifth word part $F$ whenever $D\ne0$. Let $x_{ij},y_{ij}$ be [LIII's coefficients](campaign53_returns.md#1-disjoint-and-shared-letters) on $[T_i,T_j]$ after deleting all stems. Write $I$ for the sum of their squares on the individual return being read. The following three anonymous coefficients are invariant under independent changes of meridians:
$$
\begin{array}{c|c}
00102021 & 4I\\
00120021 & -2I+\sum_{s,i}(a_{si}^4-a_{si}^2)\\
00120201 & 4I
\end{array}
$$
In particular either outside entry recovers the difference statistic $\Delta=I_X-I_Y$. For the three-cycle just considered, the triples stay $(8,-4,8)$ and $(0,0,0)$ through the shortest adjacent erasures. Degree eight succeeds there.

**Proof.** Each entry uses exactly three names with multiplicities $4,2,2$. On killing all but a prescribed triple, conjugations descend to conjugations. With fewer than three names the word becomes trivial. The only possible triples consist of $h$ and two branches, or $h$, one branch and one stem. In the first case the fourth part is leading or zero, giving the squared template $B$ of LIII with the displayed multipliers. In the second case there is one inverse and one positive copy of the same carried commutator. Up to conjugation the traveler reads $[s^a,[h,b_i]]$ with $a=a_{si}$. Cyclic projection eliminates that outer conjugation.

On such a triple every term of the augmentation contains all three letters. Before any change the square therefore has at least two of each. To reach the requested multiplicities the extra letters from conjugating any meridians must all be the same letter $z$ of final multiplicity four. Retain only powers of $z$ in the conjugators. Simultaneous conjugation by a power of $z$ has no effect, leaving one relative exponent $k$ on one other letter. The target coordinates are polynomials of degree at most four in $a$ and at most two in $k$. Indeed the binomial series of the stem contributes degree at most the number of copies of that letter, and the conjugations can add at most two occurrences. The [exact check](fiftyfour/eighthreturns.py) evaluates $a=-2,\ldots,2$ and $k=-1,0,1$ for each choice of $z$, with values $(0,a^4-a^2,0)$. Interpolation proves the identity for all integer powers.

### A complete failure at degree eight

Take $p=(2,3,0,1)$, with stems $(st^{-1},1,1,1)$. Now $\Delta=0$ but $R=16$, where $R=\sum_i(i-r_i)^2$. Conjugate $s$ by $h^2$ in $X$ and $t$ by $h^2$ in $Y$. Put $c=[h,b_1]$. In the latter word further conjugate $b_0$ by $c$ and $b_2,s,t$ by $c^{-1}$. These changes are invertible since their conjugators use only untouched meridians. The resulting free words have lengths 38 and 120.

Their complete anonymous arrays $U,V,W$ agree, with respectively 15, 56 and 281 nonzero entries. The named seventh and eighth differences have 744 and 5,930 entries. In the original eighth difference there is a $16C$ term in LIII's meeting template and a further 53-pattern residual. The first pair of changes removes exactly $16C$. The commutator conjugations remove exactly the rest. The archive gives the actual words and the verification on both stabilizations of the point-pushing representatives. This is a failure of these measurements on independently based meridians. No isotopy or complete classification of links is inferred.

### Unbounded ambiguity of displacement

Take an initial two-position swap with stems $(st^{-1},1)$. Append $k\ge1$ independent six-position blocks with empty stems, using new private letters and the same $h$. Compare repeating
$$
         (1,2,3,4,0,5)\qquad\text{or}\qquad(1,2,0,4,5,3).
$$
On the first history conjugate $s$ by $h^k$ in $X$, on the second conjugate $t$ by $h^k$ in $X$. Leave $Y$ alone. The pairs of anonymous arrays agree through degree eight, yet
$$
        R_{\rm first}=2+20k,\qquad R_{\rm second}=2+12k.
$$

To see this, on the initial swap the two changes have the same sixth and seventh readings, and give eighth difference $-8kC$. Check $k=0,1,2$ as in the [ledger](../artifacts/campaign54/eighthreturns.json). The polynomial degree is at most two since the original square starts at six and each extra occurrence carries at most one degree of exponent. Each appended block has trivial $Y$ by telescoping the forward cycles and $I_X=4$. LIII's empty-stem formula gives eighth difference $8C$ per block. In concatenating blocks the older $X$ is conjugated by the next inverse product before multiplication by the new $X$. Its own cyclic square survives unchanged. Through degree eight the only possible cross terms pair the degree-four part of an appended return with the degree-three or degree-four part of the preceding return. The conjugator starts in degree two and does not change those parts. Swapping the two fresh private indices in each bracket negates that term and fixes its partner, so its anonymous image is zero. This proves cancellation for all $k$. The direct check at $k=1$ gives 22 and 14 with the same paired observations. With the stem-set color one can delete all stems before taking the eighth reading. That restores LIII's leading formula and hence $R$.

## Return to a parity cycle

For a binary word of length $n$ and weight $s\ge2$ cycle its occupied positions forward, fixing all others. At a cut put $g$ equal to the wrap gap from the last occupied position to the first in the new order. Then $Y$ with empty stems telescopes, and
$$
     \Delta=I_X=2(n-g)-s+1,\qquad R=\sum_j g_j^2+n^2-2ng .
$$
Indeed the forward cycle on the occupied positions has $s-1$ inversions there. Each internal zero contributes exactly two inversions, one from the preceding occupied position and one from the wrap. The wrap replaces $g^2$ in the gap-square sum by $(n-g)^2$. For the singleton take $g=n$ and for the empty word use zero readings. Thus the independent-basing result supplies a local gap measurement at a chosen root, even when the general displacement measurement is lost.
