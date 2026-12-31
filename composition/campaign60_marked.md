# LX · A price for keeping the clock or moving the cut

[Forecast](sixty/marked.md) · [Tetrahedral comparisons 4 and 5](lix_pilot/tetrahedral.md#what-are-the-new-deep-connections-between-the-recurring-lines-that-the-past-campaigns-revealed) · [All origins](sixty/markedmotion.py) · [Certificates](../artifacts/campaign60/markedmotion.json) · [Tests](../test_composition60_marked.py)

**On the actual twelve-step walk, one cubic reading needs exactly three height labels to recover the word at precision of order $M^{-3}$. Recovering the full starting phase needs eleven. Two adjacent cubic readings at a shared height need no label and recover even the travel direction.** With independently restarted heights and hidden direction even all twelve addresses fail at this scale. The observer never sees the log multiplier in these comparisons.

At any public finite height, one exact cubic identifies even the clock family and the sign of the frequency choice among all 240 readings. With hidden heights, asking for that sign in addition to the tagged phase increases the price from eleven to twenty-one labels.

Four companion experiments change what the receiver is allowed to keep.

* [A different height at each address](campaign60_markeddrift.md) with adjacent ratios bounded by $\kappa$ gives a sharp threshold between 1.187719261 and 1.187719262. From 1.17 to just below that threshold the same problem costs twelve fixed reports or seven adaptive ones.
* [One octonion product on the same clock](campaign60_markedclock.md) can calibrate the cubic even through a separately hidden multiplication table. A normalized direction nearly loses the distinction when two equally detuned conventions are admissible.
* [Two transported frame types on a six-site loop](campaign60_markedgauge.md) read reversal in one determinant. All six edges and five residue bits are necessary in the specified model. The [first-return counts](campaign60_markedgauge.md#every-integral-list-and-every-first-return) are explicit at every modulus. With the same signs as braid blocks, one can exchange a paid cut movement for a Fox colouring measurement.
* [Divide stored products or clear a final target](campaign60_markedbanks.md) on the installed 49. The three historical prices agree on two different banks, but storing fractional coordinates has different costs. In the 24-cycle experiment every saved bit of early sign information can cost an entire cyclic index in the worst case.

## The measured walk

Use the [LVI walk and jet](campaign56_sixthjet.md) with the [exact LIX normalization](campaign59_detune.md). The subject is $W=\text{EENDENENDDND}$ or $V=\text{EENDNDENDDEN}$. The three ordinary clock origins index the cyclic shifts of $r=(0,2,1)$. Choose the origin, then rotate the resulting twelve-term stream. A phase index is twelve times the clock origin plus the rotation, starting at zero. There are 72 tagged phases. The shortcut control uses $r=(0,1)$, giving 48 phases. Motion changes the rotation within the selected stream. The clock origin does not restart. The underlying integer chart still takes one shortcut step.

For displacements $x+iy=1,i,-1-i$ in E,N,D order and detuning $\delta$ put
\[
 p_j=(-1)^{r_j}(x_j\cos(r_j\delta)-y_j\sin(r_j\delta)),\qquad s_j=\sum_{i<j}p_i .
\]
Our scalar report is
\[
 R=C\sum_j 2^{2s_j-p_j}-K\sum_j 2^{2s_j},\qquad
 K=8+4\pi^2,\quad C=K(1+\pi/2)-\pi^3/12 .
\]
At resonance the [checker](sixty/markedclock.py) compares all $36^2$ ordinary cross-word pairs on this scalar alone. There are exactly 46 cubic ties. Each has a nonzero sixth-order difference. The 386 other same-multiplier comparisons already separate, as do all pairs at different origins. All $24^2$ shortcut comparisons separate at cubic, including 288 with equal multipliers. This recovers the earlier population without giving the multiplier to the new observer.

The integer height $M\le H\le2M$ is unknown and may differ between competing hypotheses. With $L=\ln2$ and
\[
 a_H+i b_H=\sum_{j=0}^H\frac{2i^j}{(j+1)(j+2)(j+3)},\qquad
 \delta_H=L(3+2b_H)/(1-a_H)-\pi ,
\]
write $d_0=\pi-2L$, $d_1=\pi+2L$, $\lambda_M=(2M)^{-3}$. The [two separate tails](campaign59_detune.md#two-alternating-tails-and-a-cancellation) give
\[
 \delta_H=\lambda_M d_j X_H+O(M^{-4}),\quad
 j=H\bmod 2,\qquad
 X_H=(-1)^{\lfloor H/2\rfloor}(2M/H)^3 .
\]
Indeed the respective real and imaginary remainders come from $i^{H+1}(U_{H+1}+iU_{H+2})$ with $U_n$ between $1/((n+1)(n+2)(n+3))$ and $1/(n(n+1)(n+2))$. Each fixed residue class supplies a mesh of width $O(1/M)$ on its signed interval of magnitudes one through eight. The mirror frequency $2\pi/L-(3+2b_H)/(1-a_H)$ replaces $\delta_H$ by its negative. Both give the results below, even if the choice itself is hidden and constant throughout an acquisition.

For a fixed code or motion rule, measure the smallest sup distance between competing records under a common label. Half that separation is the sharp radius for independent bounded errors, with failure possible at equality by a common midpoint. The scale question is whether the separation is at least $c\lambda_M$ for some fixed $c>0$ for every sufficiently large $M$. A noiseless height label must depend **only on the height**, and may depend on $M$. In particular the messenger cannot just send the word. There is no assumed stochastic distribution or bound on the complexity of computing the label.

## Why three and eleven are exact

At each phase $i$ let $u_i=R_i'(0)$. Nominally unequal pairs can be discarded for this asymptotic question by finiteness. For a tied pair the first-order conflict is $u_i\delta_H=u_j\delta_{H'}$. On every phase involved in a tie
\[
 u_i=L(A_i C+B_i K),\qquad
 A_i=\sum 2^{2s_j-p_j}(2s'_j-p'_j),\quad
 B_i=-\sum 2^{2s_j}2s'_j ,
\]
evaluated at zero. Both coefficients are rational. The [full list](../artifacts/campaign60/markedmotion.json) has 32 distinct projective pairs $[A_i:B_i]$, with no zero $A_i$. This includes the within-word ties needed for the stronger task.

**A simultaneous circle measurement.** The 32 real numbers $\log|A_i C/K+B_i|$ are rationally independent. A relation with integer coefficients, after exponentiating and squaring, would equate two products of rational linear polynomials at $C/K$. This number is transcendental since it is a nonconstant rational function of the transcendental $\pi$. Unique factorization and distinct projective lines force every coefficient to vanish.

Consequently as $\omega$ ranges over the real line the multiples of this vector modulo one approach any prescribed point of the 32-torus. One elementary proof averages characters along the line. Every nonconstant character has nonzero frequency so its average tends to zero. Approximating a continuous nonnegative function supported in any small open box by trigonometric polynomials gives a positive limiting average.

Assign phases that must be distinguished at a nominal tie to different positions on a regular $m$-gon. The same positions may be reused at different nominal values. Choose one $\omega$ putting the logarithms arbitrarily close to their assigned positions after multiplication and reduction modulo one. Ratios of actual slopes cancel the common factor $LK$. Transmit
\[
              \left\lfloor (m+1)\{\omega\ln|\delta_H|\}\right\rfloor .
\]
The two required positions have circle distance at least $1/m$ before approximation. Choose the approximation so their distance stays strictly greater than $1/(m+1)$. A common label therefore forces $\left|\ln |u_i\delta_H/(u_j\delta_{H'})|\right|$ uniformly away from zero. The first-order gap is at least a positive multiple of $\lambda_M$ and the remaining Taylor error is $O(\lambda_M^2)$. The argument even allows opposite signs of detuning.

For word recognition take $m=2$, one position per word. For full phase recovery, the nonsingleton nominal classes have sizes $2,2,8,2,10,4,2,2$. Hence $m=10$ suffices. The construction proves existence and a terminating search by strict interval tests, without a small frequency bound. An **explicit** one-report alternative for word recognition uses eight labels, $\omega=10257/5$. All 46 distances of $\omega\ln|u_i/u_j|$ to integers exceed .1409. The excess over $1/8$ and $|u_i|>87$ imply a gap above $.001\lambda_M$ for sufficiently large $M$. The [archive](../artifacts/campaign60/markedclock.json) keeps the integer parts and minimum distance.

**A clique that moves.** Suppose $m$ competing phases share their nominal value and have slopes of the same sign, with magnitudes $a_i$. Write $B=\max a_i$, $A=\min a_i$. Suppose two have ratio $\rho>1$ with $B\rho\le8A$. For $T$ in $[B,B\rho]$ give phase $i$ the height of residue zero modulo four nearest to the ideal scaled magnitude $T/a_i$. Use the same rounding choice whenever this magnitude repeats. Every report in this group is within $O(M^{-4})$ of the common nominal value plus the same signed linear term $\lambda_M d_0 T$. Form a mesh in $T$ with both endpoints and steps $O(1/M)$. Reports at consecutive mesh points are also this close.

With just $m$ labels either two competing reports of one group or consecutive groups have the same label, or every group uses all $m$ labels and each phase keeps its label along the mesh. The latter is impossible. The lower-slope phase of the ratio pair at the left endpoint and the higher-slope phase at the right use **the identical height**. This proves an $O(M^{-4})$ upper bound on the gap under every $m$-label scheme. It requires no regularity of how labels change with height.

The ten-phase group is
\[
 W28,W31,W32,W34,W35,\qquad V24,V26,V27,V30,V35 .
\]
All slopes are negative, $B/A<7.271$ and the W35 to W34 ratio is below 1.045. The two-phase group W34,V24 also satisfies the test using its own ratio below two. This proves sharpness at both ends. **Every intermediate price occurs.** Keep word recognition, and require separate answers within a selected subset of this group. Start with W34,V24, then add W35, then any remaining members one at a time. At each size $3\le m\le10$ the same neighbor pair still supplies the lower test. Assign the selected members different polygon positions and reuse one selected W position and one selected V position for other phases of those words. This proves exactly $m+1$ labels. The ten-member requirement already has the price of full phase identification.

## Even the frequency convention can be a requested answer

**Public height.** Give the integer $H$, keeping the choice of ordinary or shortcut clock and of supplied or mirror frequency hidden. For every $H\ge0$, one exact cubic report distinguishes **all 240** possibilities (72 ordinary plus 48 shortcut phases, each at two frequencies). This is separate from inferring a travel sign before moving. A single position has no travel information.

The [finite and tail proof](sixty/markedprefix.py) uses the [outward-rounded LIX functions](fiftynine/detune.py). For $H=0,\ldots,41$ evaluate each stream in reverse by the one-letter update $r\leftarrow 2^{2p}r+C2^{-p}-K$ starting at zero. Sort the 240 intervals and check every consecutive gap. The [archive](../artifacts/campaign60/markedprefix.json) records the least gap and its endpoints at each height for the separate and joint alphabets. The initial letter O or S in the joint table denotes the clock and the final sign denotes $\delta_H$ or $-\delta_H$. At height zero the closest readings are ordinary W18 and shortcut W13, both mirrored, at distance $0.0540322\ldots$. The change already occurs here, or at height one if an imaginary product channel is also required.

For $|\delta|\le10^{-4}$ there are 28,224 nominally separated pairs of signed phases with interval gaps exceeding .541. The remaining 456 pairs have derivative gaps exceeding 2.867 throughout that interval, applying the corresponding sign to each derivative. The mean-value theorem gives separation for every nonzero detuning there. By the tail bound this covers $H\ge42$. The supplied and mirror signs differ physically in these reports. Nothing here singles out the supplied frequency as the one that must be used.

**Hidden height.** With either clock family allowed the original three- and eleven-label laws are unchanged, since the two nominal alphabets are disjoint and the shortcut phases are distinct. If the choice of frequency is also a requested answer, with the messenger still seeing only height, the following are exact alphabet sizes at the same precision order.

| Requested decision | Labels |
|---|---:|
| Supplied versus mirror alone | 3 |
| Word and frequency choice | 5 |
| Clock, tagged starting phase and frequency choice | 21 |

To see this, put $\chi(x)=0$ for $x>0$ and $1/2$ for $x<0$. Use the same polygon proof with the transmitted circle coordinate
\[
                  \omega\ln|\delta_H|+\chi(\delta_H)\pmod1 .
\]
The coordinate of the first variation $q=\varepsilon u_i\delta_H$ is now the sum modulo one of the transmitted coordinate and $\omega\ln|u_i|+\chi(\varepsilon u_i)$. A change of frequency sign $\varepsilon$ gives the antipode. For frequency alone use two antipodal positions. For word and frequency put W and V a quarter-turn apart and take their antipodes. For the full task allocate a distinct one of ten consecutive vertices of a regular 20-gon to each nominally tied phase before taking antipodes. The same 32 independent logarithms suffice to place all nonsingleton phases as close as required, using the known sign of each slope in assigning the target. A nominal singleton only has its own opposite-frequency rival and needs no approximation. As before one extra bin gives strict margin.

For the converse duplicate the moving group W34,V24, or the full ten-way group, with both frequency signs. A common first variation now uses two opposite height residues, zero and two modulo four. Use a fixed residue for each phase and frequency choice. The original pair giving the repeated endpoint still uses the **same residue**, so the moving-group proof requires strictly more than four or twenty labels. For the frequency-only lower bound use V28 on the supplied frequency and V29 on the mirror. They have the same nominal value, with $87<u_{28}<88$ and $-113<u_{29}<-111$ in that word. The two effective slopes have the same sign and their ratio is less than two. This yields the two-member obstruction directly.

## Spend a movement instead

Read now at the initial position and after one physical step. Both readings use the **same height**. With unknown orientation include both travel signs in each hypothesis. The following constants multiply $d_0\lambda_M$, up to $o(\lambda_M)$, for the least separation. Indices include the tag and start. Opposite traversals can give additional minimizers.

| Task | Travel sign | Tied comparisons at resonance | Constant | Attaining pair |
|---|---|---:|---:|---|
| Word | Known positive | 18 | 357.31187653 | W29+, V28+ |
| Word | Hidden | 72 | 140.17935511 | W31−, V27+ |
| Starting phase | Hidden | 120 | 4.16107656 | V25+, V34+ |
| Starting phase and travel sign | Hidden | 124 | 4.16107656 | V25+, V34+ |

For any nominal tie let $a,b$ be the two derivative vectors in $\mathbb R^2$. The unknown signed radial magnitudes in units $d_0\lambda_M$ are at least $1-o(1)$. Taking the determinant against each vector gives the lower coefficient
\[
                    \frac{|\det(a,b)|}{\min(\|a\|_1,\|b\|_1)} .
\]
The interval calculation bounds every such minor away from zero. For the winners take $\|a\|_1\le\|b\|_1$, give the second vector unit magnitude and the first signed magnitude $\langle\operatorname{sign}a,b\rangle/\|a\|_1$. This attains the bound because the difference is orthogonal to the sign vector. The absolute ratios are between 1 and 8, hence available asymptotically already on the even heights with the two signs. The shortcut control has **no** nominal two-report ties even when the sense of travel is hidden.

The failure under a restart has a literal location. Start W at 24 going forward and V at 34 going backward. All twelve cubic values tie at resonance. The twelve derivative ratios are positive and in $(.253,6.917)$. If a different hidden height may be chosen at each location, match the two first variations separately there using the residue-zero meshes. Even all twelve measurements have gap at most $O(M^{-4})$. Reusing these adversarial choices on revisits defeats adaptive motion too. This is the same common-scale distinction as in [the two-point measurement](campaign59_shortbands.md), now with the discrete height and actual origin list.

## Price at the exact resonance

For word recognition, physically move in either direction around the cycle and pay the number of edges traversed. Require one common worst-case cap on reports and another on moves. The table gives minimum moves. A travel bit may be revealed quite late.

| Reports allowed | Fixed offsets with known sign | Adaptive, known sign | Adaptive, sign given only after all reports |
|---:|---:|---:|---:|
| 1 or 2 | Impossible | Impossible | Impossible |
| 3 | Impossible | 7 | 7 |
| 4 | 6 | 5 | 5 |
| 5 or more | 5 | 5 | 5 |

For fixed scripts the best four-report offsets include $0,1,4,6$, and the best five include $0,1,2,4,5$. Slide any traversed arc to start at zero by rotation uncertainty, so enumerating increasing offset subsets suffices. Fewer than five moves can see at most five consecutive positions and those still have a common word. For adaptive scripts keep the complete candidate list, present offset, remaining count and date of disclosure. Partition by the next reading and minimize cyclic distance plus maximum remaining price. At disclosure, split by sign and convert to oriented offsets. The checker includes waiting at the present point when a later bit is due. Without the travel bit no number of reports suffices, by the reflected coupling just proved. The initial expectation about two reports at exact resonance failed. At small nonzero detuning the same coupling is broken by one shared height.

The changes above concern reading an already supplied jet to chosen accuracy. They give no acquisition theorem for an entire map or inference of a special zeta frequency.

### Replays

Run `python -B -m composition.sixty.MODULE --out PATH` separately for `markedmotion`, `markedprefix`, `markedclock`, `markeddrift`, `markedguide`, `markedgauge`, `markedbanks` and `markedlocal`. Run `python -B -m unittest test_composition60_marked` for independent checks. The [LIX finite prefix](campaign59_detune.md#the-first-certified-change) covers both detuning signs through height 41 and the uniform derivative region from 42 on. The new claims about label counts and conditioning are asymptotic with the stated worst-case contracts.
