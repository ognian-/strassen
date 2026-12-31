# LX · Which places need a node reading?

[Predictions](sixty/node.md) · [The two density boundaries and loss laws](campaign60_node_loss.md) · [Code](sixty/node.py) · [Evidence](../artifacts/campaign60/node.json) · [Tests](../test_composition60_node.py) · [Original obligations](campaign60_plan.md#keep-the-frontier-intact)

The [rational twins](campaign59_nodecurves.md) hide precisely one eighth of their differences behind the resolution of singularities. The same phenomenon occurs over [a quadratic field](campaign59_maskednodes.md). Are they special? **At this minimum density, every completely hidden example has the same six-letter group and the same distinguished central pair.** This forces an exact three-sign description. It also gives a way to schedule the reading before being told the two twists.

* On the rational family the first smooth count alone locates every required purchase.
* In general the same rule buys at most one quarter of places, and this is optimal for a controller seeing the current smooth counts of an unnamed pair. Even every extension at that place and every public sign of the whole candidate list can fail to improve this guarantee.
* A preannounced calendar, a decision after one local observation and a decision after the entire global stream have different costs.
* The [joint-image comparison](campaign60_node_loss.md) changes the conclusion if smooth counts are allowed to disagree. It gives exact prices for independent omissions, selective loss, changing the bit or adding a quadratic extension. One quarter of replacements suffices to move from $15/16$ to $7/8$ under independent assignment.

These deductions use the project's [component argument](lvii_pilot/gln/density.md) and [geometric comparison](lvii_pilot/gln/nodes.md). They use neither Shurui Liu's [categorical local manuscript](context/liu-local.md) nor Jihao Liu's [global occurrence input](lvii_pilot/gln/whittaker.md). The [earlier account](lvii_pilot/gln/density.md) distinguishes Wenxuan Chen's comparison over some extension at each prime from our fixed receivers. No new proof of any of those results, Lean acceptance or priority claim is implied.

## Three receivers

At a good place with odd residue cardinality $q$ write the degree-one polynomial of a genus-two Jacobian as $1-aT+bT^2-qaT^3+q^2T^4$. On the six geometric branch points let $r,s$ count singleton and two-cycles of Frobenius. The inversion quotient has 16 geometric nodes. Use the same convention on both sides.

| Observation | Reading |
|---|---|
| Singular quotient | $1+q^2+b$ |
| Rational nodes including the origin | $f=1+\binom r2+s$ |
| Smooth Kummer resolution | $1+q^2+b+qf$ |

Set $S=b/q+f$, computed from the last row. The old bit is $[f\in\{1,8\}]$ and the newer one is $[f=4]$. Contact with the singular quotient or with $f$ itself is charged separately. The comparison target is isogeny over the same number field after one possibly trivial quadratic twist. Such a twist leaves every exterior and node observation unchanged. We use Dirichlet densities, excluding the finitely many bad and auxiliary places. The component theorem gives natural component fractions for these tests. The requirement of a receipt below means actually acquiring a differentiating bit, even if its location is predictable.

## A rigidity theorem for completely hidden differences

Let the smooth counts agree on a density-one set. In particular this covers equality on every extension. Suppose the quadratic-twist conclusion fails and disagreement of the newer bit has density exactly $1/8$. The result also holds if this exact density is assumed instead for the old bit, for $f$, or for $b$.

Then the two branch actions have a common kernel. Their common faithful image $H$ up to relabeling on either side is a Sylow two-subgroup of $S_6$, the dihedral group of order eight on a square times the independent flip of the remaining two letters. The entire discrepancy set in that image is
\[
                         Z(H)\setminus[H,H].
\]
Its two elements exchange a transposition with a triple transposition. Each accounts for $1/16$, and the discrepancy persists at odd powers alone. The absolute gap in $b$ is $4q$.

### Why the extremal equality is rigid

Use the [moving and finite components](lvii_pilot/gln/density.md#2-what-one-component-detects) of the primitive normalized exterior representation $W$, defined by $q^{-1}\wedge^2=1\oplus W$ at Frobenius. The smooth equality extends to a character identity on every component. The moving parts agree, and the difference $\Delta$ of the two finite orthogonal characters is $f_B-f_A$. Their common dimension is at most three, and their determinants agree. Consequently $|\Delta|\le4$. A permutation has $f=16$ only at the identity and every other value is at most eight. Hence the kernels agree. Corresponding permutations, including their powers, have the same order. Their possible unequal $f$ are exactly the following order-wise options from the [six-letter table](lvii_pilot/gln/nodes.md#2-one-bit-is-sufficient).

| Order | Counts | Absolute difference |
|---|---|---:|
| 2 | 4 and 8 | 4 |
| 3 | 1 and 4 | 3 |
| 6 | 1 and 2 | 1 |

The old bit detects all three. The new bit detects the first two. By [LIX](campaign59_local.md#a-different-single-bit-recovers-the-optimal-seven-eighths-threshold) the first two together have mass at least $1/8$. Thus all the versions of the hypothesis give equality for the new bit.

Here is the equality check in that character bound. The nonzero difference has squared norm at least two by irreducible orthogonality and equal dimensions. At equality of the density its norm squared is at most $16/8+7/8<3$, so cancellation leaves two inequivalent irreducibles of equal dimension. Dimension one violates the determinant constraint. If absolute difference one occurs, in dimension two the squaring count in [LIX](campaign59_local.md#a-different-single-bit-recovers-the-optimal-seven-eighths-threshold) gives $p_1\le6p_3$ for the probabilities of absolute differences one and three. Then the squared norm is at most $2-7p_3+p_1<2$. In dimension three the same proof at a difference of one gives probability of absolute difference at least two bounded below by the least of $22/144,52/288,154/576,1/4$. Each is strictly greater than $1/8$. These arguments remain strict at the endpoint. Thus the whole $1/8$ must have absolute difference four to attain squared norm two. The two signs occur equally often since neither remaining irreducible is trivial.

### Which permutation groups can do this?

The sides differ by a group isomorphism between their faithful six-letter images. In each image precisely $|H|/16$ transpositions have ceased to be transpositions on the other side. This forces $16\mid |H|$. In particular the image contains a Sylow two-subgroup of $S_6$, and hence three disjoint transpositions.

Connect letters when their transposition belongs to $H$. Each connected component carries its full symmetric group by products along paths. The component sizes can only be $6$, $4+2$ or $2+2+2$.

* On six letters the full symmetric group would need 45 changed transpositions and has only 15.
* In the $4+2$ case the group is $S_4\times C_2$ of order 48. The transpositions are two conjugacy classes of sizes six and one. Their loss must be a union of classes, and cannot have size three.
* In the last case the group lies in $C_2^3\rtimes S_3$, so it has order 16 or 48. At 48 it is this entire group. The same argument applies to the opposite image, so both must now be of this type. Their three transpositions are characteristic as a set. Indeed the center has one nonidentity element $c$, the simultaneous flip, and the even flip subgroup $V$ of order four is the largest normal two-subgroup of the derived group $V\rtimes A_3$. The transpositions are exactly $c(V\setminus\{1\})$. This excludes any loss.

At order 16 both images are Sylow subgroups. Write the group as $D_8\times\langle t\rangle$ and let $z$ be the half-turn of the square. The transpositions form one class of size two in the square and the singleton $t$. Losing one forces $t$ to move. The commutator subgroup $\{1,z\}$ is characteristic, so $t$ can only go to $tz$. This proves the claimed support. The [automorphism check](sixty/node.py) gives 8, 8, 24 and 24 automorphisms changing respectively 0, 2, 4 and 6 node readings. These are counts of permutation identifications. They do not assert geometric realizability for every identification.

### What the coefficient space gains

Let $\rho$ be the standard plane of the square, trivial on $t$, and $\epsilon$ the sign of $t$, trivial on the square. With $t$ a transposition in image A, the difference at $t$ is $-4$ and at $tz$ is $4$. Thus on the full component group
\[
                   \Delta=\chi_{\epsilon\rho}-\chi_{\rho}
\]
by inflation. This identifies the two residual irreducibles without first assuming a Bolza model. In particular the primitive exterior representations split as these respective planes plus a common orthogonal three-space $T$ of determinant $\det\rho$. This follows by cancellation of common constituents in the finite part and equality of the moving modules. The planes are real irreducibles of multiplicity one, so their invariant forms are nondegenerate. Conversely the [actual rational curves](campaign59_nodecurves.md) realize the extremal density. No classification of the underlying curves up to isomorphism is needed.

## A rule based on the smooth receipt alone

**Purchase precisely when $6<S<10$.** For the minimal carriers above this costs at most $1/4$ and covers every separating place of nonsquare norm. Square norms have density zero. If a guarantee on every good place is required, add all square norms for the same density. The signal $S$ is available before the optional bit.

The Weil bound for the normalized exterior trace is $-2\le b/q\le6$, from the two reciprocal pairs on degree one. At a discrepancy the two counts are four and eight, so $6\le S\le10$. The upper endpoint would give $b=6q$ on the four side, with all four degree-one roots equal to $\sqrt q$ or all equal to $-\sqrt q$. This contradicts integrality of $a$ for nonsquare $q$.

At the lower endpoint the eight side would have $b=-2q$. The roots would be two copies each of $\sqrt q,-\sqrt q$. By semisimplicity of finite-field Frobenius on the rational Tate module, $F^2=qI$, hence the adjoint under the polarized pairing is $F$ itself. On the integral two-adic Tate lattice $\langle Fx,x\rangle=0$ by skew symmetry. The same holds for $F-I$. Consequently the form $\langle(F-I)x,y\rangle$ remains alternating modulo two. Its rank is even and is the rank of $F-I$ by perfectness. Eight fixed points would give rank one. This excludes the endpoint. Equivalently semisimplicity here follows from the semisimple rational endomorphism algebra over the finite field, where Frobenius is central.

For the converse bound use the three-space $T$ above. The identity has $S\ge14$. At $z$ the plane contributes $-2$, $f=4$, and $S=1-2+\operatorname{tr} T+4\le6$. For a reflection the plane trace vanishes and $T$ has determinant minus one. Its trace is at most one, so $S\le6$ unless $f=8$. A quarter-turn has plane trace zero, $f=2$ and $\operatorname{tr}T\le3$, giving the same upper bound. These trace bounds follow from the orthogonal eigenvalue pairs and the Weil absolute values. The only possible excess purchases are therefore the two noncentral transpositions, another $1/8$. This argument also explains why the sign of the node correction matters.

### On the rational family the rule is exact

Use the [rational branch table](campaign59_nodecurves.md#branch-coordinates) with $c,e$ the changes of sign of $i,\sqrt2$, and the third sign the parity of $j$. For any odd $n\ge3$, the carrier is $c=e=1$ and $j$ even. The only noncentral transpositions occur at $c=1,e=0$ when the effective rotation is a coordinate half-turn about a horizontal axis. Here Frobenius exchanges the two inequivalent two-dimensional summands $U,U^\vee$ of the Bolza action. For example their traces at the lifted quarter-turn are conjugate multiples of $\sqrt{-2}$, which changes sign.

The square of this Frobenius acts by a scalar on each summand. Indeed its field action on the lifts is now trivial and its transported branch action is the identity, so the residual lift is central. The two scalars are equal because Frobenius exchanges the summands. Polarization gives their common value $\pm q$. The positive option is impossible by the rank-one obstruction for $f=8$ above. In the negative case the two reciprocal pairs give $b=2q$ and $S=10$. Thus the strict interval excludes exactly these false candidates without buying any public signs. The argument works for each odd power at a rational prime. At even powers the three signs are trivial and the interval does not fire by the group test.

The [records](../artifacts/campaign60/node.json) retain the two old populations and add two new pairs of integral sextics at the earlier residue characteristics. The last two use fresh point counts over the base field and the quadratic extension and independent branch cycles. Newton identities check twelve powers. There are 29 allowed primes per row. The endpoints are genuine controls for a strict test.

| $n$ | Flagged base primes | $S=6$ | $S=10$ |
|---|---|---:|---:|
| 3 | 3, 19, 59, 83 | 11 | 4 |
| 5 | 11, 19, 43, 67, 83, 107 | 11 | 4 |
| 7 | 11, 19, 43, 67, 107 | 11 | 4 |
| 9 | 3, 43, 59, 107 | 13 | 2 |

The smooth comparisons agree in all 1,392 checks. On separating powers both bits and the singular reading differ, as does a control with the correction subtracted instead of added. These pairs reach $7/8$ for either bit. They cannot attain the old $15/16$ boundary. Their complete smooth equality forces equal branch orders and thereby prevents the hidden order change in the [second experiment](campaign60_node_loss.md).


## Four unknown pairs over one field

The following realization will also be used for the [loss theorem](campaign60_node_loss.md#realizing-the-bounds-with-geometric-twists). Start with $k_0=\mathbb Q(\sqrt{-2})$ and $K=k_0(i)$. Use the [explicit Bolza lifts](campaign59_maskednodes.md#realizing-the-two-actions-over-the-quadratic-field) of all rotations. Their group is $G$, and the nonidentity automorphism $\tau$ of $K/k_0$ acts by conjugation by the lift of $H:x\mapsto-1/x$. The map
\[
 G\rtimes\langle\tau\rangle\longrightarrow O\times C_2,\qquad
 (g,\tau^c)\longmapsto(\bar g\,\bar H^c,c)
\]
is a surjective homomorphism, with $\bar H^2=1$ on the vertices. Here $O$ is the octahedral rotation group. The raw branch action of $(r,c)$ is $(-I)^c r$. We keep $c$ common to all factors. A twist uses a signed lift in the semidirect product, never just the rotation.

**Realization over a number field allowed to vary.** For any subgroup of the simultaneous projected actions of this form take its full preimage $\Gamma$ with common field action. If $c$ is trivial start over $K$. Otherwise take an $S_N$ extension of $k_0$ disjoint from $K$, embedding $\Gamma$ faithfully in $S_N$, for example by disjoint regular actions of the ambient factors. To justify this existence choose a monic polynomial by the Chinese remainder theorem with three separable reductions of cycle types $(N),(N-1,1),(2,1^{N-2})$ at sufficiently large primes, with the last splitting in $K$. The Galois group is transitive, then doubly transitive and contains a transposition, hence is symmetric. The splitting condition on the last prime excludes the unique quadratic subextension. In the compositum take the fixed field $k$ of the graph of the map $\Gamma\to C_2$ in $S_N\times C_2$. With trivial $c$ just take the fixed field of the embedded group over $K$. In either case the induced action of $G_k$ on the constants is the prescribed one. Projection onto each semidirect coordinate supplies an honest cocycle by the multiplication law. Finite Galois descent gives smooth curves. This construction keeps all central signs and avoids any assumption that the projective action itself is a cocycle of lifts.

At a fixed place and power the normalized smooth signal equals
\[
                1+\operatorname{tr}r+f+\operatorname{sgn}(\pi r)\,L
\]
where $\pi$ permutes the three axes and the number $L$ is common to all coordinates. This is the [two-summand calculation](campaign59_maskednodes.md#why-every-smooth-extension-count-agrees) over a field containing $\sqrt{-2}$. Removing the lift of $H^c$ leaves the two common scalars with product $q$. Their squares divided by $q$ give the sum $L$. The determinant on the two-dimensional summand is the sign of the axis permutation since it is a character and the quarter-turn has determinant minus one. The two determinant terms have this same sign. The mixed summand gives $1+\operatorname{tr}r$. The formula applies with the updated scalars at each power.

### A local lower bound even with all extensions

Use rotations $M:x\mapsto ix$ and $H$ as above. Write $M^j H^d$ with $j\bmod4$, $d\bmod2$. The parity of $j$ and the exponent $d$ are homomorphisms. Choose three independent public binary coordinates $c,u,v$. Index the four candidate pairs by $a,b\in\{0,1\}$. In pair $(a,b)$ take
\[
 d=u+ac,\qquad j\bmod2=v+bc,\qquad
 r_1=M^jH^d,\qquad r_2=M^{j+2c}H^d.
\]
Use **all** choices of the high bit of $j$ independently across the four pairs. These constraints define a group because $M^2$ is central in the dihedral rotations. The realization just proved supplies all eight curves over one field. Finite Chebotarev gives a uniform population of the three signs.

Within each pair both smooth streams agree on all extensions by the rotation and node table. The separating set is exactly
\[
                 E_{ab}=\{c=1,\ u=a,\ v=b\}.
\]
Indeed inversion with rotations $1,M^2$ gives $(\operatorname{tr}r,f)=(3,4),(-1,8)$. Inversion with either horizontal coordinate half-turn gives $(-1,8)$ on both sides. All four of these cases have $\operatorname{tr}r+f=7$ and positive axis sign. Their squares are trivial. Thus at **the very same place** every power of the smooth report agrees between an active pair and the inactive pair with the other $a$ and the same $b$. This comparison does not require equating unrelated Frobenius scales. The first reading also agrees between the other two pairs at $c=1,v\ne b$, but there the square separates a quarter-turn from an edge half-turn. The [finite check](sixty/node.py) preserves that failed stronger comparison.

A buyer told the full list and all public signs, but denied the index of the chosen pair, must therefore purchase on both $E_{0b}$ and $E_{1b}$ when responding to either pair with that $b$. Otherwise it would miss a required receipt in one of the two contexts. This costs $1/4$ on each actual candidate, matching the interval rule. The lower bound permits the place name and all public arithmetic data shared by the candidates. A sign explicitly tied to the hidden choice could instead disclose the index and is a separate channel.

| Time of choice, on this four-pair list | Optimal scheduled density |
|---|---:|
| One calendar announced before seeing the selected stream | $1/2$ |
| Current place after any smooth extensions, with no inherited index information | $1/4$ |
| Pair known with the relevant signs, or identifiable by the whole calibrated global stream | $1/8$ |

For the first row the four requests partition $c=1$. The last row uses the following general distinction. The locus of the identity in the branch image can be read from $S\ge14$. At $f=16$ the inequality always holds. At $f=8$ equality would require $b=6q$, with scalar Frobenius by semisimplicity, impossible for eight fixed points even at square norm. Smaller $f$ never reaches it. If two candidate streams have identical such loci up to density zero, finite Chebotarev on the joint branch image forces identical kernels. Their central carrier then agrees by the rigidity theorem. On a given finite list with known comparison streams, finitely many places suffice to separate different kernels. With an archive of earlier comparison records, learn the cell first and only then use it. If necessary buy conservatively until these records arrive. This adds only finitely many payments in a density model. It gives no uniform deadline on the first distinguishing prime and no algorithm synthesizing the comparison streams from scratch.

### Paying for the signs

With only named binary signs on this list, the preannounced half costs one probe of $c$ per place. Without that sign buy at every place. The current-place interval policy needs no signs. Once the index is known, the strict flag on nonsquare norms leaves exactly the two cells with that $b$ and different $a$. One probe of $u$ inside the flag suffices, an average sign charge $1/4$. This is necessary if the available summary is the flag plus adaptive linear questions on these three signs, since both cells occur. On a single known minimal carrier in general, three independent signs of $H/[H,H]$ specify the cell. The upper controller may use the smooth flag followed by one sign distinguishing the central transposition from the two conjugate noncentral transpositions. They have different classes in the abelianization. With signs alone the exact cell needs three in the worst case and $7/4$ on average, stopping on first failure. The singleton has codimension three and every informative binary linear test splits its current affine cell evenly.

The sign bill is an observation contract. A rule handed an arbitrary free program of the place name could already compute arithmetic signs. No lower bound treating them as hidden is claimed in that different model. The same-place indistinguishability result above survives even that strengthening.

### Paying for the first mistake instead of a full archive

There is a sharper online rule on this same list. Keep the hidden index fixed through successive good places of nonsquare norm. Allow the buyer to retain the result of a paid node comparison. At the **first** flag buy the reading unconditionally and ask for the single sign $u$. If the nodes differ, store $a=u$. Otherwise store $a=1-u$. For every future flag ask for $u$ and buy precisely when $u=a$. No other place requires a sign or a purchase. The unknown $b$ never needs to be learned because the flag already tests the necessary relation to $v$.

Thus a single persistent bit plus one sign on flagged inputs guarantees every receipt with **at most one unnecessary purchase over the entire stream**. It reaches density $1/8$ with average sign charge $1/4$. The additive one is optimal for a fresh controller on arbitrary orders. Present a place in $E_{0b}$ first. With all candidate-independent signs available, the controller must still buy for the indistinguishable inactive alternative. With no memory the earlier quarter lower bound returns. In particular exact operational calibration can be smaller than identifying the two-bit index.

If instead a training phase permits selected places, withhold node receipts and charge both extension counts and signs. At a certified $c=1$ the first smooth flag and $v$ determine $b$. On a nonflag there $j$ is odd. The square has branch identity for $d=1$ and a vertical half-turn for $d=0$. Its normalized smooth reading is respectively at least 18 or at most six. Thus the square and $u$ give $a$. Choose one place each with $c=1,v=0$ and $c=1,v=1$, stopping after the first if it was a nonflag. One square suffices in total. The worst-case payment on the selected places is two base smooth readings, one square, two certificates of $c$, two of $v$ and one of $u$. This charges the displayed signs even for a place selected under their conditions. Finding eligible places may require additional screening. Their densities are each $1/4$, with no bound here on the length or cost of that search.

The selected-visit count two is sharp for identifying the full index even with free public signs. At $c=1$ the two candidates with $b=v$ give identical smooth readings at all powers. At $c=0$ only the high bit of $j$ can vary across the candidates, giving at most two answers even with all powers. With a uniform prior at least two of four candidates need a second visit, and the construction attains the resulting mean $3/2$. This contrasts with the receiver that learns a single operational bit by paying once on the very cell where the square cannot help.

## The common calendar on rational families, including its sign bill

On the [rational family](campaign59_nodecurves.md#a-shared-observation-calendar-and-the-union-of-requests) take $r\ge1$ independent last signs and the two common signs. Before observing any smooth count, allow adaptive binary **linear** questions of all $r+2$ signs. Each costs one. Require every actual receipt needed by any member. The exact nondominated pairs of scheduled density and average sign charge are
\[
 \left(1,0\right),\quad\left(\tfrac12,1\right),\quad
 \left(\tfrac14,\tfrac32\right),\quad
 \left(\tfrac14(1-2^{-r}),\,2-2^{-r-1}\right).
\]
Here schedules are deterministic on the sign population. Public mixtures convexify these pairs. Test the common signs first and, if aiming for the union itself, stop on the first positive last sign.

For necessity, fewer purchases than one need at least one test. Fewer than half require at least one second test on half the inputs. The union inside the common quarter has just one excluded point. Fewer than a quarter therefore forces the exact union, since the total number of assignments is $2^{r+2}$. The union has odd size. Its disjoint accepting leaves have power-of-two sizes, so some accepting leaf is a singleton. The path to it requires $r+2$ successive independent cuts. The probability of reaching the successive tests on this path is $1,1/2,\ldots,2^{-r-1}$, giving the last price. The [exact decision calculation](../artifacts/campaign60/node.json) tries every linear question through $r=3$, including 2,451 affine subproblems in the last case. At $r=2$ the union has density $3/16$, and the exact payment for choosing it is $15/8$ sign probes per place. If the current smooth reading of the selected pair is available instead, the rational interval rule pays just $1/8$ in receipts and zero extra signs.

### An erased set chosen before the pair

Fix the same $r$ rational candidates. A selective eraser told the candidate can suppress the full difference at cost $1/8$. An eraser acting before disclosure must spend the entire union price to guarantee this. At intermediate cost $e$, the **greatest erased discrepancy density guaranteed for every candidate** has a simple rule. On the common quarter let $m$ be the number of positive last signs. Its unconditional mass is
\[
                p_m=2^{-r-2}\binom rm .
\]
Spend in decreasing order of $m>0$, thinning symmetrically at the last layer. If the amounts spent there are $s_m\le p_m$, the guaranteed deletion is $\sum_m ms_m/r$. Indeed the worst candidate cannot lose more than the candidate average. Exchanging a lower layer for a higher one increases that average, and symmetry attains it for every candidate. A fractional final layer can be realized by independent thinning with the prescribed density. For two candidates and $e=1/8$, spend $1/16$ in the overlap and $1/16$ across the two private cells. Each loses $3/32$, leaving $1/32$. Independent erasure of rate $1/8$ everywhere would remove only $1/64$ from each. The same calculation gives the maximum minimum coverage if a purchaser can afford only a partial calendar.

This is a bidirectional use of [incidence and retirement](campaign59_retirement.md). A higher overlap receives priority when the identity arrives too late, and assigning every incidence independently would give the wrong payment. In the [band receiver](campaign60_receive.md) the reference also has to precede a hidden choice. Private calendar randomization protects a compensator there. Randomization alone cannot certify every missing node receipt in the two indistinguishable histories above.

## Scope of the classification

The rigidity result classifies the faithful six-point image, the two noncommon exterior planes and the carrier when all smooth counts agree and the minimum is attained. Other $7/8$ examples may spend disagreement in the smooth counts themselves, as in [LIX gluing](campaign59_local.md#counting-the-agreement). Their images are outside that classification. Next, ask for the next possible support size above $1/8$ under complete masking, preserving real descent and testing cubic as well as involution changes. On a finite hidden list price the first guaranteed comparison date under a cap on observing places. The present density argument does not bound such a date.

Run from repository root with the usual dependencies. This entry point also checks the [second chapter](campaign60_node_loss.md).

~~~sh
python -B -m composition.sixty.node --out /tmp/node.json
python -B -m unittest test_composition60_node
~~~
