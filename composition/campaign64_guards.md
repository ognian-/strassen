# Six primitive closure readings and a cheaper role for the guards

[Old eleven](campaign63_guards.md) · [Knot control](campaign27_recovery.md) · [Exact cone and product checks](sixtyfour/guards.py) · [Prices](../artifacts/campaign64/guards.json)

The subject is a nonempty reduced word in the marked free group of LXIII. Know its two end letters. Each absolute trace comes from a cyclically reduced return. A proper power is unreadable. Allow **one missing position in total**, including a possible proper power, and one arbitrary wrong surviving scalar. The missing position can be adversarial even if all returns are primitive. Fix the probes before seeing the readings.

**Six probes are necessary and sufficient.** Keep common positive one-letter guards $a,b$ chosen to make $W a g$ and $h b W$ reduced. Between them insert each of

`gggh gghh ghGh ghhh gHgh gHGh`.

This costs 36 appended letters for six attempts including both guards. For the earlier five-letter core requirement use the first six of

`ggggh ggghh gghgh gghGh ggHgh ghggh ghghh`.

The seventh buys a second erasure, e.g. one additional to a forbidden power. Every triple passes the same four-corner certificate (the second list can also be checked by the formula below). At most one proper power occurs. For the four-letter cores use the [period argument](campaign63_guards.md#only-primitive-returns-can-be-read) on $m-2$ consecutive common letters. This meets $2m/3$ already at $m=6$, and the core-five case is the old bound. Within the fixed first/last common-core design four is the least uniform core length just by counting, since three letters allow at most three such cores.

## Why three clean readings suffice

In trace order the unknown is $U=bWa$. Let $I$ be the attracting interval of $b$ and $J$ that of $a^{-1}$, from `poly_complex` Theory 133. The four intervals for $g,G,h,H$ have endpoints $(6,7),(-3,-2),(18,19),(9,10)$ divided by four.

Each generator takes the exterior of its opposite interval strictly inside its own. Check infinity and both endpoints, with the pole interior to the opposite interval. Hence $U$ takes the exterior of $J$ inside $I$ and its pole lies in $J$. Divide by $U_{21}$ so the denominator is $z-y_0$ with $y_0\in J$. The normalized matrix lies in the convex hull of
\[
 \begin{pmatrix}x&-xy\\1&-y\end{pmatrix},
 \qquad x\in\partial I,\quad y\in\partial J .
\]
Indeed express $y_0$ by barycentric weights at the two endpoints. In the summand whose denominator vanishes at one endpoint take $x$ equal to the value of the map at the **other**. This matches the numerator at both endpoints. Split each such $x$ across $\partial I$.

Each signed trace is congruent to $\pm2$ modulo seven with common sign, since both generators reduce to $-I$. Absolute readings therefore determine signed readings up to a common reversal. Choose one lift. For a core $S$ the normalized trace at a corner equals $(1,-y)S(x,1)^t$. This never changes sign on the rectangle since $S$ maps $I$ strictly into the $g$ interval disjoint from $J$. Hence two solutions with the chosen lift have $U_{21}$ of the same sign.

For three cores take the signed column-deletion minors $(A,B,C,E)$ of their three flattened row-major matrices, alternating starting positive. The kernel for the trace measurements is spanned by the **transpose** of the reshaped cofactor vector. The derivative of determinant along this direction on a corner is
\[
 Ex+Bxy-C-Ay .
\]
On every triple the four values have one strict sign. This also proves rank three. Two distinct determinant-one solutions would force the derivative to vanish at their midpoint since determinant is quadratic. But its normalization still lies in the same convex hull. This proves projective recovery, hence word recovery by freeness. Two candidate decodings must agree on at least $6-1-2=3$ positions.

## A lower bound even with arbitrary fixed legal suffixes

Select two distinct tested words $P,Q$ closing the given ends. Take a long reduced block $V$ with those ends and an internal delimiter appearing once, for example a run of $g$ longer than every suffix plus both short end pads, shielded on both sides by $h$. Choose the pads to avoid cancellation. Compare
\[
 V P V Q V,\qquad V Q V P V.
\]
Appending either $P$ or $Q$ gives cyclic rotations, so two readings agree. All tested closures are primitive. A repeated word would repeat the delimiter, hence would have to repeat three times and all three intervening words would have to coincide. This would give $P=Q$. If the two positions use the same suffix, introduce an auxiliary distinct legal $Q$ instead. The histories are different by the same delimiter argument and have equal length. For any panel with at most five probes, erasing one disagreement leaves at most two, split between the two errors to give a common record. Seven are necessary with two freely chosen losses. The lower bound charges fixed panels and adversarial losses. An automatic forbidden power as the **only** possible loss has less adversarial freedom.

On the pure three-braid subgroup the [six genuine knot closures](campaign27_recovery.md#a-deletion-and-a-wrong-answer-together) of total crossing length 28 already work without the extra full twist. With two charged pure guards use determinant on $W a S_i b$ and rotate to $b W a S_i$. The two guards cost four crossings per attempt, giving a concrete implementation at 52 before cancellation. The prefix $b W a$ is pure. The whole tested braid has the required three-cycle permutation. The late [suspect address](campaign27_recovery.md) still buys no saving if every pair can be named only after installation. For the full signed pure matrix image six is necessary by the [two-probe obstruction](campaign26_knots.md). We use that lower bound on the full pure domain only.

## A finite loss law, including overlapping legal starts

For the additive comparison allow the substitutions `ggghh` and `gghgh` at an announced set $S\subseteq\{1,\ldots,n-4\}$. No proper nonempty suffix of **either** word is a prefix of either. Thus every occurrence remains isolated even after a replacement. No new allowed occurrence can arise, since it would overlap a replacement still present in one of the two forms. A subject with $k$ allowed occurrences has a Boolean cube of exactly $2^k$ histories. In each class forbid one of the two words everywhere on $S$.

For an exact class count start a vector of ones at the four first letters. Pass along $n-1$ ordinary adjacency steps $A_{ij}=[j\ne i^{-1}]$. At each allowed start one may additionally jump forward **four steps** by the matrix $-E_{g,h}$, summing incoming vectors before proceeding. Sum at the last layer. This is inclusion-exclusion over disjoint forbidden words, with adjacent end-to-start overlaps of length one automatically zero. Fixed ends are obtained by changing the initial and final vectors. For uniform reduced inputs the expected log class size in bits is **$|S|/162$**, since there are two words out of $4\cdot3^4$ at every position. The primitive observer erases none of those bits. The bilateral difference on the full shift gives another reverse failure. A periodic output of period $n$ lifts at period $n$ exactly when the period sum vanishes modulo $b$, and otherwise the least multiple is $n b/\gcd(b,\text{sum})$ for a primitive output. Equal exponential growth does not see either finite charge.

## Retained Strassen products for arbitrary surrounding galleries

Use the same [physical products and rational linear reuse](campaign63_guards.md#returning-the-guards-to-the-seven-purchases). Start with all seven or erase any one. Record $(e,M,v)$, initial loss, set of later visited chambers, and current chamber in $S_3$. The stock is the rational span of the initial survivors and all products in $M$. For every continuation the fresh price is exactly the rank increase. Each added multiplication contributes at most one dimension and an independent extension by actual rows attains the bound. Right reflection updates the chamber **before** its products enter. This proves the search closes after finitely many states without imposing a word limit.

For any future spelling of complete braid blocks, compare the cost of the two next choices. At a fixed stock and position a shared suffix adds the same rows to both candidate unions but can eliminate a strict preference. With the full initial stock, `sssts` and `ssstss` leave exactly the same visited chambers and span. The next `sts` versus `tst` costs 0 versus 1 in the first case and ties in the second. Knowing the incoming span alone fails. With a compulsory final purchase of **every** chamber all preferences vanish. A compulsory return inventory at the identity alone is different.

| Final obligation | Individual move prices | Relative braid prices | Individual braid prices | Relative move prices |
|---|---:|---:|---:|---:|
| None | 12 | 4 | 11 | 11 |
| Identity stock | 11 | 4 | 10 | 11 |
| Every chamber | 1 | 1 | 1 | 1 |

Entries count distinguishable states for every suffix in the named alphabet. Compare the price of extending versus stopping immediately, including the final obligation in both. Relative observations subtract the two next extension prices after any common prefix. This comparison does not append another common suffix to both alternatives before the subtraction. From one common class refine by these observations and the two successor classes. Induction gives equality through each depth, and equality at stabilization gives equality forever. All partitions stabilize by depth two.

There are 688 reachable records, 18 actual spans and 43 span-position pairs. To compare spans exactly record membership of all initial rows and of all complete chamber lists. These are all the possible generators. Even arbitrary individual move prices cannot recover the span, by $12<18$. Conversely such a price record determines every braid comparison by adding consecutive differences, and even the two-step experiment suffices to determine its entire future. This separates deciding the next purchase from reconstructing the installation.

## A single bit for the preferred braid in arbitrary surroundings

Now ask a stronger question. Describe the initial record **before** the rest of the gallery is known. After receiving arbitrary words $u,v$ choose the cheaper of $u\,sts\,v$ and $u\,tst\,v$, with either accepted on equality. This allows both additional prefixes and suffixes, as opposed to just observing successive block prices. Can a message smaller than the full comparison record suffice?

[Evaluate all surroundings](sixtyfour/_surround.py) on the individual move-price machine above. Write $c_a(i)$ and $T_a(i)$ for the price and next state of letter $a$. Starting at the zero vector, prepend arbitrary letters by $f(i)\mapsto c_a(i)+f(T_a i)$. With no final obligation this closes at eleven suffix price vectors. For each vector prepend `sts` and `tst` and subtract the two results. Prepending to both sides together now merely pulls differences back by $T_a$. Close again. There are exactly **six** comparison vectors. Both closures are exact because the initial vector and every transition are included. Identical counts hold for compulsory identity inventory.

There are **eleven** distinct per-state answers to these six signed price questions. But for the actual decision, join two states only when some comparison demands strictly opposite choices. The graph is precisely $K_{3,3}$ plus isolates. In the archived numbering its shores are $1,4,5$ and $2,3,7$. All nine conflicts already occur at the empty surroundings. A single bit naming the shore, with either assignment fixed for isolates, is necessary and sufficient. Given the later comparison, in each color take the unique strictly required answer if present. This is safe because there are no internal edges. Compulsory purchase of every chamber removes all conflicts.

Even knowing the retained span for free, that bit can be necessary. With the full initial seven, `st` and `stts` visit the same set including the initial chamber. The first requires `tst` and the second `sts` on the next undecorated choice. Exactly three of the eighteen spans have such conflicts. This sharpens the earlier example of a strict price becoming a tie.
