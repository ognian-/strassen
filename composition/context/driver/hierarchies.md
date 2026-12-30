# When a nestohedron describes a composition decision

[Study overview](README.md) · [Rotation example](pappus.md) · [Replay](checks.txt)

## First choose what the labels mean

Let $V$ be a finite list of individually possible requests. A set of requests is compatible when **one legal witness** meets all its members. An unrequested feature is allowed to be present in the witness. This makes compatibility hereditary. For exact output lists that prohibit unrequested features, or tasks where withdrawing a request changes the rules, this assumption requires a new test.

Let $\mathcal C$ be the inclusion-minimal incompatible subsets. Form the smallest building set $\mathcal B$ containing the singletons and $\mathcal C$, closing under union of intersecting members. Equivalently, its nonsingleton members are unions of connected collections of conflicts, connected by nonempty overlaps. Use the nestohedron
\[
 P_{\mathcal B}=\sum_{B\in\mathcal B}\operatorname{conv}\{e_i:i\in B\}.
\]
We use the standard description of [Postnikov, Reiner and Williams, §§6–8](https://arxiv.org/abs/math/0609184). Nested families have members nested or disjoint, with no union of two or more incomparable members back in the building set. The reduced nested complex omits the maximal components. A vertex can be depicted by choosing a root in each component and recursively repeating on the components after deleting that root. For a strict priority list, take the **last**, lowest-priority label as root each time. This amounts to maximizing with larger coordinates for lower priorities. Singletons that are whole components are always free and can be carried as isolated leaves.

**Observation 1.** A set of singleton labels can be kept together in a nested family precisely when those requests have a common witness. Indeed the only possible obstruction is a subunion in $\mathcal B$ of size at least two. Every such member contains a conflict and every minimal conflict is itself a member. This realizes an arbitrary finite hereditary problem on the singleton labels of a nested complex. New nonsingleton members record overlaps. They make no assertion that a physical merge exists.

**Observation 2.** An order, its nestohedron vertex and its accepted set contain progressively different information. With a fixed strict order, greedily accept a request exactly if it remains compatible with all previously accepted ones. A vertex determines the last member of each conflict, since every building-set member has a unique highest ancestor among its elements. For each conflict direct the others toward that last member. All these precedence constraints are acyclic. A request is rejected exactly when some conflict ending there has all its other members accepted. This recursion computes the greedy result from the vertex even outside the matroid case.

**Minimality for this decision.** Among building sets on the same labels whose vertices determine greedy acceptance for every strict order, $\mathcal B$ is the smallest by inclusion. If a minimal conflict $C$ is missing, the other building set restricted to $C$ has at least two components. Place $C$ before all other labels, putting two elements in different components last within $C$. Exchange just those two. Every building-set member has the same last element. Members leaving $C$ have their last element outside it, and those inside $C$ cannot contain both exchanged labels. Hence the vertex is unchanged. Greedy acceptance rejects the last member of $C$, which changed. This proves necessity of each conflict and therefore of the whole overlap closure. The claim concerns building sets and this particular decision. Smaller arbitrary data representations may exist.

## When can we just read the leaves?

A leaf is exactly an element that is not last in any conflict. Indeed a nontrivial descendant set is a connected union of conflicts, so its root belongs to at least one of them. Conversely the last member of a conflict has descendants.

If the compatible sets are the independent sets of a matroid, greedy rejects an element precisely when adding it does not raise the rank of the **entire** preceding prefix. Previously accepted elements span the prefix. This is equivalent to being last in a circuit. Thus the leaves give a basis. For the standard optimization property of matroid greedy, see [the greedy characterization of matroids](https://page.math.tu-berlin.de/~felsner/Lehre/SemMatS/Literatur/0.All1.pdf#page=7).

Here is a short converse with a useful failure certificate. If circuit elimination fails, take distinct minimal conflicts $C,D$ sharing $e$ with no conflict in $(C\cup D)\setminus\{e\}$. In the restriction to their union put $b\in D\setminus C$ last and $e$ next to last. Neither is a leaf. But every subset avoiding $e$ is compatible, so $b$ could be added to the leaves. They are not maximal. In fact greedy rejects $e$ and accepts $b$. Thus **leaves suffice throughout all restrictions if and only if circuit elimination holds**. Priorities outside the union can also be placed later to witness the error for the full system.

## Two views of the same legal basis

Take a matroid $M$ and its dual. A basis of the dual is the complement of an ordinary basis. Ignore fixed loops or coloops where appropriate. Apply the preceding construction to circuits of $M$ in forward priority order and circuits of $M^*$ in reverse priority order. These are building sets on subsets of the ground set. They differ from the construction on a lattice of flats used in [matroid nested-set fans](https://arxiv.org/abs/math/0411260).

**Gluing rule.** A forward vertex and a reverse vertex occur together for some common priority list if and only if their leaf sets are complementary bases. Conditional on the basis, every pair of the two allowed hierarchies is realizable.

* Necessity follows directly from the dual rank formula $r^*(S)=|S|-r(V)+r(V\setminus S)$. A reverse rank increase at a label is exactly a forward rank nonincrease there.
* For sufficiency, in the forward forest put all its leaves first. This still realizes that forest if the nonleaves retain their relative order, since every root comes after its descendants. The leaves can be in any order. Similarly for the reverse forest. Put the forward basis first in the reverse of the required reverse-nonleaf order. Then put the complement in the required forward-nonleaf order. Reading this common list in the two directions realizes both trees.

This is a lossless join for the two specified records. It need not reconstruct their underlying priority list. [The nine-point test](pappus.md) counts precisely the residual ambiguity. Compare [Campaign R's pentagon](../../../composition/retrospective/pentagon.md), where forgetting the shared input instead introduced spurious joins.

## A second positive example from the metric experiment

The [four-point criterion](../harmonics/metrics.md) asks for one eleven-product rotation installation, then at most three extra products for **one** future metric from a list. A single metric up to scale is a point $z=x+iy$ in the lower half-plane. Distinct rays have distinct points. The allowable lists are exactly the linearly independent sets of
\[
              (1,x,y,x^2+y^2).
\]
Indeed any three distinct points lift independently, by strict convexity on a line and ordinary affine independence off a line. Four lift dependently just when one generalized circle or straight line contains all four. An independent smaller list extends to a valid quartet by choosing outside the exceptional locus. A longer list cannot be served.

Take $A,B,C,D,E,F$ at $-i,-2i,1-i,2-i,-3i,-4i$. The minimal conflicts are $ABEF,BCDE,ABCDF,ACDEF$. The first four letters in $ABEF$ lie on a line and $BCDE$ on a circle. Neither five-point obstruction contains a bad quartet. The building set has 11 members and 26 vertices over 13 possible four-metric bases. Pairwise tests would see no incompatibilities at all. Requiring a seven-product ordinary start as well changes the compatible sets to those of size at most one by the [prefix criterion](../harmonics/prefix.md) and its transformed realizations. Thus an implementation constraint changes the geometry on the very same metric points.

## Negative control from actual binary gadgets

On the [28 selected XLIX witnesses](../../../artifacts/campaign49/obstructions.json) after both cuts, label the original slots in archive order. A merge of two terms agreeing on two legs XORs the third. There is no zero erasure in these small examples. Keep a support for every intermediate result.

The supports of mergeable groups fail the building-set axiom in **all 28**. Closing them adds two impossible unions in 25 examples and three in the remaining three. For witness 1, suppressing the common middle factor 5, the first terms are
\[
 a=(4,2),\ b=(4,32),\ c=(11,33),\ d=(15,32).
\]
Both $ab$ and $bd$ are possible. Their union $abd$ has rank two on the two displayed legs. Treating every connected union as a multiplication invents a nonexistent slot.

Instead let a request name a merge **event** by its leaf support. A compatible family must occur in one real history, which may contain auxiliary events. Enumerating all terminal histories gives this comparison.

| Original case | Left event | Middle event | Right event | Shortest schedule attaining two final products |
|---|---|---|---|---|
| 1 | $bd$ | $ab$ | $bcd$ | $bd$ then $bcd$, two rounds |
| 28 | $ac$ | $bc$ | $bd$ | $ac$ and $bd$ in parallel, one round |

In both cases the middle request conflicts with each endpoint and the two endpoints are compatible. The conflict graph is the three-vertex path. Its nestohedron is a pentagon. The two possible maximal event sets have identical final costs in both examples, three terms for the middle alone and two for both endpoints. Yet one computation needs an intermediate result and the other does not. A synchronous round takes any disjoint merges available at its beginning. Under a one-round deadline the attainable costs are three and two. Keeping the order of the dependency is indispensable.

This also gives the smallest failure of reading the leaves as a decision. With priority left, middle, right, only left is a leaf. Greedy accepts both endpoints. The rejected middle obligation had blocked the right endpoint in the static reading. The circuit-elimination test fails.

The full comparison gives 26 pentagons and two 326-vertex nestohedra of events. All 28 full event systems fail circuit elimination. Looking **only at immediately available merges**, 27 of the 28 pass. These counts describe the selected obstruction archive, not a population frequency. See [the replay](checks.txt). For rank claims about surviving individual products under different output orientations see the independent [binary readout test](../harmonics/binary.md).
