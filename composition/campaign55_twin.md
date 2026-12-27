# LV · A joint takeover can move the maximum without a joint score event

Use [the LIV purchase experiment](campaign54_fox.md) with **both** forced positions $a,b$ bought and upgraded. Keep the 18 mandatory magnitudes, 104 banks, seven purchases, two arbitrary purchase losses, old bank fallback on a loss, no double count and the fifth-to-first guarantee. Each gain $g_i\ge1$ and price $t_i\ge0$ can be different. The surviving magnitude is
\[
g_i W_i=g_i\big(|R_i|+t_i C(\sigma_i(x-y))_+\big),
\qquad \sigma_i\in\{1,-1\}.
\]
Here $C=D(1,0,0)$ and $D,P$ are first and fourth mandatory magnitudes. Switching the derivative sign allows the other side. The raw derivative budget uses $t_i=t|\partial_x R_i-\partial_y R_i|/C$. The old optimal score is $p$. Define $M_i=\max W_i/P$ on the square.

## No first joint change of optimum

For all 667 bans the reoptimized guarantee is exactly
\[
\boxed{\min\left(p,\,(g_aM_a)^{-1},\,(g_bM_b)^{-1}\right)} .
\]
Thus **no** parameters change the guaranteed score while leaving both single-upgrade optima unchanged. This obstruction also holds for arbitrary derivative sides chosen independently. The [pre-outcome concern](fiftyfive/disclosure_protocol.md) about the two permitted losses was justified.

* Removing both purchases at the old worst point leaves four mandatory values strictly above $pD$ and an available bank with no optional above it. This caps every modified plan by $p$.
* Any old winning plan contains both labels. Whenever $D$ stays top the numerator can only increase. If an upgrade $i$ passes $D$, the fifth magnitude is at least $P$, since that upgrade and the four leading mandatory rows remain. This gives the matching lower bound.
* Suppose $(g_iM_i)^{-1}\le p$. At a maximizer of $W_i/P$ the upgrade is strictly above $D$ because $P/D>p$. There are exactly three mandatory readings strictly above $P$ and at most one optional, position 1, **before** the upgrades. Choose an old bank without 1. Erase the other upgrade, erase 1 if purchased, and otherwise fill the second loss away from $i$. The fifth is $P$. The second loss is essential to this simple exclusion whenever 1 is high and purchased.

For a fixed old winner this also characterizes equality. Keep the old minimizer with its old bank and loss conditions if the first bound binds. For each binding upgrade $i$ also take its entire maximizing locus, retaining $i$ and requiring every other live optional magnitude to be at most $P$. This condition uses the upgraded value for the other purchase if live and the ordinary bank value if lost. A simultaneous tie above $D$ cannot realize the upper branch as there would be two live upgrades and three mandatory readings strictly greater than $P$. At a score switch take the union of the applicable loci.

[Rechecking the contacts](fiftyfive/twin.py) recovers the positive-side points, five fourth-order segments and isolated switches from LIV for these four rows. With negative side the fourth-order vertex orders for 15, 23, 26, 35 are respectively $(45)$, $(1,45)$, $(1,32,45)$, $(45)$. All three new-side changes are isolated, at approximately $14.455149$ on 23 and $33.664540,44.362303$ on 26. The [archive](../artifacts/campaign55/twin.json) separates orders 1 and 4, both signs, 2,588,383 old winners with repetitions and 10,800 literal loss and gain tests. Each envelope breakpoint is reconstructed by intersecting the two vertex lines. Tied vertices exhaust the possible hull by convexity on order cells. Splitting their entire chord at every signed comparison with a possible affine numerator tests each open piece and each endpoint, including optional position 1. Hence the score proof applies also at transitions.

## First simultaneous maximum

A different question **does** require joint geometry. Give both upgrades the same gain, price $t$ and orientation, with the normalized derivative. Define $J$ as the maximum of $\min(W_a,W_b)/D$, and $E$ as that maximum restricted to $|R_a|=|R_b|$. The least gain for both retained values to reach or pass $D$ somewhere is $\max(1,1/J)$. For them to be equal maxima at or above $D$ it is $\max(1,1/E)$. Visibility at an unspecified point is an existence test on the square. For an unknown side, take the worse gain, allowing the witnessing point to depend on that side.

| Pair | Both pass, $t=0$ | Equal top, $t=0$ | Both pass, blind $t=100$ | Equal top, blind $t=100$ |
|---|---:|---:|---:|---:|
| 15,23 | 28.5363 | 40.0545 | 7.4852 | 40.0545 |
| 15,26 | 12.6635 | 13.1924 | 7.4852 | 13.1924 |
| 15,35 | 17.1917 | 40.3066 | 7.4852 | 8.0314 |
| 23,26 | 28.5363 | 47.2526 | 7.1845 | 47.2526 |
| 23,35 | **33.6141** | 40.5953 | 7.1845 | 7.4084 |
| 26,35 | 17.1917 | 20.6862 | 7.0083 | 20.6862 |

The individual onsets for 23 and 35 are only 28.5363 and 17.1917. The peaks do not coincide. For 15 and 26 on the negative side the joint optimum is itself a tie on the interval from $27.8569\ldots$ to $82.5666\ldots$ in $t$, strictly later in gain than either single onset in its interior. Intersect each top polygon with $R_a=\pm R_b$. Within each resulting piece the smaller magnitude has a fixed label and its positive-part augmentation is convex. The two cuts only intersect where both raw readings vanish. Such a point is unnecessary for the maximum since on either tie line the numerator is convex along the full segment, and along each open sector an interior apex can be bounded along that line. Thus polygon corners and cut endpoints suffice for $J$ and only tie endpoints and tied corners are needed for $E$. Each gives an affine line in $t$ after division by $D$. Take the upper hull. The pair rows in the archive index lexicographically sorted primitive homogeneous points from this construction, then list tied indices and the two envelopes. Entries give the onset in $t$, vertex index and reciprocal at the onset. Rational outputs printed as integers are floors at scale $10^{18}$.

## What to buy before the side is known

An optional derivative has no positive value for the **score** at fixed gains. Both $M_i$ increase weakly with price. It can strictly improve **visibility** even in advance, as the $15,35$ and $23,35$ ties show. For every row, $M_i^-(t)>M_i^+(t)$ for every positive $t$. Check the difference at all vertices of the two envelopes in parameter space and the slopes on the last ray. This survives row-dependent conversion to raw derivative prices. Consequently, when a common side is adversarial, advance disclosure has zero worst-case score value even if choosing which of two compulsory upgrades carries an extra derivative. Optimize for minus, which is worse for every action.

An average over sides changes the answer. With no bans, gains both 100, and one compulsory normalized derivative at $t=100$, the score matrix is

| Side | Attach to 15 | Attach to 26 |
|---|---:|---:|
| Plus | .018169480039 | .017404209826 |
| Minus | .005563331656 | .006629051529 |

The blind optimum changes from 26 to 15 when plus has probability $.582045681756\ldots$. The tie is the minus advantage of 26 divided by the sum of the two winning margins. Informing the buyer is strictly valuable for every interior prior. This is the same prior-sensitive decision as in [digit coding](campaign54_sender.md), while a change from peak visibility to guaranteed score removes the joint obstruction. Replacing the forced positions, protecting them against loss, or treating a derivative as a second independent reading would change the experiment.

Replay with `python -B -m composition.campaign55 twin` and `python -B -m unittest test_composition55_twin`.
