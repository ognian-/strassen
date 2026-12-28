# Can anonymous returns recover a calendar?

[LVII scope](campaign57_plan.md#first-returns) · [LVI return layers](campaign56_returnlayers.md) · [Predictions](lvii_pilot/returns_contract.md) · [Cycle proof](lvii_pilot/loops.md) · [Shared boundaries](lvii_pilot/boundary.md) · [Exact data](../artifacts/campaign57_pilot/calendar.json) · [Tests](../test_composition57_calendar.py)

**Adopt the fifth question in `primes-advice.md`.** Keep the four existing questions and the same 57 recurring identifiers. The note asks whether the geometry that recognizes an irreducible return also knows *when* it occurs. There is a sharp separation. A complete table of independent sum incidences recognizes prime layers. On the 70-point clock it cannot tell which of two of them is five. Even allowing every unmarked addition diagram with two independent cycles leaves that ambiguity. With two live first-return walks, an observer can test ordinary addition on every supplied triple without reading a number.

This is an assessment after revision `e294b35`. The note supplied the exchange, the first-lap and path proposals, the common-unit coordinate and the averaging interpretation. Below are independent checks and further deductions. The exact cycle bound, the distinction between trees and unrestricted diagrams, the examples on the five-vertex graph and the lattice variation are follow-ups. No priority claim is intended.

## Which names survive?

In turns modulo one, write $R_n$ for the whole polygon of order $n$ and $E_n$ for its first-return layer. The origin has order one. Give the observer the origin layer and only the relation
\[
             T(a,b,c)\ \Longleftrightarrow\
             \exists x\in E_a,\ y\in E_b,\quad x+y\in E_c .
\]
Occurrences of a layer can choose different points. The names are opaque. The table exposes no within-layer counts, points, angles or numerical order.

**On a complete cyclic grid the entire symmetry group consists of arbitrary exchanges of odd prime axes of equal height.** The same statement on all positive times allows every permutation of the odd primes. To see necessity, [LVI](campaign56_returnlayers.md#primality-with-boolean-incidence-only) recovers the layers of $R_n$ as the union of the two- and three-fold sums of $E_n$. This recovers inclusion. The nonidentity elements with a totally ordered lower interval are precisely the prime powers. They form separate chains, each fixed in its own order once its bottom atom is fixed. Every other element is their join. Among atoms only two fails $T(a,a,a)$.

For sufficiency, at one primary component unequal input exponents force the larger as output. Equal positive exponents allow every smaller one by partial or full cancellation. The same exponent is possible precisely at an odd prime. Two zero exponents give zero. These rules follow by adding two units modulo a prime power and combine independently across components. Thus no other distinction is available to this table.

| Clock | Layers | True ordered triples | Inclusion symmetries | Table symmetries | With a triangle test |
|---:|---:|---:|---:|---:|---:|
| 36 | 9 | 120 | 2 | 1 | 1 |
| 60 | 12 | 250 | 2 | 2 | 1 |
| 70 | 8 | 100 | 6 | 2 | 2 |

The triangle asks for three nonzero points of the same atom with all three pairwise differences on it. It is the first failure of proper colouring with only two available points. At 60 the exchange takes $3+3=6$ to another true statement, but $2+3=5$ to $2+5=3$. At 70 it takes $2+5=7$ to $2+7=5$. The 36-clock controls the exceptional behaviour of two even when chain heights coincide. Rigidity on one supplied grid does not itself assign absolute times across grids. For instance the tables on 6 and 10 are isomorphic, but the atom above two in numerical order equals one plus two on only the first grid.

**A numerical cutoff is already a partial observation.** On times $1,\ldots,B$, the allowed exchanges are exactly the permutations of odd primes within blocks of equal $\lfloor B/p\rfloor$. The lower intervals are intact, and the number of multiples is the size of the upper interval. If $p<q$ have the same count $k$, then $p>\sqrt B$. Otherwise $p^2\le B<p(p+1)$ gives different counts already at $p,p+1$, and $B\ge p(p+1)$ gives a gap of at least one. Thus $k<p$ and exchanging $ip$ and $iq$ for $1\le i\le k$ preserves the entire board and its primary rules. On the LVI interval through 64, direct addition gives 1,223 true triples. All nine adjacent exchanges in the blocks
\[
       (17,19),\quad(23,29,31),\quad(37,41,43,47,53,59,61)
\]
preserve the table. There are exactly **60,480** symmetries. On an arbitrary damaged board even the lower intervals can fail. The projection to times 1 and 4 after deleting 2 is isomorphic to the true two-layer board.

## What one reusable point buys

If the observer can count witnesses, even the origin column suffices. The count of pairs in $E_d^2$ summing to zero is $|E_d|$, since the second point must be the negative of the first. Sum those counts over the recovered lower interval of $m$ to obtain $|R_m|=m$. On an atom the smallest impossible clique of distinct nonzero points also has size $p$. Both calibrations use an external integer resource.

Keep the *same* step $x\in E_m$ as a translation. The first return to its start has duration $m$ for every generator, including the one-edge identity case. Refreshed choices from the same layer can instead take $x,-x$ and close after two steps at every layer. Reading off the lap length with an outside counter would introduce arithmetic. One can test a proposed relation without doing that.

Give a finite controller three read-only step choices, one per input slot, cursors starting at the origin and a flag when a cursor returns. The live-position counts below exclude the step choices and the fixed origin. No numerical counter, layer table, angles or materialized path copies are needed for the first two procedures. A simultaneous tick can be serialized by storing one flag while taking the second step. It is the ability to **resume a partial lap** that matters.

* **Addition.** Advance an $m$-cursor and the proposed result $r$ together. Reject if $r$ returns before or with $m$. At the first return of $m$, reuse its cursor for $n$ and continue the unfinished $r$-lap. Accept exactly on a simultaneous first return. This uses two live positions and $2\min(m+n,r)$ translation calls. On a true instance with independent opaque streams every endpoint must be seen. Otherwise lengthening an unseen stream would give the same transcript and a false equation. The price on true instances is therefore sharp for this stream interface.
* **Multiplication.** For each entire $n$-lap advance the $m$-cursor once. Advance $r$ at every inner step. Reject any early return of $r$ and accept exactly if its first return coincides with completion of the outer lap. For $s=\min(mn,r)$ the construction takes three positions and $2s+\lfloor s/n\rfloor$ calls. This is an upper bound.
* **Multiplication with an extra sensor.** Check $R_n\subseteq R_r$ from the table. Compare the first $m$-return with the first positive visit of the $r$-cursor to $R_n$. Its projected step generates $R_r/R_n$, of order $r/n$. Two positions suffice if the current point's membership in the subpolygon is observable. Without the inclusion check the test would accept $3\cdot4=6$, since the first visit then takes $6/\gcd(4,6)=3$ steps.

Each construction decides a relation on supplied slots. A request to build a new layer would require further operations. The verifier used independent opaque point tokens and shuffled layer names. It checked the two flag procedures and the subpolygon procedure on all **605,656** ordered point triples, counting the origin. Both multiplication procedures agreed throughout.

| Clock | Point triples | True sums | True products | Layer pairs lacking a sum / product on this board |
|---:|---:|---:|---:|---:|
| 36 | 46,656 | 935 | 1,365 | 63 / 45 |
| 60 | 216,000 | 3,295 | 3,861 | 112 / 90 |
| 70 | 343,000 | 14,153 | 7,227 | 58 / 37 |

A missing output is outside a construction task on the original board. For a common nonzero start one may compare to that retained start instead. Merely removing the privileged origin is therefore an inadequate negative test if the initial point can still be saved. Replacing a step by its negative, or by any generator of the same layer, preserves the answers. It can change a dated crossing or an oriented frame.

## A distributive law that loses a diagonal

Take paths $A,B,C$ of lengths $a,b,c$, each with a retained choice of generator. Concatenate paths for addition. In a product $AB$ replace each edge of $A$ by a fresh copy of $B$, retaining the outer choice once. Write $u,v,w$ for the respective numbers of generator choices. For supplied layers these are $|E_a|,|E_b|,|E_c|$. At this stage the path type includes its construction history. No new generator is chosen for a sum.

The two associations of a triple product have $u v^a w^{ab}$ assignments. Both index the innermost choices by the same ordered pairs of outer and middle edges. Also $(A+B)C$ and $AC+BC$ each have $uv w^{a+b}$ assignments. But
\[
   C(A+B)\text{ has } w(uv)^c,\qquad CA+CB\text{ with independent outer choices has }w^2(uv)^c.
\]
For $3(2+1)$ there are nine steps in each construction and **two versus four** assignments. Imposing the diagonal on the two outer choices restores the bijection of assignments. If the second occurrence must reproduce the first generator after it is gone, exactly $w$ messages are necessary and sufficient for that task. A count alone can be corrected by division under this symmetry.

Even with the diagonal restored, the first construction visits $A,B$ alternately in whole blocks, and the second puts all the $A$ blocks first. Complete, unmarked path lengths agree. For $c>1$ the first label disagreement in this order is at step $a+1$. A physical exchange of blocks, a return to the start and an integral lift must each be priced separately. This is a concrete reverse test for [shared RDIC nodes](campaign56_sharednodes.md) and [time-stamped carries](campaign56_crossingdate.md).

## Why completing each lap in isolation loses information

Consider any fixed finite collection of finite-state instruments that see a complete lap as non-return flags followed by a return flag. Only the finite summary of a finished lap is released. There is no pause to operate on another lap, no timing side channel, and no stream of intermediate outputs. Even if the client keeps the full table and the answers to **all** unmarked diagrams of any fixed cycle budget, these summaries do not recover addition uniformly over all finite grids.

For each instrument the map from incoming to outgoing state on a lap is eventually periodic in its length, by repetition of powers of the non-return transition. Take a common eventual period and threshold. Choose two sufficiently large odd primes $p<q$ congruent modulo that period by the pigeonhole principle. Take the grid of size $pq(p-1)$. Both prime axes have height one. Every moved layer $dp$ exchanges with $dq$ beyond the threshold, preserving all the lap summaries. Choose both primes above the [cycle threshold](lvii_pilot/loops.md) as well. Then every allowed anonymous diagram answer is preserved. Yet $1+(p-1)=p$ becomes false. This proves an obstruction even to using those finite summaries adaptively. It leaves open stronger instruments that can read a growing state or act inside a lap.

## Which kind of sharing pays?

1. **No pinned points.** With at most $b\ge1$ independent cycles per connected addition diagram, equal-height axes above $\max(3,2^{b-1}+1)$ are still interchangeable. The [proof](lvii_pilot/loops.md) controls both the number of matchings of a minor and the simultaneous nonvanishing of coordinates. In particular three cycles are necessary and sufficient for five against any larger prime. For a specified large prime $p$ the optimal cost is asymptotic to $\log_2 p$. The cost here counts independent cycles of the variable–gate graph. Walk length is a separate resource.
2. **Two retained inputs.** On the 60-clock the supplied **350** common-unit classes over 144 ordered layer pairs are correct with unrestricted additive continuations. Trees distinguish **300**. A fixed generator as an external observer raises the unrestricted total to 3,600. The [boundary proof](lvii_pilot/boundary.md) also gives an exact formula at any number of slots and the integral rank when the request is a population count.
3. **A higher-order decision on the old graph.** Through four selected edges on the LVI simple graph all pairwise tree observations determine closure. [Five edges suffice to break this](lvii_pilot/boundary.md#the-first-failure-on-the-old-five-vertex-board). A second five-edge example survives all single-cycle pair tests. [Two cycles per pair suffice for the whole graph](lvii_pilot/boundary.md#two-cycles-per-pair-are-necessary-and-sufficient-on-the-full-comparison) if auxiliary layers are available and all answers are retained jointly. This reconciles small local tests with the old unbounded size of minimal closing supports. A conjunction can use many simultaneous local facts.

## The denominator belongs to the lattice

For a polygon subgroup put $A_m=\sum_{x\in R_m}T_x$ in the translation algebra and $P_m=A_m/m$. The [LVI fibre identity](campaign56_returnlayers.md#what-survives-before-multiplying-the-readings) implies $P_mP_n=P_{\operatorname{lcm}(m,n)}$. The least denominator of $P_m$ on the regular point lattice is $m$, witnessed by the image of the origin basis vector. On $N=p^h$ the projector $P_N=(1+t+\cdots+t^{N-1})/N$ has value one on the trivial character and zero on every other block. Thus $p^{h-1}P_N$ is exactly the [delayed lift](campaign56_chaincost.md), with denominator $p$ still present.

There is a stronger control on **the same rational action**. For $s\mid N$ take the translation-invariant lattice
\[
             L_s=\{v\in\mathbb Z^N:\ \sum_i v_i\equiv0\bmod s\}.
\]
It has index $s$. Every proper $P_m$ still has denominator $m$. Choose $e_0-e_j$ with $j$ in another coset of $R_m$ to see an entry $1/m$. Multiplying by $m$ always works because averaging preserves the sum. But $P_N$ has exact denominator $N/s$, witnessed by $s e_0$. Thus the full denominator can be **any divisor of $N$ while every proper one stays fixed**. On a prime-power grid $s=p$ even removes the residual denominator of the scaled projector on this lattice. The original polynomial interpolation question keeps its original lattice.

## Handoff and reproducibility

The next tests, including deletion, travel and the cost of a physical chart, are in the [extended scope](campaign57_plan.md#first-returns). The numerical clocks, the triangle, all point triples and the two-input restrictions were [fixed before the runs](lvii_pilot/returns_contract.md). The cutoff census, the subpolygon implementation, the lattice variation and the two five-edge witnesses are follow-ups. These are structural results for supplied configurations. The [80 failed reverse tests](campaign56_waveblind.md) still stand. Any proposed distributional signal must survive fresh labels, all eight removed arc means and matched address controls.

Run at the repository root with one worker. The code uses only the standard library.

```sh
python3 -B -m composition.lvii_pilot
python3 -B -m unittest -v test_composition57_calendar
python3 -B -m composition.frontier
```

The first command compares the regenerated report byte for byte with the [archive](../artifacts/campaign57_pilot/calendar.json). Give it `--out DIRECTORY` for a separate copy. The [controller](lvii_pilot/calendar.py), [boundary verifier](lvii_pilot/boundary.py) and [cycle checks](lvii_pilot/loops.py) separate numerical verification from the permissions of each observer.
