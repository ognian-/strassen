# LIX · A second tariff and repeated cyclic blocks

[Prediction](fiftynine/tariff.md) · [Calculation](fiftynine/tariff.py) · [Exact margins](../artifacts/campaign59/tariff.json) · [Checks](../test_composition59_tariff.py)

## An exact boundary for the two flag fees

Use the [3,012 weighted tuples](campaign58_horizons.md#retaining-two-bits-at-different-times), with first price $\alpha$ for one binary predicate of ranks at up to two passed sites. After buying it, a single later bit at any passed site costs $\beta$. Prices are nonnegative in units of one ordinary probe. Buying a second bit requires buying the first. The exact region of strict improvement over the best no-flag bill is
\[
  \boxed{\quad187489\,\alpha<\max(10289,\ 15169-177200\,\beta).\quad}
\]
The only break is $\beta=61/2215$. This describes when the flags are worth buying, without requiring the same optimum order at every point inside that region.

Probe $1,2,3,4,5$ in a cheapest order to five passes. Exactly $M=187489$ maps remain and one more ordinary probe suffices. Together those charges achieve the no-flag total of 71,823,655,907. At that node ask if either of sites 2 and 3 has rank zero. Each yes certifies acceptance and saves the ordinary probe. There are 10,289 such maps. On the other 177,200 maps one can additionally ask if site 4 has rank zero. This certifies 4,880 further successes. These policies supply both affine bounds.

For necessity every fixed policy has affine price. Thus it suffices to prove no improvement at $\beta=0$ and at the break, with $\alpha$ on the displayed boundary. Interpolate, then use monotonicity on the horizontal branch. Use the same 21 orbits of first-purchase histories as in LVIII. If a measured site is reached at all before either purchase, only a pass can continue. Replace the ordinary probes up to the first purchase by a cheapest order reaching the passed set. This leaves every future option unchanged.

Let $g$ be the [earlier whole-rank lower margin](../artifacts/campaign58/horizons.json) for this orbit in units of $1/M$ at equal price $Q/M=10289/M$. Write $\beta=b/c$ and $\alpha=A/M$ at an endpoint. With $n$ maps entering this first purchase, the second is purchased on at most $n$. Thus a lower margin in units of $1/(cM)$ is
\[
             cg+((A-2Q)c+bM)n.
\]
Use that bound away from five passes except where inconclusive. The latter is the four-pass case $1,2,4,7$ with pair $1,2$. Recompute the decision recursion there by giving the buyer all ranks for each purchased bit. In a disclosed cell stop for a forced decision, or use one ordinary probe followed by its passing child, or buy the newly priced single-site disclosure if still available. A purchase charges the full cell mass and sums the resulting children. The exact lower margins are positive at both endpoints. Five-pass singleton purchases also pass the full-disclosure test.

At five passes with a pair, giving away ranks is **too generous**. At the break and pair $2,3$ or $2,4$ the full-disclosure margin is $-88,467,809,584$ in those scaled units. The true two-bit margin is exactly zero. To compute it, partition maps by the first pair of ranks. A branch plan is accept, reject, ordinary probe, or any of the seven bipartitions of any one passed site's four possible ranks with one of those three decisions on each answer. In each first cell a wrong verdict makes the plan infeasible. Keep each plan's vector of total costs over first cells. Remove dominated vectors. For each pair of remaining plans, use the cheaper legal plan independently on each first cell. That selection **is** the first bit. This exhaustive binary search gives zero at both tight pairs and both endpoints, with strictly positive margin at $1,2$. The later question changes the threshold only if its tariff falls below the break. Whole ranks for a bit would predict a false improvement even at the break.

## When several Jordan blocks share a single correction

Retain the [seven separate tags](campaign58_horizons.md#beyond-diagonal-rescaling-in-the-seven-tags) and rational operations, allowing arbitrary bilinear refactoring within one tag. For a $k$ by $k$ rational matrix $B$ count elementary divisors as follows. For each irreducible $f$ count all its primary blocks if $\deg f>1$, and only blocks $f^j$ with $j>1$ if $\deg f=1$. Let $m(B)$ be the largest of these counts, zero when none contribute. Then
\[
                     \pi(B)=\operatorname{rank}(I_k,B)=k+m(B).
\]
Here rank denotes two-slice tensor rank.

First $\pi(B)-k$ is the least rank of $B-D$ for a rationally diagonalizable $D$. A decomposition into $k+r$ bilinear terms gives $k$ of them that span on both long legs and have nonzero identity-slice coefficients. This follows by Cauchy–Binet on the identity. Choose $D$ diagonal in the corresponding first-leg basis with entries the ratios of second to first coefficients. In $B-DI$ those $k$ terms cancel, leaving rank at most $r$. The converse expands $D$ in its eigenbasis and adds a rank decomposition of the error to the second slice.

For necessity put $E=B-D$. A root $\lambda$ of a nonlinear rational irreducible is absent from the spectrum of $D$. Over a splitting field $E$ is injective on the $\lambda$ eigenspace of $B$. Its dimension counts the associated blocks, since the base has characteristic zero. For a rational root let
\[
    W=\ker(B-\lambda I)\cap\operatorname{im}(B-\lambda I),\qquad
    T=\operatorname{im}(D-\lambda I).
\]
The dimension of $W$ counts exactly the nonsimple Jordan blocks at this root. Its projection modulo $T$ lies in the projection of $\operatorname{im} E$. And $E$ embeds $W\cap T$ into $\operatorname{im}E\cap T$, since there $E=-(D-\lambda I)$ and $T$ is complementary to the kernel of that map. The two charges add to at most $\operatorname{rank} E$. This recovers every required lower bound simultaneously.

Conversely distribute the charged primary blocks into $m(B)$ groups, at most one for each irreducible in a group. Coprimality makes each group cyclic. Change the last column of a companion presentation to a polynomial with distinct rational roots, costing at most one per group. Uncharged rational lines already split. The maxima count repeated primary obstructions even when their individual block lengths differ.

In the notation of LVIII and $Q=P^{-1}$ the price at retained coordinates $K$ with $|K|=k$ becomes
\[
 7k+3\operatorname{rank}(I_k-P_{KK}Q_{KK})+2m(P_{KK})+2m(Q_{KK}).
\]
At full size the last two charges coincide by inversion. At six positions, three repeated size-two Jordan blocks at the same nonzero root cost 54, but three at distinct roots cost 46. Three repeated copies of one irreducible quadratic again cost 54. Repeated scalar blocks cost 42. The [triangular and conjugated charts](campaign58_horizons.md#beyond-diagonal-rescaling-in-the-seven-tags) still have the same full cost 18 and respective one-coordinate prices 7 and 10. A retained coordinate of an inverse need not invert the retained coordinate. Further sharing across tags is outside this calculation.

A direct common lesson is that the full cost can depend on the *worst simultaneous obstruction* even when each part has a small private repair. The flag problem additionally shows why treating a shared predicate as a whole coordinate may fail close to a price boundary.
