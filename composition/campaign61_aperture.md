# LXI · Seven traces recover a moving two-interval aperture

[Question 4](campaign61_plan.md#4-a-moving-aperture-can-have-the-correct-size-and-the-wrong-multiplication) · [Forecast](sixtyone/aperture.md) · [Earlier inverse](campaign60_aperture.md) · [Exact computation](sixtyone/aperture.py) · [Data](../artifacts/campaign61/aperture.json) · [Tests](../test_composition61_aperture.py)

**The uniform deadline for at most two active intervals is seven.** Six consecutive traces can hide the difference between no real splitting and one on a region of positive measure. At that date there are at most two candidate widths. One bit of feedback suffices. Revealing the rotation in advance reduces the sharp deadline to six.

The companion experiments change the [allowed angular movements](campaign61_aperture_moves.md), the [physical measurement calendar](campaign61_aperture_calendar.md) and the [boundary conditions for transport](campaign61_aperture_transport.md). Each can change the decision even when the previous readings agree.

## One subject and two observations

Use the [actual octonion controls](campaign60_measured.md#one-observer-over-time), Haar measure on a circle, and a single rotation. A position in the active set switches on both named generators of its pair. The two pairs see consecutive positions. A single endomorphism at a given start must commute through the whole dated list. Let $L_j$ be the mass inactive at positions $0,\ldots,j$ simultaneously, $L_{-1}=1$, $q=L_0$. Keeping the union of active axes over $r$ consecutive dates gives
\[
 d_r=1+2L_{r-1}+5L_r,\qquad
 \mu_{\mathbb R}(r)=L_r,\qquad \mu_{\mathbb C}(r)=2L_{r-1}-L_r.
\]
Here $d_r$ is the unnormalized population trace of the commutant. The two masses count where a proper idempotent exists inside a fibre. We pay for $d_1,\ldots,d_m$ and want the width and both splitting masses **through the paid date**. Neither the origin nor the hidden itinerary is supplied. No forecast of a later aperture or motion is implicit.

Write $P_t=L_{t-2}-2L_{t-1}+L_t$ for the unconditional mass active now with first return to activity after exactly $t$ steps. This is inclusion and exclusion applied to the two ends of an inactive run. Include the label $\infty$ when some positive mass never hits. On finite returns a run spanning a return of length $t$ contributes $(t-j-1)_+$ to $L_j$ per unit of its starting mass. The never-hit part contributes its own mass. These facts apply also to rational rotations without specifying a single orbit.

## The geometric constraint behind the inverse

For at most two intervals the following implication is the useful one. Only the **presence** of the indicated first returns is needed.
\[
\begin{array}{ll}
 P_1 P_3 P_5>0 &\Longrightarrow 2L_7\le L_6,\\
 P_4(P_2+P_6)>0 &\Longrightarrow 2L_7\ge L_6.
\end{array}
\]
Thus a list of short return times controls how much of a longer inactive run must survive. This is a geometric restriction beyond positivity, convexity and counting the return labels. The [finite proof](#finite-proof-by-clipping-actual-intervals) uses only linear comparisons over the integers.

All three odd tests matter. Use the parameter convention $(p,u,r,s,a)$ for consecutive active and inactive lengths $p,r,u,s$ and step $a$, dividing everything by $N=p+u+r+s$. Drop tests 1, 3 or 5 in order. The examples $(4,1,20,3,11),(4,1,14,9,11),(4,1,11,4,7)$ retain the other two yet reverse the inequality. On the even side $(5,4,10,5,11)$ has 2 and 6 alone, and $(1,1,7,3,1)$ has 4 alone. Both fail. The two-component assumption matters too. Take polygon cells $0,1,4,9$ active on 19 with unit step. The consecutive return gaps are $1,3,5,10$. Three active components give $2L_7>L_6$. The cells $0,3,4,5,12$ on 21 with step two have gaps $2,4,6,1,8$, giving $2L_7<L_6$ despite all three even tests.

## A decoder that also prices rounding

Treat $q$ as a trial variable $x$. Generate affine forms $L_0=x$, $L_j=(d_j-1-2L_{j-1})/5$. Let $r_i$ be the root of $P_i(x)$ for $1\le i\le6$. The slopes are $-12/5$ for $i=1$ and $(49/25)(-2/5)^{i-2}$ thereafter. Every valid width lies between
\[
 a=\max(r_2,r_4,r_6),\qquad b=\min(r_1,r_3,r_5).
\]
Let $x_*$ solve $2L_7(x)=L_6(x)$. The difference on the left minus right has strictly negative slope. At an interior width both geometric tests apply, so the width equals $x_*$. At the lower endpoint of a nondegenerate interval all three odd tests apply, forcing $x_*\le a$. At the upper endpoint all three even tests apply, forcing $x_*\ge b$. Thus
\[
 \boxed{q=\min(b,\max(a,x_*))}.
\]
This formula also handles a degenerate interval. Feed $q$ back to the affine recurrence for every requested reading. It uses no equality branch on nearly coincident data.

Already after **six** reports the candidate set has at most two members. Add $L_6(x)\ge0$ to the lower bounds. A strict interior solution would have all six $P_i>0$ and $L_6>0$. A length-seven inactive run requires a return of length at least eight or the never-hit label. This violates the [six-label bound](campaign60_aperture.md#how-topology-restores-or-destroys-the-deadline). One binary answer selecting the smaller or larger endpoint resolves the ambiguity. Equivalently compare the top degree at the first date, $L_1$, against its predicted midpoint. The comparison needs the data or a stored reading by then. A **single exact** top degree and $d_1$ recover $q$ immediately by $q=(d_1-1-5L_1)/2$. An early action cannot be repaired by a late seventh reading.

For arbitrary absolute trace errors bounded by $\eta$, the displayed decoder has width error at most
\[
 \frac{77933}{576}\eta .
\]
Indeed min and max preserve the largest Lipschitz bound in the maximum norm. At fixed trial width the error in $L_j$ is at most $(1-(2/5)^j)\eta/3$. Thus the six return roots, including the first separately, all cost less than $27\eta$ by their slopes. Solve $2L_7-L_6=0$ first as $L_6=2(d_7-1)/9$. The amplification there is exactly $(5/2)^6(2/9+1/3)-1/3$. A subsequent recovered $L_j$ has error at most $(2/5)^j$ times the width bound plus $(1-(2/5)^j)\eta/3$. The formula is an extension to rounded inputs. It does not certify their physical realizability.

The constant is sharp. On $N=664097$ take $(248206,60482,232845,122564,61282)$ and $(191588,39167,390895,42447,312433)$. Their width difference is $77933/N$ and the seven trace differences alternate $+576/N,-576/N,\ldots,+576/N$. Their midpoint is possible under errors $288/N$ on either side. In contrast an exact top degree with the same rounded first trace costs at most $\eta/2$ in width. With both readings rounded at the same tolerance the direct bound is $3\eta$. These compare prescribed instruments at an absolute error scale.

## Can the bit be sent without feedback?

The [marked pilot comparison](campaign61_renewal_marks.md#a-change-of-amplitude-reverses-the-preferred-deadline) suggests asking **which observation** the sender can use. Fix arbitrary real endpoints and unknown rotation. Require exact recovery from the six traces and a zero-error side message. Its decoder sees all six. Its encoder sees the indicated measurement alone, with no feedback unless specified.

| Encoder input | Minimum alphabet |
|---|---:|
| Width $q$ before the reports | Continuum |
| Real splitting mass $L_1$ before the reports | Continuum |
| The support of first returns through five | 2 |
| $L_1$ after receiving the comparison threshold from the decoder | 2 |

For the third encoder send $\mathbf1_{P_1P_3P_5>0}$. In any collision the smaller width has all three positive by the slopes above. The larger has $P_2,P_4,P_6,L_6>0$, so at least one of the tested three must vanish by the six-label bound. The two candidate endpoints determine the decoding convention. The fourth encoder is the midpoint comparison already given. Its return channel to the encoder is free in this row. The collision below rules out a constant message in either case. The support test uses exact population information about zeros. No finite-sample confidence guarantee follows without a mass margin.

For the first two lower bounds use the [three rays](campaign61_aperture_moves.md#what-buys-a-sixth-common-reading) of the chamber that also realizes the turns at 17 and 37. Normalize each ray to unit mass. All convex combinations still give two legitimate geometries with the same six reports by linearity in this chamber. On the first two rays the common values of $(q,L_1)$ are $(3/4,1/2)$ and $(7/10,2/5)$. On the third ray the differences, second history less first, are
\[
               \Delta q=15625/377369,\qquad
               \Delta L_1=-6250/377369.
\]
Fix either scalar. Mixing the first two rays gives a nondegenerate interval $I$ on the diagonal of its pair plot. The third gives a point $(x,y)$ off the diagonal. Their convex hull contains all ordered distinct pairs in a sufficiently short interval about the midpoint of $I$, with the appropriate orientation. Indeed for any such pair $(u,v)$ assign the third ray weight $\theta=(v-u)/(y-x)$, then $(u-\theta x)/(1-\theta)$ lies in $I$ since the weight is uniformly small. This varies the **actual interval lengths and rotation**, without mixing the population laws.

Thus every two different scalar values in that short interval require different messages, even though the decoder may have only two candidates at a time. Sending the scalar exactly suffices. For width error at most $\epsilon$ and exact traces, each scalar-only alphabet instead has size $\Theta(1/\epsilon)$. Take separated values in the interval for the lower bound and uniformly quantize the scalar for the upper, using $d_1$ for $L_1$. This gives a continuous version of the marked pilot's conflict graph. In reverse it predicts the missing price if an angular sensor may choose a reporting threshold only after the anonymous readings arrive.

## The smallest common polygon

For the grid count all starting cells with equal weight. On $N=134877$ use the two rows below. Both steps are coprime to $N$. The integer counts are also exact Haar masses after division by $N$, because the translates preserve the within-cell fractional position.

| Row | $(p,u,r,s,a)$ | $NL_0,\ldots,NL_7$ |
|---|---|---|
| A | $(49990,12250,47657,24980,12490)$ | $72637,47897,23157,10667,480,240,0,0$ |
| B | $(38628,7987,79459,8803,63437)$ | $88262,41647,25657,9667,880,80,64,48$ |

The six common trace numerators are $519636,346456,234526,158611,137037,135357$. The seventh changes by 368. An immediate real splitting decision costs one bit on this pair. For a common data stream through six with $q_B>q_A$ the exact bounds are
\[
 q_B-q_A\le\frac{15625}{134877},\qquad
 |a_B-a_A|\ge\frac{546}{15625}(q_B-q_A),
\]
where steps in these inequalities are folded to $[0,1/2]$ in **turns**. Both follow from the finite argument below. The first is attained above. Since $\Delta L_6=(64/15625)\Delta q$, a positive grid count discrepancy $N\Delta q$ is at least 15625 on any common $N$-grid. This proves minimality even if one permits nonprimitive steps. It does not constrain experiments using two different denominators.

The second bound is attained on $343497$ by $(45843,37500,220178,39976,77476)$ and $(33859,33859,156828,118951,78022)$. In particular supplying the folded step suffices after six. Five still fail on the same step. On $34993$ take $(7892,7500,19065,536,8036)$ and $(7780,4487,14434,8292,8036)$. These last examples retain all Haar starts, including multiple orbits.

## How many first-return labels are necessary?

The exact minima for a six-reading collision are **nine labels in total**, **five on the larger list**, and **nine for the longest finite return if every orbit hits**. The first two prices count the two lists separately, including $\infty$ whenever needed. The last is a separate minimization.

Indeed $\Delta L_j=(-2/5)^j\Delta q$ forces 1, 3, 5 in A and 2, 4, 6 in B. Both need a later label, as $L_5(A)>0$ and $L_6(B)>0$. The even test gives $L_7(B)>0$, requiring at least nine if all orbits hit. The [archive](../artifacts/campaign61/aperture.json) gives a pair on 441727 with longest return nine. On 189510 the lists $\{1,3,4,5,8\}$ and $\{2,4,6,11\}$ attain the two cardinality bounds.

To exclude four plus four, restrict to faces with all other returns through six absent. There are 14 feasible chamber pairs. Set $H=L_5-L_6$, the mass returning strictly after six. All feasible positive-discrepancy pairs on these faces have $H>0$ on each side. The two values of
\[
 M=7+L_6/H
\]
are either both strictly between seven and eight or both strictly between eight and nine. For verification the code checks this on matched generating rays. Width-tied rays in a given pair of cones lie in the same **closed** range and at least one positive-discrepancy ray must occur. The ratio in any mixture is an $H$-weighted mean. With a single later label $H>0$ excludes $\infty$, leaving one finite time, which would make $M$ that integer. In fact each member of this pure early-support case needs at least two later labels. Merely listing the six alternating signs would miss this obstruction.

## Finite proof by clipping actual intervals

[Source](sixtyone/aperture.py) · [Integer certificates and examples](../artifacts/campaign61/aperture.json)

1. Rotate the origin, exchange the two arcs and reflect as necessary. One may assume $p\ge u\ge0$, $r\ge s\ge0$ independently. Reflecting the step alone preserves lengths of constant runs by reversing time. The unit-mass section with $0\le a\le1/2$ is a tetrahedron times an interval. Its eight initial vertices are given in homogeneous integer coordinates in `prism`. Faces allow empty or merged components.
2. Start with $I_0=[p,p+r)\cup[N-s,N)$. Replace $I_j$ by $I_0\cap (I_j-a)$ modulo $N$ to get $I_{j+1}$. Each pairwise intersection uses translated endpoints at $-a$ and $N-a$. Test for disjointness and then take the later left and earlier right. Whenever a comparison changes sign on a cell, split it at that equality. Every retained endpoint and length is then linear in the five homogeneous coordinates. Old equalities on the boundary are safe because run lengths are continuous in these coordinates, including coincident cuts. A cell split keeps the vertices on each side and intersections with the cut edges. A pair of vertices forms an edge exactly when no third vertex has all their common tight constraints. This follows by taking the smallest face containing the pair. The bit masks in `less` implement this test.
3. For each desired positive return discard a cell only when the corresponding linear nonnegative mass vanishes throughout it. For the geometric inequalities discard $L_6=0$ cases since $L_7=0$ there too. Stop earlier when a run ends identically. For the matching problem both laws must allow every run through date five, by monotonicity and the alternating discrepancy. On the surviving cells test the inequalities at **all** vertices. Here are the complete counts with multiplicity across cells. Every retained vertex and each cell's ray sum is checked again by directly sorting translated endpoints.

| Required positive labels | Cells reaching date 7 | Vertex incidences with $L_6>0$ | Range of $L_7/L_6$ there |
|---|---:|---:|---|
| $1,3,5$ | 27 | 37 | $[0,1/2]$ |
| $2,4$ | 105 | 230 | $[1/2,1]$ |
| $4,6$ | 189 | 247 | $[1/2,1]$ |
| $2,4,6$ | 45 | 74 | $[1/2,1]$ |

4. For the sharp six-reading prices, there are 30 A cells and 34 B cells. On any pair start with nonnegative weights on both lists of rays. Intersect first with equality of mass, then the six homogeneous trace equalities one at a time. In the weight orthant with the preceding equalities, faces are obtained by forcing coordinate subsets to zero. A new ray either already lies on the new hyperplane or comes from an opposite-sign adjacent pair. Two rays are adjacent exactly when their combined support contains no other ray support. This is the same minimal-face argument. The checker `reduce_pair` keeps these supports, eliminating each equation by positive integer combinations. Rays may be rescaled independently. No rounding or numerical rank decision enters this step.
5. Of the 1020 pairs, 465 admit positive width discrepancy. Their projected positive rays give 596 distinct normalized parameter pairs. Every retained cone has a single weak sign of the step difference on all rays. The archive checks both inequalities on these generators, including the zero-width-difference generators for the step bound. Thus they hold after normalization on the whole matched set. The four-plus-four test repeats the computation on the indicated faces by discarding any vertex with a forbidden positive early return.

Run `python -B -m composition.sixtyone.aperture --out /tmp/aperture.json`. This is a finite proof with an executable enumeration. The seven-date decoder alone needs only steps 1–3 above, followed by the two explicit example checks. The cost and support refinements use the matched cones. No independence of starts, rational-angle assumption or regularization is used for the upper bounds.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

A lower bound on the number of reports came from an alternating ambiguity. Its converse now depends on the order of the actual cuts. First-return supports constrain a survival ratio, which selects a root of a trace equation. In reverse, recovered run masses determine the return histograms by two differences, and a polygon realizes each extremal decision exactly. The next comparison changes which endpoints can be built from the angular moves. The distinction between an external cut and one generated by the context survives even after supplying actual Gaussian rotations.
