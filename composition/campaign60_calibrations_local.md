# One marked reading before the second boundary

[Guide](campaign60_calibrations.md) · [Prediction log](sixty/calibrations_local.md) · [Calculation](sixty/calibrations_local.py) · [Signs, periods and probes](../artifacts/campaign60/calibrations_local.json) · [Tests](../test_composition60_calibrations_local.py) · [Coxeter comparison](campaign60_calibrations_localmetric.md)

**A completely zero folded product can hide twenty-one independent answers at its next boundary.** On the historical eight chambers the last surviving answer persists four more steps after that zero. The surviving quantity obeys the derivative of matrix multiplication. On a marked braid an ordered pair of Weyl factors changes which single scalar can be measured. On local unit characters an affine version of this probe has a sharp price even when the character is renewed after each measurement.

## The history of a single arrow

Keep the [actual 128 arrows](campaign59_twisted.md) with $h$ the nontrivial central stabilizer, and the quoted lift lists. Use grade $c(g,i)$ in $\mathbb F_2$ as there. For each of the 2,048 composable ordered pairs the verifier independently changes either lift by $h$. Both the historical and independent-bit actions give
\[
 c_1,\ c_2,\ c_{21}=c_1+c_2 .
\]
The two flips leave the product and endpoints unchanged. The single interior question “what is the first grade?” suffices to recover both grades given the product. Once only the product remains no continuation can recover that grade. The same holds for any chosen prefix in a longer unknown factorization. It recovers the suffix grade too. Recovering all $n$ grades costs $n-1$ such bits since every binary string of the given parity occurs. This gives a multiplication rule for the [two moving factors](campaign59_galleries.md#interchanging-two-measurements). With only the endpoint chambers and no product, both lifts have to be resolved for a two-factor answer.

The uncertainty here allows independent choices of arrow lifts. The historical products retain $T^2=h$ for either lift and $S^2=1$. The independent control has both squares equal to one. One interior reading of a repeated **same** lift of $T$ identifies that lift. Its square is already fixed. On the [earlier hidden-section question](campaign59_twisted.md#four-observations-calibrate-a-moving-reader) the first step of $T,S,T,S$ gives the relative sign of $T$, and the product gives the parity indicating scalar versus order-sensitive $S$. They leave six of twelve starting behaviours in one of the first-sign classes before using the product. After both observations four can still agree in the order-sensitive class. The four physical sign observations remain necessary for predicting every continuation. Distinguish the sign of a product from the signed additive quotient below.

## Charge only what reaches the next boundary

Identify the integral arrow algebra by the chosen section with matrices of size eight over $\mathbb Z[h]/(h^2-1)$. Write a general element as
\[
               B=S+(h-1)Y .
\]
Here $S$ is the public folded matrix. $Y$ records the hidden grade-one coefficients. Its entries are independent integers since the grade-zero coefficients are $S-Y$. Letters $S_i$ in a list below denote these known matrices. This use is distinct from the fixed reflection $S$ above.

The [signed additive quotient](campaign59_twisted.md#all-ordered-products-before-the-fold) retains both loop traces modulo two, with their sum already determined by the fold. It need not respect arbitrary multiplication on representatives. For example a nonloop dies but gluing its opposite can give a surviving loop. Ask instead what must be kept **before** that quotient to pass a future multiplication and then close. After the list $B_1\cdots B_n$, glue one arbitrary known arrow $C$, and take the signed quotient. Products are in matrix order.

Since $(h-1)^2=-2(h-1)$, the unreported part before this last operation is exactly
\[
       D=\sum_{i=1}^n L_iY_iR_i\bmod 2,
       \qquad L_i=S_1\cdots S_{i-1},\quad R_i=S_{i+1}\cdots S_n .
\]
Empty products are identities. The needed new bit is the ordinary matrix trace of $D$ times the fold of $C$, meaning $\operatorname{tr}(D S_C)$, up to the known grade contribution of $C$. Taking a grade-zero matrix unit reads any specified entry. This uses actual arrows. A single physical moving-coefficient test of the [81-cycle action](campaign59_twisted.md#the-physical-coefficient-and-the-price-of-trace-precision) can read the grade at closure. The fixed opposite chamber gives only the fold. If $C$ is announced before discarding the lift, at most **one bit** is required. After a premature quotient, even a request closing just one nonloop can fail.

### Exact number of bits for a late challenge

Let $a_i=\operatorname{rank}_{\mathbb F_2}L_i$, $b_i=\operatorname{rank}_{\mathbb F_2}R_i$ and put $a_{n+1}=0$. A joint message before learning $C$ costs exactly
\[
        \boxed{\quad \sum_{i=1}^n(a_i-a_{i+1})b_i\quad}.
\]
Indeed the possible matrices in the $i$th summand form the tensor product of the column space of $L_i$ and row space of $R_i$. The former spaces nest downward, the latter upward. Split the column flag into successive complements. Each such row of coordinates can use exactly its last allowed right space, of dimension $b_i$. Every matrix in the resulting sum occurs, and any two that differ can be separated by one closing arrow. If independent senders each see only their own lift after learning all folds, their total fixed-width cost is $\sum_i a_i b_i$. Holding the other lifts fixed proves every individual lower bound.

Use alternating folded matrices $I+P_S,I+P_T$ on the eight actual chambers, with either start. Here $P_g$ is the chamber permutation. Allow arbitrary integral lifts at these folds. The control in the last column instead imposes the same hidden matrix $Y$ on every factor. All counts come from independent binary column elimination on the product derivative.

| Factors | Joint | Separate | Same $Y$ |
|---:|---:|---:|---:|
|1|64|64|64|
|2|48|64|32|
|3|40|64|35|
|4|31|56|20|
|5|21|41|14|
|6|10|20|6|
|7|6|10|4|
|8|3|4|2|
|9|1|1|1|
|10 and beyond|0|0|0|

Successive ranks of the folded product are $8,4,3,2,1,0$ starting at zero factors. These also follow by the ordinary eight-cycle action. Over $\mathbb F_2$ each edge matching takes differences at its four pairs and repeats them on both endpoints. Applying the other matching induces the cyclic first difference on four values. Its successive ranks are $3,2,1,0$ since $z^4-1=(z-1)^4$. At length nine only the fifth lift can matter. Paying to keep an extreme lift after learning this horizon buys nothing. At length ten every fold already kills at least one side of every term.


### Reuse of one lift and the first mixed term

Repeat a single lift with fold $P_g$ of order $d=1,2,4$. For an arbitrary common hidden matrix the sharp charge at length $n$ is
\[
  \frac{64}{d}\max(0,d+1-2^{v_2(n)})\ \text{bits}.
\]
Multiply the derivative on the right by $P_g^{1-n}$. What remains is the sum of the first $n$ conjugations on ordered chamber pairs. Each orbit has length $d$ by regularity on the effective quotient. In its cyclic module $\mathbb F_2[z]/(z-1)^d$ the sum is multiplication by $(z^n-1)/(z-1)$, with order $2^{v_2(n)}-1$ at one. This proves the formula. When the only hidden entries are the independent signs **on the eight occupied permutation addresses**, divide by eight since these too form free cycles. If just the central lift of the whole group element changes, the cost is one bit for odd $n$ and zero otherwise. The verifier retains all 16 historical labels through $n=16$.

Return to the ordinary quotient at precision $2^k$. For two factors the missing matrix is
\[
            S_1Y_2+Y_1 S_2-2Y_1Y_2 .
\]
Thus a purely additive treatment fails already at four, for two copies of $h-1$. Given all folds, if two independent senders must preserve every late closing test, the sender on the left now owes $64(k-1)+8\operatorname{rank}_2 S_2$ bits. A difference $B$ of its possible matrices can be ignored precisely when $B S_2=0$ and $2B=0$ modulo $2^k$, by allowing $Y_2$ to be zero or the identity and then arbitrary. Hence $B=2^{k-1}B_0$, with $B_0 S_2=0$ modulo two. The count follows. Interchange the sides for the other price.

For a **single loop** of fold one, raised to the $n$th power, the number of bits needed to recover its hidden coefficient modulo $2^k$ is $k$ at odd $n$ and $\max(0,k-1-v_2(n))$ at even $n$. The output is $(1-(1-2y)^n)/2$. The odd residues modulo $2^{k+1}$ raised to an odd exponent permute. At even $n$, signs disappear and the residues congruent to one modulo four form a cyclic group of order $2^{k-1}$, generated by five. This follows by successively squaring five, each square increasing the order of divisibility of the difference from one by one. The script checks the actual powers at all 128 pairs of $k\le8,n\le16$. Thus a charge for the original unmultiplied coefficient can overprice a product even when the answer requires high precision.

## Transfer to the marked braid

Use the [four 202-crossing histories](campaign59_jacobi.md#the-marked-braid-under-a-changing-character), the same additive character shared within a normalized reading and an independently renewed nonzero character multiplier for **each** new reading. The exponent of an ordinary displaced trace is $Q_i(z)$, always nonzero for nonzero $z$ on these four histories over $\mathbb F_{13}$. No number of such probes identifies the history with arbitrary renewal.

Now pay for **two ordered Weyl factors** within one normalized reading. Their net displacement is $z=v+w$ but the exponent before multiplication by the hidden character parameter is
\[
               Q_i(z)+\frac{v_1w_2-v_2w_1}{2}.
\]
This follows directly by applying the two operators $W(q,k)e_y=\zeta^{k(y-q/2)}e_{y-q}$ in matrix order. Equivalently place one insertion on either side of the braid lift and use cyclicity with the corresponding order. At a fixed nonzero $z$ every scalar shift is possible. Forgetting the ordered factorization before evaluating the product loses that shift. Reversing the order keeps $z$ and negates the shift. Reversing both phase conventions along with it would change the experiment.

| Ordered pair $v,w$ | Unshifted exponents | Added scalar | Histories giving one |
|---|---|---:|---|
| $(0,8),(1,1)$ | $(4,4,3,1)$ | 9 | 0 and 1 |
| $(0,9),(1,11)$ | $(11,4,11,6)$ | 2 | 0 and 2 |

The two bits recover the history even with complete renewal. Both reversed products return a nontrivial phase on every history, destroying the distinction. Under renewal every nonzero exponent can yield any nontrivial thirteenth root. Thus a single such reading has at most two guaranteed outcomes. The optimum is two normalized readings costing four Weyl factors. A lone factor in either reading would give no guaranteed information. With a single net displacement fixed throughout, every successive probe is only a membership question about **one** fibre. The 169 possible displacements have respectively one, two, three or four different values on 13,12,48,96 choices. Only the final 96 can work, and they take three readings even adaptively. The calculation reconstructs all four braid matrices, tests every ordered pair and obtains each two-history zero mask on 156 pairs. This is a new allowance on marked presentations. It does not change the earlier pure-point obstruction or yield an invariant of the unmarked knot.


## Return to local reciprocity

Keep the [odd-prime local character](campaign59_local.md#1-a-wild-character-a-uniformizer-and-an-operator)
\[
      w(u)=(1-u^{p-1})/p\bmod p,\qquad
      \chi_i(p^n u)=\zeta^{ni+w(u)}.
\]
Use the same reciprocity convention. Inverting the representative reverses the unit exponent as well. If the measured representative is $pu$, then the available scalar label is $j=i+w(u)$. Inserting a known unit $1+pa$ changes it to $j+a$. A new external law now renews the embedding by any multiplier in $\mathbb F_p^\times$ between probes, holding it fixed within each product. The controlled observable is exactly a zero test in the worst case. The inward test of the [earlier signed loop](#reuse-of-one-lift-and-the-first-mixed-term) is now literal exponent multiplication. The $n$th power forgets $j$ altogether when $p\mid n$ and otherwise retains it.

**Exact renewal tariff.** Suppose future products require $r$ independent linear combinations of free local phase labels, and controlled probes can make arbitrary such combinations and affine shifts. Products, inverses and known units realize the operations. With fresh embeddings the sharp number of scalar probes is
\[
                         r(p-1).
\]
For the upper bound test $p-1$ values of each required coordinate. For necessity restrict the free labels to an affine copy of $\mathbb F_p^r$ on which the required combinations are injective. On an adaptive path answer nonzero whenever possible and choose a fixed nontrivial observed phase, adjusting the hidden multiplier. A forced zero removes no remaining point. The product of the affine forms on the nonzero answers is therefore zero everywhere except the unique final point. A polynomial representing such a nonzero point mass must have total degree at least $r(p-1)$. Indeed reduce by $x_i^p=x_i$ without increasing degree. In the resulting basis its unique representative is a nonzero multiple of $\prod_i(1-(x_i-a_i)^{p-1})$ at the designated point $a$. Uniqueness follows by interpolation one variable at a time. This proves the lower bound even with feedback.

The tariff is in readings, distinct from the $p^r$ messages in an exact one-shot disclosure or the $r$ scalar readings with known embedding. For a common hidden embedding a single known nonzero reference before those $r$ readings suffices. No affine shifts of $j$ alone distinguish $i$ and $w(u)$ separately. Retaining $u^{-1}$ until multiplication removes the ambiguity. If all future products kill that coordinate, the reference can be dropped entirely. The script rechecks the unit choices for $p=3,5,7,11,13$. These are scalar obligations. The local monodromy test retains its separate operator requirement.

At $p=2$ the interpolation bound reduces to one bit per surviving coordinate, equal to the signed chamber price when challenged by arbitrary closing arrows. The marked braid tests a different population. There are four points, two crossing fibres and no free affine plane of labels. The contrast suggests testing sparse populations of local characters against actual multiplicative probe lists, including where a known normalizing unit must physically be installed before two boundaries are joined. In the other direction, use the chamber calculation to predict how many simultaneous braid labels survive after tensoring two independently marked factors and passing to a chosen trace. A fresh character between the two factors inside one probe would be another law.


## A measured clock selecting the braid reading

[Forecast](sixty/calibrations_local.md#before-returning-the-calibrated-clock-to-a-stochastic-braid) · [Calculation](sixty/calibrations_localrenew.py) · [Intervals and charges](../artifacts/campaign60/calibrations_localrenew.json) · [Physical replay](../test_composition60_calibrations_local.py)

Use the same four histories. Draw the first unreported character uniformly among the twelve nonzero choices. At every boundary of normalized readings keep it with probability $1-p$ and otherwise **redraw** uniformly, independently. A redraw can give the same character. No redraw happens inside a reading containing two or more factors. This law interpolates the old adversarial models only at the two endpoints. It is a new comparison with equal history priors and a hard total stock of Weyl factors. An announced answer has to specify the history.

### Ordinary probes at every horizon

With nonzero ordinary probes $v_0,\ldots,v_n$ write $Y_j$ for the observed exponent, so $Y_j=u_j Q_i(v_j)$ with $u_j$ the hidden multiplier. The first exponent is uniform and uninformative. Each later ratio $Y_j/Y_{j-1}$ has a distinguished answer
\[
  r_i=Q_i(v_j)/Q_i(v_{j-1}).
\]
Its conditional probability is $a=1-p+p/12$. Each other nonzero answer has probability $b=p/12$. This conditional law holds even after conditioning on the whole preceding transcript and the history. Given the history the previous observation already fixes the previous multiplier. A zero direction can be replaced by an arbitrary nonzero direction and its answer ignored.

**For every horizon and every prior the alternating pair $(1,0),(1,2)$ is optimal among ordinary probes, including adaptive ones.** At every boundary it assigns four distinct nominal ratios. To prove optimality first allow an arbitrary assignment of the four histories to the twelve answers at every step. For any prior weights write the unnormalized success score after subsequent separating steps as a sum over future words of maxima of four weighted likelihoods. This expression also covers the last decision by taking the empty word. At a new step every answer starts each history at coefficient $b$ and raises exactly its assigned histories to $a$. Splitting an assigned group into two using an unused answer cannot decrease the sum of maxima. For each future word and each affected answer the gain above its common baseline is the maximum of zero and the gains from individual boosted histories. The two separate maxima sum to at least the combined one. Thus by backward induction separation always suffices. The two old directions realize that relaxed optimum on the actual matrices. The same proof allows externally given redraw probabilities varying by date.

For equal priors, among $12^n$ possible answer words let $c_{n,j}$ count those for which the largest occurrence count of any of the four distinguished letters is $j$, relabeling each step by history. The optimal ordinary success is
\[
 \frac14\sum_j c_{n,j} a^j b^{n-j}.
\]
In particular $c_{2,j}$ for $j=0,1,2$ are $64,76,4$. For a fixed colliding pair, such as histories zero and one sharing the first reading 7, only their two distinguished letters count. The other ten are uninformative. A majority of those two with fair ties is optimal for equal priors. For $p<1$ the mean score difference per transition is $1-p$ in favor of the true history, and the independent changes give consistency by the law of large numbers. At $p=1$ all ordinary probes are uninformative.

### Spending the same factors differently

The exact best success probabilities allowing ordered products are as follows.

| Factor stock | Optimal success | First redesign as redraws increase |
|---:|---|---|
| 1 | $1/4$ | none |
| 2 | $\max(1-3p/4,\,1/2)$ | $p=2/3$ |
| 3 | $\max(1-p/4-p^2/2,\,1-p/2)$ | $p=1/2$ |
| 4 or more | $1$ | two crossed zero sets |

Any single reading contains only the zero event and a uniformly masked nonzero answer. Thus its best success is at most one half, attained by a shifted probe. A nontrivial split of three factors can use a pure probe and one shifted probe. If the shifted reading has a nonempty proper zero set it contributes one definitely distinguishable class. Among nonzero histories let $d$ be the number of distinct nominal ratios. The score from this part, before division by four, is $d(1-p)+p$. The same bound holds in either order. When zero is seen first the next pure reading alone is uninformative. Conditional on any first nonzero value, histories giving nonzero on that first test have equal weights, so adaptively choosing the second test cannot evade the bound. Here $d\le3$. With no zero set the ordinary two-reading bound applies, and a constant zero conveys nothing.

Attain the mixed score with $(1,0)$ and the product $(0,8),(1,7)$. The latter has net $(1,2)$ and shift $-4$, changing $(4,10,6,5)$ to $(0,6,2,1)$. Reversing the product gives $(8,1,10,9)$, losing the protected zero. Thus $d=3$ in the intended order. The all-ordinary scores come from the preceding formula. The two crossed products already exhibited give exact recovery at stock four. The [test](../test_composition60_calibrations_local.py) enumerates actual hidden multiplier paths at both breakpoints and both endpoints, including both orders of the mixed schedule.

### Put the clock back

At each boundary independently choose a uniform point of the [original silent intervals](campaign60_calibrationsphase.md) of one cap $N$. Trigger a redraw exactly when the point loses silence at displacement $d$. This is an imposed sampling rule for the comparison. The clock by itself implies no distribution on characters. Then
\[
               p=1-T_N(d)/T_N(1).
\]
The archived bounds on the **lengths** give the following exact decisions, with probabilities rounded here.

| Cap | $d=3/2$ | $d=7/4$ | $d=2$ |
|---:|---:|---:|---:|
| 473,859 | 0.339407 | 0.618751 | 0.728423 |
| 532,468 | 0.389570 | 0.635488 | 0.735380 |
| 532,469 | 0.389570 | 0.635488 | 0.735380 |

At $3/2$ both stocks two and three should spend only ordinary factors. At $7/4$ stock two should still buy ordinary readings while stock three should buy one shifted product. At $2$ both stocks should buy a product. In the reverse direction a switch of the preferred three-factor schedule detects whether the retained duration falls below one half of its original value. The stock-two switch detects the one-third threshold. The earlier midpoint of initial and final durations has a different baseline. Testing this prediction under a shared clock start, so redraws at different boundaries become correlated, requires a new conditional likelihood law.
