# The price of not knowing which elliptic leg moved

[Prediction](fiftyseven/jointlifts.md) · [LVI independent turns](campaign56_quarter.md) · [Matching and integral replay](fiftyseven/jointlifts.py) · [Results](../artifacts/campaign57/jointlifts.json)

Take the [same square CM product](campaign54_cm.md) on $2p$ legs, with $p$ positive signs and $p$ negative ones. Write $M=2^p$ and use the measured plane $P=\mathbb Z U+\mathbb Z V$ of
\[
  U+iV=\prod_j(a_j-i s_j b_j),\qquad s_j=(-1)^{j+1}.
\]
A quarter turn on leg $j$ sends $a\mapsto-b,b\mapsto a$. Its action on the plane is $J^{s_j}$ with $JU=V,JV=-U$. Keep $1\le k\le p$ disjoint, independently moving reference quartets with $p-k$ or more fixed labels. In degree $p$, analysis is through integral point slots. Synthesis may use general integral algebraic classes. The return must be an equal positive multiplier on $U,V$.

Here is a price for uncertainty even with the two induced actions fixed. Two generators rotate separate positive legs. The known assignment costs $4M$. Interchanging the names of the two elliptic legs still costs $4M$. A common installation before learning which assignment holds costs **$8M$**. With a third available positive leg, leaving the first assignment fixed and choosing either of the remaining two legs for the second generator still costs **$4M$**. The second ambiguous choice is free. The first is as expensive as keeping all synthesis columns inside the measured plane.

## What is held in common

Let $G=(\mathbb Z/4)^k$ act by single turns on the named quartets. A lift $L$ specifies $2p$ elliptic windings modulo four for each generator. Thus $u\in G$ turns the elliptic legs by $Lu$. Consider a nonempty family of lifts. Require the total character $\chi=s^tL$ to be identical for all lifts, with **every** component odd. One common choice means the same analysis rows restricted to $P$ and the same synthesis cohomology classes at all reference addresses. Each lift must admit geometric representatives by integral correspondences. We do not require one fixed chain representative on all different quotients.

Over $\mathbb F_2$ let $H$ be the span of the all-ones vector and all columns of all differences $L-L_0$. Set $T=H+\operatorname{im} L_0$ and $r=\dim T-\dim H$. The choice of $L_0$ within the family is immaterial. Elements of $H$ have even weight. Hence $1\le r\le k$.

**Theorem.** If $\dim T-1\le p$, the exact common multiplier is
\[
             \boxed{2^{2k-r} M}.
\]
Requiring all synthesis columns to stay in $P$ costs $2^{2k-1}M$. The unrestricted formula is a lower bound even without the dimension hypothesis. The hypothesis holds for any single lift and for arbitrary uncertainties among positive attachments.

### Divisibility

Every slot row is divisible by $M$ by the [integral probe calculation](campaign54_cm.md). A slot with nonzero row has trivial stabilizer. Indeed stabilizers are products of subgroups on the disjoint quartets and each individual nonidentity generator power has no fixed nonzero row. Each contributing orbit therefore has $4^k$ slots.

Project the synthesis columns to one degree-one leg per elliptic factor using integral Künneth projection. This preserves $P$ and the middle Hodge type $(p,p)$. A simultaneous quarter turn on every leg acts identically there, since the eigenvalues on a term of this type multiply to $i^p(-i)^p=1$. Even turns on individual legs act by signs. Every difference motion $L-L_0$ fixes the common column because the reference permutation is the same under both transports. It follows that if $L_0u\bmod2\in H$, then on this projected column the action of $u$ is a sign. That sign equals its sign on $P$. Indeed use a product of differences and the simultaneous quarter turn to remove the odd components, then only individual half turns remain. The induced action on the analysis row is the same sign.

Thus all terms in each coset of a subgroup of size $2^{2k-r}$ coincide in the return. The plane has a unit minor in the projected coordinates, giving the asserted divisibility. Inside $P$ all elements with even effective turn already act by signs, giving the second bound.

### A matching lemma

Pair the positive legs bijectively with the negative ones. Write $\pi$ for the binary map adding the two members of each pair. A matching exists for which
\[
                    \ker(\pi|_T)=\langle\mathbf 1\rangle .
\]
In fact one can improve any deficient matching by changing just two partners.

