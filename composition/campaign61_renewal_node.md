# LXI · A second exact density of hidden node differences

[Joint 6](campaign61_renewal.md) · [Earlier equality case](campaign60_node.md) · [Loss law](campaign60_node_loss.md) · [Checks](sixtyone/renewal_node.py) · [Finite records](../artifacts/campaign61/renewal_node.json)

Keep the smooth Kummer receiver on genus-two Jacobians over number fields. Count good places by Dirichlet density. Assume the smooth counts agree on a density-one set. Among pairs failing isogeny over the same field up to quadratic twist, the two smallest positive disagreement densities of the added bit $N=[f=4]$ are exactly
$$
                 \boxed{1/8,\quad 2/9}.
$$
Both occur over the rationals. The conclusion also holds for the old bit $O=[f\in\{1,8\}]$, for $f$ itself and for the singular count, under the same smooth agreement hypothesis. Here $f$ counts rational two-torsion including zero. The [first boundary](campaign60_node.md#which-permutation-groups-can-do-this) has a central pair in a group of order 16. The second has **two punctured lines in a plane over three**. There the common kernel no longer identifies the marks that matter, even with access to every smooth stream.

## Why the interval is empty

We use [the component argument](lvii_pilot/gln/nodes.md) as in LX. Write $b$ for the middle coefficient in degree one, so that the smooth count over the field of size $q$ is $1+q^2+b+qf$. Equality extends to all components and their powers. The difference $D=f_A-f_B$ of branch characters is the opposite difference of the finite parts of the normalized exterior characters, each of dimension at most three. In particular $|D|\le4$, forcing the two branch kernels equal since $f=16$ only at the identity and $f\le8$ otherwise. Both branch images are faithful embeddings of the same group $H$ into $S_6$.

On $H$, $D$ is a difference of representations of degrees at most three. Indeed average the two finite representations' characters over the common kernel on the component group. This takes the kernel-invariant spaces, leaving their difference unchanged. In particular both the mean and squared norm of $D$ are integers.

Use the [LIX list of all 55 nontrivial subgroup classes](../artifacts/campaign59/local.json), with its [generation argument](fiftynine/_local_groups.py). The following exclusion calculation concerns the projected group on one side only. It allows even many assignments which could never be the second projection. By the same-order table, on each conjugacy class we may either retain $f$ or make the change indicated below. Cycle lengths are concatenated.

| Shape on side A | 21111 | 222 or 2211 | 3111 | 33 | 321 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| $D$ if changed | 4 | $-4$ | 3 | $-3$ | 1 | $-1$ |

Every other shape has zero difference. Use only these necessary tests.

* $N$ changes exactly at $|D|>1$. Retain strictly between $1/8$ and $1/4$.
* Keep the two integrality tests and $D(g)=D(g^{-1})$.
* For order six the two shapes give $D(g^2)=3D(g)$. If changed, their cubes give $D(g^3)=4D(g)$. The square of an order-four element can never change.

The [enumeration](sixtyone/renewal_node.py) tests 2,815 subsets of eligible classes. Exactly seven survive. The indices below are lexicographic on permutations starting at zero. The last two columns give a specific obstruction.

| Generators | Order | Changed $N$ | Changed $f$ | Assignments | $x$ | $g$ |
|---|---:|---:|---:|---:|---:|---:|
| 1,152 | 720 | 110 | 350 | 1 | 510 | 130 |
| 3,151 | 360 | 80 | 80 | 1 | 510 | 130 |
| 3,451 | 36 | 8 | 8 | 1 | 4 | 451 |
| 3,25,121 | 18 | 4 | 4 | 4 | 144 or 4 | none |

In the first three rows the element $x$ of order three changes. The indicated $g$ conjugates $x$ to an independent commuting $y$, and $y$ to $x^{-1}$. On the plane they generate, every nontrivial character has orbit four under $g$. Restriction of **any** degree at most three representation must therefore be trivial on that plane. This contradicts $D(x)\ne0$. At order 18 the eight elements of order three and the identity form a plane $P$ with the other coset acting by inversion. In each faithful six-letter embedding, $P$ acts on disjoint triples and has two lines of single three-cycles. A change on four elements exchanges one such line with a double-cycle line. This proves the claimed support restriction. LX already excluded any extra differences at the $1/8$ equality case. Above that value the other three receipts dominate $N$ under smooth equality, giving the same gap for them.

## Actual rational twists

Use
$$
 C_A:\quad y^2=(x^3+A)(x^3+4A),\qquad E_D:\quad v^2=u^3+D^2.
$$
Here $A$ is a nonzero rational. Scaling $x$ by a cube root and $y$ by its cube identifies all the curves over the algebraic closure. Their six simple roots give genus two. The map to $E_{2/A}$ is
$$
 u=-3x/(x^3+A),\qquad
 v=(2/A)(x^3-A/2)y/(x^3+A)^2.
$$
Substitution reduces to $(z+A)^3-27A^2 z/4=(z-A/2)^2(z+4A)$. Its pullback of $du/v$ is $3A\,dx/y$. Invert by $(x,y)\mapsto(1/x,y/(2Ax^3))$ to reach $C_{1/(4A)}$. The same map there gives $E_{8A}$, pulling the differential back to a nonzero multiple of $x\,dx/y$. The maps extend on the smooth proper curves. Independence of the two differentials proves an isogeny
$$
                   J(C_A)\ \sim_{\mathbb Q}\ E_{2/A}\times E_{8A}
$$
by the induced homomorphism on Jacobians.

Take three ordered pairs with parameters
$$
               (A_j,1/A_j),\qquad A_j=3\cdot2^j,\quad j=0,1,2.
$$
Over $\mathbb Q(\zeta_3)$ denote the additive cubic characters of $2,3$ by $x,y$. The nine values are independent and uniform in their common splitting field. Indeed the valuations over two and three show independence modulo cubes, with ramification two at three. Equivalently after adjoining a cube root of two, an element whose cube is three would have to be an eigenvector on one of the three power lines, contradicting those valuations. Over the rationals conjugation negates both characters, giving order 18. Use uniform counts for conjugacy-stable events by Chebotarev.

For the parameter $A$ let $d$ denote its character, so the pair gives $d=\pm(y+jx)$. On the plane, the branch triples rotate by $d$ and $d-x$. Thus
$$
 f=4^{[d=0]+[d=x]}.
$$
The two elliptic factors have twist characters $x-d$ and $d$. Indeed $E_1\to E_D$ scales coordinates by $D^{2/3},D$, and cubic rotation acts on the two eigenlines by opposite nontrivial characters. The latter follows from its action on the differential and its conjugate. For primes split in the quadratic field these lines are preserved. In the middle coefficient of the product, two terms are the elliptic determinants, two use the sum of twist characters and two use their difference. Thus
$$
 b/q=2+L_x+\zeta_3^{x-2d}+\zeta_3^{2d-x}
$$
with $L_x$ common to all six curves. Switching the character convention just interchanges the lines. Off the plane the triples each have a transposition, $f=4$, and both elliptic traces vanish because the lines are exchanged. This also follows at inert rational primes by bijectivity of cubing.

On the plane the portion $b/q+f-L_x$ is 20 at $(0,0)$, 2 at $x=0,\ y\ne0$, and **5 throughout $x\ne0$**. Hence all six smooth readings agree, also after replacing Frobenius by any power. For pair $j$ the differences occur precisely on
$$
 x\ne0,\qquad y+jx\ne0.
$$
Four elements out of eighteen. At a difference $f$ switches between four and one and $b$ changes by $3q$ in magnitude, excluding isogeny up to quadratic twist. Both bits work, at every power prime to three on the separating cells. For three of the six curves one can recover the same family by rational inversion. Distinct presentations are retained for the ordered comparison.

The code checks 33 good primes through 199 on all six models. It directly counts the sextic including both points at infinity and each elliptic equation. It tests equality of the first traces from the two procedures and computes twelve powers from the two elliptic recurrences and the actual branch cycle types. At 7, 13 and 31 the lists of $f$ are respectively $(1,4,4,4,4,1)$, $(4,1,1,4,4,4)$ and six ones. The common smooth excesses over $1+q^2$ are 22, 64 and 16. These finite checks support the formulas. They do not prove the densities.

## Paying after a missing reading

Give the place and common field data for free but hide the ordered pair index $j$. Requiring a **receipt** at each separating place differs from merely deciding whether it would separate. All three global smooth streams agree everywhere in the experiment. A calendar independent of the hidden index needs the union $x\ne0$ on the plane, of density $1/3$, for the receipts. Seeing the entire smooth archive leaves that price unchanged. With the index it costs $2/9$. Even a permanent message allowing the optimal schedule for each individual pair needs three values, because the union of any two supports already costs $1/3$. In the [earlier order-16 example](campaign60_node.md#four-unknown-pairs-over-one-field) the common kernel itself determined the carrier and could be learned from the full smooth history.

At a place in this union the three possible **ordered** $N$ readings are $11,10,01$ in a known order derived from $j+y/x=0,1,-1$. One full inspection there identifies the index for the entire future. If only equality of the bits is disclosed, two inspections in distinct cells are necessary in the worst case and sufficient. Each merely tests one index. A repeated inspection in the first cell can never substitute for the second cell. There is no uniform deadline here for a new prime to present the requisite cell.

Consider three distinct loss contracts.

* With the two-bit receipt lost as a whole independently at fraction $p$, the surviving disagreement density is $(1-p)2/9$ almost surely by [independent thinning](campaign60_node_loss.md#from-the-two-density-vectors-to-the-prices). Selective loss of density at most $e$ leaves at worst $(2/9-e)_+$. With memory, inspecting the first missing union receipt identifies the index even if no earlier receipt is used. Repair all later missing active receipts. The sharp additional densities for complete service are $2p/9$ and $\min(e,2/9)$ respectively, with at most one unnecessary repair.
* Instead demand the local decision, with **one side** missing and no inherited index information. An observed zero forces the omitted bit to one. An observed one has two explanations with different decisions, so buy one inspection of the lost side. A fixed side omitted independently with probability $p$, or a uniform side with that probability, costs exactly $2p/9$ in inspection density. Selective erasure allowed to choose both place and side costs $\min(e,1/3)$ in the worst case. Erase a zero on active cells and either bit elsewhere. This lower test assumes the controller must handle arbitrary erasure positions and cannot infer a type from a known probabilistic selection rule. To restore literal missing data by repurchase even when logically inferred, charge every lost union side instead.
* If the two sides can both be lost independently, exactly one follow-up bit at a double loss is insufficient for the local decision. Either chosen side may return one. If a second inspection is allowed, its necessity depends on the first answer. A comparison delivered as one atomic answer would suffice for the decision but could not name all three future states.

The support, rather than just its density, sets the inspection price. With memory a single ordered inspection replaces the permanent ternary message by the next useful date.

## The earlier $1/16$ question in the geometric descent family

Now allow the smooth counts to differ. Keep the [simultaneously descended Bolza actions](campaign60_node.md#four-unknown-pairs-over-one-field) over number fields containing $\sqrt{-2}$ with common field sign. In this family the next possible **positive old-bit plus base** support after $1/16$ is exactly $1/8$.

Here are details establishing the lower bound. If the total support is below $1/8$, the moving exterior representations agree by [the component test](lvii_pilot/gln/density.md#2-what-one-component-detects). In the [Bolza trace formula](campaign60_node.md#four-unknown-pairs-over-one-field) the only moving term is the common scalar sum $L$ times axis parity. This sum is a character plus its inverse on the connected part. They are nonconstant, since at most three dimensions of the five-dimensional primitive exterior representation are finite. On each component they remain two distinct characters with nonzero coefficients because over this field the two summands are preserved. Thus the parity characters agree.

With common parity, any identity versus three-cycle discrepancy of the projected axis actions already changes the old receiver by the [rotation table](campaign60_node_loss.md#realizing-the-bounds-with-geometric-twists). On the common even subgroup, each projection lands in a cyclic group of order three. If their kernels differ, the probability of just one being identity there is at least $4/9$ by counting the two linear forms. This is too large even after weighting by the even subgroup. Hence the axis kernels agree. After relabeling, the two axis maps coincide, since cyclic groups of order two or three and the full symmetric group on three letters have all their isomorphisms realized by conjugation in that group.

Write $q_0$ for the axis image order. Only over its identity can the old receiver differ. The discrepancy there is precisely one rotation being trivial. Project the kernel onto its two even-flip planes, forgetting the common field sign. If the projections have ranks $i,j$ and the joint image rank $d$, the total rate is
$$
          (2^{-i}+2^{-j}-2^{1-d})/q_0 .
$$
Here $\max(i,j)\le d\le i+j$. When three divides $q_0$, the three-cycle has irreducible action on the plane, so $i,j,d$ are even. For the joint rank, take the first projection and its invariant kernel. The [small table](../artifacts/campaign61/renewal_node.json) leaves only $q_0=6$, $i=j=2,d=4$ below $1/8$ among positive rates. This gives $1/16$.

The [free-sign realization](campaign60_node_loss.md#realizing-the-bounds-with-geometric-twists) and order-16 example give both endpoints. For the second, the dihedral rotations with $r_2=r_1M^{2c}$ from [LX](campaign60_node.md#a-local-lower-bound-even-with-all-extensions) keep the field fixed as required in the construction. The general gap with *smooth discrepancies allowed* outside this Bolza family remains open here.

For a reverse test, take the local one-inspection menu to a fourth hidden proof client. Decide whether losing one name permits the next name to identify the installation or merely test a single possibility. In the other direction, optimize the order of the first **two** paid arithmetic inspections under an observation cost for publicly locating a required cell. The uniform density alone does not price this waiting time.
