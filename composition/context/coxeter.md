# When a Coxeter chamber changes the price of a rotation

31 December 2026 · Geometry of Context · Follow-up assessment during the pause

[Local Langlands methods](liu-local.md) · [Square and correlation](harmonics/square.md) · [Rotations](harmonics/rotations.md) · [Recursive scheme](harmonics/recursive.md) · [Priority pentagon](../campaign59_priority.md)

**Recommendation.** Carry the action on the actual product labels, the metric and the dates at which new outputs can be requested along with the Coxeter data. The same six chambers give two different experiments below. In one, a collapsed chamber hides a saving. In the other, the seven products are carried into one another exactly, yet the metric determines the size of the installation.

These finite deductions use the project's product formulas. [Liu, §7.2, especially Proposition 7.2.11](https://srliu.com/math_papers/categorical_local_langlands.pdf#page=115), motivates comparing routes by common subdivisions and testing the transport on changes of chamber. The mathematical objects in that proof are different. None of the following depends on the categorical local Langlands conjecture. No priority claim is intended.

## 1. The skipped chamber has a price

[Work 1122](file:///home/ogi-agent/poly_complex/poly_complex/work-1122.md) retains reduced expressions and braid moves. [Work 1132](file:///home/ogi-agent/poly_complex/poly_complex/work-1132.md) and its [exact example](file:///home/ogi-agent/poly_complex/poly_complex/evidence/type-A-Cambrian-descent-pilot-v1.json#L188) select the 312-avoiding representatives of one type-A Cambrian orientation. [Theory 70](file:///home/ogi-agent/poly_complex/poly_complex/theory-70.md) treats the skipped ranks. [Theory 71, §9](file:///home/ogi-agent/poly_complex/poly_complex/theory-71.md) records which inversions were crossed. For background see [Reading on Cambrian lattices](https://arxiv.org/abs/math/0402086).

Use the simple reflections on the $A_2$ root lattice and the quarter-turn
\[
 S=\begin{pmatrix}-1&1\\0&1\end{pmatrix},\qquad
 T=\begin{pmatrix}1&0\\1&-1\end{pmatrix},\qquad
 J=\begin{pmatrix}0&-1\\1&0\end{pmatrix}.
\]
The two reflections satisfy $S^2=T^2=I$, $STS=TST$ and preserve the Cartan form $G_*=\left(\begin{smallmatrix}2&-1\\-1&2\end{smallmatrix}\right)$. With right multiplication on permutations, the two routes from the identity to the longest word are

| Route | Full gallery | Visible orders in Work 1132 |
|---|---|---|
| $STS$ | $123,213,231,321$ | $123,213,231,321$ |
| $TST$ | $123,132,312,321$ | $123,132,321$ |

At each chamber $V$ install the [seven products](../../hub_composition.py#L19-L27) on $AV^{-1},VBW^{-1}$ for fixed $W$. Their ordinary output is $ABW^{-1}$, from which $AB$ is free by linear readout. Ask for the **additional scalar products** required for $AB^T$ on the original inputs. The [exact criterion](harmonics/square.md#2-one-ordinary-request-hides-two-different-prices) is three if $W^{-1}V$ is proportional to $J$ and four otherwise.

For $W=I$ every price is four. Now set $W=\left(\begin{smallmatrix}1&1\\0&1\end{smallmatrix}\right)$. Since $TS=-WJ$ and no two elements here are proportional, **312 is the unique price-three chamber**. Its first retained product contains the right factor $B_{12}-B_{21}$ up to sign. Removing it changes the attainable minimum along the second route. The two installations agree on the entire pentagon of visible prices. One hidden binary choice suffices to tell them apart and becomes observable at the missing checkpoint.

The historical descent collision also acquires a decision. $132=T$ and $231=ST$ have the same right descent, ordinary decoded output and current price. Appending $S$ increases length in both cases and gives $312$ and $321$, with prices three and four. The shortest distinguishing continuation therefore has length one.

This comparison prices a possible installation at a checkpoint. Retaining products across a change of installation, or charging to move between checkpoints, requires a separate schedule.

### A parity law for all dihedral types

For $I_2(m)$, $m\ge3$, take the faithful real plane reflection representation and the orientation of (71.13). The full weak order has two length-$m$ routes from $1$ to $w_0$. The sortable representatives keep the whole $s$ route and compress the other route after $t$. This conceals $m-2$ intermediate states. The Cambrian polygon has $m+2$ vertices, distinct from the original polygon on which the group acts.

For any desired chamber $V_*$, choose $W=V_*J^{-1}$. The discounts are precisely the chambers projectively equal to $V_*$. The only possible real scalar symmetries are $I,-I$, since the group is finite.

* **Odd $m$.** The group lacks $-I$. Any one of the $m-2$ hidden dates can be the sole discount. A generic $W$ gives no discount. These $m-1$ possibilities agree on all visible prices. With those readings free, reporting the complete hidden price profile requires exactly $\lceil\log_2(m-1)\rceil$ fixed bits in the worst case.
* **Even $m$.** Here $w_0=-I$. Each hidden vertex has an antipode on the visible long route, at length $m-k$ for a hidden vertex of length $k$. Their prices agree for every $W$. Thus the complete visible price profile recovers all hidden prices for free. Their dates on the original routes can still differ. For $B_2$ take $S=\mathrm{diag}(-1,1)$, $T$ the coordinate swap and $W=T$. The $STST$ route costs $(4,3,4,4,4)$ and $TSTS$ costs $(4,4,4,3,4)$.

The result is for a receiver with access to the whole visible profile and knowledge of the representation. A question due before the opposite reading arrives has different costs. This gives a timing experiment for the [priority pentagon](../campaign59_priority.md). Its internal winner measurements have their own legality rules.

## 2. Which symmetries really preserve the seven slots?

Use $p_1,\ldots,p_7$ in repository order. Orient the singleton and three pairs as
\[
 -p_1,\quad (p_2,-p_4),\quad(-p_3,p_5),\quad(-p_6,-p_7).
\]
These are the [three parallel pairs in the outer quotient](driver/recursive.md#2-the-known-28-product-completion). Let $d_i$ be first minus second within each oriented pair. For $C=AB$ and $t=\mathrm{tr}(C)$,
\[
 d_1=C_{21},\quad d_2=-C_{12},\quad d_3=C_{11}-C_{22}-d_1-d_2.
\]
Twice the oriented singleton plus the six signed entries is $-t$. The 48 ways of permuting the pairs and independently swapping their ends form the signed permutation group $W(B_3)$, fixing $t$ and acting on the three $d_i$. Compare the [historical type B census](file:///home/ogi-agent/poly_complex/poly_complex/theory134-typeB-Coxeter-census.md).

To preserve the ordinary matrix determinant one must preserve
\[
 4\det C=t^2+(d_1+d_2-d_3)^2-2(d_1^2+d_2^2+d_3^2).
\]
Exactly twelve of the 48 do so. They preserve the line through $(1,1,-1)$, with two sign choices per permutation. All twelve have actual realizations on the inputs if reversing the roles of the inputs is allowed. Simultaneous conjugation by $S,T$ and the map $(A,B)\mapsto(\mathrm{adj}(B),\mathrm{adj}(A))$ give the following signed lists by substitution. A negative index negates the corresponding original product.

| Action | Images of slots 1 through 7 |
|---|---|
| $S$ | $1,-4,6,-2,-7,3,-5$ |
| $T$ | $1,-6,-5,7,-3,-2,4$ |
| Reversed adjugates | $1,-4,-5,-2,-3,7,6$ |

The first two induce the six permutations of the three pairs and generate $S_3$. The third reverses all three pairs, commutes with them and gives the other six. This classifies determinant preservation **within the indicated 48 relabelings**. The full multiplication tensor can have other automorphisms.

There is also a lattice test. The four independent rows $t,d_1,d_2,d_3$ generate an index-two sublattice of the four ordinary output rows. Recovering a diagonal entry requires $(t\pm(d_1+d_2+d_3))/2$. Over the integers the trace and differences have a parity constraint, although the original seven products have integral ordinary readout.

## 3. The same group changes the price of angular service

Now keep the original seven products fixed. The receiver requests $AB$ and all $A H J_G H^{-1}B$, $H\in\langle S,T\rangle$. Here $G$ is any fixed positive definite real symmetric form and $J_G=\sqrt{\det G}\,G^{-1}J$ is its oriented quarter-turn. The products must be installed before the frame is specified. The receiver may choose a new linear readout afterwards. No reflected matrix is itself requested.

| Metric in these root coordinates | Independent turn directions | Total products retaining the seven |
|---|---:|---:|
| $G$ proportional to $G_*$ | 1 | **11** |
| Every other positive metric, including $I$ | 3 | **16** |

**Why the jump is exact.** In a $G_*$-orthonormal basis the group acts by Euclidean reflections and a $120^\circ$ rotation. On traceless endomorphisms the skew line carries the determinant character, while the two-dimensional symmetric traceless space rotates by twice the angle. Averaging the three rotations projects onto the skew line. Every real complex structure has nonzero skew component because a real symmetric matrix cannot square to $-I$. The symmetric component vanishes exactly for the $G_*$ quarter-turn up to sign, equivalently $G\propto G_*$. Any nonzero symmetric component spans its plane under the rotations. This proves the two orbit dimensions.

In the second case the turns and identity span all two-by-two insertions. Their outputs recover all sixteen input monomials. Extend the seven independent products to a basis using nine coordinate products. In the first case a change of middle coordinates reduces the single turn to [the rotation completion theorem](harmonics/rotations.md#3-exact-completion-theorem), giving four extra products. Four are necessary directly. In the original seven slots the $A_{12}$ coefficient involves only row two of $B$ and the $A_{21}$ coefficient only row one. For a real $K$ with $K^2=-I$, both off-diagonal entries are nonzero. Inspecting the opposite rows forces every coefficient of a combination of the four $AKB$ entries lying in the old span to vanish.

**Reverse inference.** Under this contract the product count tests whether the metric is the invariant one up to scale. This is an exact algebraic distinction. Stability at a fixed error tolerance near the Cartan ray remains open.

### A completion by the Coxeter element itself

Put $R=ST$ and $D=\sqrt3 J_{G_*}=\left(\begin{smallmatrix}1&-2\\2&-1\end{smallmatrix}\right)$. Then
\[
 R^3=I,\qquad I+R+R^2=0,\qquad D=I+2R=-I-2R^2.
\]
Form the seven variants $p'_i=p_i(AR,RB)$. Direct substitution gives
\[
 p'_4=-p_2,\qquad p'_5=-p_3,\qquad p'_6=p_7.
\]
So only **1, 2, 3, 7** need to be purchased. Applying the ordinary decoder to this reconstructed list gives $AR^2B$. The required formula is
\[
                      ADB=-AB-2AR^2B.
\]
The four-direction lower bound above proves that every one of those new slots is necessary within this family of variants. With $TS=R^{-1}$ instead the reused entries are $p'_2=-p_4,\ p'_3=-p_5,\ p'_7=p_6$, and the necessary new slots are **1, 4, 5, 6**. The two orientations give the same output capability using different products.

As a control, the [Euclidean completion](../campaign58_exterior.md) uses $I-J$ on both inputs at slots 1, 2, 3, 6. With that index list the $R$ construction spans only ten directions including the original seven, because its sixth variant is already present. With $R^{-1}$ it spans nine. I checked the ranks over the rationals for every four-element subset of variants for each of $I-J,R,R^{-1}$. The successful lists for $I-J$ are 1236 and 1237. The two Coxeter lists above are unique for their respective orientations.

The coefficient comparison is separate. The new formula is integral for the primitive integral target $D$ with the displayed unimodular input changes. The unit quarter-turn still requires division by $\sqrt3$. For the fixed [Euclidean installation](../lix_pilot/tetrahedral.md#4-a-changed-price-on-the-actual-49-product-installation) the primitive target $J$ requires multiplier two. Both the demanded matrix and the input changes have changed, so this is not a cheaper implementation of that Euclidean request.

### Return to the 49-product square

Keep the seven-by-seven recursive scheme. In the new request insert $I_2\otimes H J_G H^{-1}$ for every $H$ before one common store is read. The left input form of a new product is called separated when its coefficients factor between the outer and inner indices. Define separation on the right in the same way.

| Required total with 49 retained | Cartan ray | Other positive metrics |
|---|---:|---:|
| All new left forms separated, or all new right forms separated | **77** | **112** |
| Arbitrary new forms, bounds only | **71–77** | **91–112** |

Here is how the [earlier recursive argument](harmonics/recursive.md) transfers. Write $M$ for the inner seven-dimensional span and $W$ for the four ordinary outer outputs. After quotienting by $M$ on the inner pair, the required directions form $W\otimes\mathbb R^k$, with $k=4$ on the Cartan ray and $k=16-7=9$ otherwise. The two counts follow from the preceding proof. The old span is the tensor product of the two seven-dimensional spaces, so the exact number of new independent directions modulo the old products is $4k$.

With one side separated, projection to these $k$ directions gives an ordinary $\langle2,2,2k\rangle$ multiplication as in the [one-sided proof](harmonics/recursive.md#a-stronger-restriction-that-survives-arbitrary-mixing-of-outer-addresses). The [two-row bound](harmonics/rotations.md#5-sharp-rectangular-consequences) costs $7k$. Buying $k$ inner products at each of seven outer slots attains that count.

In particular, on the Cartan ray the 77-product construction consists of the original 49 and the four specified $R$ variants at each outer address. The outer decoder has integer coefficients, so the integral formula for the $D$ insertion survives recursion without another scale.

For the unrestricted lower bound set each left block to $X_{ij} E_{12}$ and allow just the first row in each right block. Every old product vanishes. The surviving outputs span the eight entries of an ordinary $\langle2,2,4\rangle$ multiplication, since one requested turn has nonzero lower-left entry. Every other insertion on the restriction supplies only scalar multiples of the same entries or zeros. Choose $4k-8$ independent new directions vanishing on that restriction and eliminate their pivot slots from the eight surviving readouts. At least fourteen products remain by the same two-row bound. Thus the total is at least $49+(4k-8)+14$. The disjoint ranges certify a genuine change even without the separation hypothesis. The bounds leave the two unrestricted optima open.

## 4. Which wall readings survive a polytope fold?

[Theory 173](file:///home/ogi-agent/poly_complex/poly_complex/theory173-root-parallel-edge-law.md) relates surviving chamber edges to root directions. [Theory 174](file:///home/ogi-agent/poly_complex/poly_complex/theory174-Cambrian-predictor-boundary.md) records failures of coefficient prediction from root kind alone. The following finite test applies to the [conflict nestohedron](driver/hierarchies.md) even when it is outside the Cambrian family.

Use a hereditary feasibility family on individually feasible labels with at least one minimal conflict. Construct the building set from the singletons and the minimal conflicts by closing under overlapping unions. Read a priority order by taking the last label in each building member. We want an observation that is constant on the resulting vertex and determines the greedy acceptance decision. Suppose the observation is a sum in an abelian group of functions of the relative order on subsets of size at most $d$. Allow arbitrary many functions, an arbitrary output group, and an unrestricted final decoder. Then the least such $d$ is
\[
 \max\{|C|:C\text{ is a minimal conflict}\}.
\]

The upper bound uses a separate coordinate for the last label of each minimal conflict. Process each conflict at that last label. Reject it if all the others have been accepted. The recorded precedences admit a topological ordering and this recursion is independent of the order among unrelated labels.

For the lower bound put a largest conflict $C$ first, keeping the suffix fixed. There is no nonsingleton building member strictly inside $C$, and every member meeting the suffix has a fixed winner. The vertex therefore depends only on the last member of $C$, exactly the one rejected within $C$. Pick $i,j\in C$ and write $R=C\setminus\{i,j\}$. For each $D\subseteq R$ consider the initial order $D,i,j,R\setminus D$ with fixed internal order in both lists. Subtract the observation after swapping $i,j$. This difference is zero except at $D=R$, where it must be nonzero. Its full alternating sum over $D$ is nonzero. A summand missing either $i$ or $j$ has zero difference. A summand missing any element of $R$ cancels in that sum by toggling the missing element. Some summand must see the whole conflict.

On the [actual nine-site rotation installation](driver/pappus.md#the-two-nestohedra-and-the-remaining-bit) this prices the two descriptions of the same 75 designs. Helpers have circuits of size six and seven, giving **seven**. Omissions have circuits of size three and four, giving **four**. These are arities of additive order observations required to descend to the vertex. If an observer can collect raw pairwise comparisons without requiring that they descend first, it can recover the full order and then compute the decision.

## 5. What to test next

* **Price a walk, including reuse.** On the historical short and long routes, fix when transpose may be requested, whether a previous slot is still held and whether changing the inputs costs an operation. Test the odd/even prediction with $I_2(5)$ and $I_2(6)$ held out from the two small examples. Compare prices that are knowable by the deadline with those recoverable afterwards.
* **Perturb the invariant metric.** The exact cost jumps for arbitrarily small nonzero transverse perturbations. Freeze a norm, a bound on decoder coefficients and a tolerance before testing when that jump becomes observable. Return the first stable separation to the [gain-sensitive price experiment](../campaign59_gain.md).
* **Test gallery contraction on real executions.** In the [nine 506 components](../campaign59_swaps.md) legal scripts are linear extensions of a partial order. Every shortest adjacent-swap path between two extensions is legal, since it swaps only pairs reversed between the two orders, necessarily incomparable. This applies separately to each of the five optimal partial orders. The no-interposition rule prevents crossing between their five cuts while staying optimal. Compare the costs of a commuting square or braid hexagon at each intermediate stop, keeping the full signed state. A Coxeter word relation alone does not certify price preservation.

## Reproducing the two Cartan completions

The rank calculations for the six frames and the two sample metrics were checked directly on all sixteen input monomials of the repository scheme. I also checked both integral Cartan constructions on all 256 recursive input monomials and all sixteen output entries. The general cost bounds are deductions. No campaign search was resumed.

Run this check from the repository root. Here $X,Y$ are outer matrix units and $A,B$ are inner matrix units. The tensor products give all matrix units of size four.

```python
from itertools import product
from composition.fiftyeight.exterior import installed

def mm(A, B):
    a,b,c,d=A
    e,f,g,h=B
    return (a*e+b*g, a*f+b*h, c*e+d*g, c*f+d*h)

def lin(coeff, A):
    return sum(k*A[2*i+j-3] for (i,j),k in coeff.items())

def slots(A, B):
    return [lin(x,A)*lin(y,B) for x,y,_ in scheme]

def decode(p):
    return tuple(sum(u*z.get(ij,0) for u,(_,_,z) in zip(p,scheme))
                 for ij in product((1,2),repeat=2))

scheme = installed()
I, R, D = (1,0,0,1), (0,-1,1,-1), (1,-2,2,-1)
E = [tuple(int(i==j) for i in range(4)) for j in range(4)]
for A,B in product(E,repeat=2):
    p = slots(A,B)
    assert decode(p)==mm(A,B)
    for H, links in [(R, {4:-2,5:-3,6:7}), (mm(R,R), {2:-4,3:-5,7:6})]:
        q = slots(mm(A,H),mm(H,B))
        for i,j in links.items():
            assert q[i-1]==(1 if j>0 else -1)*p[abs(j)-1]
        sign = -1 if H==R else 1
        val = tuple(sign*(x+2*y) for x,y in zip(decode(p),decode(q)))
        assert val == mm(mm(A,D),B)
        for X,Y in product(E,repeat=2):
            for outer,inner in product(range(4),repeat=2):
                decoded = decode([n*val[inner] for n in slots(X,Y)])[outer]
                assert decoded == mm(X,Y)[outer]*mm(mm(A,D),B)[inner]
```
