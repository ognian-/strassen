# Campaign LII · Exact changes between samples

[Report](campaign52.md) · [LI controls](campaign51_proofs.md) · [Replay](fiftytwo/protocol.md)

## A supremum cut off by a moving tie

For the 134 retained jobs in [LI's source order](fiftyone/clocks.py), let $R(q,h)$ be the fifth largest absolute row divided by the largest, for the rows $x+h(y+qz)$ of a job. Compare it with that job's $R(0,h)$. We require **strict** decrease for every job at every height $0<h<r$ with one common slope $q\in[0,1]$.

The [exact certificate](../artifacts/campaign52/clocks.json) gives
$$
q_* \simeq 0.48242620698411204624,\qquad
\sup r \simeq 0.03904175823608078054.
$$
No slope attains the supremum. Write $q=(48242620697+3u)/10^{11}$. The exact definition uses the stored integer arrays `E` and `W`. Take the unique root $u_*\in(0,1)$ of $E_0+E_1u+E_2u^2=0$. The radius is the unique root in $(0.0390417,0.0390419)$ of
$$
W_0+u_*W_1+(W_2+u_*W_3)h+(W_4+u_*W_5)h^2=0 .
$$
Each reported interval is obtained by 110 rational bisections. The arrays also allow direct verification without printing thousands of digits here.

**Upper bound.** Replay LI's necessary slope cuts excluding its final one, then evaluate job 13 at $H_0=0.0390417$. A slope reaching beyond $H_0$ must belong to $(0.48242613,0.48242625)$. LI's interval test uses closures at each height. Removing singleton intersections is safe because strict improvement at finitely many heights is open.

In job 1 the fifth row changes between the negative copies of rows 10 and 9 at the moving height
$$
h_c(q)=(x_{10}-x_9)/(y_9-y_{10}+q(z_9-z_{10})) .
$$
This is near 0.028885162. The top is $+8$. At slope zero the fifth and top there are $+1,+9$. Cross-multiplying the two ratios at this height gives `E` up to a positive factor. It increases through zero on the entire retained slope interval. At $q=q_*$ even equality disqualifies the slope. All larger remaining slopes fail there too.

At job 13 between $H_0$ and $0.0390419$, the five-to-one comparison uses rows $+12,+8$ and $+1,+9$ respectively. Its cross difference is the `W` polynomial. It increases with height and decreases with slope. Thus every smaller slope fails strictly before the displayed radius. [The verifier](fiftytwo/clocks.py) checks the selected ranks on these full domains by bounding the signed linear forms at the homogeneous corners.

**Lower bound.** Work in the narrow slab $0\le u\le1$. Use positive and negative copies of each row. A row whose maximum at the four corners is below the fifth largest corner minimum can never enter the top five. Among the survivors, order all possible crossings in height, for both slope $q$ and slope zero. Each has homogeneous coordinates $(a,b+cu)$ representing $a/(b+cu)$ with positive denominator. Endpoint comparisons suffice to keep their order throughout the slab since determinants are affine. Identical crossings are combined. This gives 9,088 height intervals across the jobs.

On one interval the four selected rows give the difference $D=$ fifth times reference top minus top times reference fifth. Substitute a positive homogeneous interpolation between the endpoint rays. The coefficients on the two squares and the mixed term are quadratics in $u$. For $A+Bu+Cu^2$ the three Bernstein coefficients are $A,A+B/2,A+B+C$. Nonpositive coefficients with some strict negativity ensure negativity for $0<u<1$. The height-zero equality is allowed. All remaining exceptional coefficients are endpoint terms of two kinds.

* Jobs 1, 3, 6, 10, 42, 60, 64, 68 and 72 share exactly `E`, on both sides of their moving tie.
* Jobs 13, 15, 18, 22, 47, 76, 80, 84 and 88 share exactly `W` at the last interval. Before its unique positive crossing in the stated height band the sign is negative. In that last interval the left and mixed coefficients are negative and the right coefficient positive, hence there is only one sign transition.

Thus slopes approaching $q_*$ from below work up to radii tending to the stated root. This is a result for the retained rows and loss criterion. It does not extrapolate to other clocks.

## Complete real margin curve for the two phase entries

Use [LI's nondominated profiles](../artifacts/campaign51/phase.json). One policy costs the maximum of its active affine functions, a class costs the minimum over its policies. Componentwise domination at identical multiplicities survives real changes of either sign. An absent multiplicity contributes no affine function. Write $m>0$ for the required gap, incumbent class cost minus challenger class cost **at least** $m$. Pay $|x|+|y|$ in physical units. Define $a,b$ by the first two [stored parameters](../artifacts/campaign52/regions.json) divided by the original denominator $S=10^{54}$. Approximately $a=819.598671$ and $b=1331.598671$. Put $K=a+b$, $L=a+768$,
$$
m_1=4096-K,\quad m_2=4096-L,\quad m_3=4352-b .
$$

| Margin | Minimum | Optimal locations |
| --- | --- | --- |
| $0<m<m_1$ | $K+2m$ | $(1,5),(2,1)$ and $(0,2),(0,4)$ |
| $m=m_1$ | $4096+m$ | Both above and $(0,4),(0,5)$ |
| $m_1<m\le m_2$ | $4096+m$ | $(0,4),(0,5)$ |
| $m_2<m\le m_3$ | $L+2m$ | $(0,4),(0,5)$ |
| $m>m_3$ | Infeasible | None |

The break values are approximately 1,944.802658, 2,508.401329 and 3,020.401329. The first pair can take $(x,y)=(a+m,b+m)$, the second $(b-512+m,a+512+m)$, the last $(\max(4096,L+m),m)$. All use challenger threshold 8,961. The first two allocations differ by exactly $474204/S$ in each coordinate. Rounding them together breaks a witness. For a strict gap greater than $m$ the right-hand limit gives the infimum for $0\le m<m_3$ and there is no minimizer, since price is strictly increasing. This treats real edits of the supplied finite precision table.

[The check](fiftytwo/regions.py) quantifies the failure of each construction by seeking a real counterexample. For each of the 153 location pairs ask whether a policy can meet threshold $h$ while all incumbent policies cost at least $h+m$, and either beat the table, tie outside the indicated pairs, or remain feasible beyond $m_3$. Each rational linear arithmetic query with Boolean conditions is unsatisfiable. Separate queries verify the displayed realizations.

## An observation bank priced by two extra normals

Use the five [LI triangle directions](../artifacts/campaign51/triangle.json). An eleven-row solution needs three from each isolated group and counts $(1,2,2)$ in some order on the three triangle edges. Take normals 90 and 98 in the zero-based [proof list](../artifacts/campaign51/banks.json). Subtract 2 from each price hitting the first and 12 from each hitting the second. Every admissible selection hits each at least three times, so add back at least $3(2+12)=42$.

The three cheapest adjusted prices in the five nonempty roles in LI order are $(3351,3357,3361)$, $(3361,3361,3362)$, $(3360,3360,3360)$, $(3359,3361,3362)$ and $(3360,3363,3376)$. Taking the required cheapest entries and adding back 42 gives 36,998, 36,997 and **36,995**. LI attained the last price. The argument works before enumerating banks.

To minimize the number of additional normals **from this list**, take every cheaper triangle-admissible selection and mark all normals at which fewer than three rows hit. The [266 masks reduce to 11 minimal obligations](../artifacts/campaign52/banks.json). They have empty common intersection. Branching on a first unmet mask gives 20 minimum pairs. This lower bound does not cover arbitrary unlisted normals.

## Removing a Fox-H measurement

[Reopen all 8,347,680 seven-element purchases](fiftytwo/fox.py), with 6,724,520 available under each single ban. At one point of the parameter square sort absolute readings. Keep a maximizer and lose the two largest other optional readings. This minimizes fifth over maximum. Equivalently the numerator is the larger of seventh overall and fifth among protected entries, where the base and one maximizer are protected. Indeed fifth cannot fall below either, and any excess above both is removed by deleting those two optional readings. An entry already installed contributes zero as a purchase. The shortcut is checked against explicitly deleting pairs.

Each point of the square and bank yields a simultaneous upper bound. Start from LI points, choose an upper maximizer under each ban, and try the full signed maximum-cell and fifth-level certificate. On failure add an offending point and repeat. [Fourteen point and bank tests](../artifacts/campaign52/fox.json) suffice. Each successful lower verification covers all 104 banks and 21 deletions.

| Forbidden | A certified purchase | Surviving five at a tight test |
| --- | --- | --- |
| 15 | 0,1,4,12,23,26,35 | 0,1,4,12,35 |
| 23 | 0,1,2,4,15,26,35 | 0,1,2,4,35 |
| 26 | 0,1,4,12,15,23,35 | 0,1,4,12,35 |

All three prices agree **exactly**, approximately 0.02480902432434. The proposed three-way split into different critical cells fails on the certified witnesses. They share test zero and bank zero, with two survivor sets. This records a tight test for each, without claiming uniqueness of the purchase or of all continuous minimizers.

## Moving the rational triangle

Let $m\in[m_0,m_0+w]$, $t\in[t_0,t_0+w]$. Take the four points $(a,b)=(m+\delta t,0)$ and $(m+\delta t,t)$ for $\delta=0,1$. Map them to
$$
 X=\sqrt{(a+1/2)/(2+a+b)},\quad Y=\sqrt{(b+1/2)/(2+a+b)} .
$$
We now choose **one new triangle per box**, required to work simultaneously over all its real parameters. Vertices of the produced triangles are rational points on the unit arc. The impossibility test allows the entire boundary of the circular segment between the arc and $X+Y=1$.

| $m_0$ | $t_0$ | First failed width with LI triangle | Last integer width with a new common triangle | First impossible integer width |
| ---: | ---: | ---: | ---: | ---: |
| 16 | 15 | 4 | 7 | 8 |
| 16 | 32 | 2 | 3 | 4 |
| 18 | 15 | 4 | 7 | 8 |
| 18 | 32 | 2 | 3 | 4 |
| 19 | 15 | 4 | 8 | 9 |
| 19 | 32 | 2 | 3 | 4 |

### Why endpoints alone are insufficient

The positive square-root map has inverse determined by $1-X^2-Y^2=1/(2+a+b)$. On a two-dimensional parameter parallelogram it takes the interior to an open set. Hence a linear support function takes extrema on the boundary. All these boundaries, including the bottom horizontal edges, are **elliptic arcs**.

* At fixed $b$, $X^2+(b+3/2)Y^2/(b+1/2)=1$.
* On $a=p+\delta b$, put $c=p+(1-\delta)/2$. Then $(1+1/c)X^2+(1-\delta/c)Y^2=1$.

For a proposed chord check signed area at all endpoints by integer square-root enclosures. With positive coefficients the minimum of a linear form along a positive ellipse arc is at an endpoint. Its maximum can be internal. Write the ellipse as $uX^2+vY^2=1$ and the linear form as $xX+yY$. For positive $x,y$ its full-arc maximum squared is $W=x^2/u+y^2/v$. It occurs at $X^2=(x/u)^2/W$. If this is inside the endpoint range, require the rational squared support of the chord to exceed $W$. Every accepted triangle has two upper chords with positive normals and the opposite lower chord. [The validator](fiftytwo/geometry.py) checks orientations and retains the exact margins at all applicable tangencies.

In particular the width-eight proposal at $(19,15)$ passed a grid but initially failed the finite-depth interval enclosure. Its three parameters on the rational arc, in units of $10^{-8}$, are 3,745,884, 29,786,226 and 45,918,112. All four relevant tangent tests succeed. This resolves the apparent failure.

For impossibility take all 16 point occurrences at the four parameter corners. Use [the enclosing-triangle exclusion](fortysix/geometry.py) on this joint list. Moving vertices radially away from an interior point of an enclosing triangle allows boundary vertices. Subdivide the ordered full boundary, including the straight edge. For a chord from bin $i$ to bin $j$, the most permissive forward cap test uses the end of $i$ and start of $j$, since the cut-off boundary arc is then contained in every candidate arc. Accept even a point box touching the admissible half-plane. The last permissible next bin is monotone, so three greedy forward steps upper-bound the progress of any proposed triangle. A strict shortfall of one full turn in every starting bin proves exclusion. [All six proofs](../artifacts/campaign52/geometry.json) terminate with strictly negative maximum excess. Nested parameter boxes then give the claimed integer thresholds. No real critical width is inferred between the adjacent integers.

## One linear inequality separates the entire wheel interval

For a tangent wheel with central radius one write $u_i=r_i/(1+r_i)$ for the four rim radii. Let $c_{ij}$ be the positive boundary conductances after eliminating the hub. A necessary inequality, with the rim in the stated cyclic order, is
$$
 \boxed{c_{03}+2c_{13}+c_{23}\ \le\ 7/5}.
$$
For the [LI two-interior template](fiftyone/metric.py) this same linear form is at least $1.42746$ throughout the radius interval $[0.50950,0.51050]$. Thus even a convex mixture of the stated wheels cannot reproduce these responses. The coefficient choice came from numerical exploration. The bound is certified separately and no optimality is claimed.

For adjacent rim parameters $u,v$ let $w=\sqrt{uv/(1-uv)}$. The two spoke contributions are $w(1-u),w(1-v)$, the rim conductance is $w(1-u)(1-v)/(u+v-2uv)$. Write $s_i$ for the sum at each spoke. The star term of the displayed form is
$$
 \frac{s_3(s_0+s_2+2s_1)}{s_0+s_2+s_1+s_3}.
$$
It increases in $s_1,s_3$. After taking their upper bounds it is monotone in $s_0+s_2$ with derivative of sign $s_3-s_1$. Add the two upper rim bounds. The AM–GM inequality on $u(1-v)+v(1-u)$ gives the extra bound
$$
 \mathrm{rim}(u,v)\le \frac12\sqrt{\frac{(1-u)(1-v)}{1-uv}},
$$
decreasing in both inputs. This avoids an overly large enclosure near the corners.

[Directed integer subdivision](fiftytwo/geometry.py) starts at the full four-dimensional cube, cycles the split axis, and uses scale $2^{24}$. The 3,451 leaves end by depth 16. The largest certified upper numerator is 23,488,027, below $(7/5)2^{24}$. At boundary singularities the estimates are bounds on limits from the open cube. On the other side the [archive](../artifacts/campaign52/geometry.json) checks 20 contiguous directed-interval subproblems of the two-interior Schur complement. Every lower numerator at scale 100,000 is at least 142,746. This proof replaces a varying choice among six coordinate failures with a single joint separation.
