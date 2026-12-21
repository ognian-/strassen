# Campaign XXXI assessment · Which loops survive a longer observation?

21 December 2026 · [Proposed scope](campaign31_plan.md) · [Attachment model](campaign30_joins.md) · [Pilot](persistence_pilot.py) · [Evidence](../artifacts/campaign31/persistence_pilot.json) · [Tests](../test_persistence_pilot.py)

**Recommendation.** Keep the labelled attachment tree. Add homology maps between nested time windows to the arithmetic observations. For problems that require one common witness, record which loops disappear merely by filling every triangle of pairwise contacts. These choices matter on actual data. Two sets of five certified Collatz paths agree up to relabelling at every ternary scale in each of two windows. In one set the old loop survives the time extension. In the other a new loop replaces it.

## What the preprint supplies

[Benjamin, Gäfvert, Rahkooy, Amethyst and Harrington, *Topology of spatiotemporal trajectories*](https://arxiv.org/abs/2612.31211), submitted 18 December 2026, builds on Kim's dynamic metric space construction. For labels $i,j$ and integer window $I=[a,b]$ take

\[
 d_I(i,j)=\min_{e\in I}d_e(i,j),\qquad
 R(I,r)=\{\sigma:\ d_I(i,j)\le r\text{ for every pair in }\sigma\}.
\]

The three coordinates are $-a,b,r$. Enlarging the window or increasing the radius adds simplices. A different time may realize each edge. The minimum need not obey the triangle inequality. [Definition 1](https://arxiv.org/pdf/2612.31211#page=4) uses Euclidean positions and [Definition S8](https://arxiv.org/pdf/2612.31211#page=19) permits time-dependent pseudometrics.

Two contributions are especially useful here.

* [Forest clouds, `S1.4](https://arxiv.org/pdf/2612.31211#page=29) follow leaves through ancestral positions before they split. This gives us consistent identities even while observations coincide. A missing ancestor needs the paper's absence convention. Our selected paths are present throughout.
* [Theorem 2](https://arxiv.org/pdf/2612.31211#page=4) counts surviving generators when **only scale changes**. The [linear evaluation cost in Proposition S24](https://arxiv.org/pdf/2612.31211#page=29) assumes the sparse data from a presentation and Gröbner basis are available. Construction costs remain. A temporal inclusion can change the set of active generators in a different way. We compute its image directly.

The paper's demonstrations concern trajectory data including swarms and cell lineages. The arithmetic metrics, proofs, experiments and suggested transfers below are ours. We use exact finite slices over $\mathbf F_2$ in positive degree. We did not run the authors' software or reconstruct a full landscape.

## An exact zero-scale control

Take the [Campaign XXX family](../artifacts/campaign30/attachments.json) of pairs $(n_i,v_i)$ with common ordinary cut $D$ and remaining depth $L$ to first arrival at 1. At suffix time $e$ let $P_i(e)$ be the most recent **odd** value reached from $v_i$ by ordinary step $e$. Hold that value through the even steps. Reverse the clock to get the rooted tree, from 1 to the distinct $v_i$. Give each distinct position at each level its own node. With the clock running forward these are merging branches.

**Claim.** On this family let $A_e(i,j)$ indicate whether the orbit from $n_i$ has visited any odd vertex of the certified branch from $v_j$ by $D+e$. With any spatial metric separating distinct odd integers,

\[
 A_e(i,j)=[P_i(e)=P_j(e)],\qquad
 \operatorname{rank} A_b=\beta_0 R([a,b],0).
\]

Indeed no sender before $D$ has small enough remaining depth to meet a receiver. Equal remaining depths force every common odd vertex to be reached at equal suffix times. After meeting, deterministic continuation keeps the paths together. Thus equality at any time in $[a,b]$ is equivalent to equality at $b$. Each equivalence class contributes one all-ones block of rank one over any field and one simplex. All higher homology vanishes. The first meeting time is itself an ultrametric on the suffix starts, since two mergers by $e$ imply the third. For nested windows the map on unreduced $H_0$ is onto, with rank the target component count. The labelled partition tells us **which** questions have the same reply, information lost in the count.

This restates the earlier block theorem topologically and identifies its limit. At positive radius there can be extra contacts. Hence $\beta_0 R([a,b],r)\le\operatorname{rank} A_b$ and components can give only a lower bound. On this fixed public family $\lceil\log_2\beta_0 R([a,b],0)\rceil$ bits suffice and are necessary for a deterministic fixed-length message by naming a block.

**Clock audit.** Walking the ordinary map from each integer and testing first hits against each supplied odd list gives 1,219,120 ordered replies at 696 cut-delay combinations. All agree. Twelve archived cuts contain nine distinct row lists. At $(k,t)=(11,17)$, $D=39,L=69$.

| Extra ordinary steps | 0 | 5 | 6 | 8 | 17 | 34 | 69 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Exact components | 82 | 82 | 81 | 81 | 76 | 53 | 1 |

The first merger is **at 6**. Suffixes 3,727 and 134,197 coincide at the even value 25,162 at step 5 and first share the odd value 12,581 at step 6. Counting the current ordinary states instead gives a wrong rank at 56 of 70 delays. The previous checkpoint at 8 was correct.

## Two windows with the same individual shapes and different maps

Run separate spatial metrics $d_p(x,y)=p^{-\nu_p(x-y)}$ for $p=2,3$, with $d_p(x,x)=0$. Radius $p^{-s}$ means agreement modulo $p^s$. At one instant each residue class is a simplex, so $\beta_1=0$ at every radius. A loop spanning several instants can record switches between residue classes. It does **not** imply a directed cycle of the Collatz map.

Take $I=[0,8]\subset J=[0,17]$. Number the five entries of each row below from 0 to 4. Both are selections from the 82 genuine paths. They share one path.

| Selection | Odd suffix starts in order | First exact merger within selection |
|---|---|---:|
| A | 3599, 134459, 134315, 144335, 24317 | 49 |
| B | 134315, 138113, 138725, 160295, 160751 | 51 |

For each pair the maximum number of matching low trits over the window determines the entire scale filtration. The A-to-B permutations $(2,1,0,3,4)$ on $I$ and $(0,3,2,4,1)$ on $J$, in image-list notation, match all ten depths exactly. The [archive](../artifacts/campaign31/persistence_pilot.json) gives the depths in lexicographic pair order. The two fixed-window filtrations thus agree separately up to isomorphism at **all scales**. The relabellings differ.

At modulus 81 each early graph is a square $01,12,23,03$ with one attached edge. Both later graphs also have one independent loop.

| Selection | Attached edge on $I$ | Edges added on $J$ | Image rank on $H_1(I)\to H_1(J)$ |
|---|---|---|---:|
| A | 24 | 04, 13 | **0** |
| B | 04 | 24, 34 | **1** |

In A the new diagonal 13 fills the old square with triangles 013 and 123. A new square through vertex 4 remains. In B no triangle contains edge 01, so the original square survives. This example is minimal in number of labels for such a replacement in flag complexes. On at most four vertices a nonzero first homology requires a chordless four-cycle using all four. Adding either diagonal kills the only cycle.

Consequently even knowing the complete scale filtrations **separately at those two windows** misses a relevant map. We have made no claim that the landscapes at *all other windows* agree. The examples were selected by searching for this contrast. Their later merger times do not establish prediction.


## What changes on all 82 paths?

Fix the same $I,J$ and take $K=[0,34]$. Each image column below measures which classes persist under the specified inclusion. The scale column holds $I$ fixed and drops one binary or ternary digit.

| Modulus $m=p^s$ | $\beta_1(I)$ | $\beta_1(J)$ | $\beta_1(K)$ | $I\to J$ | $J\to K$ | $m\to m/p$ | Shuffled $\beta_1(I)$, range |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 128 | 26 | 49 | 4 | 23 | 3 | 16 | 42–57 |
| 256 | 9 | 55 | 47 | 9 | 30 | 7 | 21–30 |
| 81 | 27 | 14 | 0 | 4 | 0 | 2 | 29–51 |
| 243 | 8 | 34 | 47 | 7 | 17 | 2 | 8–17 |

For inclusion $U\subset V$ we compute $\dim(Z_1(U)+B_1(V))-\dim B_1(V)$ using fundamental cycles of a spanning forest and triangle boundaries in common edge coordinates. At modulus 81 only four of the 27 early classes survive into a space of dimension 14. Every window containing the final time is a full simplex, at every radius.

**Control.** Exchange arithmetic values between distinct odd nodes with identical time intervals and multiplicities using one permutation for the entire trace. There are 746 values in nonsingleton exchange classes. This preserves dwell times, the whole exact labelled merger tree and every individual frame as a multiset. The 19 permutations break arithmetic succession and are synthetic controls. The temporal signal differs from these controls even though each instantaneous geometry is preserved up to relabelling. But edge density also changes. At modulus 81 the real early graph has 325 edges versus 360–377 shuffled. No incremental forecasting power over simple counts follows. Scales and examples are exploratory.

## When must all edges have the same witness?

For any window and radius compare the paper's $R$ with the union of instantaneous complexes

\[
 W(I,r)=\bigcup_{e\in I}\mathrm{Rips}(d_e,r)\subset R(I,r).
\]

In $W$ a simplex needs one time supporting the whole set. Both complexes have the same graph. Thus the induced $H_1(W)\to H_1(R)$ is onto, and its kernel is exactly $B_1(R)/B_1(W)$. These kernels inherit maps under window extension. For $I\subset J$ their image rank is

\[
 \dim(B_1(R_I)+B_1(W_J))-\dim B_1(W_J).
\]

This counts independent classes, avoiding overcounting triangles whose boundaries are already consequences of other witnesses. For these residue partitions two instants always give $W=R$. If two members of a clique are in different blocks at the first time, they share a block at the second. Every other member must be in that second block, since it cannot share both different first blocks. Three instants suffice for a difference.

| Modulus | $\beta_1(W_I)$ | $\beta_1(R_I)$ | Kernel dimension at $I$ | Kernel image at $J$ |
|---:|---:|---:|---:|---:|
| 128 | 29 | 26 | 3 | 3 |
| 256 | 10 | 9 | 1 | 1 |
| 81 | **55** | **27** | **28** | **27** |
| 243 | 13 | 8 | 5 | 5 |

For example take zero-based rows 0, 7 and 65 of the original 82 at modulus 81. Their three pairs agree respectively at $\{2\}$, $\{4,5,6,7\}$ and $\{0,1\}$. No common time exists. The boundary of this triangle remains nonzero even after reducing by **all** simultaneous triangles on all 82 vertices in $I$. It vanishes under flag completion. This distinction should be measured whenever a decision requires a common witness.

### A second exact application to angles

On three named labels form the complex whose face $S$ means that **one** support of cost at most optimum plus $\delta$ avoids every label in $S$. Equivalently it is the nerve of three sets of affordable supports. This construction uses the same witness rule with a support in place of time. Its filtration parameter is price slack.

Each genuine triple in the [XXIX](../artifacts/campaign29/angles.json) and [XXX](../artifacts/campaign30/angles.json) tables has all proper faces at slack zero. The [avoidance computation](twentynine/angles.cpp) and [direct deletion prices](thirty/angles.py) give the first slack at which the whole triangle appears. Reading their tallies, the 19 old triples split 17/0/2 by position and the 73 regrafted ones split 47/15/11. **All 92 have the bar $[0,1)$** on their respective three-label complexes. Pairwise completion loses every one of them at birth. These are local calculations on existing optima. They do not imply 92 independent classes on a larger common label set.

## Priorities for the next campaign

1. **Collatz, digits and steering.** Compare greedy and one-deviation inverse choices on the same permitted pool. At a fixed observation deadline, use the two inclusion ranks and the kernel image to predict subsequent loss of attachment rank. Freeze windows, scales and size strata first. Compare with the current exact partition, dwell profile, residue counts, edge counts and pair-contact durations. Hold out entire suffix families, with no reuse of identical row lists. Score the actual later attachment rank. In reverse, use literal common suffixes to label which proximity signals anticipate an exact merger. A shuffle difference alone earns no steering role.
2. **Angles, RDIC and fold.** Away from label 1, price the first simultaneous filling on each new graft. For a controller fix a common input history and take a face to mean one legal continuation table satisfies every obligation in it. Use only restrictions for which feasibility is downward closed. Compare with pairwise compatibility and replay any minimal missing face against all tied replies. Feed these counterexamples to the table search and use a successful whole table as a filling witness. A minimal missing set of size $h\ge3$ has the boundary of an $(h-1)$-simplex on its own vertices. It may fill through other vertices in the full complex. Retain the labelled obstruction even if global homology vanishes.
3. **Pascal and Work2.** Follow a family of neighbouring routes through the same contractions, recording normalized positions and common supports. A single moving label gives a point in every window. Compare route families with their reversals and with the [14 signed areas and 91 commutators](campaign30_proofs.md). Reversal reflects the time coordinates and preserves the full-window distances. Ordinary loop counts cannot recover the sign of a traversal or the order in a commutator. Test which labelled deletions change persistence while the existing area decoder still works, then try the predicted vulnerable deletions on the decoder.
4. **Compiler, Walsh and EML.** Start with alternatives that compute the same verified outputs. On operation windows ask which obligations fit one legal schedule at a given live-slot budget. Recover the [retained scalar and 24 EML cuts](campaign30.md) before ranking alternatives. Mere overlap of individual unbroken lifetimes gives an interval graph. Removing the earliest finishing interval leaves its later neighbours pairwise intersecting, so this alone yields no first homology. Seek conflicts among alternative carries, owners and recomputations. A dataflow node with several parents also needs explicit provenance if one tries to use the forest model.
5. **Fox and marked clocks.** Use contacts among normalized candidate responses as noise tolerance increases, retaining the actual common-factor and sign tests. Several pairwise near-collisions may require incompatible factors. Try the smallest missing joint faces first and validate each against the [punctured recovery certificates](campaign30_proofs.md). A topological score cannot certify the minimum measurement budget.

There is no inference here about arbitrary orbits, convergence or the existence of nontrivial Collatz cycles. The most useful immediate transfer is the distinction between an old class surviving, a replacement appearing, and a class disappearing only because pairwise evidence was treated as simultaneous.

## Reproduction

Run at repository root.

```sh
python -B -m composition.persistence_pilot
python -B -m unittest test_persistence_pilot test_collatz_pilot test_composition30 test_frontier
python -B -m composition.frontier
```

The pilot reads the two angle tallies and the XXX attachment archive. It writes only [the pilot report](../artifacts/campaign31/persistence_pilot.json). The fixed five-path witnesses are replayed directly. In the report, `early`, `longer`, `late`, `half` and `coarse` give $[\beta_0,\beta_1]$ for $I,J,[8,17],K$ and $I$ at modulus $m/p$, respectively. Edge counts follow that order. `backward` extends $[8,17]$ to $J$ by moving the left endpoint. `controls` is indexed by seed 0 through 18, then by `moduli`. The tests include all 729 graph inclusions on four labelled vertices with independent chain enumeration.
