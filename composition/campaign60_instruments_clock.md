# LX · Recovering a hidden clock between byte decisions

[Questions](sixty/instruments.md) · [Graph, action and phase checks](sixty/instruments_clock.py) · [Records](../artifacts/campaign60/instruments_clock.json) · [LIX public cycles](campaign59_publicgaps.md)

## An unknown list of changing positive cycles

Use the [mixed grammar](campaign54_lagproof.md#contract) at fixed chart with known total byte length $n$, without pad, reset, initial advice or revision. The offline encoder keeps widths 1, 2 and 4 across every boundary. The online encoder sees the current byte or also the next one and must see its whole record. Measure excess in body bits against full-information optimization on this same input.

Permit a hidden partition into $J$ intervals of three kinds.

1. In a cycle interval the positives follow any one [LIX predicted orbit](campaign59_publicgaps.md#the-physical-question) in any phase. Each positive is preceded by 0, 1 or 3 zeros independently. The interval ends on a positive.
2. An arbitrary uninterrupted zero run has no prescribed length.
3. An isolated arbitrary byte can account for an exception.

Neither the boundary dates nor even $J$ are sent. There is a legal encoder with excess at most $\rho n+500(J+1)$ under each of the following prices. Thus with a sublinear bound on $J$, allowing at least one interval, the exact limiting worst-case rates are

| Chart | No preview | One more visible byte |
|---|---:|---:|
|Line|457/64|215/61|
|Square|29/4|18/5|

These are the public-orbit maxima even with the phase and switches concealed. In the preview column the upper strategies refuse pairs starting on a positive. The lower bounds are attained by the earlier public games allowing those pairs.

For comparison the [unrestricted floors and ceilings](campaign58_preview.md#6-one-visible-byte-hidden-rivals-and-pending-changes) remain $[201/28,29/4]$, $[147/40,369/100]$ on the line and $[651/88,15/2]$, $\{18/5\}$ on the square, in table order. To force the three open floors against this particular encoder, a sequence must have asymptotic minimum interval density at least respectively
\[
           \frac{17}{448\cdot500},\quad
           \frac{367}{2440\cdot500},\quad
           \frac{13}{88\cdot500}.
\]
This follows by subtracting the rates. The constants are conservative. The result excludes even arbitrarily long zero slabs as a source of the missing gap when changes really are sparse. It does not settle the effect of hidden comparator states on unrestricted words.

### First recover the phase, then use a uniform allowance

The table of directed pairs of consecutive positive bytes identifies the cycle and the next phase uniquely. This holds across all six square cycles, and also on the line. In a genuine cycle interval, once two positives have been consumed, we can therefore recognize the current edge from those positives and the number of zeros since them. The effective phase is an observation of the input. It need not agree with the current **encoder predictor state**, which is retained separately. If an edge or a visible successor is inconsistent, use the literal action and keep tracking. When four or more consecutive zeros have been seen, use the zero policy below on the interior of the run. Never start a pair without both bytes visible. The next interval cannot change the actions except at its immediate boundary, including the forced last byte of a pair.

To use the actual LIX optimal rates without knowing when the interval ends, take its full-state dynamic operator $T$ on byte edges. At preview one this includes the state $Q$ for a second byte already paid in its pair. The offline charge is 4 per positive and 1 on the first zero of a nonempty gap. The maximum over possible next letters precedes the minimum over their feasible actions. For no preview use the original opposite move order. These are precisely the [two operators and their full-array repeat certificates](campaign59_publicgaps.md#a-forced-second-byte-is-a-separate-state). If $T^{l+p}0=T^l0+p\rho'$ on every state, put
\[
       H=\min_{l\le u<l+p}(T^u0-u\rho')
\]
entrywise. Monotonicity and additive homogeneity imply $T H\le H+\rho'$. On the line with one-byte preview the [separate integer upper certificate](campaign59_publicgaps.md#two-inequalities-in-place-of-a-long-cycle) already has this property, with span at most $1355/61$. At an actual decision use a minimizing action for the inequality, giving a telescoping bound over every legal subpath. No terminal oracle or alignment state is used.

Here are explicit margins for that argument.

* The graph of byte edges has directed diameter 20 on the line and 8 on the square. For any two graph edges take a path of $p\le20$ steps, including the first observation and reaching the second. Every step pays at least $-4$ after charges. At the endpoint the [six-bit replay](campaign54_lagproof.md#comparing-histories-at-and-across-a-cut) covers the different incoming predictor at the same cursor. A forced second-byte state can lower the value from a free one by at most 10, by the singleton literal alternative. This also applies when the adversary selected the path before observing the choices.
* At count $u\ge p$ the free value at the first state is therefore at least the free value at the second with $u-p$ steps minus $4p+16$. Increasing the horizon by $p$ raises values by at most $10p$, by monotonicity using a literal terminal strategy. For $u<p$ use the elementary range $[-4u,10u]$. Free components differ by at most $14p+16$ with the diameter substituted for $p$. A forced component is at most the free maximum plus 4 by the previous-horizon formula and at least its own free value minus 10. Thus each adjusted array, and the coordinatewise minimum, have span at most **310**. The formula for one replay uses identical available actions on the two predictor histories. It would be invalid for two different visible widths.

### Boundary accounting on the actual grammar

Use the following caps to make the numerical constant explicit. On a zero singleton every label costs at most 17, on a positive singleton from the orbit at most 17, and on a pair starting in zero and ending at most 23 at most 18. There are at most **eight bytes** through the second positive. A pair entering from the previous interval leaves its second byte paid. A pair ending on the second positive cannot skip the next byte. After precisely those first two consumed positives the controller can use the allowance. A final incompatible or absent successor costs at most 10 by literal. Thus the introductory and closing cost together is at most $8\cdot18+10$.

For offline lower bounds charge gaps on the **last** zero as in [LIX](campaign59_publicgaps.md#a-forced-second-byte-is-a-separate-state). Every internal width pays at least its total charge. Across boundaries drop all charges on records straddling a cut, losing at most three bytes at either end of the interval, or 24 units. Replacing last by first zero preserves the interval totals. The inequality for the middle section uses at most this total because the charges are nonnegative. Combined with span 310, the paid excess is at most $\rho$ times the interval length plus $310+144+10+24=488$.

A non-orbit positive is handled by a singleton literal when encountered. If the preceding byte was zero and the visible successor is incompatible, do the same on that zero. Thus a one-byte exception is also covered. For a long all-zero interval use singles or pairs according to preview, subject to visibility, with the following actions.

* For the online predictor first name labels 1,2. Starting in any state then repeat $1,2,1,2$ on the line, $1,6,1,2$ on the square. Four such records cost at most 38 bits on singles or 42 on pairs. Allow four leading bytes to notice the run, two records to acquire the state, a trailing single and up to three further records for an incomplete period. This overhead is below 200 bits. If the interval begins inside an existing zero run the same periodic strategy continues, with only a possible partial period at that boundary.
* Offline, a width-four all-zero tuple costs at least nine. A run of **three** nines is possible. Four are impossible, since each nine requires the predicted label to have value 2 or 3 and the next four predictions never all do this. The fourth or another record then costs at least 11. Thus any four quartets cost at least 38. For any mixture of four widths with one short record, each record costs at least eight and their lengths sum to at most 14. With exactly one short record the better bound $8+3\cdot9=35$ applies, and with at least two the length is at most 12. Hence the lower charge is $38/16$ per byte, losing at most 18 boundary and incomplete-group bytes. The lines' two excess slopes here are at most $38/4-38/16$ and $42/8-38/16$, both below the corresponding prices.

The bound of 500 per interval covers all three cases. No encoder action uses the interval count. The public periodic lower games fit inside this family and already cover large known lengths by bounded terminal changes. This proves equality in the sparse-switch limit. The earlier conditional comparison with [sublinear pending revisions](campaign57_pending.md#3-what-one-change-can-be-worth-conditionally) still applies through same-action replay on these inputs. At positive revision density the present calculation gives an upper bound by refusing all edits. It leaves the earlier two delayed families and their legal edit dates intact.

## The exact clean phase price for every interval length

At the last edit date of the [two LIV endings](campaign59_phasecarry.md#an-extremal-pair-of-word-lengths), the incoming bit phase $r$ in a flush width $n$ gives a bad interval when $(r+b)\bmod n<d$. The empirically certified lengths are $d=2$ on the line and $d=4$ on the square, with $b$ constrained by the predictor and the cut. In this **separate instrument** allow every translation of a single interval. Complement the answer to use the shorter length and suppose $3\le d\le n/2$. Let $g=\gcd(n,d)$. The exact clean purchase cost is
\[
 g\left\lceil\frac{n}{2g}\right\rceil
 +\begin{cases}
 1 & n=2dq+1,\quad q\ge2,\\
 1 & n=2dq-1,\quad q\ge3,\\
 0 & \text{otherwise}.
 \end{cases}
\]
This fills the missing clean case in the [LIX translated test](campaign59_phasecarry.md#the-law-for-freely-translated-measurements). For length one buy $n-1$, for length two the earlier answer is $\lceil2(n-1)/3\rceil$. For distance $k\ge2$ and $d\ge2$ the earlier $g\lceil kn/(2g)\rceil$ continues to apply.

Write $x_i$ for buying the interval beginning at $i$. Separation is equivalent to two requirements. First $x_i+x_{i-d}\ge1$ because neighbours must differ. Second, at most one position may have no selected interval covering it. Indeed if two positions share a selected interval, along their arc inside it any selected test changes at most once. Equal endpoints then force every neighbour on that arc to agree. Having at most one empty signature means there is at most one run of $d$ consecutive zeros, since the first rule forbids a longer one.

The neighbour inequalities are vertex covers on the $g$ cycles of step $d$, giving the first term. If $g>1$, put $N=n/g$ and make the zeros
\[
   j+((j\bmod2)+2t)d\bmod n,\qquad
   0\le j<g,\quad 0\le t<\lfloor N/2\rfloor .
\]
Each consecutive pair of fibres inside a block of $g$ positions has disjoint zero levels. Thus a run of zeros has length at most two. If $n$ is even and $g=1$, alternate ordinary positions.

For coprime odd $n$ put $k=(n-1)/2$. Every minimum cover has the same zero pattern up to translation, namely $2dt$, $0\le t<k$. Indeed the maximum independent set in the step cycle has just one doubled gap. Let $a$ be the absolute least residue of $(2d)^{-1}\bmod n$. In the $t$ coordinates a run of $d$ zeros must remain inside $[0,k-1]$, stepping by $+a$ or $-a$ without wrap. The number of runs is therefore $\max(0,k-(d-1)a)$. A positive count forces $2da=n\pm1$ since $2da<dn/(d-1)$ and $d\ge3$. At $n=2dq+1$ it equals $q$ and at $2dq-1$ it equals $q-1$. This proves the exceptional lower bounds.

To add just one purchase start with $q$ copies of $B\bar B$ where $B=0^{d-2}10$. In the plus case append 1 and change the zero at index $d-3$ to one. In the minus case delete the final bit and change indices $0,d-1$ to one. Across the new join the only possible uncovered step-$d$ edges before these changes are precisely the indicated positions. Inside, complementary pairs cover each edge. No remaining zero run reaches $d$.

The literal construction and all shifts are checked through width 48, with an independent clean lower search through 12. At $d=4$ the clean cost jumps from 8 at 15 positions to 10 at 17 and from 13 at 23 to 14 at 25. At 17 the original mixed dictionary has just fourteen response classes and the square dictionary alone eleven. The translated price buys a different identification right. The original flag, predictor restart, both outcomes and retained-bit constraints still determine which physical tests are offered.
