# Campaign LIV · Pricing a mark on a meridian

[Geometry and conventions](campaign53_returns.md) · [Six coefficient tests](../artifacts/campaign54/steminvariants.json) · [Matched lower readings and torsion](../artifacts/campaign54/stemchoice.json) · [Color prices](../artifacts/campaign54/stemcolors.json) · [Actual crossings and degree eight](campaign54_twists.md)

**One common color on the stem set suffices.** With no colors the answer depends on the cubic part of the traveler. We give an exact criterion for a linear seventh-degree reading, a price for choosing it from lower data, and an example where even a nonlinear decoder of both arrays fails. Naming one particular stem has a different cost from marking the whole set.

## Observer and signal

Use LIII's oriented closed traveler in the complement of the stationary unlink. Keep the traveler distinguished. Other meridians can be conjugated and their names permuted. Work with the integral Magnus substitution $x\mapsto 1+X$. For a word with no positive terms below degree three write
$$
 M(w)=1+D+E+F+\cdots,\qquad
 U=\langle D^2\rangle,\quad V=2\langle DE\rangle,\quad
 W=\langle E^2+2DF\rangle .
$$
Here $D,E,F$ have degrees three through five. Angle brackets sum coefficients on each cyclic orbit, counting distinct spellings once. Anonymous readings sum further under renaming. A pattern such as `0010123` is the least first-occurrence encoding over all rotations. This convention is integral even on short orbits.

Use $T_i=[h,b_i]$ in the free Lie algebra, with common letter $h$ and distinct $b_i$. At position $i$ conjugate the group commutator on the same pair by the chosen stem word, giving $A_i$. Change the private index to $p(i)$ with the same stem to give $B_i$. The two returns are $X=(\prod A_i)^{-1}\prod B_i$ and $Y=\prod(A_i^{-1}B_i)$. Put $r_i=p^{-1}(i)$ and let $a_{si}$ be the exponent sum of stem letter $s$ at $r_i$ minus its value at $i$. Rows of $a$ sum to zero. Then
$$
 D=\sum_{s,i}a_{si}[s,T_i],\qquad
 c_i=\sum_s a_{si},\quad H=\sum a_{si}^2,\quad J=\sum_i c_i^2.
$$
LIII gives the common-presentation anonymous difference $V_X-V_Y=2G A$ with $G=\sum c_i(i-r_i)$ and template $A$ the anonymous projection of $\langle [s,T_1][T_1,T_2]\rangle$. In the disjoint-letter design that template vanishes. We retain this negative control.

After a change of meridians, put the names back first. The quadratic substitution at a letter $x$ is a sum of $[y,x]$. Thus $V$ changes by a linear combination of $\partial_{xy}U$ with $\partial_{xy}$ replacing one $x$ in all possible places by $[y,x]$. Every such elementary change is possible by conjugating one free meridian by another, an invertible change of its basing path. The smaller model of pure braids in the ordered disk gives the symmetric changes $J_{xy}=(\partial_{xy}+\partial_{yx})U$. The adjacent crossing calculation in the [companion note](campaign54_twists.md) proves both inclusion and realization for this smaller model.

## Classification for a fixed nonzero cubic

Allow a rational linear functional on the anonymous $V$ which is invariant on each individual presentation and takes a nonzero value on $A$. It may be chosen knowing all of $D$. Such a detector exists exactly when
$$
                 c_i=\lambda a_{si}\qquad(a_{si}\ne0)
$$
for a single number $\lambda$. The criterion holds under either change model. For $\lambda\ne0$, every used column must have exactly $\lambda$ nonzero entries and all must be equal in that column. At $\lambda=0$ every column sum vanishes and $G=0$. In that case the criterion describes reading the template, without claiming a nonzero signal on this particular word. If $D=0$, both sixth and seventh readings vanish.

**Sufficiency.** Let $K$ denote coefficient `0010123` and $L$ coefficient `0010122`. On $A$ they give $(-1,0)$. Define
$$
 w_{si}=2(a_{si}(c_i-a_{si}),a_{si}^2).
