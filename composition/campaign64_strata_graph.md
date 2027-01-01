# Can another place restore an orientation?

[Study](campaign64_strata.md) · [Prediction](campaign64_strata_forecast.md) · [Graph identities](campaign63_strata_seven.md) · [Arithmetic ledger](../artifacts/campaign64/strata.json)

Keep the actual K3 graph of degree seven, its projected symmetric class $G$ and the rational projector $P$ of [LXIII](campaign63_strata_seven.md#an-identity-already-in-rational-chow). In the rational Chow correspondence ring over $F=\mathbf Q(\sqrt7)$ their span has identity $P$, relation $G^2=7P$, trace pairing $\operatorname{diag}(6,42)$, and descent action $G\mapsto-G$. Keep the descended degree-one higher cycle
$$
     w=P\{5\}+G\{a_7\},\qquad a_7=(2+\sqrt7)/(2-\sqrt7).
$$
This is a fixed rational realization by half the trace because conjugation inverts $a_7$. On restriction to $F$ use the two calibrated cycle axes $P/6,G/42$ to read the class. Its constant-field symbols are $5,a_7$ in additive unit notation. These give the first étale edge by the [projection formula](campaign63_strata_regulators.md#two-cycles-and-their-exact-contractions).

## Change the coefficient place, then erase its orientation

Take coefficient $\mathbf Q_p$. At its own finite places, rational local Kummer has coordinates valuation and logarithm on the units. We measure the number of independent coefficient directions in the split pair after restriction to one completion of $F$. For comparison measure the simultaneous coefficient rank when both completions above a split prime are identified in the same frame.

| Situation | Rank at one place | Simultaneous rank above $p$ |
|---|---:|---:|
| $p=3$ |2|2|
| $p=5$ |2|2|
| $p\ne3,5$ inert or ramified in $F$ |2|2|
| $p\ne3,5$ split in $F$ |1|2|

At three, $a_7$ has valuation one or minus one, and 5 has a nonzero unit logarithm. At five the roles reverse. At all other places both are units. Their logarithms are nonzero since neither algebraic number is torsion. This follows using the logarithm on a sufficiently small principal unit group of finite index, also at two. In the field case these nonzero logarithms lie in the two different eigenspaces for the involution as a $\mathbf Q_p$-linear map. In the split case each local unit logarithm is scalar. The two columns in the marked basis are $(u,v)$ and $(u,-v)$ with $uv\ne0$, giving the answer. At places with residue characteristic different from the chosen coefficient prime, rational local Kummer sees only the valuation. This distinction matters for comparisons with a geometric residue.

For an exact first-digit test use $x^k$ congruent to one modulo $p$ with $k$ prime to $p$. At the odd unramified primes here the logarithm divided by $p$ equals $(x^k-1)/(kp)$ modulo $p$. The [producer](sixtyfour/strata.py) uses the exponents $p-1$ on scalar units, $p+1$ on the inert norm-one unit. The [independent control](../test_composition64_strata.py) uses $p^2-1$ directly in the quadratic algebra.

| $p$ | $\sqrt7\bmod p$ | $u/p\bmod p$ | $v/p\bmod p$ |
|---:|---|---:|---|
|13|inert|12|$2\sqrt7$|
|709|113|180|563|
|709|596|180|146|

In particular both readings survive even on these first digits. The two split **unmarked** local unit lines can be identified by changing the sign of the second axis at one place. Such a change would collapse the recovered rank to one. If the receiver knows the pair is conjugate, it can recover the missing sign of exactly one labelled place from the other. On the promise allowing both $(u,v),(u,v)$ and $(u,v),(u,-v)$ with $uv\ne0$, the sign at the first place alone is insufficient to identify the second. Both models exist using the unit $a_7$ versus a repeated local direction, the second comparison allowing arbitrary local classes. On this latter promise one additional relative orientation bit is necessary and sufficient for the rank. Even when conjugacy is imposed, erasing the signs of both places leaves a global sign choice for a **signed** request. This can be realized by changing $G\{a_7\}$ to $G\{a_7^{-1}\}$ on the original geometric example.

## What the Kummer places supply

At the old [Legendre parameter](campaign64_strata_kummer.md) the marked Chow boundaries of $(Z_a,Z_b,Z_c)$ at the split places have the following values. They are read by the graph difference divided by its square $-8$ as in [the original computation](campaign63_strata_kummer.md#actual-independent-readings).

| $p$ | $i\bmod p$ | $(a,b,c)\bmod p$ | Row |
|---:|---:|---|---|
|13|5|$(7,7,12)$|$(0,0,1)$|
|13|8|$(2,12,2)$|$(0,1,0)$|
|709|96|$(355,355,708)$|$(0,0,1)$|
|709|613|$(2,708,2)$|$(0,1,0)$|

The simple zero orders follow from $96^2+1=13\cdot709$. These are Chow boundary statements. In the projected étale version take an auxiliary coefficient prime distinct from the row prime, for example 13 at 709. The logarithm at 709 used coefficient 709. No equality between these realization maps is being assumed.

For the rational descent of $Z_b-Z_c$ the two rows at each prime therefore read $-1,1$. Under the promise of a multiple of this class, and with fixed place names, one oriented nonzero row determines every other signed row. For an unrestricted combination of both axes the two places at thirteen supply the missing sign of either output at 709 by matching the *same axis*, provided the output is nonzero. On $Z_b$ the $c$-row vanishes. It gives no calibration for the remaining $b$-row, even though a conjugate-prime relation worked for the rational difference. No new place of good reduction can calibrate $Z_a$ by this method, by the [vanishing proof](campaign64_strata_kummer.md#every-good-place-boundary-on-the-first-axis).

Does an orientation in one of these two geometries buy one in the other at the same rational prime? At 709 the answer is no. To see the precise price, choose a place of the compositum $\mathbf Q(i,\sqrt7)$ above 709, retain the two nonzero readings only up to opposite signs, and request the signed unit digit of $a_7$ and the signed Kummer difference. There are four places with all four independent root choices, since the two quadratic fields are distinct, both split and the compositum has degree four. All four signed output pairs occur. Full recovery thus needs four messages. Disclosing only the $i$-mark leaves two, and so does disclosing only the $\sqrt7$-mark. For the product of the signs alone two suffice. The bit naming the root of $\sqrt{-7}=i\sqrt7$ gives exactly this answer, after fixing an origin. This test assumes the place name has been withheld and the digits are charged up to sign. A disclosed root or a signed nonzero measurement in the same quadratic field already restores that mark. It is the independence of the fields that breaks the proposed transfer.

## A signed continuation from one physical measurement

Work first over $F$ with rational coefficients and retain a common frame. Write an arbitrary input in the two axes as $P\{x\}+G\{y\}$, allowing rational linear combinations of symbols. The single contraction with $(P+\lambda G)/6$ reads the row $(1,7\lambda)$ on the two symbols. Apply $G$ on one side and take the **same** contraction. The second row is $(7\lambda,7)$ by the Chow identity. Their determinant is $7(1-7\lambda^2)$. Thus **every** rational $\lambda$ makes one instrument sufficient with one graph continuation. The two columns can be recovered already as rational unit-symbol classes. A single fixed scalar row without continuation always misses a direction, by using two rational multiples of the same symbol in its kernel. The left and right operations give the same answer because these correspondences commute. Applying both before contracting multiplies the first row by seven and supplies no independent measurement.

In the split coefficient field the choice $\lambda=\pm1/\sqrt7$ fails even with arbitrary further continuations in this algebra, since the row is now an eigenvector. There are two such slopes modulo 709 and none modulo 13. This is a linear realization test. The singular local slope does not define a rational Chow correspondence. An unmarked generator $\pm G$ gives an unknown sign on the second reading. For instance at $\lambda=0$ the two inputs with symbols $(x,y)$ and $(x,-y)$ in additive notation give the same data after changing that sign. One calibration bit is necessary for the signed answer on this promise. Reading $G^2$ cannot supply it. The comparison returns the local sign test to an actual choice between composing once or twice.

## Which price changes?

* **Coefficient support.** The least supporting coefficient for $w$ has rank two over the rational base, as one ordinary Tate and one quadratic-character Tate direction. Restriction to $F$ untwists them. Even after any further finite extension the valuation witnesses at three and five persist. For $P\{35\}$ the rank is one. An ordered change of detector leaves these statements intact.
* **Representative and reuse.** The displayed $w$ is a rational trace construction over the original base. Over $F$ it has an expression with two simple cycle-times-symbol terms, and one such term cannot realize its rank. This counts terms after restriction, irrespective of how a trace was presented. Composition on either side moves the two axes. It cannot change the span of constant symbols. In particular no linear coefficient map sends $w$ to $P\{35\}$ since its valuation above seven is zero. For $P\{5\}+G\{7\}$ the sum projection does give $P\{35\}$, at the expense of the descent and logarithm properties above.
* **Closed carrier.** For the variable family $P\{x\}+G\{y\}$ over $F$, being supported on a fixed closed subset times the variable torus is equivalent to carrying both $P,G$ individually. Restrict to the complement and take the two residues, or conversely form the products there. This does not give a least closed carrier for a constant specialization.
* **Embedding.** Degree one suffices for both projection and inclusion of the two axes, by the same correspondences and their normalized duals, equivariant with the quadratic twist. Degree zero fails by weight. If a silent $\mathbf Q(2)$ is added to the coefficient, the request alone still needs degree one. Embedding the whole enlarged coefficient or surjecting to it requires degree three by the weight bound. The [two-circle construction](campaign63_strata_regulators.md#three-different-prices-and-a-fourth-weight) realizes it with the original cycle times the two ordered variable units. It is equivariant here since the circles and the ample hyperplane can be chosen over the rational base, and the involution acts on the graph axis by the named sign.

Thus additional composition helps a physical reading, while the coefficient and embedding prices have separate lower certificates. Losing the place label can still destroy the compatibility decision at one fixed prime.