Regard the evaluations at each leg as linear forms on $T$ and let $d_i$ be the sum of the two evaluations in pair $i$. They kill the constant vector. If the rank is below $\dim T-1$, choose a nonconstant $x\in T$ constant on each pair. There is also a nonzero dependence $\sum b_i d_i=0$, since the rank is below $p$. Its coefficients are not all one because some vector in $T$ has odd weight. Thus two pairs have different $x$ values and different $b$ values. Otherwise comparison across the two nonempty $x$ classes would make every $b$ equal.

Interchange the negative partners of these pairs. Both affected forms gain the same $\delta$, the sum of the two negative evaluations. It is outside the previous span since $\delta(x)=1$. Applying the previous dependence to the new forms produces exactly $\delta$. Hence the new span contains the old span and has gained one dimension. Iteration proves the lemma.

### Construction with integral columns

For each matched pair let $R_i=aa+bb$ and $S_i$ be its translate by a positive-leg quarter turn. These are the cross divisor and its translated class with the axes removed. Order the products to give positive all-$a$ coefficient. The product of $R_i+iS_i$ is $U+iV$. In its real part the terms are indexed by even subsets $A$ of the pairs, with coefficient $(-1)^{|A|/2}$ and $S_i$ chosen precisely on $A$. Leg turns act by signed permutations of these products, translating the subset index by the parity of the paired windings.

Put $K=\pi H$, $C=\pi T$ and let $E$ be the even subspace of $C$. Then $K\subset E$ and $|E|/|K|=2^{r-1}$. In each coset of $E$ among the even subsets choose **one coset of $K$**. Take $W$ to be the sum of the corresponding terms of $U$, with their existing signs. It has $2^{p-r}$ terms. Each difference motion fixes $W$, since it preserves $U$ and permutes these terms within their selected cosets.

Use the free reference orbit with one point label in each quartet and the remaining labels fixed. Install $W$ and the $M U^*$ probe at the initial slot. Transport them through the chosen lift. The resulting slot maps are independent of that choice. An element in the kernel of $\chi$ acts on even subsets modulo $K$ by an element of $E/K$. This map is onto. Any required parity has a lift of even turn, and adding twice a generator corrects turn two to zero without changing parity. The translates of $W$ therefore sum over $\ker\chi$ to
\[
                \frac{4^{k-1}}{2^{r-1}}U=2^{2k-r-1}U .
\]
The remaining four turns against the transported probe give $2^{2k-r}M$ on both components. Using $U$ throughout in place of $W$ gives $2^{2k-1}M$. As in LVI, taking the full orbit of representatives on the fourth-power cover gives integral correspondences on each quotient without averaging by a denominator.

## A component formula

When each generator turns one positive leg by one quarter, draw the graph of all possible assignments. Include only legs that can be used. Join any two legs that can receive the same generator, even if the remaining assignments are correlated. Every graph edge supplies its endpoint difference in $H$. Across each component these span all even subsets and no odd subset. The all-ones vector has support on the unused negative side, so it imposes no further identification of positive attachments. The quotient has exactly one dimension per component.

Consequently $r$ is **the number of connected components**. With $k$ distinct attachments every known permutation costs $2^k M$. Losing the entire permutation costs $2^{2k-1}M$. Fixing the first $h$ names and leaving $k-h>0$ arbitrarily permuted gives $r=h+1$. Thus each recovered name until the last independent one halves the multiplier. An extra possible attachment only matters when it joins components. This gives a direct tariff for naming a location in the exchange and information-retention experiments.

## Checks and boundaries

The finite audit enumerates all 33,896 arrays of odd parity columns at $p=2,3$ with $1\le k\le p$. At $p=k=3$, 768 need two successive exchanges from the original matching. The [slot replay](fiftyseven/jointlifts.py) moves actual signed products and analysis probes and sums all $4^k$ terms separately for each returned coordinate, checking column agreement at every slot. It includes independent, repeated and concealed permutations through four pairs and two examples with negative legs. With $p=k=4$ the price goes from 256 to 2,048 under arbitrary permutation uncertainty. The [independent tests](../test_composition57_jointlifts.py) check all two-permutation component counts through four and the all-ones obstruction.

This proof uses odd character on each quartet. If $\dim T-1>p$ the matching as stated is impossible, and the argument gives only the lower bound and the plane construction. A time-ordered distinction between two excursions alone cannot change any of these prices unless it changes the allowable assignments or the specified action.