$$
The pair $(K,L)$ on $\partial_{xy}U$ is $w_{si}$ for $(x,y)=(s,b_i)$, its row sum for $(s,h)$, the negative column sum for either $(h,b_i)$ or $(b_i,h)$, and zero otherwise. Hence $-K+(\lambda-1)L$ has unit response to $A$ and cancels all changes.

**Necessity, already for pure twists.** Use six coordinates in order
`0001213`, $L$, $K$, `0010213`, `0012123`, `0012134`. They are injective on the rational span of all these anonymous changes and $A$. Write $a_i$ for a column and $a_s$ for a row in the formulas below. The last two coordinates are called the tail.

* $J_{b_i b_j}$ has zero first four entries and tail $(2\|a_i-a_j\|^2,0)$.
* $J_{st}$ has zero first four entries and tail $(-4\|a_s-a_t\|^2,2\|a_s-a_t\|^2)$.
* $J_{s b_i}$ starts with $(-l,l,k,l)$ where $(k,l)=w_{si}$.

The first type supplies the fifth axis because a nonzero matrix of zero row sums cannot have all columns equal. If the criterion fails, two rows differ, so the two types supply the entire tail. Two different ratios in the third type then isolate the $K$ axis modulo the tail. This puts $A$ in the rational span of actual twist changes. An invariant linear functional must kill it.

**Why six coordinates suffice at unbounded size.** Every row is a sum of multiples of $T_i-T_0$ in bracket coordinates. Polarize the two factors in $U$. A pair of elementary rows uses at most two stems and three bracket indices including the common reference. A derivative can use only a letter already present as $x$ and at most one more letter as $y$. This includes an unused stem or branch. The [finite identity proof](fiftyfour/steminvariants.py) checks single basis terms and their pair sums, including repeated terms, then all 56 directed changes on the eight representative letters. For every resulting **full** anonymous array it checks exact reconstruction from a basis consisting of $A$ and five changes of the one-stem, two-branch square. The six-coordinate determinant is $-1024$. All displayed quadratic identities are checked on that same spanning test. This proves them by polarization over the integers. The nonunit determinant matters for reduction at two.

## What a lower reading buys

The entire anonymous $U$ is determined by $H,J$. At `001212` and `001234` its values are
$$
                       u=-4H,\qquad v=-2(J-H).
$$
The two-column reconstruction in the same checker proves sufficiency. It also follows by sorting the two factors by equality of their stem and private letters and using the zero row sums.

On the promised family $J=\lambda H$ and $\lambda=1+2v/u$. With at most $m$ stem letters and $\lambda>0$, exactly $m$ choices of invariant seventh-degree scalar are necessary and sufficient in the worst case. Use the criterion for the upper bound. For each $\lambda=1,\ldots,m$ take two positions and put each of $\lambda$ distinct stem letters once at the first, the rest absent. For two distinct choices at least one family has an unused stem and hence supplies the full tail above. Their third-type changes isolate $A$ jointly. No single linear scalar can work on both. Thus the index costs $\lceil\log_2 m\rceil$ fixed bits. This prices a selector for linear readings, with the family promise.

If charged per **fixed rational linear measurement** on $U$, uniform in the number of positions, the exact price is zero at $m=1$, one at $m=2,3$ and two from $m=4$ on. For $m\le3$ the sign of $J-2H$ separates the positive choices. Any one linear measurement is constant times $H$ along each ray. Four rays force two multipliers of the same sign, allowing zero as its own sign. Take enough disjoint two-position swaps with the same active letters to match those rational values and pad by fixed positions to a common length. This proves the lower bound. If a nonlinear function of the whole lower array is free, the ratio itself of course gives the index.

