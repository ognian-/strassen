# Paying for a component, a local reading or a closed diagram

[Study](campaign61_collapse.md) · [Weighted producer](campaign61_collapse_weights.md) · [Exact comparison](sixtyone/collapse.py) · [Records](../artifacts/campaign61/collapse.json)

## The full pencil and the order of the decision

Take $d=2m$, $Y=\{\sum_{2}^7 x_i^d=0\}\subset\mathbf P^5$ and $V=H^4_{\rm prim}(Y,\mathbb Q)$. For every $\lambda^d=-1$ let $C_\lambda$ be pullback from $Y$ to the projective-line bundle resolving the cone $x_1=\lambda x_0$, followed by pushforward to $X$. Its primitive input maps into primitive cohomology. Indeed pushing the hyperplane cube down the bundle gives $h_Y^2$. Distinct cones meet transversely along $Y$ away from their vertices, so off-diagonal pairings equal the form $Q_Y$ on $V$. Their sum is invariant under the group scaling $x_1$ alone. The finite quotient is $\mathbf P^6$ with no primitive cohomology. Hence $\sum C_\lambda=0$ on $V$. The self-pairings follow by subtraction. This proves the proposed Gram formula
$$
 (J-dI)\otimes Q_Y
$$
including its sign and its entire kernel, the common diagonal. Here $J$ is the all-ones matrix. Nondegeneracy of $Q_Y$ is essential. The calculation first bounds the map's kernel from above, and the geometric sum proves equality.

Each cone contributes exactly the image described, plus the ambient direction. Remove its vertex and use the line-bundle Thom isomorphism in Borel–Moore homology. Successively attaching cones along $Y$ introduces no new degree-six homology generators since $H_5(Y)=0$. Smooth pencil members add only an ambient direction by Lefschetz. At the actual central union the $m$ cones therefore give primitive rank $m(\chi(Y)-5)$, including **366** at $m=2$. This is a homological support count, not the number of rational Hodge classes.

For $\alpha$ primitive define $r_\lambda\in V$ by $\langle r_\lambda,v\rangle_Y=\langle\alpha,C_\lambda(v)\rangle_X$. First verify
$$
 \alpha=-d^{-1}\sum C_\lambda(r_\lambda).
$$
Indeed, the right side is the projection onto the image. A nonzero residual invalidates every purchase in this pencil. For an explicit failure, take a degree-one Fermat three-plane $P$ pairing $0$ with $2$ and $1$ with $3$, and pair the remaining four arbitrarily. Rotate coordinates 0 and 1 together by a primitive $d$th root to get $P'$. All cone readings agree because the rotation fixes $Y$ and the bundle projections. But $(P-P')^2=2((1-(1-d)^4)/d-(2-d))\ne0$ for $d\ge4$. For this and the plane calculations below the clean intersection of two middle planes meeting in $\mathbf P^k$ has excess Chern class $(1+h)^{k+1}/(1+dh)$, obtained from the tangent bundles of the hypersurface, both planes and their common plane. The coefficient of $h^k$ is $(1-(1-d)^{k+1})/d$.

After projection succeeds, a set of omitted components is legal exactly when their whole $r_\lambda$ values coincide. Indeed all representations differ by a common vector. Thus the price is $d$ minus the largest multiplicity of an equal reading. For the ruling difference use the fourfold ruling difference $u$ on $Y$. Factoring the first branch polynomial shows
$$
 \gamma=\sum_{\lambda^m=i} C_\lambda(u).
$$
The two readings are $-m u,+m u$. Pairings with planes give a second certificate. Choose a residual plane in the all-positive branch on $Y$ and let $P_\lambda$ be the plane over it. The $m^4$ all-positive three-planes are transitively permuted by the deck group and sum to $A$, so each pairs with $\gamma$ by $-m^3$. Switching the first branch reverses this sign. Two omitted planes restrict identically on every purchased cone because each intersects it in the residual plane. They restrict identically on the union by Mayer–Vietoris and $H^5(Y)=0$. Thus no cross-sign pair can both be omitted. This gives exactly $K_{m,m}$ and two minimum covers. At the central union only one of those covers is present.

### A marked counterexample to the scalar policy

