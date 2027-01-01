# A compulsory product can be ruled out at every length

[Forecast](sixtyone/horizons.md) · [Earlier finite reduction](campaign60_horizons_integral.md#a-finite-reduction-with-no-bound-on-the-number-of-exteriors) · [Compressed subtraction](sixtyone/horizons_slot.cpp) · [Ledger and direct tests](sixtyone/horizons_meta.py) · [Results](../artifacts/campaign61/horizons_meta.json)

**In the binary one-edge equality case $(D,g)=(4,1)$, representative 0 fails for every number of exterior deletions.** Representative 1 was already excluded by [three tight prices](campaign58_horizons.md#a-parity-obstruction-on-a-one-edge-path). Here a finite one-product test, applied to all labels, gives a new constraint on their sum. It misses the contradiction if even one of two facts is dropped. The long vectors must pass the same probes. The passing products must together reproduce the diagonal blocks. Both tests retain the [original edited tensor](campaign59_countspace.md#short-counts-before-choosing-a-decomposition). This concerns the indicated distance and equality conditions, with no bound on a different editing problem.

## The finite test

There are $p+1$ intact exterior two-by-two blocks, two local two-by-two blocks joined by the edge at $(2,0)$ and $p$ surviving scalar centers of four types with counts $a,b,c,d$. The edge entry has mask $2^t$, $t=0$ or $3$. Each of the $10+4p$ products has a nonzero short mask $s$ and long vectors $u,v$ of length $6+3p$. Use the positive-price observed matrices of indices 3, 4 and 5 in [the fixed list](fiftyfour/opposite.py), in every tight orientation recorded in [the equality archive](../artifacts/campaign58/horizons.json). As before, each probe sends the four short entries to a square matrix $L$ with only the first $h$ rows and first $h$ columns observed. At a center $i$ use the left kernel of $L_{i\\oplus1}$, the right kernel of $L_{i\\oplus2}$, and their intersections with the measured subspaces. This is the [leaf quotient](fiftythree/tradeoff.py). In particular the $i$ and $i\\oplus3$ coordinates at the surviving center diagonal are fixed. The two others are discarded in the diagonal check. Indeed the leaf substitutions at that row and column can only add the two neighboring basis masks.

For each partial matrix the minimum completion rank is the sum of the ranks of the row and column observations minus that on their intersection. On a tight probe subtracting any one common product must lower that sum by its full short charge. A smaller drop leaves too little price for the other products. A larger one violates subadditivity. We use the three ranks of each subtraction **together**, including observations with only one active long leg in some components.

Here are implementation details that permit exhaustive enumeration without a bound on $p$.

* On a repeated type with $m$ blocks of width $e$ act by $A\\in{\\rm GL}_m(2)$ on $u$ and $A^{-t}$ on $v$, where the superscript means inverse transpose. The target and every repeated observation are fixed. Reduce the $m\\times e$ array of $u$ to a basis of its row space followed by zeros. Keep $v$ arbitrary on those first rows. Reduce its remaining rows using only the unused positions. The binary two-plane has just five subspaces. With the rows packed in consecutive two-bit fields the basis representatives are $0,1,2,3,9$. This leaves at most four active intact exterior blocks. For each of the four center types use $(0,0),(1,0),(0,1),(1,1),(1,2)$ with zero, one or two active positions. The last case has two nonzero orthogonal vectors. Neither of the one-sided cases can simply be dropped.
* Complete the **short** observed matrix at minimum rank $r$ by trying every entry of its unobserved lower right square. Factor it as $XY^t$. Each of the three updates has auxiliary width $r\\le3$ and factors $U,V$ from $u\\otimes X,v\\otimes Y$ on its observed spaces. For target $G$ eliminate its nonsingular part. Store $L,R$, the row spans of the remaining components of $U,V$ on the two residual spaces, and $K=V^tG^-U$ via the same pivots. For a direct sum take spans of the respective residual rows and add the small $K$ matrices.
* In the bordered matrix with blocks $G,U,V^t,I_r$, pivoting first on the identity computes the updated rank plus $r$. Pivoting on the nonsingular part of $G$ leaves the residuals and $I_r+K$. Hence the rank **change** on this observation is
$$
 \\dim L+\\dim R-r+
 \\operatorname{rk}\\bigl((y^t(I_r+K)x)_{y\\in R^\\perp,x\\in L^\\perp}\\bigr),
$$
using any bases. The three changes in the signed sum must give $-r$. Direct subtraction on the original observations checks the first surviving example per label on two probes. This is a separate implementation check. The exhaustive test uses the bordered formula.

Also use the tight all-ones scalar 15 when $t=0$. A short mask of odd weight contributes one. The long factors must be in the column and row spaces of the target and have inverse pairing one there. This is the rank-one subtraction test, valid for a singular target with any inner inverse. The local matrix is $\\operatorname{diag}(J_2,J_2)+E_{20}$, where $J_2$ is all ones. Each intact exterior contributes $J_2$. Its two factors must be constant within the block. The center directions are killed. Scalars 6 and 9 are tight as well at zero, and 9 is tight at edge 3. Their respective core targets are direct sums of exchange matrices and identities, adding $E_{20}$ when the selected bit observes the edge. For 6 retain the type 1,2 diagonals and for 9 those of types 0,3. Test the inverse pairings in these coordinates.

Store one projection of a successful slot. Its entries are the short-labeled local four-by-four outer product, the sum of the short-labeled diagonal exterior two-by-two blocks, the four sums over like-type center diagonals with their two visible bits, and a one-hot short label. All sums are binary. The local and trace information is invariant under the basis choices above. Scalar 6 and 9 tests on a contributing slot depend only on this data. Before testing them the program can discard any duplicate raw local legs, exterior trace and four center pairings whose component requirements dominate those of an already retained copy at the same $s$. It never uses this shortcut to compare the supports of two **different** slots.

## The contradiction at edge zero

[The common count equations](campaign59_countspace.md#short-counts-before-choosing-a-decomposition) already exclude masks 6 and 9 and give
$$
 (z_7,z_{11},z_{13},z_{14})=(a+\\epsilon,b+1-\\epsilon,c+1-\\epsilon,d+\\epsilon),
 \\qquad \\epsilon\\in\\{0,1\\}.
$$
The finite check gives an especially small certificate even before scalar 6 and 9 filtering. In every surviving slot let $w_i$ be the dot product of its two long vectors on center type $i$. The complete possible four-bit words, with $w_0$ least significant, are

| Short mask | Center pairing word |
|---|---:|
|1, 2, 3, 4, 5, 8, 10, 12, 15|0|
|7|1|
|11|2|
|13|4|
|14|8|

For each $i$ take the trace of the type-$i$ diagonal on the coefficient of basis vector $i$. This trace is its population modulo two. In the table exactly one mask contributes to each such trace and contributes one per slot. Thus
$$
 (z_7,z_{11},z_{13},z_{14})\\equiv (a,b,c,d)\\pmod2 .
$$
The first two coordinates already demand opposite values of $\\epsilon$. This proves the claimed all-length exclusion. The [archive](../artifacts/campaign61/horizons_meta.json) also solves the full binary span equations. Its dual failures cover all 32 parity choices of $(a,b,c,d,\\epsilon)$, without any positivity assumption on these counts.

**A second proof using orthogonality.** For each of the four weight-three masks there are eight raw representatives after the partial probes and the all-ones test, **before** any support is discarded. The local $u$ is zero or 12 and local $v$ zero or 3. The packed exterior $(u,v)$ is $(3,3)$ or $(3,15)$. The only touched center type is the indicated one with $(1,1)$. These statements are asserted inside the compressed loop. Reversing the basis change keeps both exterior factors constant within each two-slot block, though positions can spread over many blocks.

Choose scalar 9 for masks 7 and 14, and 6 for 11 and 13. At a tight invertible image the factors of all contributing products form dual bases under inverse pairing. Within products of one of these masks the **cross** pairing of any $u$ with any $v$ vanishes on the local space because their local blocks are opposite and the edge correction kills the first vector. It vanishes on the intact exteriors because both are constant there. All of the identity pairing among these products must therefore factor through the one indicated center type. This gives
$$
 z_7\\le a,\\quad z_{11}\\le b,\\quad z_{13}\\le c,\\quad z_{14}\\le d,
$$
again impossible. A single slot is locally quite feasible when the appropriate center is present. For example take zero local legs, exterior $(3,3)$ and the indicated center pair. The failure appears when one price ledger requests too many of the same kind.

## Two centers on edge three

[Simultaneous slack test](sixtyone/horizons_edge.cpp) · [Physical replay](sixtyone/horizons_edge.py) · [Ledger-level outcomes](../artifacts/campaign61/horizons_edge.json)

At edge zero with exactly three deletions the short ledger alone has 40 candidates before the scalar inequalities, eight afterwards, still eight under the alternating inequalities and none after demanding the indicated labels at the available centers. The all-length argument above explains this boundary failure. At edge three with **two** deletions, 30,637 candidates become 794 and then 784 on the same initial tests. These 784 all pass both availability and span using just the tight partial tests of the finite reduction and scalar 9. Indeed the unrestricted local span there has rank 64 even after scalar 9, compared with rank 57 at zero. This is a genuine change of mechanism.

Now give each ledger its own slack $s$ at each of the fifteen ordinary scalar and fifteen alternating probes. Compute $s$ as total predicted short charges minus the target rank on the leaf quotient. For a selected label of charge $q$ the change $\Delta$ in target rank under subtraction must obey
\[
                             q+\Delta\le s.
\]
The remaining slots have at most the unspent price, proving necessity even for positive slack. Use the same bordered formula as above at **full** observation, with $q=1$ for each active scalar and $q=2$ for an active alternating probe. A zero charge imposes no extra restriction. Retain the same raw coordinates through all the tests before projecting away any support. With three exterior blocks the reduction uses at most three active positions, and each center type may use at most its own multiplicity. For each ledger separately, ask whether every demanded short label has an admissible slot. Then ask whether the joint projected target, including the 15 parities of the multiplicities, belongs to the binary span of the admissible projections of **demanded** labels only.

| Center types | Before slot tests | Partial and all scalar | Also alternating | Also projected span |
|---|---:|---:|---:|---:|
|00|82|16|13|13|
|01|96|35|33|22|
|02|96|35|33|22|
|03|82|23|18|18|
|11|37|1|0|0|
|12|80|17|12|2|
|13|96|43|41|27|
|22|37|1|0|0|
|23|96|43|41|27|
|33|82|19|11|10|
|Total|784|233|202|141|

The replay lifts one admissible slot per center pair to literal twelve-coordinate long vectors and independently checks the prices on the original matrices. Each center pair admits some such slot even if no ledger has all of its labels. At types 11 and 22 the two-center case is excluded entirely. At types 12 the span test alone removes ten of the twelve independently feasible lists. In all, 643 of the 784 fail. A passing span allows arbitrary parity combinations, without enforcing exact multiplicities, cross pairings or the other entries of the target. No one of the 141 is certified as attainable. The next comparison should impose the larger original partial probe, then simultaneous subtraction of two prescribed labels over these ledger-dependent pools. The finite reduction allows this second test without identifying the two long bases.

## When are three binary flags worth purchasing?

[The installed policy](campaign60_horizons_integral.md#the-next-break-in-the-flag-tariff) · [Relaxations and independent binary checks](sixtyone/horizons_flags.py) · [Margins](../artifacts/campaign61/horizons_flags.json) · [Complete envelope](sixtyone/horizons_envelope.cpp) · [Direct policy replay](sixtyone/horizons_envelope.py) · [Intervals](../artifacts/campaign61/horizons_envelope.json)

Retain the 3,012 weighted tuples of [the two-fee experiment](campaign59_tariff.md#an-exact-boundary-for-the-two-flag-fees). One ordinary probe costs one. The first flag lets the buyer ask one binary predicate of the ranks at up to two already passed sites for $\alpha$. After purchase, up to two more flags may be taken, each on one passed site for $\beta$. All charges are nonnegative. Only an ordinary pass can continue. Determine strict improvement against the no-flag optimum of 71,823,655,907. As before this does not ask for an optimal policy at every point inside that region.

**Seventeen openings disappear under a relaxation.** Write $M=187489$. The installed LX strategy alone improves whenever
\[
                  M\alpha<\max(19873-349520\beta,\ 15169-177200\beta,\ 10289).
\]
Use the same 21 orbits of passed sets and first questions, each reached in a cheapest ordinary order for that set. Grant every purchased flag all ranks of its queried sites. At each reached cell a forced verdict is free. Otherwise compare ordinary probing with its passing child and, if allowed, purchase of the next disclosure followed by the sum of child costs. Keep lower envelopes since every policy is affine in the fees. At the three vertices $\beta=0,49/1795,61/2215$ of the displayed boundary, seventeen of the orbits have strictly positive relaxed margins. By interpolation on each segment and monotonicity on the horizontal ray, none of the seventeen can improve on or above this boundary. Below it a feasible binary policy already improves.

Four openings remain. At passes $1,2,3,4,5$ try the pairs $(1,2),(2,3),(2,4)$. At passes $1,2,4,7$ try $(1,2)$. Enforcing the two **later** binary flags alone still permits a spurious improvement in this last case by disclosing the first pair in full. At all four openings we therefore use all $2^{16}$ assignments of one bit to the 16 first cells, identifying a mask with its complement only by exchanging branch roles.

**A cost rule using the actual failed tuples.** In the five-pass population the weight is $M$. The 41 rejected rank tuples on passed sites all have twins among the 104 accepting ones. This remains true under every restriction defined only by those ranks. Any pure cell is therefore accepting. One further ordinary probe completely decides a mixed cell. If one flag remains then at a given site the best question asks whether the site's rank is outside the set seen on rejects in that cell. This stops for free on exactly the accepted ranks certifiable at that site, minimizing remaining ordinary work for the same price. Compare all passed sites and direct probing. If two flags remain also try all seven bipartitions of any one passed site and apply the one-flag rule separately to its two children. In particular we allow a later flag to reuse a site.

With four passes the weight is 555,633. Again all 33 rejected four-rank tuples are among the 96 accepting ones. Each possible next ordinary site gives exactly the same weight distribution over these four-rank tuples after a pass, and the same rejected tuple **support**. At the resulting five passes each rejected tuple on those five sites also has an accepting twin. Thus any restriction solely on the four ranks that still has some rejection retains some rejection upon passing a fifth ordinary site, whichever one. Stopping with ordinary probes alone after a mixed cell costs its weight plus the passing weight. A last flag on a passed site that certifies an accepting subset immediately saves **two** ordinary probes per such accepted history. Alternatively one can pay for the ordinary probe first, then choose a flag according to the new situation. With both later flags left, try the same three ordinary choices plus each of the 28 binary questions on the four passed sites, then apply the preceding rule to every child.

For the implementation tabulate every subset of first cells by its mass and rejected support. For a child defined by a second question, a rank value at a third site can count toward the saving exactly on subsets missing every first cell where that child and rank have a reject. Add its mass to those subsets, maximize over third sites and charge flag fees only in cells where asked. Store pairs $(x,y)$ of total later flag weight and ordinary work, keeping the lower hull for $\beta\ge0$ at each node. Add the complementary first branches and take the lower hull again. This pruning is exact since either child can attain its own minimum at the common fee. For exposure $n$ of the first flag, the ordinary continuation price without it is $e=M$ at five passes and $e=M+n$ at four. Both entry paths plus those prices attain the no-flag optimum, verified directly by subset recursion. Each candidate therefore supplies the bound
\[
                   M\alpha < M(e-y-\beta x)/n .
\]
The union is obtained by taking the upper envelope of these rational lines. The archive retains the exact first masks and both subsequent literal question plans on every active segment. It numbers sites from one, ranks from zero, and first bit positions by $4u+v$ on the ordered pair of ranks. The Python replay computes ordinary and paid flag masses again from those partitions.

**Exact global threshold.** The four hulls have 4,4,4,6 vertices respectively. Their upper envelope gives strict improvement exactly when
\[
 187489\alpha<\max\big(20528-370322\beta,\
                      16048-203154\beta,\
                      11392-31330\beta,\ 10289\big).
\]
The breaks are $35/1306,291/10739,1103/31330$, in that order. The first three pieces use the first five passes and the same binary question at sites two and four. Ask whether either rank is zero **or** the ordered pair is $(1,3)$. The final piece drops the extra cell, allowing either sites two and four or sites two and three.

For the first mask 4511, on its yes branch ask at site three if the rank is zero or one. According to the reply ask at site one whether the rank is nonzero or at site four whether it is below three. On the first mask's no branch, for the first two pieces ask whether the third site has rank zero. For the first piece alone follow its no reply by asking the same question at site five. A forced cell always stops and a remaining mixed cell pays the ordinary probe. The previous binary optimum at two flags would have stopped buying further observations at $61/2215$. At exactly that fee the new threshold still exceeds the old by $532015/2215$ in units of $M\alpha$. The separate 65,536-mask calculation on each five-pass pair reproduces all three old-vertex margins.
