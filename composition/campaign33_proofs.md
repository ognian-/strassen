# Campaign XXXIII · Proofs and limits of the models

[Results](campaign33.md) · [Larch3](campaign33_larch3.md) · [Reproduction](thirtythree/protocol.md) · [Geometry background](campaign33_geometry.md) · [Rival hypothesis](campaign33_rival.md)

## Two letters of inverse delay

Keep the [XXXII one-way interface](campaign32_proofs.md#delayed-attachment-on-certified-paths). The attachment root and suffix length fix the ordinary time to any common subsequent odd vertex. All paths here are already certified.

Take $m=81$, $λ=12664/10000$ and the positive integer vector $W$ in [delay](../artifacts/campaign33/delay.json). For $r=m,3m$ put
$$
 (K_r w)(y)=\sum_{a=1}^{2r}
 [2^ay\bmod9\in\{4,7\}]
 \frac{λ^{-a-1}}{1-λ^{-2r}}\,
 w(((2^ay-1)/3)\bmod r).
$$
Evaluate only included terms. The source takes unit residues modulo $3r$. The geometric denominator accounts for all positive exponents in each class since $2^{2r}=1\pmod {3r}$ by Euler's theorem. Changing a representative by $3r$ leaves the successor unchanged modulo $r$.

[The search](thirtythree/delay.py) rounds each coefficient up to a multiple of $10^{-14}$. Power iteration proposes candidates. Only the inequalities certify them. [The test](../test_composition33.py) independently verifies with exact fractions
$$
 K_{3m} K_m W(y)\le W(y\bmod m),\qquad \max K_m W\le 10124040368 .
$$
The intermediate residue must be carried modulo $3m$. Maximizing over its lifts before consuming the second letter would allow incompatible choices.

For exact cost $d$ and an even number of inverse letters, induct on $d$ starting with the empty path. Peel off the first two letters and sum the inductive bounds. Terms whose cost exceeds $d$ only enlarge the upper bound. This gives $λ^d W(y)/\min W$. For odd length peel off just one letter before using the even bound. Summing both parities gives the constant
$$
 C=(\max W + 10124040368)/4240334867.
$$
This prefactor is larger than the prior one. Keep the best of the three bounds at small delays. For $N$ answers, at delay $e$ any group that has merged by then has size at most $Cλ^e$. The one-way answer rank is at least $N/(Cλ^e)$.

**Conditional consequence.** With the same density and size assumptions $N=Ω(3^k/k)$ and $L\le12k$, the rank still grows exponentially at $e=\lfloor5L/13\rfloor$. Indeed $λ^{60}<3^{13}$. No density assumption enters the finite paths, the operator inequalities or the block bound. The conclusion says nothing about an algorithm allowed to reread the start.

For the bounded three-deviation experiment the [witnesses](../artifacts/campaign33/delay.json) include ordinary paths from leaves below $6·3^{17}$. At a position before the final letter the alternative is the second legal unit-producing exponent. The last letter can add a positive multiple of six for a single deviation. At $(D,L)=(39,69),(40,77),(40,82)$ the old 737, 773, 796 roots become 745, 773, 802. The first joint maximum in the enumeration is $(39,82)$ with 802 roots and 213 distinct half-delay answers. Equal cut counts need not have the same roots.

## What marked joins can prove

Let $T_s$ be the odd map for $3x+s$, $s=±1$. For a leaf $x=6j+3$ write $a_i$ for the forward exponents and $A_i=\sum_{h\le i} a_h$. Set $B_0=0$ and $B_i=3B_{i-1}+s2^{A_{i-1}}$. Then
$$
 2^{A_d}T_s^d(x)=3^dx+B_d .
$$
This gives an exact inverse replay, with ordinary cost $A_d+d$. Restrict starts to the actual range, check oddness and keep both hit bits at the stated clock.

**Two marked letters identify a missing trit.** Given $j\bmod 3^{t-1}$, the three candidates in $[0,3^t)$ have leaf differences with 2-adic valuation one or two. Matching two exponents forces a difference divisible by $2^{1+A_2}$ because both final vertices are odd. This is impossible. The pair $(A_2,B_2)$ suffices since $s B_2=3+2^{a_1}$. In general knowing $d$ exponents separates the candidates above precision $r$ as soon as $2^d\ge 3^{t-r}$. This is an upper bound on the number of marked letters given the low trits. It charges neither computing them nor a separate-cell implementation.

On the [134-step panel](../artifacts/campaign33/rival.json) the minus-map ten-trit minority is 17,292. One valuation reduces it to 3,587. The two-letter sum gives 1,200 and adding translation gives zero. The plus panel bottoms out at its 81,399 overlaps. This reduction works even for arbitrary labels. It supplies no operator for the separate inputs of the [perturbed-template problem](campaign33_rival.md#what-can-the-letters-implement). The earlier exact-output obstruction continues to apply. A table of leaf marks at height $t$ still has $3^t$ addresses and is not a bound polynomial in $3^k$ uniformly for $k\ll t$.

**Unequal joins are already complete for component constancy.** Every odd $u$ prime to three has a leaf preimage $L_s(u)=(2^a u-s)/3$ with a unique $1\le a\le6$ since 2 generates the six units modulo 9. All leaf preimages of $u$ agree under the equal one-step requirement. Write their label as $c(u)$. Apply the two-against-one requirement to $L_s(u)$ and $L_s(T_s u)$. Their targets coincide and hence $c(u)=c(T_s u)$. This makes the extension constant on every weak component. Conversely a component coloring respects all those joins. In fact the two-against-one test alone suffices by comparing each leaf above $u$ to the same leaf above $T_s u$.

Both lifts are bounded by $(64u+1)/3$ at argument $u$. This explains which extra heights may be needed. It gives no uniform finite closing time for chains of such requirements. The geometric split already breaks on 3 and 21, meeting at 1 in seven ordinary steps on both paths. The delayed split and the 24 depth colors have explicit failures in the archive. Genuine minus cycles pass. The plus sign has yet to supply a constraint excluding a genuine rival. Agreement of component labels is a separate condition from equality of deadline-hit bits.

## Schedules, links and periodic controls

[Compiler](thirtythree/compiler.py) releases only the artificial barrier on descendants of the selected product, then releases the entire barrier. Reindexing follows the signed input identities before checking the tensor. The controls retain the original date of each named product.

For [Walsh](thirtythree/links.py), use the two tail results 26 and 53 on the first instance, 53 and 27 on the second. They use only inputs. All earlier mixed prefixes have the same remaining tail. For every subset $S$ of the two, at most $|S|$ input values used by $S$ have no other tail use or output commitment. Each produced result lives until after the cut. Erase the early results from any interleaving and restore them at their old tail positions. At every retained prefix this can add at most $|S|$ original inputs and removes $|S|$ values. Thus peak and the three dates only improve or stay fixed. Keeping all earlier orders proves equality of the feasible deadline regions. This projects every order in the enlarged menu, even though its raw timestamp set can change. The old 188 and 182 vectors and the two earlier bars survive in the sense of feasible dates. The registered replay checks signed outputs and records the loads of the remaining suffix.

At a cut, store the ideal of completed operations. Live values are the intersection of what exists with what a remaining operation or output needs. Barrier edges affect readiness only. A forward pass gives reachable ideals and a reverse pass retains exactly those with a continuation. A direction toggles a single operation. Test a candidate cube only if every proper face exists. Its opposite vertex decides the remaining test because every allowable single toggle between ideals is a legal edge. The least ideal supplies one common prefix, the greatest one a common completion. We enumerate incoming, outgoing and mixed directions. There is a significant distinction even at the same peak. After releasing two results the first Walsh witness requires 22 slots, whereas on the second the missing corner itself uses only 21 and has no viable completion in this cut. These are exhaustive link calculations on two specified signed programs. The [144-plan pilot](../artifacts/campaign33/geometry_pilot.json) tested outgoing boundaries at sampled compiler prefixes only.

For the periodic controls take one vertex and reversible unit edges. Add a square torus for each commuting pair. In the four examples the signed links are respectively four isolated points, a four-cycle, a four-cycle plus two isolated points, and the complete bipartite graph on parts of sizes two and four. All are flag. The universal covers are a regular tree, a Euclidean plane, planes joined by edges in the tree of cosets of $\mathbb Z^2*\mathbb Z$, and the product of a line with a regular tree. In the third case the quotient is the wedge of a square torus with a circle. Collapsing each lifted torus plane to a point leaves a tree by free-product normal form. Gluing these pieces at points cannot create a loop or a shortcut within a piece. The universal covers are simply connected, locally finite, CAT(0) and geodesically complete. In the wedge case extend within a plane or continue through bridge edges with link distance at least $π$. Interior edge geodesics extend at either end. The deck actions are proper and cocompact by the finite quotients.

A generator translates its lifted line. In the free tree and on the bridge line of the wedge it has rank one, since an interior point of such an edge has a one-dimensional neighborhood. In the two product examples every line lies in a flat plane by extending its factor projections. These controls check the geometric-action hypotheses discussed in the [paper assessment](campaign33_geometry.md). They do not transfer the theorem to a bounded computation. A forward schedule strictly increases the completed count, while even a generator followed by its inverse returns to the same point. No label-preserving map sending all such steps to legal forward steps exists. The modular cusp control and the absence of geodesic completeness for a bounded nontrivial schedule remain in force.

## Smooth reserves and homogeneous masses

For cutoff $b$, start the extremal recursion at the stopping price if affordable. For a letter $f(z)=\max(T,C+z)$ skip $T>b$, recurse on the child with cutoff $b-C$ and apply $f$ to the greatest available child price. Take the largest result including the stop. Use the actual maximum legal budget of each child as a second cap. Induction on the remaining menu proves this computes the largest reserve, including in the presence of gaps. The minimum is the optimal stop. For a fixed pair the signed difference is monotone between its two breaks and constant on the tails. Its extreme values on any common nonempty menu are obtained at the two reachable endpoints. Two equal endpoints give pointwise equality on that menu. They cannot certify successor identity, tied actions or availability on another menu. [The depth-three test](thirtythree/smooth.py) appends the same allowed letter and reply to both orders. It checks the full suffix menu independently, as well as the marked slope order and the floor of $\log_4 A$ in base four. Three step terms are strictly below the next power. For a full smooth evaluation including a fourth, reserve term, choose a base above four. The $1,742$ distinct-profile equalities coexist with $53,707$ pairs having some unequal feasibility.

Put $x=\sqrt a$, $y=\sqrt b$, $t=\sqrt{1+x^2+y^2}$. The hyperboloid metric is $dx^2+dy^2-(x\,dx+y\,dy)^2/t^2$. The orthonormal frame obtained from the boost of the two coordinate vectors has connection form, up to orientation,
$$
 ω=(x\,dy-y\,dx)/(1+t),\qquad dω=dx\wedge dy/t.
$$
The sign used in [the replay](thirtythree/pascal.py) is positive for the first-coordinate step followed by the second and the reverse return. Independent Simpson integrals along the four sides and over the rectangle agree to $10^{-12}$ on the panel. Reversing orientation negates the rotation. Projection to the fixed-mass circle loses the area. In mass coordinates the density is $1/(4\sqrt{ab(1+a+b)})$. Translation in either positive direction decreases it, but a larger total by itself need not. At unit steps $(0.5,5.5)$ gives more area than $(2.5,2.5)$. Gamma ratios give $a/(a+b)$ and the fixed-mass direction is orthogonal to the radius in square-root coordinates.

With exact mass and two noisy readings $q,r$, eliminate coordinate $z$ in a missing triple $i,y,z$. The worst amplification on $i$ for independent unit errors is
$$
 \frac{|r_y-r_z|+|q_y-q_z|}
 {|(q_i-q_z)(r_y-r_z)-(q_y-q_z)(r_i-r_z)|}.
$$
Retain $q_j=2j-k+1$. The search uses symmetric strictly convex integer rows with second differences growing outwards and $|r_j|\le(k-1)^2$. Checking all triples gives **705/218 and 1093/238** in place of 53/4 and 77/4. These are attained bounds on the selected rows. Global optimality is open. If the coordinate error is at most $ε$ and shapes remain positive, the two rectangles translated by $±(ε,ε)$ bound the area by monotonicity of the density. Negate and reverse the bounds for reversed orientation. [The noise tests](../artifacts/campaign33/pascal.json) use both signs of each error at magnitude 0.01 on fresh swaps.

## Paying for the next answer

### Count substitutions

Fix the physical state. Write $h,g,f$ for the sets agreeing with the received first, second and third counts. The possible rows are exactly
$$
(h\cap g)\cup ((h\mathbin{\triangle}g)\cap f).
$$
The first part allows a clean transcript or a wrong third count. The other part uses the only fault at the first or the second count and requires the last answer to be truthful. A stop takes $f$ equal to the universe. This formulation retains the physical row even if several rows have the same valid terminal labels.

For a subset of rows $S$, the minimum terminal alphabet covers $S$ by acceptable labels. Pick a row, try each label it accepts, remove every row accepting that label and recurse. Equal label lists can be collapsed **after** the reply masks intersect. The [compiled search](thirtythree/counts.cpp) tabulates that last operation over small blocks. It visits all second masks and all legal third masks in order of increasing weight. For a fixed second mask, third choices in different branches do not constrain each other. At a proposed alphabet cap take the cheapest passing third mask per branch, then the worst branch. Stop a branch when even the rows agreeing with the first two counts exceed the cap, or no remaining mask can beat the current secondary price. Feasibility is monotone in the cap. A previous valid policy gives the initial ceiling. The [tests](../test_composition33.py) independently reconstruct the four disjoint physical cases, calculate their union and verify the cover against the original uncompressed rows. The direct full-subset implementation and the compressed solver agreed on every policy.

### Other communication bounds

For the chiral reader an adversary can erase the first question. Every state and the whole remaining substitution budget are then possible, so the optimal 42 from XXXII must still be paid. The cheapest possible first observation costs eight. For the upper bound, ask the nine-unit question until two answers agree, ignoring a flagged erasure. If the first two available replies disagree, a third one settles that question and releases the second question from repetition. Otherwise the eight-unit question gets its own majority test. One erasure adds at most nine. These strategies leave a one-unit gap.

In the phase experiment a single preset without new information has worst regret $G$. A rule using different presets on its two branches must pay the observation fee $b$ and in at least one branch an actual change $c$. The first two regimes have a common optimal preset, and the third has an optimal preset of its own. Preinstall the former and change only for the latter. With nonnegative fees and the right to decline the observation, the exact price is $\min(G,b+c)$. The placement of the switch relative to the observation is part of this statement.

## Exact support and traffic on the expanded library

Over the binary field a plane has three nonzero forms. Replacing two generators by any two of the three preserves both the accepted addresses and the union of raw input positions. The three nonzero column labels can be permuted arbitrarily by basis change. Thus four external positions give the unlabelled partitions into at most three blocks, numbering $1+7+6=14$. For each partition enumerate both internal masks. When one restriction is zero, exchanging the other two generators avoids duplicates. The library uses one external bit per column signature, together with the previous witnesses. The conclusion concerns this finite library.

Fix a raw support. A binary prefix code can always assign a row to the shortest compatible codeword. If two words tie, put all remaining compatible rows on the earlier one. This permits dropping strictly contained coverage masks, and it permits branching on a shortest word by removing its whole coverage from the other masks. The [recursive routine](thirtythree/transport.py) retains each residual mass histogram and applies Huffman pricing. There is a shortcut for a strict improvement under a ceiling at most twice the total row mass $M$. A nontrivial improved code must have a one-bit leaf, otherwise its cost is at least $2M$. Put one class at this leaf, pay $M$ and solve the remainder under the reduced ceiling. One remaining class costs zero further bits. This recursion is exact even when the previous optimum is tied in several ways.

Apply that test first to the unrestricted library. Once a support of size $k$ attains the unrestricted minimum, sizes above it are dominated. The binary subset transform enumerates all masks below the stopping size. Identical maximal families need only their cheapest support. Reconstruct the surviving codes with the complete histogram method and verify each physical inverse. Here are all changes on the three refreshed cases, in pairs of support and traffic.

| Deletion | Previous frontier | Four external positions |
|---|---|---|
| 6 | (7,78), (8,70), (9,67) | (7,78), (8,68), (9,67) |
| 13 | (7,69), (8,55), (10,48) | (7,66), (8,53), (9,48) |
| 14 | (6,77), (7,59), (8,53), (9,51), (10,36) | (6,77), (7,59), (8,50), (10,36) |

## Factor spans and residual labels

For twelve nonzero rank-one slots, two slots at most per nonzero binary triple, at least six distinct triples occur. Their coordinate columns have rank three. The three zero sums bound the matrix span dimension by nine. For a **connected** component of total rank four the [component inequality](campaign28_extraction.md) thus bounds the sum of factor dimensions by ten. Each factor span has dimension at least four.

Let $R(S)$ be the sum of the two vector ranks of a slot subset. It is submodular with increments between zero and two. A nonempty support of a zero combination has $R(S)\le |S|$ by the rank inequality for a zero matrix product with invertible diagonal weights. Deleting any one term preserves both spans, since that term is in the matrix span of the others. If $q$ is any combination of the three coordinate weights and $j\ne0$, weighting by $q-j$ gives a multiple of the rank-four total. Its support therefore has $R\ge8$. The [interval propagation](thirtythree/ranks.py) uses these inequalities for the listed integer combinations on all 4,096 subsets. Thirteen patterns give contradictions at both nine and ten. This forces $4+4$ in those cases. A fixed point on the other fifteen is only a necessary condition.

At a repeated pattern, replacing $a b^t+c d^t$ by $(a+c)b^t+c(d-b)^t$ preserves both the weighted sums and the total. The [three examples](thirtythree/components.py) have matrix span nine. They illustrate the difference from the diagonal examples without resolving the [complementary-rank condition](campaign32_proofs.md) for a full extraction.

In the separate binary supplier experiment, subtract $n$ assigned terms from the rank-13 budget. Quotient one leg by another designated basis label and a second leg by a candidate label. If distinct terms supply the two labels, both disappear, leaving budget $11-n$. Therefore a certified excess forces the candidate, if used, to be supplied by that very basis term. Two such obligations at distinct required basis slots cannot both be met by a single term. The [residual masks](../artifacts/campaign33/residual.json) include nonsingleton obligations before filtering. The argument requires the designated suppliers. Candidate labels here come from the represented residual. A new decomposition could introduce other labels.

## Conflict accounting and signed observations

On the eleven-pair middle layer the independent orbit bound is 11,456. An edge means two orbits cannot attain their respective local maxima simultaneously. The [enumeration](thirtythree/knots.py) examines equal-length pairs through index separation 60 and checks the transported offsets under every rotation. A matching charges 443 distinct units. A clique of size $s$ charges $s-1$ since at most one member can attain its maximum. The partition into 217 cliques of the 893 incident vertices thus adds 676, giving **12,132**. The saved 159 independent vertices bound the minimum vertex cover of this particular conflict graph by 734. This last number is an upper bound on the graph deduction. The geometric optimum may be larger.

The correction experiment uses clean-injective first batches with at most two further adaptive readings. At price 14 there is no further budget, so two words differing in only two coordinates would have intersecting one-substitution balls. At price 12 at most one reading remains. A pair differing in only one coordinate could give the same received prefix with one clean and one spent candidate. The clean candidate can still fake the other's last reply. This explains the two early injectivity screens. The 470 width-four ties refer to multisets admitting the required change of the old prefix positions.

The [signed projective test](thirtythree/net.py) uses the [XXXII kernel argument](campaign32_proofs.md) for all 48 supports, with one relative sign per extra row after scaling. Failure of a split-product witness means the difference is visible to at most four rows, all of which may be punctured. Otherwise each rank deficit needs its own real-ray or other certificate. Changing pivots finds 13 more complete banks. The remaining forty modular deficiencies are open.

On the clock simplex each case is a maximum of finitely many linear forms, hence convex. Its value anywhere in a triangle is bounded above by the largest of its three vertex values. The minimum over cases of these upper bounds is still an upper bound on the worst-case margin anywhere in that triangle. For both rational enclosures it agrees already on the root triangle with the value at $(0,1,0)$. This certifies the optimum over that simplex independently of the finite tolerance test.
