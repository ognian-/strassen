# Two Jacobians can agree at every completion on their two-torsion

[Langlands comparison](langlands.md) · [Exterior-square input](jacobian.md) · [Segre signs](segre.md) · [Integral cycles](polar_graph.md) · [Program](modtwo.py) · [Group census](../../../artifacts/campaign57_pilot/gln_modtwo.json)

A concrete case over $\mathbb Q$ is given by the smooth projective curves
\[
  y^2=(z^2-5)(z^2-29)(z^2-145),\qquad
  y^2=(z^2-1)(z^4-68z^2+576).
\]
**At every completion their Jacobian two-torsions are isomorphic as symplectic Galois modules. Globally their spaces of rational two-torsion have dimensions two and one.** Even after the local tests at the bad places one cannot choose a common global comparison. In this example the two semisimplifications are both trivial of dimension four. We identify the precise mechanism, its scope and the relation to our primitive triple lattice.

This concerns reduction of a lattice modulo two. It does not contradict a statement about semisimple characteristic-zero representations, nor does it test automorphy by comparing reductions. The two integer Frobenius traces at the common good prime 17 are $4,-8$ by summing the quadratic characters including infinity.

## 1. Which four-dimensional representation is the companion?

Let $B$ be the six geometric branch labels of a genus-two double cover in characteristic different from two. Put $E(B)=\ker(\mathbb F_2^B\xrightarrow{\sum}\mathbb F_2)$, with the dot product. The symplectic space
\[
                    V=E(B)/\langle\mathbf1\rangle
\]
is the two-torsion of its Jacobian. A pair of labels represents the difference of the corresponding Weierstrass points. See [Boxer, Calegari, Gee and Pilloni, §8.1, in particular (8.1.1)](https://www.math.uchicago.edu/~fcale/papers/Modular.pdf#page=180). Thus the fifteen matchings are the maximal isotropic planes. In fact their three pairs are the three nonzero vectors of such a plane, and orthogonality of distinct pairs means disjointness.

Use the [six pentads](segre.md#1-matchings-and-pentads) $I$ of $B$. Each isotropic plane $L$ is the unique common matching of two pentads $P,Q$. Let
\[
 W=\ker(\wedge^2 V\xrightarrow{\rm contraction}\mathbb F_2),
 \qquad V^\circ=W/\langle\omega\rangle,
\]
where $\omega=e_1\wedge f_1+e_2\wedge f_2$ in a symplectic basis. There are natural isometries
\[
     E(I)\simeq W,\qquad E(I)/\langle\mathbf1\rangle\simeq V^\circ.      \tag{1}
\]
On the first space take the quadratic refinement $\operatorname{wt}(x)/2\bmod 2$ and on the second take the Pfaffian on bivectors. On the quotients use the induced alternating forms, since the quadratic values of the radical generators are one.

**Proof.** Write $p_L=u\wedge v$ for any basis of $L$, well-defined over $\mathbb F_2$. Assign
\[
                         e_P+e_Q\longmapsto p_L+\omega .
\]
The wedge pairing of two $p_L$'s equals one exactly for complementary planes. In pentad coordinates this is adjacency of pairs sharing exactly one end. Thus the pairing table of the fifteen images agrees with the pair dot products, of rank four. The $p_L$'s are precisely the nonzero decomposables of $W$. Their pairing against $\omega$ vanishes and $\mathrm{Pf}(\omega)=1$. They span $W$, for instance the four products choosing one basis vector from each hyperbolic plane and $(e_1+e_2)\wedge(f_1+f_2)$ span it. The sum of the three $p_L$'s for a triangle on the pentads therefore lies in the radical $\langle\omega\rangle$. Its Pfaffian is one from the three cross terms. Hence the assigned images sum to zero. Triangles generate all relations on pairs, proving linearity.

For three disjoint pairs covering $I$, the three $p_L$'s sum to zero. They are in the radical by the same pairing test and the Pfaffian is now zero. Hence the all-ones vector goes to $\omega$. This and the rank-four pairing give the isomorphism. The assigned generators have Pfaffian one, enough for the quadratic identity by polarization. All operations commute with the action on the original labels.

**Which integral lift?** On a principally polarized rank-four Tate lattice the contraction is onto the rank-one target, so the integral kernel reduces to $W$. Over $\mathbb Z_2$ the contraction of the inverse form is twice a generator up to sign. This explains why its line lands inside the kernel only on reduction. At two we also lose the distinction between the twists of the rank-one target.

## 2. A direct identification with the earlier triple calculation

Let $K(B)$ be the saturated integral kernel of pair totals on the twenty triples of $B$. In the [matching calculation](segre.md) the map $D=H/2$ on the integral sum-zero lattice on $I$ takes values in $K(B)$ and has index three. Reduction gives $E(I)\simeq K(B)/2K(B)$. The sign twist of the relabelling action disappears. Thus
\[
             K(B)/2K(B)\ \simeq\ W.
\]
There is a particularly simple rule. A signed matching column $Z_L$ corresponds to $p_L$, and the all-ones class on triples goes to $\omega$. Indeed the two pentad signs agree on the eight transversals of $L$ and differ on the other twelve triples by their scalar product. Hence $D(e_P-e_Q)$ reduces to $\mathbf1+Z_L$. For $\mathbf1$ on $I$ use a balanced lift with three signs of each kind. Since every row of $H$ has three signs of each kind, the half product is odd.

On $K(B)$ the natural quadratic form here is $\|v\|^2/4\bmod 2$, polarized by $\langle v,w\rangle/2\bmod2$. The matching Gram shows the norms divisible by four and the pairings even. As $D^\top D$ is six times the dot product on the sum-zero space, this agrees with $\operatorname{wt}/2$ and hence with the Pfaffian. The [calculation](modtwo.py) checks all 32 vectors and every addition. Taking the kernel of the incidence matrix *after* reduction would instead give dimension ten. It is important to use the integral kernel.

The label convention matters too. If the branch set came from an original history with six labels $I$, its branches $B$ were the **pentads** of those labels. Taking pentads twice returns $I$ by assigning to each original vertex the five outer matchings from its five incident edges. Thus (1) realizes the primitive reduction on triples of the *branch* labels. On triples of the initial labels we get $E(B)$ and the quotient $V$. This is an actual relation of modules, more specific than the numerical coincidence of two ranks five.

## 3. What the local polynomial does

At an odd good place with residue size $q$, suppose the geometric Frobenius polynomial of $V$ is
\[
                   1+aT+bT^2+aT^3+T^4 \quad\bmod 2.
\]
Then the polynomial of $V^\circ$ is
\[
                   1+bT+aT^2+bT^3+T^4 \quad\bmod 2.                    \tag{2}
\]
Indeed take all six pair products of the four roots in the determinant convention and remove $(1+T)^2$ for the contraction quotient and the invariant line. The first coefficient in characteristic two is $b$. The second before removing these factors is $a^2+1$ by the elementary symmetric identities, leaving $a^2=a$ in $\mathbb F_2$. Equivalently for a permutation with cycle sizes $d_i$ we have $\prod_i(1+T^{d_i})/(1+T)^2$ on $V$, so (2) is tested on all 720 permutations. This equality uses $\mathbb F_2$-rationality, not an unrestricted swap over its algebraic closure.

For a second curve with branch set $I$ as Galois set, (2) and the [Kummer trace formula](jacobian.md) give
\[
       \#C^\circ(\mathbb F_q)\equiv
       \#(J/\{\pm1\})(\mathbb F_q)\pmod 2.
\]
For the smooth Kummer one must first subtract $q\,\#J[2]\,(\mathbb F_q)$. The same identity holds over every finite extension of this residue field. A parity observation can thus be transferred in both directions. The integer traces need not agree.

## 4. Sharp group tests

For any subgroup $G\le S(B)$ acting on the two spaces there are three different tests.

| Required agreement | Necessary and sufficient |
|---|---|
| Semisimplifications of $V,V^\circ$ | $3\nmid \#G$ |
| Actual restrictions to every cyclic subgroup | In addition, no single or triple transposition |
| One actual $G$-isomorphism | In addition, no Klein four subgroup |

The last test is also equivalent to a $G$-equivariant bijection $B\simeq I$. Consequently allowing arbitrary linear intertwiners gives the same answer as requiring symplectic ones. The middle test only concerns cyclic restrictions.

**Proof.** The action on pentads is the outer automorphism. The cycle correspondence follows either by counting fixed pentads or by the [complete permutation table](../../../artifacts/campaign57_pilot/gln_modtwo.json). It interchanges $2\,1^4$ and $2^3$, $3\,1^3$ and $3^2$, $3\,2\,1$ and $6$, fixing the remaining partitions. An element of order three has different trace on the two modules, since the trace modulo two is the number of fixed letters modulo two. The two exchanged involution types have ranks one and two for $g-1$. Thus the first two conditions are necessary, and when they hold every cyclic subgroup already has a bijection of the two six-sets.

Suppose $3\nmid |G|$. If five divides $|G|$, an orbit containing a five-cycle cannot have size six. The group fixes one letter and lies in $S_5$. Its number of Sylow five subgroups divides eight and is one modulo five, hence is one. The group therefore lies in the affine normalizer $\mathbb F_5\rtimes\mathbb F_5^\times$ of order twenty. The pentad representation sends this normalizer to a conjugate since all cyclic groups of order five are conjugate. Every automorphism of the affine normalizer is inner. Indeed conjugate first to fix a generating translation. The multiplier two must then go to an affine map of the same multiplier, which a translation adjusts. This gives a common relabelling on the entire normalizer. Without a factor five the group is a two-group, whose simple modules in characteristic two are trivial. This proves the first row.

For the third row consider a Klein four all of whose involutions are double transpositions. Its two possible orbit structures are $4+1+1$ and $2+2+2$. Counting fixed letters for the three involutions gives three orbits. In the first structure a paired orbit accompanying a regular orbit is impossible since some involution would move six letters. In the second structure the group flips even numbers of pairs. These types interchange under the outer action. For example their centralizers contain respectively one and three transpositions, and respectively three and one triple transpositions. Their fixed spaces in $V$ have dimensions one and two. Indeed any fixed coset has a fixed representative, since each involution fixes a letter and cannot add the all-ones word. Count the invariant even words modulo constants. These dimensions also rule out any larger group containing the Klein four.

Conversely, in the two-group case without a Klein four there is at most one involution. Any other would commute with a central one. Any faithful action of a nontrivial such group contains a free orbit, since the central involution fixes every nonfree orbit. Thus the order is at most four here, and the group is cyclic. This proves the last row.

**Independent enumeration.** The program grows subgroups by one generator, discarding duplicate conjugacy classes only after storing all their conjugates. For every representative it searches for one relabelling working on its generators and checks the corresponding obstruction in the negative cases. Among 1,455 subgroups in 56 conjugacy classes, 716 fail already after semisimplification, 420 more fail a cyclic test, 30 of order four and 45 of order eight pass the cyclic tests but fail globally, and 244 admit one simultaneous relabelling.

## 5. All completions

For a number field all cyclic tests occur at unramified places by Chebotarev. The test at any place uses the image of its full decomposition group. A local isomorphism at every place with no global one occurs **exactly** for one of the two all-double Klein types or the even dihedral group of order eight, with all decomposition images cyclic.

Here is the remaining group argument. Once all cyclic tests pass, a noncyclic obstruction has to be a two-group by §4. Embed it into a Sylow two subgroup on $4+2$ letters, a square group of order eight times a group of order two. Projection to the square group is injective because its kernel would give a single transposition. In order eight the subgroup is the graph of sign. The square group is generated by involutions, so the double-transposition requirement forces this choice. Every noncyclic subgroup of the resulting exceptions contains an obstructing Klein four. Conversely each cyclic restriction passes.

**Biquadratic example at the start.** The field $\mathbb Q(\sqrt5,\sqrt{29})$ gives the even flips of three pairs. The roots of the second sextic are $\pm1$ and the four values $\pm\sqrt5\pm\sqrt{29}$, giving the companion action. The only possible finite ramification is at 5 and 29. Each of these splits in the other quadratic field since 29 is a square modulo 5 and 5 a square modulo 29. Thus every decomposition image is cyclic, including at two. At real places the action is trivial. The rational ranks are two and one as in §4. Since an odd-degree isogeny induces an isomorphism on two-torsion there is no such rational isogeny. Already the different integer traces at 17 exclude any rational isogeny.

**An example with equal rational ranks.** Put $u,v=1\pm8\sqrt{17}$, $n=uv=-1087$, $a^2=u,b^2=v$. Take the two sextics
\[
  (z^4-2z^2-1087)(z^2+1087),\qquad (z^2-17)(z^4-4z^2+4352).
\]
Here $1087$ is prime by division through 31. The ideals of $u,v$ in $\mathbb Q(\sqrt{17})$ are distinct primes of that norm since their sum is two. So the two square classes are independent. The group has order eight, generated by sign changes of $a,b$ and their interchange. The first six-set is $\{\pm a,\pm b,\pm ab\}$. The second is $\{\pm\sqrt{17},\pm a\pm b\}$. These are the two faithful even $4+2$ actions with the roles of the two Klein four subgroups exchanged. Indeed the four-point stabilizer has to be one of the two reflection types and the last two letters carry the sign of the first four. On the subgroup of the two sign changes the first action is $2+2+2$ and the second $4+1+1$. The group interchanging $a,b$ together with simultaneous negation gives the reverse. Thus the two actions are companions. Both rational ranks are one. Restricting to $\mathbb Q(\sqrt{17})$ already separates them.

Only 2, 17 and 1087 need ramification checks. At two, 17 is a square and both $u,v$ reduce to 1 modulo eight under either choice of square root, so all split. At 17 both units reduce to 1 over the ramified quadratic extension. At 1087, $64\cdot17\equiv1$, so $\sqrt{17}$ splits and one of $u,v$ has valuation one. The other reduces to 2, a square since $1087\equiv7\bmod8$. Each resulting local extension has degree at most two. The archimedean images are cyclic as well.

## 6. A check back on the older family

In [the gluing example](gluing.md) at $a=4$ the six ordered branch points have splitting field of degree eighteen. Its group contains elements of order three, so the companion fails even the semisimple test. The two independent cubic rotations are seen already in characteristic two. In contrast the quadratic twist of 34 acts by a scalar sign and disappears identically on two-torsion. This separates three distinct operations on the same input. Forgetting the polarizing line, choosing the other six-set and changing the quadratic twist each has its own test. None of these operations is a change of the selected prime in an automatically supplied global compatible system.
