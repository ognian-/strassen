# Campaign LIV · Which Jones edits can be prearranged?

[Scope](campaign54_plan.md) · [Variable counts](campaign54_lifts.md) · [LIII atlas](campaign53_atlas.md) · [Edit pilot](campaign54_centroid.md) · [Execution](campaign54_memory.md)

Fix $k=0$ on the supplied examples. The measurements here are polynomial identities or variations of supplied settings. We exclude factors and witness search. A 14-component observation records signs and magnitudes even away from the zero set. Its mask forgets both. These distinctions matter even on one small chart.

## All three face pairs can work and the cube can still fail

[Proof checks](fiftyfour/corrections.py) · [Exact residuals, thresholds and distance brackets](../artifacts/campaign54/corrections.json)

The old [real and integer charts](campaign53_atlas.md#fourteen-local-directions-and-two-smaller-edit-complexes) and support eliminations are rechecked. They keep fourteen real normal directions and respectively eight and four active faces. The counts ten and eleven for isolated labels with unit edits count different objects from the largest simultaneous additive dimensions nine and eleven. In particular at the small point a $7,11$ square using the same two unit translations at every corner still fails by the earlier argument. The new motions below are real and coordinated. Every selected axis is one simultaneous update with a public amplitude. All changes to a lifted input require the consistent updates of its dependent coordinates.

### A signed obstruction even with extra freedom at the start

At the small real zero let $h,v,w\in(0,1/4]$ be the heights of labels $6,7,11$. An absent axis has height zero. Retain the old choices $x=1-h,s=h/9,u=1+v$. Put
$$
     D=1+u^2(u^2-1),\quad q=D^2-1,\quad H=\sqrt{1+4q}.
$$
With $d=0$ the joint update $c=(H-1+h)/u+w$ gives precisely
$$
       Q_6=h(2-h),\qquad Q_7=-v(2+v),\qquad Q_{11}=-uw(2H+uw).
$$
All other readings vanish. Allow each axis to include its **own fixed translations** of both $c$ and $d$. Keep the other choices just given and all remaining inputs fixed. Even after choosing these translations for the three particular heights, **no such box realizes these signed targets on every corner**. One additional correction suffices. If only signs, or even just the zero mask, are required, zero state-dependent corrections suffice on the same corners.

To prove this, singletons at $u=1$ force the $c$ increments $h,w$. All $d$ increments are nonnegative by the face at the origin. Write $T=2+20d_7$, $P=\sqrt{1+qT^2}$. The 7-only corner forces $1+u c_7=P$. Put $B=20d_6,C=20d_{11},p=hv,m=uw$. The pairs with 7 require
$$
        qB(2T+B)=2Pp+p^2,\qquad
        qC(2T+C)=2(P-H)m .
$$
The 6,11 pair works automatically. Subtract the pair identities at the triple. Its residual error relative to the requested 11 value is $2(qBC-pm)$. The function $\sqrt{1+qt^2}$ is strictly convex, so the first equation gives $B/p<P/(qT)$ by comparison with its tangent. The second gives $C/m\le(P-H)/(qT)$. Consequently
$$
       \frac{qBC}{pm}\le\frac{P(P-H)}{qT^2}<1
$$
since $P^2=1+qT^2$ and $PH>1$. The error is strictly negative.

Choose $d_7=d_{11}=0$, $c_7=(H-1)/u$ and
$$
      20d_6=\sqrt{4+(2Hhv+h^2v^2)/q}-2 .
$$
This solves all pairs, and the extra $-2hvuw$ at the triple preserves the negative sign. Increasing $d$ once more only on that corner, to $\big(\sqrt{4+(2(H+uw)hv+h^2v^2)/q}-2\big)/20$, gives the exact answer. This is a minimum of one corrected corner with one changed coordinate for this fixed-translation chart. It uses advance knowledge of $v$ when preparing the $6$ translation.

### A mask obstruction on a different triple

There are even fixed translations where **an extra label first appears on the triple**. Use $h,v,w$ for axes $4,7,13$ in that order. On 4 set $n=2-h$, add $h/20$ to $d$, put $f=\sqrt{32(n+1)^2+1}$, add $h/n^2$ to $b$ and add $h$ to the input named $v$ in the equations. On 7 change $u$ to $1+v$ and $c$ to $(H-1)/u$. On 13 subtract $w$ from $y$ and from the input named $v$. All increments for a given axis depend only on its own amplitude. These are nonnegative settings on every face.

Reading 12 is repaired by $b$ because its coefficient at $a=1$ is $-n^2$. The three intended readings are $-2h,-v(2+v),3w$. The only other potentially nonzero one is
$$
      Q_{11}=q\big((2-hw/5)^2-4\big).
$$
Every proper face out of the origin with a missing axis is valid. Every triple with three positive heights breaks 11. The mixed third derivative at the origin is $-16/5$. This example falsifies pairwise verification for the **proposed translations**. Different realizations of the three labels are allowed in the earlier coordinated box.

## Paying to correct a stale translation

Now keep the isolated translations with $d=0$. They give the stale value $c=(H-1)/u+h+w$. Compared to the exact joint setting, $x+cu$ is high by $p=hv$. On the whole box the missing term in $c$ is $-hv/u$, a product of one function of each height. Its mixed derivative is $-1/(1+v)^2$. This gives one separated product and excludes zero products after subtraction of single-axis effects. With $w=0$ the unintended reading has mixed derivative $-2$ at zero. Retaining first variations alone misses the repair.

For $hv>0$ the shortest support has size one. There are exactly two single-input repairs with all fourteen signed readouts prescribed. In the original Euclidean metric their lengths are
$$
    \ell_c=p/u,\qquad
    \ell_d=(\sqrt{4+(2Gp+p^2)/q}-2)/20,\qquad G=H+uw .
$$
The first lowers $c$ and the second raises $d$. Even with two changed coordinates these are the only useful axes. Changing $a$ would force disjoint repairs of 5, 6 and 9. With $a$ fixed, 6 and 7 fix $x,u$ on the orthant. Varying $n$ forces both 3 and 4 to be repaired, while varying $y$ requires repairs in 8 and 13. In each case the other input sets for those repairs are disjoint. The remaining inputs outside $c,d$ cannot change 11 under these restrictions.

For fixed $h,w$ there is exactly one switch for $0<v\le1/4$. The $d$ correction is shorter precisely when
$$
       Z=q(80/u+400hv/u^2)-2G-hv>0 .
$$
At zero the continuous expression is negative. At $1/4$ it is positive by substitution. Since $q$ has positive nonconstant coefficients in $v$, $q\le vq'$ and $q'\ge4$. Hence $(q/u)'\ge q'/u^2$ and $qv/u^2$ increases. Also $2H'=4q'/H$. These give $Z'\ge (80/u^2-4)q'-2w-h>0$. The checker compares squares with the leading sign retained and encloses all 72 thresholds on the grid $h=i/32,w=k/32$, $1\le i\le8,0\le k\le8$, to $2^{-40}$. At $v=j/1024$, $1\le j\le8$, the $c$ correction wins 497 of 576 and $d$ wins 79.

A shorter Euclidean repair uses **both** coordinates. For $0\le z\le\ell_d$ increase $d$ by $z$ and decrease $c$ by $S=(G+p-R)/u$, $R=\sqrt{G^2+q(80z+400z^2)}$. Going beyond this interval can only increase the length above $\ell_d$. Minimize $z^2+S^2$. Its derivative is negative at zero and positive at $\ell_d$. Its third derivative is strictly positive in the interval since $R'>0,R''>0,R'''<0$, using $G^2-4q\ge1$. Thus its first derivative crosses zero exactly once and the optimum is strictly interior. The bracket test compares $(u^2z+RR')R$ with $(G+p)RR'$ by a positive squaring and a signed test in $\mathbb Q[H]$. Four sample optima have certified brackets for both coordinates.

**What is charged.** With $i,j,k$ now each in $0,\ldots,8$, the direct $c$ correction takes 65 distinct values including zero. A fixed-length answer hidden from a receiver without the amplitudes needs seven bits, or six for the 64 nonzero values with an external active flag. Conditional on $v>0$ the nine possibilities cost four. With $h,v$ public the value costs no transmission and the product still has to be formed. A fixed address is free by agreement. An arbitrary one of 25 addresses costs five bits, a choice between $c,d$ one bit, and an unordered pair among the 25 costs nine bits. These are address prices apart from magnitude and sign. A raw mixed-derivative address for one of 14 readings and two distinct inputs needs 13 bits for $14\binom{25}2$ possibilities. For arbitrary real magnitudes we claim no finite exact value code. The Euclidean prices above concern the input geometry. The [arithmetic and retained-coordinate prices](campaign54_memory.md) measure different resources.

## Eight erased columns and a single physical table

[Verifier](fiftyfour/boxmenu.py) · [Addresses and bills](../artifacts/campaign54/boxmenu.json) · [LIII definitions](campaign53_atlas.md#closure-addresses-and-responses-under-erasures)

This is the separate signed-box experiment. Rebuild the 2,092 named boxes at the six earlier edits. The public key is the multiset of surviving column signatures. A query returns a sorted projected row or absence. Ambiguous histories must identify the original box. A fixed panel distinguishes every unequal pair. The service menu instead promises one lookup on **every** group admitting such a lookup, and two on the exceptions. These objectives give different installation prices.

| Erased | Ambiguous groups | Histories | Different-box pairs | Fixed panel | Service menu | Exceptional histories |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6 | 6144 | 12366 | 6348 | 3 | 4 | 0 |
| 7 | 4233 | 9054 | 6720 | 9 | 10 | 8 |
| 8 | 2129 | 6534 | 17614 | 9 | 11 | 24 |
| Shared | | | | **9** | **11** | |

The exceptional public group at eight contains the same eight boxes as the one at seven, each three times, with identical projected responses within a box. After contraction the **entire** list of first-address partitions and remaining separation masks agrees with the seven-erasure control. There are eight distinct partitions. Every nonsingleton answer leaves two different boxes on the contracted list. In particular the best response bill and the best visit count are achieved by different questions. On ordinary groups a one-call address always uses the ceiling logarithm of the number of boxes in conditional response bits. It meets that information bound.

For each unequal pair, form its set of separating addresses. To require a single successful address use the intersection of these sets for the whole group. On the exceptions include all pair separations and the desired first-partition class. After the first query the unresolved pairs have their own installed follow-ups. For a lower bound one can even drop that first-partition class. The same 11 addresses are still necessary in cardinality. To minimize the full list remove implied obligations and branch on an unmet one. Every remaining disjoint sublist bounds the number of additional purchases. Addresses producing the same unmet list have the same continuation options, so retain the cheapest to install. The [saved recurrence sizes](../artifacts/campaign54/boxmenu.json) concern this search. They do not count physical panels.

**A table shared across surviving column sets.** For each address store its nine-bit name and a four-bit exception count. Store one slot per box, with one presence bit, a 27-bit offset integer and ten 18-bit absolute entries in original column order. After deleting columns the integer order remains fixed. But 114 pairs of rows in the full tables have tied integers. The other 655,192 integers are singletons within their boxes. For each installed row in such a pair, keep the 12-bit box name, one orientation bit and the other ten entries. Compare the projected tuples before returning the requested one. The largest exception count is eight, which requires all four header bits. No original column identity is inferred from its sorted rank.

This costs $435149m+193e$ bits at $m$ installed addresses and $e$ exceptions. Minimizing $m$ then $e$ is exact since even all 228 exception slots together cost less than one address. With all three erasure levels and both preferred first questions, the optimum has 11 addresses and four exceptions, **4,787,411 bits**. One minimizing list is $1,11,17,22,29,70,103,121,143,153,169$ in zero-based order. Three separately optimized tables for either preferred policy cost 10,880,655. This counts one physical bank and assumes the public histories, codebook and routing rule agreed. Separate copies at both ends would double the bank part. It does not bill generating the original population.

| Erased | Save response bits, visits | Conditional bits | Save visits, visits | Conditional bits |
| ---: | ---: | ---: | ---: | ---: |
| 6 | 12366 | 12417 | 12366 | 12417 |
| 7 | 9062 | 9673 | 9056 | 9675 |
| 8 | 6558 | 11523 | 6540 | 11529 |

Every history in these schedules is replayed, including all sorted ties. The two totals with one installed bank and a public rule are 4,821,024 and 4,821,032. Charging four selection bits per call instead gives 4,932,968 and 4,932,880. The second gains 24 visits across the three populations but spends eight added reply bits. Thus a per-visit fee crosses at exactly $1/3$ bit in this comparison. The checker prices direct raw replies separately. Arbitrary variable-length codes and deliberately delaying service on otherwise one-call groups are outside these optima.
