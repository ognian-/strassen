# Buying information before the next price changes

[Forecast](fiftynine/carriers.md) · [Calculations](fiftynine/carriers.py) · [Finite controls](../artifacts/campaign59/carriers.json) · [Checks](../test_composition59_carriers.py)

## Two early tariffs

Use the [LVIII sale game](campaign58_observations.md#buying-a-poll-before-the-event). The first early move has rate $t$, and the second, after the optional event report, has rate $u$. Both multiply the old physical distances. Keep the survivor contract, either initial loss weight, $f=25$, the free initial pair and the original late prices. A poll costs $H$ on a negative and $H+G$ on a positive. Use $(H,G)=(h,0)$ or $(0,h)$. Put
\[
 a=9\min(t,u),\qquad b=9u,\qquad
 0\le h\le\min\{13\min(t,u)-b,\ 6-b\}.
\]
With $L/n\to\rho$, the exact limiting bill per date is
\[
 \boxed{\min\{(9+a)\rho,\quad H+(a+b+G)\rho,\quad H+b+G/2\}.}
\]
The two rates enter differently. At $t=.4,u=.5,h=.1$ the ordinary poll has a first crossover at $1/45$ and reaches its plateau at $5/9$. Positive-only billing starts on the second line, reaching the plateau at $91/164$. With the two early rates exchanged, only the cheaper post-report rate matters, giving a plateau from $1/2$ under either bill. Interchanging the **dates** can therefore change the optimal price even if the purchase menu and the cheaper rate stay fixed.

This also extends the old equal-fee region. At $t=u=6/13$ the entire range through $h=24/13$ is covered, whereas the old third inequality stopped at $21/13$.

## Exact finite prices after fixing the survivor

There is a stronger result. Fix the surviving 5 and omit the already incurred installation and initial loss fee. For $n\ge1$ and $l$ positives available let $V_{n,l},W_{n,l}$ be the bills starting at 4 and 2, respectively. Then
\[
\begin{gathered}
 R=(9+a)l,\quad S=H(n-1)+(a+b+G)l,\\
 D_n=(b+H)n+G\lceil n/2\rceil,\qquad
 E_n=(b+H)n+G\lfloor n/2\rfloor,\\
 \boxed{V_{n,l}=\min(R,S,D_n),\qquad W_{n,l}=\min(a+V_{n,l},E_n).}
\end{gathered}
\]
In particular the ordinary-poll middle offer saves exactly one poll over the corresponding asymptotic line. Positive-only billing carries an endpoint parity term. These corrections were suggested by the original finite checks. The fixed-survivor formula itself holds on the larger region $0\le h\le a$, $b+h\le8$, with $2h\le9-b$ needed only for ordinary billing. This includes the stated free-start region. Indeed for $b\ge3$ use $h\le 6-b$, and below three use $h\le4b/9$.

**Physical comparisons.** Use only requests for 4 and for the pair 2,5 in the lower bound. On a negative report the upper policies can supply 4 even if the actual request is just for 5. The old distances obey the triangle inequality. Among all 14 mutable positions other than the locked 5, every position different from 4 costs at least eight to serve 4 late and is at early distance at least nine from 4. A direct late move from 4 to 2 costs nine. The late alternatives to a required 2 each cost at least eight if the moved position differs from 2. Hence a known switch between 4 and 2 at the second early date costs exactly $b$, and a move before knowing the request can cost as little as $a$ if either early date is available. Here $a\ge h$ follows from the price region. A targeted acquisition at 25 can be charged by forcing a request for 4. Its cost is above the one-stage allowances below.

Let $X=V_{n-1,l}$ and $Z=W_{n-1,l-1}$, with quota exceeding the horizon immaterial. Values at zero horizon are zero. At quota zero, a single return to 4 at cost $a$ from 2 suffices and is forced by asking for 4. At horizon one with positive quota, from 4 pay $b+h$, from 2 pay $b+H$. Poll and switch as required. Any prepositioning to 4 from 2 can be met by a positive at cost at least $a+b+h$, and prepositioning away from 4 can be met by a negative. Unpolled positioning away from 4 costs at least eight on a negative. This proves these boundary cases.

**Starting at 4.** For $n\ge2,l\ge1$ the following two policies cost
\[
         \max(X,9+Z),\qquad \max(X+H,b+h+Z).
\]
Stay at 4 through the second early date without polling, or poll from 4 and move on a positive. By induction
\[
             X=\min(R,S-H,D_{n-1}),\qquad
             Z=\min(R-9,S-b-h,D_n-b-h).
\]
Consequently $X\le V_{n,l}$, $9+Z\ge V_{n,l}$. If $R$ attains the minimum the first policy works. Otherwise $X+H\le V_{n,l}$ and $b+h+Z\le V_{n,l}$, so the second works.

For the matching lower bound any unpolled final positioning other than 4 is met with a request for 4 costing at least $8+X$. Polling after moving away costs at least $a+b+H+X$ on this same request. Both cover $V_{n,l}$ because $V_{n,l}\le X+b+h$. For the displayed second policy, the only way its positive term can fall below $V_{n,l}$ is
\[
                  R-9+b+h< V_{n,l}\le S.
\]
Thus $(9-b-G)(l-1)<H(n-2)$. This requires ordinary billing, $n>2$, and $l-1<(n-2)/2$. Hence $2l\le n-1$ and $S\le D_{n-1}+H$. The negative term $X+H$ covers $V_{n,l}$ as needed.

**Starting at 2.** An unpolled final positioning at 4, or polling from 4, requires an earlier transfer costing at least $a$ in addition to the just proved lower bound. Polling elsewhere costs at least $b+H+X$ on a negative, which covers $\min(a+V_{n,l},E_n)$ by the formula for $X$. An unpolled position different from 4 costs at least $8+X$, also sufficient. For attainment, polling from 2 costs at most $E_n$ because
\[
           b+H+X\le E_n,\qquad h+Z\le D_n-b\le E_n.
\]
If $a+V_{n,l}$ is cheaper and $t\le u$, restore 4 before the poll and imitate the policy from 4. If $t>u$ then $a=b$. Restore 4 at the second early date in the unpolled case. If the policy from 4 polls, poll directly from 2. The negative costs $a+H+X$ and the positive only $h+Z$, both within $a+V_{n,l}$. This finishes the induction.

**Free starts.** For an upper bound start with 5 and 4, retaining 5. For a lower bound with positive density force $c,A$ as in LVIII. This forces a fixed survivor 2 or 5 within two dates. With 2 locked, alternating 4 and 5 costs at least $\min(13\min(t,u),6)\ge b+h$ per switch. With 5 locked, use the proved finite law. One activation, lost opening terms and one initial loss under either weight system affect the total by only a bounded amount. Dividing by $n$ gives the asserted law, with zero density covered by nonnegativity and the unpolled offer.

The finite verifier recomputes the compulsory two-destination game using **all** early intermediate positions. For six tariff triples including equal rates, exchanged rates and zero, it checks both starting positions through 32 horizons and every quota by backward recursion. The archive records doubled integer charges and a doubled normalization unit. This is a separate finite check on the locked game.

## How expensive is a guard change?

For the [strict radial reports](campaign58_observations.md#radius-tolerance-and-legal-successors), retain the old all-ones arithmetic guard of value one. Compare disallowing odd after odd **only from disclosure onward**. If an ordinary continuation set of length $f$ is stored, the last parity bit suffices to obtain the guarded set. Filter the first adjacency by this bit and all later ones by the word itself. This is sharp as an extra fixed-width bit at history length four and future length two. The old 14 classes become 21. The same proof works with shifted or widened seams held fixed.

**Reversing the service changes the answer.** Suppose a receiver already has the guarded set. Even one fixed guarded receipt, the empty set, can require $n-O(1)$ extra bits to restore the unrestricted set at long deadlines. This is a conditional charge for a second message, distinct from the difference between two unconditional fixed widths.

Write $x$ for current error and $h$ for last residue, with $x'=3x/2+d$ and $d\equiv2h'-3h\bmod4$, keeping $|x|<1$. Use the [LVII endpoint construction](campaign57_rights.md) at $h=1$. For every odd numerator with $0<x<1/2$ over $2^{n-1}$ take a history with this **left** end. The final state is a single positive interval. Indeed two components must lie in opposite outer halves. A positive left end in the inner half excludes this. From 1 every allowed first letter is now odd, giving an empty guarded set. All-odd futures of length $f$ locate each left end within $2(2/3)^f$, by the sign cylinders of LVII. Therefore at least
\[
 \frac{2^{n-3}}{1+2^{n-1}(2/3)^f}
\]
different old sets occur within this one receipt. This also supplies a class lower bound on any joint encoder.

**The standalone guarded count is still large.** Use instead inner negative left ends at last letter 1, just as many by the same endpoint congruence with old clip $-1$. Force the first new letter even, so the first displacement is $+1$. Then prescribe even, odd, even, odd, continuing to an even final letter. Such words obey the guard. On an even-to-odd departure the even letter can be chosen to accept $d=0$ if $|x|<2/3$, or $d=\pm2$ on the extremes. In the latter case its sign is determined by the sign of the arrival error, which is forced by the odd letter and the subsequent even letter. Every odd-to-even departure fixes a choice of $+1$ or $-1$. Thus each such word determines all its translations. Conversely the interior points away from finitely many seams admit such a word, since the incoming transition leaves the choice of either letter of the required parity. Its cylinder has width at most $2(2/3)^f$. For even $f$, use a last arbitrary legal guarded extension of the shorter odd length, allowing either parity from its final even letter. This costs a factor at most $3/2$ in resolution. The same left-end argument now gives $n-O(1)$ standalone guarded bits for $f\ge n\log_{3/2}2$. The [old upper bound](campaign57_rights.md) on interval states still applies. Hence on these long deadlines the difference of the unconditional widths stays bounded even though the conditional supplement can grow linearly.

The reverse test explains why a mere extra bit is specific to deleting legal words from an existing language. Translating a seam changes the underlying histories. The earlier 216 common histories at four past letters give 50 joint classes at two future letters, against 14 or fewer separately. The resulting two-bit fixed-width premium defeats the one-bit prediction for seam changes. The archive retains both offsets, the widened control, fresh five-letter histories and exact state checks through nine past letters.

## Research omissions and constraints

### Policy restrictions

None affected this study.

### Interrupted investigations

None.

### Mathematical obstacles

The density law covers a sufficient three-rate polygon. The full region, including more expensive polls, is open. The guard proofs cover conditional restoration, the supplement over an ordinary stored set and unconditional widths at linear long deadlines. The standalone width difference for shorter deadlines is open.

### Technical limitations

The finite control restricts requests to the two compulsory destinations with 5 already locked. The proof handles free starts, both initial weights and the third request.

### Scope deviations

The guard change starts at the disclosed date. Retrospective changes to past legality would require a new carrier.
