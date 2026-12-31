# LX · One paid reference removes the fresh component of the clock

[Guide and flag geometry](campaign60_renew.md) · [Calculation](sixty/renewclock.py) · [Exact laws, tagged populations and braid panels](../artifacts/campaign60/renewclock.json) · [Checks](../test_composition60_renew.py)

There are two different clocks here. The [pair experiment](campaign59_leak.md) hides whether two samples share a scale. The [displacement experiment](campaign60_calibrations_local.md#put-the-clock-back) uses a measured loss of silence to set the probability of renewing a character. We use both mechanisms with an explicitly coupled reference. No coupling follows from the original observations alone.

## A tag that distinguishes partial reuse

Use the [incident corner sign](campaign60_renew.md#a-paid-comparison-between-planes) $(-1)^{t+b_L+b_M}$. On one side of a pair, the character bit $t$ and all the basis bits $b_L$ are independent fair bits. On the other side keep or independently redraw each **family**, the single character and the entire list of bases. A redraw is allowed to give the old value. The reuse decision may be correlated between families. It is independent of the actual random signs. Charge each side for every reference it uses.

Take the same three edges of a local triangle on each side and subtract their binary readings. Let $c,b$ be the indicators of character reuse and basis reuse. The difference word is uniform on the indicated set.

| $c,b$ | Support | Second moment of the average of three sign products |
|---|---|---:|
| 0,0 | all eight words | $1/3$ |
| 0,1 | 000 and 111 | 1 |
| 1,0 | the four even words | $1/3$ |
| 1,1 | 000 | 1 |

A single sign product has conditional mean $cb$. Multiplying two distinct products gives mean $b$. Multiplying all three gives mean $c$. These three moments and the constant recover all four mixture weights. Two edges per side cannot distinguish reuse of just the character from completely fresh frames. At any two edges the basis terms alone supply independent uniform bits if the edges differ, and a single common bit if they coincide. A triangle is the first comparison that separates the whole mixture. This measures a population law. Observing 000 does not certify reuse on that trial.

## The paired population with very rare sharing

Take the old [same-threshold two-point observation](campaign59_leak.md#what-to-subtract). Write $A$ for the event that the two samples share the entire squared scale, of probability $\rho>0$. Let $H$ indicate two hits, with conditional probabilities $J_s=H_{2b}(y)$ on $A$ and $J_f=H_b(y)^2$ otherwise. Impose $A=\{cb=1\}$. Conditional on the reuse choices, the tag draws are independent of the hits. Then for just **one reference per side**, with $Z$ the product of those two measured signs,
\[
                 \mathbb E[ZH]=\rho J_s .
\]
This holds even if some fresh-scale trials keep just one family. Unpaired independent tags unrelated to $A$ would fail this test. If the persistent part is merely the clock and the exponentials redraw, the retained component is the [clock-only population](campaign59_leak.md#which-part-of-the-clock-stayed-fixed), with its different coefficient.

Apply the earlier ratio at $h,2h,4h$ to the three signed means. The unknown $\rho$ cancels. There is no separate experiment to estimate a restarted population in this protocol. On all 108 [old double-ball inputs](../artifacts/campaign59/doubleball.json) including the four choices of sharing probability, the calculation forms positive and negative contributions separately. For this replay take both families fresh on independent-scale trials. Their probabilities of a positive and a negative signed hit are respectively $\rho J_s+(1-\rho)J_f/2$ and $(1-\rho)J_f/2$. We treat the archived decimal probabilities as fixed inputs to this linear mixing step.

| $h$ | Earlier raw misclassifications out of 36 | Signed misclassifications |
|---|---:|---:|
| $2^{-8}$ | 24 | 24 |
| $2^{-12}$ | 1 | 0 |
| $2^{-16}$ | 0 | 0 |

At dimension four on the selected law with $\rho=1/256$ and $h=2^{-12}$, the raw value 4.74417 had selected the time shift. The signed value 5.33296215 selects the intervention. The [earlier subtraction](campaign59_leak.md#return-to-actual-readings) also succeeded, at a different value because its population was proportional to $J_s-J_f$. The exact identity above removes every fresh-scale contribution in expectation. It does not remove the finite-radius bias of $J_s$ itself, as the first row demonstrates. These are population classifications on the earlier quadratures, without new experiments or sampling confidence claims.

### The cost when the reuse probability is itself the target

For this comparison let the whole frame be shared or the whole frame be fresh. Spend $r\le40$ independent binary **rows** of the clean panel on both sides. A collision of the resulting labels has probability one under sharing and $q=2^{-r}$ under restart. The hit and loss statements just proved use only one row. With several, let $I$ be the collision indicator and set $Z_r=(I-q)/(1-q)$. Then
\[
 \mathbb E Z_r=\rho,\qquad
 \operatorname{Var} Z_r=(1-\rho)\left(\rho+\frac1{2^r-1}\right),\qquad
 \mathbb E[(Z_rH)^2]=\rho J_s+\frac{1-\rho}{2^r-1}J_f .
\]
For these two label laws all nonmatches certify a restart. On matches the likelihood ratio is constant. Thus the collision alone is sufficient for $\rho$ and the displayed affine estimate is the unique unbiased function of it for all $\rho$.

The smallest rank making accidental matches no more numerous than shared matches satisfies $2^r\ge(1-\rho)/\rho$. At $\rho=1/256$ this needs eight. Minimizing variance times the expected number of charged references gives a different answer. Compare full purchase $2r$ with reading the two sides in rounds and stopping at the first discrepancy. The latter costs $2(\rho r+2(1-\rho)(1-2^{-r}))$ on average. This assumes both sides remain queryable. The exact minimizers among these forty rank choices are as follows.

| $\rho$ | Fixed purchase rank | Stopped purchase rank |
|---|---:|---:|
| $1/2$ | 1 | 2 |
| $1/4$ | 2 | 4 |
| $1/16$ | 6 | 9 |
| $1/256$ | 11 | 17 |

A local four-plane flag supplies at most four independent rows. Repeating the same pilot during a fixed frame cannot reach eight. Replacing the receiver by the connected forty-plane panel does reach it. This is a choice of rank for a specified family of estimators at a given design value of $\rho$, with no claim about every adaptive sequential estimator.

## Returning the character to the four marked knots

Reconstruct the [actual four 202-crossing words](campaign59_jacobi.md#the-marked-braid-under-a-changing-character) in their archived order. One epoch supplies one ordinary trace exponent $Y=uQ_i(v)$ at 13, with a uniform nonzero multiplier $u$. Attach to that epoch the finite flag whose character bit indicates whether $u$ is a nonsquare. This quadratic class is the imposed link between the two experiments. The absolute multiplier is absent from the flag. Keep the basis signs hidden and allow fresh independent signs in each epoch. A **pilot** pays for the three edges of a triangle in the same epoch. It yields the character bit exactly and hence the quadratic class of $Q_i(v)$. Fewer edges have the same distribution for either bit.

If the acquisition instead permits a second ordinary displacement in the same epoch, $Q_i(1,0)=7$ on all four histories. One such direct reference recovers $u$ and then $Q_i(1,2)=(4,10,6,5)$ suffices. With renewed epochs announced and an initial reference required, the expected number of these direct references over $n$ boundaries of redraw probability $p$ is $1+np$. For the full flag frame, the corresponding clean price is $40(1+np)$ when the entire frame redraws at the announcement. If only the character changes after the initial calibration, one incident comparison suffices upon each announcement, giving $40+np$. These prices require the renewed readings to be acquired before their own epochs close.

### Why the second pilot must sometimes be chosen adaptively

Take the adversarial fresh-multiplier limit with no same-epoch direct displacement. For every nonzero $v$, all four $Q_i(v)$ are nonzero. After the pilot only their square classes matter. Scaling $v$ multiplies the exponents by a square, leaving fourteen possibilities. The calculation finds only one balanced split, $01$ versus $23$ as sets of history indices. All four singleton splits occur.

* Two fixed pilots cannot identify four histories. Two binary columns with four distinct joint answers would have to be distinct balanced splits up to complementation. Exactly 56 unordered triples work.
* Two adaptive pilots suffice. At $(7,1)$ the first two exponents are squares, the last two nonsquares. In the first branch ask $(2,1)$ and in the second ask $(0,1)$. Both decisions use the initial pilot before ordering the second displacement.
* More generally, for fixed schedules needing distance $d=2e+r+1$ against $e$ wrong and $r$ erased whole binary answers, the exact length is $2d+[d\text{ odd}]$. To separate 0 from 1 requires at least $d$ measurements of their singleton types. Likewise 2 from 3. At equality the two sums are $d$ each and nothing else can be used. The sum of the smaller singleton counts on the two sides must then be at least $d$ for cross pairs. Equality forces all four counts to be $d/2$. For odd $d$ take floor and ceiling on each side and append the balanced split once. Damage here affects the final pilot answers. A failed component edge of a triangle has its own [repetition price](campaign60_renew.md#a-paid-comparison-between-planes).

### A stochastic change and a paid late decision

With probability $1-p$ keep the same multiplier for the second displacement and with probability $p$ redraw it independently, allowing a repeated value. Use equal priors on the quartet. The best **fixed** two-displacement success rates with zero, one and two pilots are
\[
                   1-3p/4,\qquad 1-p/2,\qquad 1-p/4 .
\]
On a redraw there are at most one, two or three distinct labels respectively. A retained multiplier cannot give success above one. The first two bounds are attained by $(1,0),(1,2)$ with the available pilot placed last. For the third take $(0,1),(2,1)$. There are 24 unordered pairs with four distinct retained ratios and three distinct sign words. Use the ratio when it names a compatible candidate and otherwise choose any compatible candidate. This is exact under retention and still optimal upon redraw because the compatible histories then have equal likelihood. The adaptive two-pilot decision above is exact under either branch.

Return to just the first two histories, using the colliding first reading $7u$. The old $(1,2)$ reveals two squares, so the late pilot there buys nothing. The four directions $(j,1)$ with $j=2,4,9,10$ instead give opposite classes and exact identification with a pilot. Take $(2,1)$, with values 5 and 3. Divide the second exponent by the multiplier recovered at the first observation. If the result lies outside $\{5,3\}$ the posterior error without buying the pilot is $1/2$. At either nominal result it is $p/(12-10p)$. Indeed each nominal answer has total mass $(6-5p)/12$ with the wrong history contributing $p/24$. A restart is hidden throughout.

Allow buying the pilot **after seeing the second exponent, while the epoch remains live**. Price the whole triangle at $1/9$ of one wrong answer. Buy off the nominal list, and on it buy exactly when $p>12/19$, breaking ties by declining. The expected bill is
\[
                      \min\left(\frac{19p}{108},\,\frac19\right).
\]
Buying beforehand would cost $\min(p/2,1/9)$ optimally. A free announcement of the renewal event before the reference expires would lower the bill to $p/9$. Buying after losing the reference leaves error $p/2$.

Use [the inherited silent lengths](../artifacts/campaign60/calibrationsclock.json) with $p=1-T_N(d)/T_N(1)$. The price was chosen after seeing those lengths to test this switch. Comparing their rational bounds to $12/19$ gives the following rule **on nominal readings**.

| Cap $N$ | $d=3/2$ | $d=7/4$ | $d=2$ |
|---:|---|---|---|
| 473,859 | decline | decline | buy |
| 532,468 | decline | buy | buy |
| 532,469 | decline | buy | buy |

At $7/4$ this separates two clock populations that led to the same decision in the [ordered-factor experiment](campaign60_calibrations_local.md#put-the-clock-back). One changed acquisition rule has therefore made the displacement informative for a different decision. All these prices keep the original braid population and impose a finite flag interface. They do not purport to infer that coupling from a knot determinant.
