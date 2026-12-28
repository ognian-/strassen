# Which high-order bit can actually repair the signed face?

[Forecast](fiftysix/continuations.md) · [Real edits](campaign54_jones.md) · [Received lists](campaign55_contingent.md) · [Marked paths](campaign55_returndigits.md) · [Controller](fiftysix/returnface.py) · [Truth tables](../artifacts/campaign56/returnface.json) · [Monomial checks](../test_composition56_returnface.py)

A cubic corner, the exact repair of its readouts and the choice of a particular script have **minimum selector degrees one, two or three** depending on the obligation. This changes which digits of the return path can serve as decisions. It also distinguishes a whole received list from a single membership question about the list.

## Three different obligations

Use labels 6,7,11 of the small supplied chart. In this order let $a,b,c$ denote the three presence bits, changing the first bit fastest. On the active axes take heights $h=1/8,v=1/16,w=1/4$. Use the [prepaid translations](campaign54_jones.md#a-signed-obstruction-even-with-extra-freedom-at-the-start), including the correction as a second offer. Thus $u=1+v$, $q=(1+u^2(u^2-1))^2-1$, $H=\sqrt{1+4q}$ and $p=hv$. The two offers for the **input** $d$ are
$$
      d_j=\frac a{20}\left(\sqrt{4+\frac{2(H+juw)p+p^2}{q}}-2\right),
      \qquad j=0,1 .
$$
All other inputs keep the prepaid choices. Both offers already include the flag of edit 6. The positive scale is $2puw=17/4096$. Against the signed targets, direct evaluation of all fourteen original polynomials at all sixteen settings leaves errors only at reading 11. In units of that scale their values are
$$
                   -abc,\qquad ab(1-c).
$$
In particular choosing the second translation everywhere creates a new label on the two-edit face $110$ in $(a,b,c)$ order. The first translation alone always gets the zero mask right.

Use the same bits to activate the [three literal pooled edits](campaign55_contingent.md) 21,100,274 with live ranks 4 and 0 as the first and second offers. Consult their actual replayed bills. With rank 4 throughout, the bill is the desired corrected polynomial minus $abc$. The additional price for rank 0 instead of 4 is **exactly $b$**. Both ranks are legal throughout. Here are the three constraints on the selector $s(a,b,c)$.

| Obligation | Necessary and sufficient | Solutions out of 256 | Least degree | Attained by |
|---|---|---:|---:|---|
| All fourteen signed Jones readings | $ab(s-c)=0$ | 64 | 1 | $c$ |
| Also the corrected repair bill | $b(s-ac)=0$ | 16 | 2 | $ac$ |
| The exact prescribed branch | $s=abc$ | 1 | 3 | $abc$ |

The lower bounds follow by restricting respectively to $a=b=1$, $b=1$ and the whole cube, so hold both over the integers and in Boolean algebra over $\mathbb F_2$. The full enumeration reports all minima for the latter. In the first row the extent of the translation already depends on edit 6. In the second it is the **marginal price** which depends on edit 7. The previous one-corner minimum remains valid for minimizing where a coordinate actually changes. Forcing the selection bit itself to equal the changed-corner indicator is a stronger request. No new zeros were sought.

## Gray digits as candidate selectors

Rebuild the consecutive-mark path of length parameter $k$ using its actual integer numerator, reverse the edit bits and divide the gain from the zero-input path by $2^k$. Reduce modulo $2^{k+e}$ for $e=0,1$ and charge $e$ extra bits. In the second chart divide by the first odd weight at that precision. Apply reflected Gray order $Y\mapsto Y\mathbin{\mathrm{xor}}(Y\!\gg\!1)$. For each desired order 3, 4 and 5, take the first $k$ admitting a nonzero coefficient at that order, then the lexicographically first support and its highest such bit. Other inputs are zero. The test scans every earlier length and support, including cases with a higher nonzero term at the same length. Register $k$ counts the edits. It can differ from the paid width $k+e$.

| Chart | $e$ | First $k$ for orders 3, 4, 5 | Integer full differences | Numbers of lower terms over $\mathbb F_2$ |
|---|---:|---|---|---|
| Raw | 0 | 5, 7, 7 | −1, −3, 1 | 1, 5, 11 |
| Raw | 1 | 5, 5, 7 | 1, −1, −3 | 2, 5, 11 |
| Odd unit removed | 0 | 6, 7, 8 | −1, −1, 1 | 1, 5, 11 |
| Odd unit removed | 1 | 5, 6, 7 | 1, −1, −1 | 2, 5, 12 |

For instance at $k=7,e=0$ the two quartic examples have signed integer coefficients $-3,-1$. Their truth strings on supports $(0,2,3,4)$ and $(1,2,3,4)$ are respectively `0100101110110000` and `0110101001101110`. Inverting the Boolean difference transform, subtract all five indicated lower monomials by XOR and both leave the full product. This pays for five term evaluations and five XORs if no sharing is used. A dense installed lower table on four inputs costs 15 coefficient bits. The **corrected** product, with the last input high, selects the required script on both real cubes. Leaving the fourth input free realizes the additional enable bit of the repair experiment, where either the prescribed corrected policy is active or all offers at this site are disabled. It costs a separate enable in this interpretation.

Now **omit** those lower corrections and clamp the extra axes high in every way, feeding each increasing three-subset as $a,b,c$. Neither quartic works on even the weakest signed request, in any of the four charts. In contrast, the raw paid cubic `01100111` gets the signed face right but fails the bill. For the normalized paid quintic, six of the ten restrictions give all signed values, three also recover the bill, and none gives the exact branch. One legal restriction gives `00000101`, exactly $ac$. These tests are on the indicated first supports. They exhibit agreement, disagreement and the price of converting the observation. They give no equivalence between the ambient path arithmetic and the Jones equations.

## First losses on the five-ray strip

For $r=5,6$ use east, north, northwest, west and south and independent cuts $c_r=0,\ldots,4$. Begin with actual points $r u_i$. The origin has the required distance $r$ from every report, lies in the board and precedes them all. For a full band the opposite extrema force that origin. Only after this check assign the [unwrapped labels](campaign55_rayjoins.md) $n=\operatorname{index}(r u_i)+8r[i<c_r]$. Test whether $x^2y$ on the requested subset is given by one integer polynomial in $n$ modulo 625. Use Newton elimination for the panel and monomials with full row and column pivoting for the independent check. A monic polynomial vanishing on the selected sites bounds the required degree below the number of sites.

For the first band alone, cut zero needs all five to fail. Cuts 1 and 2 require the northwest and east requests and any two others. Cuts 3 and 4 use northwest and south in their place. One **actual address** 189 in the [pooled disclosure trial](campaign56_jointread.md) distinguishes all 32 masks using the five named edits there in ray order. Send the one-bit failure decision or install the corresponding 32-bit selector with the ordered list dictionary. On each minimal failed set, freeze all inputs outside it low and all but three within it high. In every case the remaining table is exactly $abc$. There are ten such choices at cut zero and twelve per displaced cut counting the designated failed set. They drive the Jones and repair scripts checked above. For the reverse test, programming just the all-five condition leaves three failed inputs unrepaired on each displaced cut.

At a displaced outer band the first two-report failure uses its northwest and east or south. No two-bit gate alone can reproduce the three-edit **exact** transcript with independent axes. It can serve the $ac$ obligation by designating these ports $a,c$ and letting $b$ remain the independent offer-price edit. A third enable is needed for $abc$. On the whole ten-site population there are also new three- and four-site failures across bands. For example $c_5=1,c_6=0$ yields the three-site trigger $261=1+4+256$. Here the three literal request bits alone drive the full signed repair, with no positive clamps. The same three sites at cuts $0,0$ admit a polynomial. The geometric centre never changes.

**Charge the questions.** On five or ten named masks, a single membership query needs three or four bits to identify its address plus one reply bit in a literal protocol. A fixed address in a shared tree needs no address transmission. An arbitrary pooled list needs eight address bits among 233 splits and one inspection, plus one bit to transmit the decision. Selecting a Jones input among 25 takes five address bits, and identifying the second script among two preinstalled choices takes one bit. These are separate channels. A complete answer list is never priced as a one-bit membership reply. The ordered five patch IDs take 55 bits with independent 11-bit fields. At the receiver a first-band decision may be installed by one of three different 32-entry maps, so two bits choose it, while naming the cut takes three.

For fair independent request bits and a disclosed seam, compute optimal membership queries by branching on each relevant index, dropping all triggers requiring it on the zero branch, erasing it on the one branch and retaining only inclusion minima. Stop on no trigger or the empty trigger. Optimize worst depth and mean separately, adding one query and combining child costs by maximum or half-sum. At radius five worst depth is five and the mean rises from $62/32$ to $68/32$. At displaced cuts mean minimizers ask one member of the mandatory pair first. For both radii, worst depth is six at $c_6=0$, eight at 1 through 3 and seven at 4. Mean minimizers at every displaced outer cut start with the new mandatory pair of its two-report failure. For example at cuts $0,1$ the mean is $912/256$, against $176/64$ at $0,0$. The totals in the archive count only relevant bits. All 25 two-band cases require the entire relevant support at worst and have integer degree equal to that support size.

## Which price stays bounded?

For **any length** with these seam changes there are at most $5\cdot2\cdot625$ request types by ray, displacement flag and radius residue modulo 625. The actual literal centre test still comes first, with the ordered origin available throughout on boards containing it. Maintain presence by type. The label and target residues are fixed by type, so obtain the whole polynomial decision on the retained set. For instance one can enumerate coefficient words of length 20 modulo 625 since $\prod_{j=0}^{19}(X-j)$ evaluates to zero everywhere modulo 625. One binary decision among the two installed scripts suffices on any nominated three-face. This finite bound is independent of the strip length. It prices neither an optimal type code nor an interpolating polynomial.

For **literal named requests**, a preinstalled list of positive conjunctions with OR as its final decision needs exactly one conjunction per minimal failed set. Any conjunction detecting a minimal failure has to use all its members and no others. At radii $5+625j$ choose the same original cut and repeat the five-site minimal failure, giving arbitrarily many such sets. Displacing the cut still leaves at least one within each of those bands. Even with repeated residues, exact single-site questions need unbounded worst depth. Ask for the common four zero sites from one such original band and leave the identical-value northwest sites on those bands independently selectable. The decision is their OR. An all-negative transcript tests them all. Literal site address widths grow as well. This separates a bounded contingent action alphabet, bounded storage by residue at fixed precision, and an unbounded price for discovering what to do on uncompressed holdings.
