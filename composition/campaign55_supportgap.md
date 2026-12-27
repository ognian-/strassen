# LV · A second decrease of Walsh support has a geometric threshold

[Edit model and first optimum](campaign54_harmonics.md#paying-to-lose-the-first-walsh-coefficient) · [Checker](fiftyfive/supportgap.py) · [Spectra, edits and transfers](../artifacts/campaign55/supportgap.json) · [Independent literal checks](../test_composition55_supportgap.py)

Put $N=2^k$, $M=N/2$. Allow any address bijection of the $k$-cube. Charge $F$ changed address bits over the $kN$ directed raw single-bit edits. The mean per edit is $F/(kN)$. Let the raw sign be $s(x,t)=(-1)^t h(x)$ with $t$ the top bit. For the last chronological shortcut parity $h$ has an odd number of negatives. A top swap at $x$ is one transposition across the $t$-axis, flipping $h(x)$.

For that parity at **every tested depth $5\le k\le20$** the first two strict records in support as $F$ increases are reached at

$$F_1=kN+4(k-1),\qquad F_2=kN+4(3k-7).$$

Here the second record means strictly below the best support at the first price. There is a simpler interpretation under which the second *coefficient* is already lost at $F_1$. Every tested first record removes at least three. At depths three and four it leaves one coefficient, so a second record is impossible. No claim is made about attainment at untested depths. The lower bound below works for every odd $h$ for $k\ge5$.

For example, at $k=14$ the initial support is 8,192. An optimal single top swap at 2,582 leaves 7,844. Swapping at $3604$, $3604\oplus2$, $3604\oplus1024$ leaves 7,826. This is a witness **at** the second price. We do not optimize the size of the drop over every bijection at that price.

## A congruence and a trap for greedy choices

For any balanced sign on the cube, let $A$ be the negative set and $v=\bigoplus_{a\in A}a$. Its unnormalized Walsh coefficients satisfy, for $k\ge3$,

$$W(u)=N[u=0]-2M+4\#\{a\in A:u\cdot a=1\}\equiv4(u\cdot v)\pmod8.$$

Support below $M$ forces $v=0$. In our raw coordinates the XOR is exactly the top unit vector when $h$ has odd negative count, zero otherwise. In the first case all $M$ top-carrying coefficients are nonzero and the rest vanish. After *any* successful decrease below $M$, every coefficient is divisible by eight. One further transposition changes each by at most four, so cannot remove another. Two top swaps from the raw odd case restore the odd count and full support. To lower support again via transpositions requires at least two further swaps. This says nothing by itself about the work of the resulting **address map**, for which transpositions can share boundary.

Three top swaps at $x,x\oplus p,x\oplus q$ with distinct unit masks $p,q$ share two internal edges of the lower cube. This gives exactly $F_2$, by counting the $3(k-1)-4$ boundary edges twice in each half. Even some globally best first locations cannot be extended at that price by this shape. At depth seven the best single removes 18. The best triple of this shape removes 24, but imposing that **some** best single occurs in it reduces the removal to 17. Such failures occur at depths 7, 8, 9, 12, 13, 14 and 18. This is a restriction on extending with two more top swaps in the displayed shape.

## Why cheaper work cannot improve on the best single

Write $d=k-1$. Each output bit is balanced and has undirected crossing cost $M+e$. By the [slice bound](campaign54_harmonics.md#proof-of-the-edit-threshold) $e\ge0$, with $e\ge2(k-2)$ for every bit other than a coordinate or its complement. It is even by summing degrees on the positive half. Call these latter, more expensive bits exceptional. Without exceptional bits we have a cube isometry and no support decrease. Assume $\sum e<6k-14$. There are at most two exceptional bits.

For a set of size $a$ in dimension $d$ the undirected boundary is at least $a(d-\log_2 a)$. Induct on dimension, using the two slice bounds and the absolute difference of slice sizes. With proportions $u,1-u$, the required inequality is $H_2(u)\ge2\min(u,1-u)$ by concavity of binary entropy. For small dimensions the checker also uses the lower recursion

$$B(d,a)=\min_{x+y=a}\{B(d-1,x)+B(d-1,y)+|x-y|\}$$

over feasible slices with $B(0,0)=B(0,1)=0$.

**One exceptional bit.** After an output isometry the map adds a function $g$ of the other bits to the remaining axis, with excess $2\partial g$. To cancel the XOR this axis must be the top one. All top transpositions swap unlike signs, so $g$ has odd weight. Unless the smaller side is a singleton, its boundary is at least $3d-4$. At size three there are at most two internal edges. From five to $M/2$ use concavity of $a(d-\log_2a)$ and check the endpoints for $d\ge6$. Dimensions four and five follow from the finite recursion. The smaller side is thus a singleton and the sign changes by one top swap up to an isometry.

**Two exceptional bits.** Each has $e\le4k-12$ by the lower bound on the other and evenness. Normalize a bit to signs with Walsh coefficients divided by $N$. The sum of squares is one and the degree-weighted sum is the boundary divided by $M$, by expanding squared sign changes along each axis. The constant term vanishes. Thus degree-one squared mass is at least $1-e/M$. Some coordinate, complemented if needed, differs from the bit on exactly $2a$ vertices, with

$$1\le a\le\frac M2(1-\sqrt{(1-e/M)/k}).$$

There are $a$ disagreements in each slice of this coordinate by balance. Let $c$ count vertical pairs of disagreements. There are $M-2a+2c$ vertical crossing edges. Hence

$$e\ge2(B(d,a)-a)+2c\quad\text{and}\quad e\ge2a\log_2(M/(2a))+2c.$$

For $k=5,6,7$ the recursion leaves only $a=1,2$ and additionally $a=4$ when $k=5$. For $k\ge8$, $a\le a_0=M(1-1/\sqrt{2k})/2$ since $e\le M/2$. On $[3,a_0]$ the concave function $a\log_2(M/(2a))$ is at least $2k-5$. At three substitute directly. At the other endpoint use $-\log_2(1-x)\ge x$ to obtain at least $3M/(8\sqrt{2k})$, sufficient from eight onward. This excludes $a\ge3$. At $a=2$ the two-point boundary is at least $2d-2$, so $e\ge4k-12+2c$. The same inequality holds for the exceptional case $a=4,k=5$ by recursion. Consequently any $a>1$ forces $c=0$.

Distinct output bits have distance $M$ even after complementation. The nearby coordinates are therefore distinct since the sums of disagreement counts are less than $M$. At $k=5$ at most one bit can have $a>1$ since two would give $\sum e\ge16$. The sum of disagreements is then at most ten. At larger depths it is at most eight. Align the axes by an output isometry. The bijection now permutes each square on the two exceptional axes separately. The top axis must be among them to cancel the XOR. At least one of the two bits has $a=1$, since $2(4k-12)\ge6k-14$. Its two changes occur on a single square by balance within each square. If the other bit has $a>1$, its changes on any other square must include a vertical pair, forbidden by $c=0$. Fitting all $2a\ge4$ changes on the first square also forces a vertical pair.

Thus both have $a=1$. If they change on separate squares each acts by one axial swap. Only the top swap can change signs to achieve the required XOR correction. On the same square, altered negative membership must have even size and XOR the top unit vector. Neither zero nor all four points have this XOR. Exactly two positions differing by the top bit are altered. In both cases the **sign** is equivalent to one top swap. This completes the lower bound for all address maps.

For even negative count, any first strict decrease instead needs at least $kN+8(k-2)$ work for $k\ge4$. Two exceptional bits already cost this. With one bit, a singleton sign-changing swap forces nonzero XOR. For sizes from two through $M/2$ the entropy bound has minimum at least $2(d-1)$ by its endpoints. Adjacent pairs of top swaps attain the price whenever they succeed.

## Exact computation and return to other labels

Let $H=\widehat h$, $Z=\operatorname{sgn}(H)1_{|H|=2}$ and $V=\operatorname{sgn}(H)1_{|H|=6}$. For odd negative count, the best first removal is the maximum of $(\|Z\|_1+h(x)\widehat Z(x))/2$. A triple subtracts from $H(u)$ the quantity

$$2h(x)\chi_x(u)(1+h(x)h(x\oplus p)\chi_p(u)+h(x)h(x\oplus q)\chi_q(u)).$$

If the last two signs are both positive, test $V$ instead of $Z$. If both negative, reverse the sign condition on $Z$. Otherwise keep the single test. Multiplying the two indicators $(1\pm h(x)h(x\oplus p)\chi_p)/2$ and its $q$ counterpart reduces the counts to shifts of transforms, including that of $|V|-|Z|$. This prices all triples without a separate transform for each. The checker recomputes winning transforms directly. The archive gives depth, first removal, first location, best [removal, centre, masks] and best such tuple containing any optimal first swap. The small tests also sum every directed edit and evaluate the characters literally.

For a reverse check use the twenty actual [digit words](campaign54_sender.md) on each of two physical schedules and eight [exchange labels](campaign54_shears.md) along the 56-step balanced tape. Read each digit word from the high end. On exchange retain all 42 nonzero axis readings in order, subtracting one. The complementary message or opposite physical label supplies the other half without changing the address. For equal size $M=64$, take every phase of each repeatedly cycled word. Separately keep every contiguous window with no repetitions at the largest power of two that fits, $M=8$ or $32$. A repeated phase is a controlled new observation rule. Permuting these addresses is not a physical exchange move or a change in the deletion schedule.

| Source | Cycled odd, triple beats best single | Cycled even, adjacent pair improves | Contiguous odd | Contiguous even |
| --- | ---: | ---: | ---: | ---: |
| 01133454430 | 82/84 | 128/136 | 0/40 | 24/40 |
| 01022313324 | 72/108 | 100/112 | 0/28 | 26/52 |
| exchange | 134/168 | 168/168 | 22/34 | 44/54 |

At eight lower positions every odd sign is one flip from a character up to sign. Indeed a triple in the three-cube lies in an affine plane and a singleton is one flip from a constant. This explains the contiguous digit zeros. On the 64-position control, message 7 on the second schedule at phase zero goes from 64 to 24 by a single swap, while the best triple leaves 26. Equal negative-count parity predicts the obstruction but fails to predict attainment. For those failures only a lower bound is certified. The exchange example returns a concrete warning to shortcut coding. Even a legal family of complementary labels may need different prices for its members, and the favorable single history need not choose an extensible first swap. A next test is to require one **common** address map saving support on the full physical orbit, with the cyclic increment charge restored.
