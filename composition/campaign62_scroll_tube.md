# A normal tube still gives rows beyond the degree of the hypersurface

[Results](campaign62_scroll.md) · [LXI pole convention](campaign61_meridian_higher.md) · [Orders and actual lifts](../artifacts/campaign62/scroll_tube.json) · [Square certificates](../artifacts/campaign62/scroll_peel.json)

For $X=(F=0)\subset\mathbb P^5$ smooth of degree $d$, take a class $\alpha$ in $H^4(X,\mathbb Q)$ of type $(2,2)$ whose restriction to $X\setminus V(f)$ vanishes. Put $k=\deg f$ without a bound by $d$. For every $n\ge1$ and homogeneous $P$ of degree $2d-6+n(d-k)\ge0$,
\[
 \left\langle \alpha,\ \operatorname{Res}_X
      \frac{P f^n \Omega}{F^{n+2}}\right\rangle=0 .
\]
When $k>d$ the fixed pencil from LXI has no nonzero multiplier. The test above uses a normal tube over the support. It works for singular and reducible divisors. We require a proper divisor, with support understood set-theoretically.

## From the complement to the tube

Localization and duality identify the kernel of restriction with the image of $H_4(D)$ for the reduced divisor $D$ on $X$. This image equals the image from the disjoint union of smooth projective resolutions of its components. Indeed on taking the dual map out of $H^4(X)$, the image in $H^4(D)$ is pure of weight four by strictness. The kernel of restriction from $H^4(D)$ to the resolutions has lower weight. One direct verification uses the exact sequence of a proper modification with closed bad set $Z$ of dimension at most two and exceptional inverse image $E$. In the segment
\[
 H^3(E)\longrightarrow H^4(D)\longrightarrow H^4(\widetilde D)\oplus H^4(Z)
\]
the left group has weights at most three. A class pulled back from $X$ that is zero on $\widetilde D$ is also zero on $Z$. Indeed each two-dimensional component of $Z$ admits a generically finite proper cover in $\widetilde D$ by taking a general linear slice of a dominating component upstairs. Top-degree evaluations on these components suffice. This proves equality of the two kernels and hence the claim. Compare also [Voisin, Lemma 6](https://webusers.imj-prg.fr/~claire.voisin/Articlesweb/voisinhodge.pdf#page=15).

On a smooth resolved threefold the source is $H^2$ by duality. Polarization splits off a rational Hodge lift of type $(1,1)$ for $\alpha$. Thus it is a rational divisor class by Lefschetz $(1,1)$. Resolve these divisors and work with one smooth projective surface $S$ mapping holomorphically to $X$ with image in $D$. This step uses the dimension-four assumption. It gives rational representatives, without asserting an integral lifting theorem.

Pull the normal circle bundle of radius $\epsilon$ about $X$ back to $S$ and map it into $\mathbb P^5\setminus X$ by a smooth tubular chart. Its period of the ambient form divided by $2\pi i$ gives the requested integral. In local smooth frames $|F|$ is comparable to $\epsilon$ by normal transversality. As $f$ vanishes along the image of $S$, $f^n=O(\epsilon^n)$. Use two holomorphic and two antiholomorphic tangent directions on $S$, lifted at constant angle, and the angular direction. The angular derivative costs $O(\epsilon)$. In each antiholomorphic slot the $(1,0)$ component of the derivative vanishes at $\epsilon=0$ by holomorphicity of the map from $S$, giving a further $O(\epsilon)$ in each of the two slots. This is the factor that compensates the higher pole. The top form has size
\[
 O(\epsilon^{n+3}/\epsilon^{n+2})=O(\epsilon)
\]
in these parameters. A finite cover suffices by compactness, including at critical points of $S\to X$. The integral is independent of small positive radius and tends to zero. This proves the test.

## The degree-33 example above its pencil range

Use the [LXI residue reduction](campaign61_meridian_higher.md#one-pole-convention-for-all-the-tests) with $|h|=60-n(k-33)$ for $P=x^h$. For a term $x^e$ of $f^n$ the relevant equation at label $v$ is
\[
             h+e=32\mathbf1-v+33J,\qquad J\ge0,\quad |J|=n-1 .
\]
Each permitted reduction factor is nonzero. For fixed $e,v$ the existence of some such $h$ is equivalent to
\[
                 \sum_i\left\lfloor(e_i+v_i)/33\right\rfloor\le n-1.
\]
This test can only reject an individual term automatically when no other term or character cancels the reading, or when support is required for every character individually and that character has only this term in its row.

Here are [witnesses](../artifacts/campaign62/scroll_tube.json) at every degree requested. A single monomial survives all earlier orders and first fails at the displayed order, including for any rational vector in this orbit with all twenty entries nonzero. Its reduced support is only a coordinate arrangement, so these calibrate the tests, with no inference about the hardest reduced equation.

| Degree $k$ | 34–37 | 38–42 | 43–46 | 47–51 |
|---|---:|---:|---:|---:|
| First rejection for the supplied example |12|6|4|3|

For the indicated $n$ put $g=\lceil12/n\rceil$. Use $e=n(u,33-g)$ with $|u|=k-33+g$ and $nu_i\le32-v_i$ for a label with $v_5=11$. [The construction](sixtytwo/scroll_tube.py) picks the first such allocation and records $h,J$. At each lower order $l$ the last exponent $l(33-g)$ exceeds the largest available $33l-12$. At order $n$ the choice $J=(n-1)e_5$ works. No cancellation is possible since the monomial is unique and the row character identifies $v$.

### A stronger restriction for a common carrier at 34

If one section must carry **all** twenty characters, the first-order condition is termwise on each. There are 335 surviving degree-34 monomials outside $x_5^{22}S_{12}$, distributed as 240, 80 and 15 with final exponents 0, 1, 2. Enumerate weak compositions in five variables in the two bands of final exponent $0,\ldots,10$ and $11,\ldots,21$. Within a band only the total available in the first five slots changes. After an empty list no higher final exponent in that band can survive, since an extension of a survivor in any of the first five slots still survives.

Even allowing cancellations among all twenty labels, four passes of square rows leave respectively **260, 150, 125, 105** explicit terms outside that tail. The [peeling code](sixtytwo/scroll_peel.py) records [witnesses up to rotation](../artifacts/campaign62/scroll_peel.json). For each target $b$ require $2b$ to have just one ordered decomposition among the current explicit terms. For every other candidate sum $e=32\mathbf1-v+33J-h$ with nonnegative entries reject the witness if $e$ is an explicit pair sum, $e_5\ge44$, or some explicit $b'$ fits under $e-22e_5^{\rm unit}$. These are exactly the three possible competing sources including one or two freely chosen tail terms. For speed the six integers occupy separate bytes, all nonnegative operands at most 68. A negative coordinate in a subtraction is detected by the high bits, since the first borrow necessarily sets its own high bit. The same row proof applies to the five rotations under $v\mapsto16v$.

For a common section we can forbid cancellation between different labels. Restricting the competing shifts to the same $v$ removes the five rotations of $(0,14,7,8,5,0)$. Every one of the resulting **100** explicit terms has some first-five exponent at least 31 and last exponent at most one. Nothing has yet restricted the tail after $x_5^{22}$. An exploratory first-order continuation for a single weighted vector still had unresolved blocks. All the following conclusions assume that the **same equation** passes the rows separately at all twenty labels.

### No converse even when tests exist

Any $f=\sum_i x_i^{33}q_i$ with the $q_i$ homogeneous of degree $k-33$ passes every available order. Each term of $f^n$ already contributes at least $n$ whole 33s, above the budget $n-1$. For $k>33$ these sections form a base-point-free system on $X$. A general member is smooth by Bertini, and by weak Lefschetz its $H^2$ comes entirely from the ambient variety. It carries no nonzero primitive class. For specific reduced singular false positives at 36 through 50, use the [two-term clock controls](campaign62_scroll_binomial.md#a-sharp-distinction-within-one-and-the-same-section). The floor obstruction is then automatic at each order, even though the link test excludes the exceptional orbit.

Conversely, on the [genuine single-lift equation](campaign61_single.md), all $6,21,56$ monomials of powers one through three give **no** available row by the same floor test. The price 51 leaves exactly these three orders. Changing a coefficient without altering the exponents likewise leaves these readings empty. No local recovery of the sign or of the equation follows. The [complement and graph arguments](campaign61_scroll_graph.md) supply the positive support information separately.

## Exact answer for all the tube equations at degree 34

At degree 34 the common tests of **every** available order are equivalent to the following form, with indices modulo five in the second sum.
\[
 \boxed{
 f=\sum_{i=0}^5 x_i^{33}L_i+\sum_{i=0}^4 b_i x_i^{32}x_{i-1}^2,\qquad
 b_i b_{i-1}=0 .
 }
\]
Here the $L_i$ are arbitrary linear forms. Thus a five-cycle on the support of five coefficients survives the entire nonlinear system. All exclusions need orders at most twelve. Adding a multiple of the Fermat equation by a linear form does not change this description. Sufficiency means passing the tube tests, without any sufficiency assertion for geometric support.

### Eliminating a lowest exponent in one group

Start with the 100 explicit terms above and the unrestricted tail. Within the tail let $r$ be the lowest occurring exponent of $x_5$, and suppose $22\le r\le32$. Set $n=\lceil 12/(33-r)\rceil$. For every degree-34 monomial $x^b$ in this exact layer some $v$ gives
\[
           nb+v\le32\mathbf1+33(n-1)e_5.
\]
Here and below $e_i$ denotes a unit vector. The [finite check](../artifacts/campaign62/scroll_peel.json) enumerates every weak composition of $34-r$ into five parts and records counts by the first successful label. There are $\binom{38-r}4$ checks at each layer. The orders from $r=22$ through 32 are
\[
                          2,2,2,2,2,2,3,3,4,6,12 .
\]

Choose $b$ exposed by a strict maximum of some linear functional on the actual finite support in that layer. The term $x^{nb}$ in $f^n$ at last exponent $nr$ can arise from the layer only by repeating $b$. We show this is also the only possible contribution to the row with
\[
                       h=32\mathbf1+33(n-1)e_5-v-nb .
\]
If a different $J$ moves $p$ of the $n-1$ units away from axis 5, the required exponent there becomes $E=nr-33p$. A product with at least $n-p$ tail factors has exponent at least $(n-p)r$, strictly larger than $E$ when $p>0$. A product with fewer such factors has exponent at most
\[
             34(n-p-1)+(p+1)=33(n-p)+n-33<E
\]
since $n(34-r)<33$. For $p=0$ equality therefore requires all factors in the lowest tail layer. The nonzero coefficient at its chosen vertex contradicts the tube test. This leaves only terms with last exponent at least 33 in the tail.

Now group by the dominant first-five coordinate $i$ and use the same test. First eliminate exponent 31 in every group, then treat 32. For $r=31$ every candidate has a witness with $n=3$. For $r=32$ every candidate except $x_i^{32}x_{i-1}^2$ has one with $2\le n\le6$. These checks on the fourteen possibilities at $i=4$ and their [witnesses](../artifacts/campaign62/scroll_peel.json) suffice by rotation. The exceptional term does not prevent choosing an exposed maximum among the others if any occurs. Give the strictly larger $i-1$ exponent of that exceptional term a negative weight and break ties generically. In the preceding upper bound on a competing product replace $p+1$ by $3(p+1)$, since the non-dominant factors now contribute at most three each on axis $i$. The required inequality is $n(34-r)+2(p+1)<33$, valid in these ranges. Thus only the displayed terms and the ordinary diagonal multiples can remain.

### A uniquely determined mixed quintic

Suppose two adjacent extra terms occur. Rotate them to $i=4$ and $i-1=3$. Use their multiplicities two and three respectively. The [row](sixtytwo/scroll_peel.py) at order five has
\[
 e=(0,0,6,100,64,0),\quad v=(16,25,4,31,1,22),
 \quad J=(0,0,0,3,1,0),\quad h=32\mathbf1-v+33J-e\ge0 .
\]
For any competing product subtract 33 on the dominant axis of each of its five factors. Each diagonal factor contributes one unit somewhere. Each extra factor at $i$ contributes $-e_i+2e_{i-1}$. These signed sums in $[-5,10]$ must agree mod 33 slotwise with the displayed one, hence agree exactly. The value $-2$ at axis 4 requires at least two of that extra term. Then the value $1$ at axis 3 requires at least three of the other extra term. All factors are accounted for. Thus the sole possible coefficient is $10b_4^2 b_3^3$, with nonzero reduction multiplier. This proves the cycle constraint.

Order five is sharp for this adjacency test. Let $c_i$ count uses of the extra term on axis $i$, with $\sum c_i\le4$. Ignore each diagonal factor after charging one whole 33. Relative to $c_i$ the extra terms contribute
\[
                  \left\lfloor (v_i-c_i+2c_{i+1})/33\right\rfloor.
\]
A negative floor requires $v_i\le3$, possible in at most one slot since the labels are distinct, all congruent mod three and prime to three. It equals $-1$. Then $c_i\ge v_i+1$ and $v_{i-1}=33-2v_i$. The preceding floor is at least one unless $c_{i-1}\ge3$, which would already require at least five terms. Thus every such polynomial passes orders one through four, even with adjacent coefficients. The [independent test](../test_composition62_scroll.py) runs all multiplicities through five and checks all 32 supports.

### Why there are no further equations

Conversely for any product of degree-$34$ terms as displayed, each ordinary diagonal factor has contributed a whole 33. Ignore its extra unit since increasing an exponent cannot decrease the floor sum. The remaining active pairs $(i,i-1)$ are disjoint. A multiplicity $c$ of an extra term contributes at least $c$ to the sum of the two relevant floors. After subtracting $c$ the difference is
\[
 \left\lfloor\frac{v_i-c}{33}\right\rfloor+
 \left\lfloor\frac{v_{i-1}+2c}{33}\right\rfloor\ge0 .
\]
For $c\le v_i$ this is immediate. Otherwise write $u=c-v_i>0$ and use that $v_{i-1}+2v_i$ is a positive multiple of 33. The sum is then at least $-\lceil u/33\rceil+1+\lfloor 2u/33\rfloor\ge0$. Every product therefore exceeds the available $n-1$ floor budget. No cancellation is needed.

This also makes the converse failure robust inside the remaining templates. Fix any of their five-cycle coefficients with independent support. Varying the diagonal linear forms gives a general smooth divisor by applying Bertini to the base-point-free span of the fixed sum and all diagonal multiples and normalizing the coefficient of the fixed sum. Thus the obstruction beyond the tube must distinguish special members of these families.
