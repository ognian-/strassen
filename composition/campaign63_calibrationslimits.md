# LXIII · Signed supports, confirmation costs and exceptional branches

[Predictions](campaign63_calibrations.md#predictions-before-the-fresh-tests) · [Two earlier limits](campaign62_calibrationslimits.md)

## A signed triangle still fails at eleven writes

Keep the common sender, 703 public lists and one lost position of the [nine-write proof](campaign61_calibrationsorbit.md). On the first concealed alphabet at length twenty **eleven writes per letter still require four reads**. The two-write upper remains available. Here are all changes needed to the [ten-write argument](campaign62_calibrationslimits.md#ten-writes-still-need-four-reads). As there, supports and signs refer to reduction modulo three.

On a saturated set of 16 letters use the four checks of the [equality classification](campaign57_readloop.md#classification-of-the-checks). A long check $Q$ needs a nonzero foreign contribution, say from a letter of $P$. It is a nonzero multiple of the six check signs on $Q$. Suppose $Q$ touches another check $R\ne P,Q$. A foreign letter vanishes on a short check, hence $R$ is also long and fully active. Two shared positions are impossible. The ratios of the signs on them would have to agree, whereas the product around this cycle must differ from one. This restriction is stronger than counting the ten active positions.

One shared position uses **all eleven** writes on $Q\cup R$. The letter has a reading on $P$, so meets $P$ there. A singleton intersection violates the check on that column. Three or more intersections would force two incidence cycles since $Q\cup R$ is already connected. Hence there are exactly two, and $P$ is long since this component now has a cycle. Put $D=P\cap(Q\cup R)$. This includes the case where the triple overlap is nonempty.

Every one of the four $P$ letters activates both $Q,R$ or neither, by their common position. Its projection to $P$ is supported entirely on $D$ or entirely on the remaining four private positions, respectively. Within each part it satisfies the check, so these two subspaces have dimensions one and three. The four projected columns are independent by their readings on $P$. In particular the three private columns span the entire private hyperplane. A triple reading for the shared column would have to annihilate all three. Its private restriction has weight between one and three and cannot be a multiple of the weight-four private check. This contradiction works regardless of where the sign mismatch in the cycle occurs.

Thus a long check can only touch its contributing owner. The [star or double classification](campaign61_calibrationsorbit.md#from-20-arbitrary-positions-to-components) follows as before since two disjoint leaves still cost twelve writes. In a one-letter substitution, on any untouched component the incoming letter again annihilates all old triples. A nonzero restriction would propagate as signed constants. On a double this is impossible by the same ratio test. On a component with a short center, choose an old central letter and the erasure forcing its pair as in the [confinement proof](campaign61_calibrationsorbit.md#a-five-position-contribution-really-can-fit). Restricting the new reading to that component still gives an old reading. The pair evaluates a nonzero signed constant to a nonzero scalar, so would need an extra outside row. That row could originally have carried only the departing letter, contradicting the exclusion of unused rows and singletons. This covers the isolated five-set too.

Confinement and the same shapes suffice in the exchange and joining arguments. The last double substitution for isolated groups still cannot afford two sixes. The [3,888 trajectories on twelve projections](../artifacts/campaign62/calibrationsorbit.json) already allow every center position to be active. Their zero passes therefore apply unchanged. At twelve writes neither the private restriction nor disjoint-leaf exclusion follows. A telling reverse test for any proposed triple is to ask which nonzero coordinate **outside** the two active checks pays for its private reading.

## Exact logarithmic term for the oriented reader

For the two original masks with **oriented one-child questions**, $2h+7$ replies and one flip or invalid reply, without transverse questions, the least worst rounds satisfy
$$
 \boxed{\,5R(h)=2h+\sqrt{8h}+\tfrac12\log_2 h+O(1)\,}.
$$
The [LXI skew test](campaign61_calibrationsreader.md#the-skew-batch) was designed to save on a late reserve. It is also the right test *while building that reserve*, changing the coefficient paid at every doubling. Conversely the [LXII lower proof](campaign62_calibrationslimits.md#a-logarithmic-addition-is-compulsory) can charge earlier calls before the final positive, provided one controls where the retained embedded tree actually lies. We do not give a bounded-round correction or a result for adaptive transverse calls.

### Lower bound by retaining a clean subtree

Fix the suffix. Use the [second subtree adversary](campaign58_calibrations.md) on the full height $h$. Each batch loses $k$ levels on a maximum remaining complete binary embedding. For $m$ questions the slack is $m+5-4k\ge0$. At most $S=5R-2h+7$ slack is available. Nontight losses are at most four times their slack by $m\ge2^k-1$. Tight batches have $k=2,3$ with $m=2^k-1$ distinct proper cuts. At the start of each tight run use the earlier first response retaining a clean subtree of height $a-k$ at depth $k$ of the current height-$a$ embedding. Keep a second subtree at distance at most one. For each later batch in that run use all negatives.

**One can retain a clean depth-$k$ subtree on every one of these later steps as well.** Among the $2^k$ subtrees call one clean when there is no internal cut, not counting a cut above its root. If there are $c$ clean subtrees then $c\ge1$ and at most $c-1$ cuts outside the dirty interiors. The clean subtrees must give distinct answers since two of them would combine to height $a-k+1$. Remove just the cuts outside the dirty interiors. Each of the at most $c$ components must contain one clean subtree, including the root component. Its clean subtree answers all negatives. Retain the actual embedded subtree, keeping all its leaves. This does not change the height loss or the second-subtree price.

Consider one run starting at cumulative slack $j$. Just after its first batch, let $K$ be the cumulative loss and $p$ the longest positive literal prefix so far, possibly empty. Then $|p|\le K$. Write $d$ for the height lost on the **later** batches of this run. The old second-subtree bound is $4d\le S-j$. For the other direction, the word $p$ followed by zeros realizes every answer up to the end of the run. All later cuts in that run are proper inside the prefix and end in 1. On a truthful completion of this word each position after $p$ needs at least two direct tests of that exact first 1 after $p$, or a word changed just there can simulate the transcript with one flip. Thus at most $2|p|+7$ calls over the entire path can be spent on anything else.

* **Before and through the first batch** charge every earlier tight batch ending with cumulative loss at most $|p|$. Its retained clean subtree has height at least $h-|p|$. The literal prefix of that subtree's root has length at most $|p|$, and it agrees with $p$ because some later retained leaf extends both. A direct test of the form $p0^i1$ would cut strictly inside this clean subtree or miss the entire current embedding. Indeed the depth-$k$ subtrees are in disjoint literal cylinders, and such a test is a strict extension of this one's root. Both possibilities are impossible for a tight question. So **all calls** in the charged batches are outside the direct tests, even though $p$ was defined later. The charged losses total at least $|p|-4j-3$, allowing all nontight losses and the possible tight batch straddling $|p|$. These batches spend at least $3/2$ calls per lost level.
* In the later tight batches of the run the right child has a common first 1 after $p$. To lose $k$ levels on the whole tree one must lose at least $k-1$ on this child, requiring at least $2^{k-1}-1\ge k/2$ proper internal tests there. None can be direct.

Combining these disjoint charges gives
$$
  \tfrac32(|p|-4j-3)+d/2\le2|p|+7,\qquad d\le K+12j+23 .
$$
Thus the cumulative loss before a run beginning at slack $j$ is $O(2^j)$. Unfold one step per slack unit, allowing a fictitious run at unused indices. The first batch adds at most three, the rest at most the resulting cumulative loss plus $12j+23$, and nontight losses at most four per slack unit. The recurrence has multiplier two and additive $O(j+1)$.

In the old bound
$$
 h\le4S+\sum_{j=0}^S(3+(S-j)/4)
$$
replace the summands through $\lfloor\log_2 S\rfloor$ by $O(2^j)$, including any missing runs. Hence $h\le S^2/8-S\log_2 S/4+O(S)$. Inversion gives $S\ge\sqrt{8h}+\tfrac12\log_2 h-O(1)$ as claimed.

### Upper bound by testing before equality

Keep [LXI's main reader, payment for partial checks, rollback and protected suffix](campaign61_calibrationsreader.md#complete-reader). Use $m$ now for remaining length, $t$ for tentative advances, $s=2t-\text{calls}$ for reserve, $d$ for pending letters and $b(m)=\sqrt{m/2}$. The invariant is $d\le s$. A batch advancing $l$ letters on $k$ calls is charged $5+k-4l$ fifth-units after accounting for reserve. Make only two changes.

1. Replace the threshold by $B=\max(6,\lceil b(m)\rceil+5)$ throughout, still checking at $B+64$. This increases the failed-check estimate $4b(m)+O(1)$ only by a constant.
2. While $s<B$ use the following bootstrap. Start with singles until $s=4$. For gap $s-d\ge2$ take a full depth-two batch. At gap one take the **four-test skew batch**. At equality take a length-two zero chain. Use the old cleanup on bounded remaining lengths.

The full batch adds one reserve and consumes at most one unit of gap. The skew batch at gap one costs at most $s+1$ calls. Its negative $000$ costs $-3$, adds two reserve and exactly reaches equality. Its positive $001$ also costs $-3$ and leaves pending at most two. The other three positives cost one each, leave at most two pending and preserve reserve. A chain positive costs at most three and leaves one pending. Each chain negative costs $-1$ and adds two reserve. A run of chain steps can charge its sole positive against the skew negative which began it, except for at most one initial run. This remains true for a run straddling the change to the main loop, where a fresh chain may instead be charged the old bounded start cost. Bootstrap ends with reserve at most $B+3$ and never precedes a second bootstrap, since subsequent operations keep $s\ge B$. Rejection in bootstrap obeys the old call limit. Its reserve charge fits the main rejection bound.

Only the cost-one skew positives require repeated charges. Immediately after each, reserve $s\ge4$ is unchanged and $d\le2$. Returning to gap one needs at least $s-3$ full steps since each consumes at most one gap unit. Each adds one reserve. Thus $s-3$ at least doubles between charged events. There are at most $\log_2\sqrt h+O(1)$ of them. This is the entire unbounded bootstrap cost, including a partial bootstrap ended by detection.

For the main loop all other accounting in [LXI](campaign61_calibrationsreader.md#accounting-for-checks-at-fixed-length) is unchanged. The ceiling has the same local variations as before, the initial overshoot is below the bound $B+11$, and the negative stretches paying for a 64-check use precisely the same thresholds relative to $B$. Each main skew positive of charge one has just settled at least $B-4\ge b(m)+1$ preceding pending addresses. The charged intervals are disjoint before cleanup. Now
$$
 \int_m^{m+b(m)+1}\frac{du}{b(u)}
 \ \ge\ \frac{b(m)+1}{\sqrt{b(m)^2+(b(m)+1)/2}}>1 .
$$
This eliminates the earlier rounding loss at **all** heights outside the bounded cleanup. Integrating through any stopping point and paying the failed-check or rejection bound $4b(m)+O(1)$ gives $4b(h)+O(1)$ since $4b'=1/b$. On a truthful path only bounded cleanup remains. Adding the bootstrap and restoring units proves the upper bound. The [new finite replay](sixtythree/calibrationsreader.py) covers 4,052 flips and as many invalid replies on the short probes. At $h=2048$ steer skew replies through three quarters, then leave zeros. The first 64-check occurs after 3,126 calls with reserve and pending length 84. Suppress the oldest pending change at zero-based call 3,019. The [repair](../artifacts/campaign63/calibrationsreader.json) uses 4,095 prefix calls in 888 rounds, with 241 truthful batches after disagreement. The [independent test](../test_composition63_calibrations.py) also checks the clean-root lemma on every tight cut of the ordinary height-four tree. These are controls on the mechanism, not finite optimality claims.

## A coefficient returned from the fifth reading to the eleventh

Use [the independent chart](campaign61_calibrationschart.md), [bounded comparison](campaign62_calibrationslimits.md#the-quadratic-residual-on-the-initial-branch), definitions and hypotheses of the surviving nonsquare case at $h=3,4$. In particular $J'_5=0$, $R'_{10}=u^8(n^2+8\kappa de)$, and
$$
 J_5(a,e,0)=ae^{4-h}L_h(a,e),\qquad L_h(a,0)=\lambda n^h,\qquad
 Z=n_0Y+2d_0Y^2-\kappa e_0.
$$
Write $C_i=[e^i]R_{10}(a,e,0)$ and $S=2d$. Other arguments are suppressed. All expansions below use the **actual scaled** $a=a_0/t,d=d_0/t,u=u_0/t,\ldots$ before taking limits. Write $w=1/t$ and $x=e_0/t$.

**The first fractional correction on all attaining branches I is a common constant multiple of $Y$.** That is, $Z=\gamma+\rho Y+o(Y)$ with a constant $\rho$, including zero. In the fourth-order case it has a second, independent recovery using the fifth and seventh readings, described below. Vanishing on all attaining branches is compatible with the comparisons. A nonzero correction is compatible too, but the two ways of computing it must agree.

**Proof.** On an attaining branch $tx^h\to\lambda n^h/a$, $Y\sim\kappa x/n$. The fifth identity gives $tx^h=L_h(a,x)/a+o(x)$, since $x^{h-1}$ and $wx^{h-4}$ are both $o(x)$. Expand the eleventh through the next order after the [LXII constant](campaign62_calibrationslimits.md#the-quadratic-residual-on-the-initial-branch). The cross term $2au^6(n+4dY)^2$ of the actual square contributes a linear term **$16au^6ndY$** in the numerator. The full identity is
$$
 \boxed{8d u^8\rho =
 \partial_yR_{10}(a,0,0)+16au^6nd+
 \frac n\kappa
 \left(
 \partial_e R_9(a,0,0)+
 \frac{\lambda n^h C_{h+1}+[e]L_h\, C_h}{a}
 \right).}
 \tag{2}
$$
All $C_i$ for $i\ge2$ are divisible by $a$. Thus at first $\rho$ is a rational function with homogeneous numerator of degree nine and denominator $8d u^8$.

Apply all-branch integrality to $(a_0^2-1)^h(Z-\gamma)^h$ at degree $2h-1$. Any fast branch at $h=3$ also has the same constant $\gamma$ since its presence forces $C_h=0$ by LXII. In that case $x,Y=O(w)$ there and the same expansion before substituting $tx^h$ gives $Z-\gamma=O(w)$. On II $Z=O(1)$, and on large branches the exponent is at most $h$. At the attaining branches the limit is $a^{2h-1}\lambda\kappa^h\rho^h$. Its denominator is prime to $a$ and it is integral, forcing $\rho$ constant. This works even for a fractional exponent because the $h$th power is tested on **all** branches.

## A second reading of the same correction at fourth order

Take $h=4$. Define the elementary polynomials $T_j(e)$ by
$$
 T_0=2,\quad T_1=n,\quad T_j=nT_{j-1}+\kappa S e T_{j-2}.
$$
At $E=Y(n+SY)/\kappa$ these are $(n+SY)^j+(-SY)^j$. There must be constants $\mu,\ell,q$ such that
$$
\begin{aligned}
 L_4(a,e)&=\lambda T_4(e)+\mu e T_3(e)
         +(2-4\gamma/\kappa)a e^3+\ell e^4,\\
 Q_3(a,e,0)&=16r^2a\lambda\kappa^4,\qquad
 \partial_y Q_4(a,e,0)=16r^2a\mu\kappa^3,\\
 Q_2(a,0,0)+u^2&=16r^2 q,\\
 J_4(a,0,0)&=
 \big(q/\kappa^4+\lambda(2-\ell)\big)n^4
 -4\lambda a\rho n^3-\lambda^2\kappa^4 S^4
 +\lambda\mu\kappa^3 S^3 n
 +a\gamma[e]L_4/\kappa .
\end{aligned}
\tag{3}
$$
In particular fixing the fifth reading through degree four and the bounded comparison fixes the first fractional correction. The seventh controls which coefficients can be read that way.

**Derivation.** On I, $w$ has order $Y^4$ and $x=E-wZ/\kappa$. Put $B=n+SY$, $P(e)=Q_3(a,e,0)$ and $D(e)=\partial_yQ_4(a,e,0)$. Both are multiples of $a$ by [LXI](campaign61_calibrationschart.md#what-the-lower-readings-enforce), hence at most quadratic in $e$. Through order three in $Y$ the two lower readings give
$$
 \frac{B^4(P(E)+Y D(E))}{16r^2a\kappa^4}
 =L_4(a,E)-(2-4\gamma/\kappa)a E^3+O(Y^4).
 \tag{4}
$$
Indeed $tY^4=(P(E)+YD(E))/(16r^2 a^2)+O(Y^4)$ and $t x^4=tE^4-4\gamma E^3/\kappa+O(Y^4)$. Coefficients through order three must agree identically. Compare them successively, since each lower vanishing is polynomial in the actual scaled variables.

Subtract $\lambda T_4$ on the right, removing its constant contribution after division by $B^4$. At degree one the residual divided by $B^4$ has coefficient $([e]L_4-\lambda[e]T_4)/(\kappa n^3)$. The denominator $n$ cannot survive on the left. Homogeneity gives $\mu$ and permits subtraction of $\mu e T_3$, contributing only $\mu Y/\kappa$ through degree three. Repeat with $\nu e^2 T_2$ and $\tau e^3 T_1$ using the denominators $\kappa^2 n^2,\kappa^3 n$. Both $\nu,\tau$ vanish since the corresponding coefficients of $P(E)+YD(E)$ lie in the ideal $(n,d)$, whereas their proposed nonzero values would be scalar multiples of $r^2 a$. Thus these coefficients vanish identically.

For clarity write $[e]P=a p_1,[e^2]P=a p_2,[e]D=a d_1,[e^2]D=a d_2$. Vanishing at degrees two and three gives
$$
 S\kappa p_1+n^2p_2+n\kappa d_1=0,\qquad
 2n S p_2+S\kappa d_1+n^2d_2=0.
$$
The first forces $p_1$ to be a constant times $n$. Substitution in the second gives a linear combination of $S^2,n S,n^2$ with constant coefficients, so all four unknowns vanish. The first three assertions about $L_4,P,D$ follow.

Finally use the seventh identity one order further:
$$
 tY^4=\frac{\lambda\kappa^4+\mu\kappa^3Y}{a}
       +w\frac{Q_2(a,0,0)+u^2}{16 r^2a^2}+o(w).
$$
In the fifth identity keep
$$
 tx^4+2E^3+2E^4/a =
 L_4(a,E)/a-w\gamma[e]L_4/(\kappa a)
                +wJ_4(a,0,0)/a^2+o(w)
$$
and expand $t x^4=tY^4 B^4/\kappa^4-4(\gamma+\rho Y)E^3/\kappa+o(w)$. The coefficient of order four gives the last identity in (3) with $q=(Q_2(a,0,0)+u^2)/(16r^2)$. Its denominator cannot survive since $n$ is coprime to $r$. Hence $q$ is constant by degree.

**Independent controls.** Use the [LXI local model](campaign61_calibrationschart.md#reverse-tests-and-limits) at $h=4$, $\mu=\ell=\gamma=0$, $q=-\lambda\kappa^4$. The adequate $J_4(a,0,0)$ is $\lambda n^4-\lambda^2\kappa^4 S^4-4\lambda a\rho n^3$. Its value at $a=0$ still agrees with that model. Use $R_{10}(a,e,0)=u^8(n^2+8\kappa de)$, $R_9(a,0,0)=-2au^6n^2$, $\partial_eR_9(a,0,0)=0$ and $\partial_yR_{10}(a,0,0)=8d u^8\rho-16au^6nd$. These slots agree at their intersections and meet both comparisons at any $\rho$. Altering just the $an^3$ coefficient of $J_4$ breaks (3) while keeping the first reading of $\rho$ and the leading data. This illustrates why no conclusion from either of the two graded priorities alone is justified. The [27 quadratic substitutions](campaign61_calibrationschart.md#reverse-tests-and-limits) still reverse under the invisible $a^3$ addition in both priorities. This new check concerns the supplied lower coefficients, without establishing an actual chart or eliminating the double-zero or zero-slope possibilities. The cubic case has (2), but $w$ enters a full order earlier in (4).

## Why the cubic test has a different date

The same comparison through order three when $h=3$ also determines a lower slot, but the first fractional correction drops out. Write $\beta=2-4\gamma/\kappa$, $P_i=[e^i]P(e)$ and $D_i=[e^i]D(e)$ using the preceding notation. Necessarily, with scalars $p,q_1,q_2,\xi$,
$$
\begin{aligned}
 P_0&=0,\quad P_1=anp,\quad P_2=a q_1,\\
 D_0&=16r^2a\lambda\kappa^3-an^2p/\kappa,\quad
 D_1=-a(Sp+nq_1/\kappa),\quad D_2=a q_2,\\
 [e]L_3&=3\lambda\kappa S n,\\
 Q_2(a,0,0)+u^2-\gamma P_1/\kappa+
 \frac{\lambda\kappa^3}{a}\left(
   \frac{2n S P_2+n^2D_2}{\kappa^2}+\frac{S D_1}{\kappa}
 \right)&=16r^2\xi,\\
 J_4(a,0,0)&=\lambda n^3(\beta a-[e^2]L_3)
       +a\gamma\lambda n^3/\kappa+\xi n^4/\kappa^4.
\end{aligned}
$$

To see this, $w$ now has order three with $w/Y^3\to a/(\lambda\kappa^3)$. Through order two replace $L_4$ by $E L_3$ on the right of (4). The leading part $\lambda E T_3(E)/B^4$ is $\lambda Y/\kappa$ through order three. The second coefficient therefore forces $[e]L_3-3\lambda\kappa S n$ to be a constant times $n^2$ by the same denominator comparison, then zero by the ideal $(n,d)$. Matching the first two powers of $Y$ gives the stated $P_1,D_0,D_1$. At degree three the change in the seventh reading is
$$
   w(Q_2(a,0,0)+u^2-\gamma P_1/\kappa).
$$
Indeed $x=E-wZ/\kappa$ and now $P$ has a linear coefficient. For the fifth, replace the previous right side by
$$
 E L_3(a,E)/a-w\gamma\lambda n^3/(\kappa a)
            +w J_4(a,0,0)/a^2+o(w)
$$
and keep $tx^4=tY^4 B^4/\kappa^4-4\gamma E^3/\kappa+o(w)$. The coefficient of $Y^3$ gives the last identity with $\xi$ defined by the preceding equation. Coprimality with $n$ forces cancellation of $r^2$, making $\xi$ a scalar. Here $Y E^3=o(w)$, explaining precisely why $\rho$ is absent. Thus the same observed leading shift in the two charts has different value for inferring the lower coefficient of the fifth reading.