**The promise cannot be checked from the lower array.** In the three-cycle $(1,2,0)$ use either stems $(s^{-2},1,1)$ or $(s^{-1}t^{-1},t^{-2},1)$, where 1 is the empty word. Both give $(u,v)=(-32,0)$ and initial difference $-12A$. The former has the unit detector $-K$. On the latter six full turns erase the whole anonymous difference, with 1,440 shortest words. [Replay and shortest search](../artifacts/campaign54/stemchoice.json) hold the original six punctures fixed in both tests.

**An integral alternative.** At the two-position swap with stems $(s^2t,1)$, the template has order 48 in the quotient by integral pure-twist changes and order 12 for independent elementary conjugations. The difference is $12A$. It survives the former and dies in the latter. The least modulus detecting it under pure twists is eight. Read `0010231` minus `0012302` minus `0102312`. Every twist changes this by a multiple of eight, while the initial difference is $-12$. The [lattice test](fiftyfour/stemchoice.py) computes the order by expressing $A$ in a column Hermite basis of all changes, adding the modulus times the full coordinate lattice for the finite tests. This uses all patterns and distinguishes a surviving finite reading from the rational criterion.


## What must be colored?

A binary mark distinguishing the **set of stems** from all other components gives an integral unit reading under every permitted basing. First keep only words with exactly one stem occurrence, forget all names and use $-K$. A change to $V$ inserts a letter into $U$, which already has two stem occurrences. The signal has one. The seven-turn collision in the companion note proves that no colors cannot work uniformly even with the whole lower array. Thus two color classes are sharp in this model. This measures the alphabet of the mark, without assuming that storing a subset of named components costs only one bit in total.

For comparison, carry **one specified component**. Put `*` at this component, retain equality among other letters, then choose the least rotation with `*` before `0`. Each stem has its own signal template $A_s$ before projection. They add with coefficients $2G_s$, where $G_s=\sum_i a_{si}(i-r_i)$. A multiplier below is the least positive response to the indicated unit template among integer linear readings that annihilate the changes over the entire family. Width counts consulted coordinates. A dash means rational linear collapse.

| Tagged component and signal | Full turns only, multiplier / width | Arbitrary basing, multiplier / width |
| --- | ---: | ---: |
| Named stem, its own signal, at least two stems | 3 / 4 | — |
| Named stem, the other stem when there are two | 1 / 1 | 1 / 1 |
| Named stem, sum of the others when there are at least three | — | — |
| Hub $h$, total signal, at least two stems | 1 / 3 | — |

The first full-turn reading uses weights $8,-3,-1,3$ on `*001123`, `*011212`, `*011230`, `*012320`. For a single remaining untagged stem use $-K$ on the entries containing no tag. The hub reading uses $-1,1,1$ on `**00123`, `**01023`, `**012*2`. A full-turn detector is a statement about retaining an ordered meridian system up to pure braids. Removing that restriction can invalidate the reading, even if a component is named.

**Exactness of the table.** [The colored calculation](fiftyfour/stemcolors.py) uses the same polarization, with room for a third stem to distinguish two untagged letters. A further unused letter is indistinguishable from an unused branch for a single derivative. Every elementary zero-row-sum matrix and sum in the test occurs on one full cycle of positions by solving the consecutive stem differences and choosing words with those exponent sums. Take a rational basis of the nuisance columns from among the actual changes. Append a unit signal column. If this leaves the rank unchanged the signal is lost. Otherwise the integer combinations of measurement rows form a full lattice in the new coordinates. The denominators of the last column of its inverse Hermite basis give the least multiplier by their least common multiple. Dropping redundant nuisance columns uses only the condition of exact annihilation, so no saturation assumption is needed.

For the rational width lower bound, take distinct projective measurement rows including the final response coordinate. A one-entry solution has zero nuisance vector. A two-entry solution requires parallel nuisance vectors. For a three-entry solution some row has nonzero response. For each such row project the others away from it using a nonzero nuisance pivot. Two of the projected nuisance vectors must now be parallel with different lifted directions including response. These tests are exhaustive through three. The written probes attain the bounds and also annihilate the unwanted stem signal when it is distinct. The [ledger](../artifacts/campaign54/stemcolors.json) records the ranks and multipliers.