For $m\ge2$ choose a degree-one plane $P_Y$ in the positive branch on $Y$. Rotate one of its coordinates by a primitive $d$th root to get $P_Y'$. The rotation negates $u$, hence
$$
 v=[P_Y]+[P_Y']-(2/d) h_Y^2
$$
is primitive and perpendicular to $u$. Its square $2(d^2-4d+5)-4/d$ is positive by the preceding excess calculation. Both directions therefore come from rational algebraic cycles.

Order the positive roots first and index the $d$ positions from 1. Begin with the coefficients $\mathbf1_{\lambda^m=i}u$. Add $k v$ to coefficient $k$ on the positive half only, on the negative half only, or on both. All four inputs pass projection and give exactly the same marked scalar $u$-readings. Their costs are respectively $m$ for the original, $m$ for either one-sided change and $2m-1$ for the two-sided change. The two one-sided changes have **opposite unique minimum covers**. For this pair one bit before installation is necessary and sufficient at cost $m$. If the bit arrives after installation but before choosing the common subtraction, the best guaranteed purchase is $2m-1$, because no pair may be omitted in both histories. These conclusions hold even though the same scalar reading may be repeated without limit. This returns the distinction between an early site and a later policy to [the earlier timing comparison](campaign60_seatcode.md). The ledger tests actual ordered vector combinations and all subsets through $m=6$.

## Paying for integral producers on the moving divisor

At $m=2$ the [weighted coordinates](campaign61_collapse_weights.md) can be taken as actual quadrics. Send a matched pair to
$$
 (x_i^2+x_k^2,\ i\sqrt2 x_i x_k)
$$
and leave the unmatched squares. The Fermat sum is unchanged. The new normal on branch $j$ has a zero in every second paired slot and is null. A pulled-back ruling plane through the new tangency supplies a supported integral class. A node maps to the tangency exactly when its omitted set $J$ contains one member of each pair. The map is étale there, by the pair Jacobian $2i\sqrt2(x_i^2-x_k^2)$ and the nonzero unmatched coordinates. At any other node its image is away from the tangency. There the target plane class restricts trivially in positive degree on a small smooth chart, so the local relation component is zero.

Give each active square root a sign $\eta_i$ relative to fixed choices. The two signs of $x_1$ are distinct nodes. Orient the local generator using the same volume form in the affine chart, with the factor $\prod_{i\ne0,\ i\notin J} x_i$ to cancel active-root signs. For $j\ge1$ this monomial has degree at most six and can be homogenized in the pole-three test. A permutation of coordinates contributes the determinant sign. The orientation phase at each point is normalized continuously using that nonzero leading local period, with the same scale on each permutation orbit. For $j=0$ take the common downstairs orientation. Up to choosing the sign of each producer once, its relation column is
$$
 W_{(J,\eta),P}=
 \prod_{(i,k)\in P,\ i<k}
 (\mathbf1_{i\in J}-\mathbf1_{k\in J})
 \prod_{\ell\in T\setminus J}\eta_\ell ,
$$
where $T$ consists of the paired labels. Indeed swapping the two sites of a pair fixes the target and reverses the chosen local sign. Flipping the active paired root reflects one target coordinate, exchanging the rulings. The two plane lifts have opposite local reading since their sum is ambient. Flipping an unmatched root fixes the target map.

The noncrossing columns over all $T$ are rationally independent and span by the rank theorem. For different $T$ they are orthogonal by the root signs. For equal $T$ their Gram block is $2^{7-j}$ times the dot products of the signed transversal columns on $j$-subsets of $T$. To bound denominators integrally fix $J$ and take successive differences at the $j$ signs in $T\setminus J$. This isolates exactly that $T$ with multiplier $2^j$. The transversal matrix has a unit minor by the left-endpoint proof. Thus the nonzero Smith entries divide $2^j$. These signs can all be dropped on the last branch once $T$ is known to be the entire set, because then each fixed $J$ has just one possible character.

| Branch | Local rows | Independent matched planes | Nonzero Smith entries of $W$ | Index |
|---:|---:|---:|---|---:|
| 0 | 128 | 1 | $1$ | 1 |
| 1 | 384 | 15 | $1^{[5]},2^{[10]}$ | $2^{10}$ |
| 2 | 480 | 30 | $1^{[9]},2^{[16]},4^{[5]}$ | $2^{26}$ |
| 3 | 320 | 5 | $1^{[5]}$ | 1 |

The [elimination](sixtyone/collapse_ranks.py) uses odd pivots modulo 256 and divides the even residual by two after each exhausted layer. The proved denominator bound allows this precision. These indices are relative to the **full integral relation lattice**. It is saturated since the smooth $H_5$ is free. Adjoining the same smooth ambient generator to both lists gives exactly the same indices for the supported image, by injectivity proved from the rational rank equality and the integral exact sequence. This comparison does not claim that every saturation vector has been realized by an integral algebraic cycle.

The first factor has an elementary witness. Add the three columns of a triangle of paired labels at $j=1$. At an omitted vertex exactly two terms survive, so division by two is integral. Modulo two the columns are the vertex-edge incidence of the complete six-graph with repeated rows. Its cycle space has dimension ten. At $j=2$ the presence of a factor four shows the limitation of a binary veto alone.
## A full price curve on the 320 nodes

Take the last nonzero branch, $j=3$. The five noncrossing diagrams give integral coordinates on all relations. A **local** reading is one signed node coefficient. Forget its 16 sign lifts after correcting the sign, and identify an omitted triple with its complement after another sign. This gives ten projective rows, each physically present 32 times. A **closed** reading pairs the relation against one of the five whole diagrams instead. These detectors have radically different arithmetic.

Let $B$ be the full twenty-by-five signed transversal matrix. A column pair glues into alternating cycles. For each of the $\ell$ cycles one may choose either alternation. Every choice has the same product sign since changing an entire cycle changes an even number of factors. Thus $B^\top B$ has entries of magnitude $2^\ell$. In fact for noncrossing diagrams the sign is $(-1)^{3-\ell}$ up to a change of diagram signs. One can orient each pair from its odd to its even endpoint. Then every transversal product sign is the parity of the number of chosen evens, independent of the diagram, and all Gram entries become positive. Returning to the original smaller-first convention restores the diagram-dependent signs. With the five columns in ledger order, the closed response, after removing the 16 identical lifts, is
$$
 \begin{pmatrix}
 8&-4&-4&2&-4\\
 -4&8&2&-4&2\\
 -4&2&8&-4&2\\
 2&-4&-4&8&-4\\
 -4&2&2&-4&8
 \end{pmatrix}.
$$
Its determinant is $5184$ and Smith entries are $2,6,6,6,12$ by gcds of minors. Thus even a receiver already gifted the division by 16 needs multiplier 12 to synthesize every integral coordinate from these five pairings by integer maps. The marked node readings need multiplier one. This is a closure Gram at loop magnitude two. The centered derivative at one in the older Temperley–Lieb experiment is a different measurement.

The predicted distinction between binary and integral tests **fails for the local panels**. Among all 252 five-row minors of the ten representatives 90 vanish and 162 have absolute value one. Of all 1024 subsets, 533 suffice and 491 fail. Hence rational, binary and integral recovery coincide for every subset. That coincidence cannot be transferred back to the full [earlier Catalan installations](campaign59_middle.md) without a new unit-minor check.

Suppose an unknown vector in this lattice is to be recovered **after** at most $e$ announced erasures. Install distinct actual nodes in advance. Put $D=e+1=4q+r$, $0\le r<4$. The sharp minimum is
$$
 \begin{cases}
 5,&D=1,\\
 10q+b_r,&2\le D\le128,\quad (b_0,b_1,b_2,b_3)=(0,4,6,9),\\
 \text{infeasible},&D>128 .
 \end{cases}
$$
This is also the separation price for $e'$ arbitrary corruptions and $e''$ erasures when $D=2e'+e''+1$, by the usual minimum-distance criterion applied to differences of possible inputs. Recovery from a surviving correct subset is integral. Selecting that subset under unannounced errors is a separate nonlinear decoding step.

Here is a short converse and construction. The complements of the maximal failed masks are fifteen four-sets and fifteen six-sets. Each must carry at least $D$ installed sites counting repetitions. The four-sets form a $2$-$(10,4,2)$ design by direct enumeration. Each label occurs six times. Write the multiplicities $c_i=q+x_i$, $h=\sum x_i$. Summing all four-set inequalities and then those incident at $i$ gives
$$
 6h\ge15r,\qquad 4x_i+2h\ge6r .
$$
For $r=1,h=3$ this forces nonnegative $x_i$, but no three labels hit all four-sets. For $r=2,h=5$ or $r=3,h=8$ it forces every $x_i\ge1$, impossible. The other lower bounds follow by averaging and rank. For $r=1,q\ge1$ add one extra on labels $0,1,5,7$ in the ledger's lexicographic order of triples containing label zero. For $r=2$ add $0,1,2,4,5,7$, and for $r=3$ add every label except the last. For $D=1$ the last five suffice. All thirty conditions pass directly, including the longer six-sets. The physical supply is 32 per label and the largest possible four-set sum is 128.

As an independent check the panel enumerates allocations with repetitions through two losses. At costs $5,6,9$ the numbers of optimal **multiplicity vectors** are $162,15,10$ respectively. If the unavailable vertices are instead announced before any installation, five always suffice through 127 losses since the remaining set contains a unit minor. For an adversary with 128, erasing four whole labels can destroy all bases. This gives a return test for [the timing distinction](campaign60_upgrade.md) on an actual geometric lattice. The assumed local instrument reads a marked link coefficient. The argument does not price laboratory access to such a link.
