# LIV · What a square spiral turn costs

[Contract and straight sides](campaign54_shells.md) · [Construction](fiftyfour/_cornercert.py) · [Checks](fiftyfour/cornerturn.py) · [Evidence](../artifacts/campaign54/cornerturn.json) · [Full boards](campaign54_rings.md) · [Tests](../test_composition54_corners.py)

The sender has a destination and a radius $r$. The reader also has a centre strictly **earlier** on the east-first anticlockwise spiral. Names must be usable without knowing the centre at the sender. Distinct destinations conflict if some such centre sees both at Chebyshev distance exactly $r$. A clique gives a lower bound. A proper colouring is an actual code.

Let $L=2r+1$ and $M=rL+1$. On a straight side the exact answer is $M$. A distant turn is already more expensive. For **every** $r\ge4$ its largest clique still has size $M$, but it takes at least $M+1$ names. In fact there is an explicit $\rho_r>M$ such that even $n$ independent instances, with centres supplied to the reader separately and all destinations encoded jointly, need at least $\lceil\rho_r^n\rceil$ names. This is a joint fixed-alphabet statement. It does not imply a one-bit gap at every block length.

The [whole spiral](campaign54_rings.md) admits $2(r+2)^2$ names. Thus its price is $2r^2+O(r)$. These are deductions for a noiseless geometric experiment with a public radius. A file with already shared decoder state has a different information structure.

## Two cuts of a corner

Translate a finite configuration far northeast. Use integer coordinates before the translation. Height is $h(x,y)=\max(x,y)$ up to an additive constant. Order is lexicographic in $(h,y-x)$. Work on that ordered plane and use only finite witnesses. Take right coordinates $(X,Y)=(x,y)$ and top coordinates $(X,Y)=(y,-x)$.

The seam at southeast has exactly the same local experiment. After the translation apply $(x,y)\mapsto(y+1,-x)$. Points with $x>y$ are on the bottom side at height $x$, including its last point. The others are on the right at height $y+1$. Those last images come first on a tied new ring. Consequently the order within and between the two pieces agrees with the original order, including $x=y$. The displacement norm is unchanged. The other open corners follow by rotation.

## How large can a clique be?

Any two members differ by at most $2r$ in each coordinate and by at most $r$ in height. If their earlier centre has height $h_0$, the heights belong to $[h_0,h_0+r]$. Translate a clique along the diagonal to make its greatest height zero. Write $s$ for the absolute difference of its two coordinate maxima.

If $s>r$ the clique lies wholly on one side. In that side's coordinates it uses at most $r+1$ columns and $L$ heights. If its extreme columns differ by $r$, the later column's $Y$ coordinates cannot exceed any $Y$ on the first. Indeed a common centre has its $X$ on that first column and must be earlier there. The first point must be the upper end of the shell in that column. The two extreme columns therefore contribute at most $L+1$ together, giving $M$ in all.

For $s\le r$, use the band $-r<x-y\le r$. Two members there cannot have both coordinates strictly increasing. The centre would have to be $r$ **above** the smaller point in some coordinate to hit it and stay close to the larger. This is too high, or at $x-y=r$ it comes later on the tied ring. In particular at most one member occurs per diagonal of the band. This gives $2r$ points. Count every remaining cell in the box of side $L$ abutting the two maxima at height at least $-r$. For maxima $(0,-s)$ the two outside counts are

$$
 \sum_{j=0}^r (r+s-j),\qquad \sum_{j=0}^{r-s}(r-s+1-j).
$$

For maxima $(-s,0)$ add one per term in the first sum and subtract one per term in the second. These counts come from fixing the greater coordinate at $-j$ or $-s-j$ and counting the admissible lesser coordinates. Hence the total is at most
$$
   2r+(r+1)^2+(s^2+s)/2\le M \quad(r\ge7).
$$

For $1\le r\le6$ there are just $2r+1$ boxes per radius. The [archive](../artifacts/campaign54/cornerturn.json) gives a colouring in each, in the order of [box](fiftyfour/cornerturn.py), with conflicts generated from **all** earlier centres including those outside the box. Both cuts give the same graph. The resulting maximum clique sizes for $r=1,2,3$ are $6,13,23$ with witnesses. For $r=4,5,6$ the box bounds are at most $M$. The next construction supplies $M$ on the ordered plane for every $r$.

## What equality would force

For $0\le t\le2r$ take all columns strictly between $X$ and $X+r$ at heights $Y,\ldots,Y+2r$, then fill

* the left column from $Y+t$ through $Y+2r$,
* the right column from $Y$ through $Y+t$.

This set $K_t(X,Y)$ has size $M$. It is a clique in the right chart for $X-Y\ge3r$ and in the top chart for $X+Y\ge r$. For two members $(u,v),(u',v')$ with $u\le u'$ choose centre $(u'-r,v\pm r)$, plus if $v'>v$ and minus otherwise. Both distances are $r$. Its first coordinate is at most $u$, and equality requires $v'\le v$. In the right chart its second coordinate is strictly below $u$, since a plus requires $v\le Y+2r-1$. In the top chart its negative second coordinate is at most $u$. If this last bound is tight the centre lies on the right or at the corner and precedes the top points. In the remaining first-coordinate tie the minus sign puts it earlier along the side. This also handles two points on one column.

Suppose $M$ names suffice. Exchanging a single member between two such cliques forces the outgoing and incoming members to have the same name. Two periods follow.

| Exchange | Displacement from outgoing to incoming | Right margin $X_p-Y_p$ needed at the outgoing point | Top margin $X_p+Y_p$ needed |
| --- | --- | ---: | ---: |
| $K_t$ to $K_{t+1}$ | $P=(r,1)$ | $r+1$ | $r$ |
| $K_{2r}(X,Y)$ to $K_0(X+1,Y)$ | $D=(r+1,-2r)$ | $r$ | $3r$ |

Use $t=2r-1$ on the right and zero on top for the first exchange. Both periods preserve $\theta=LX+Y\bmod M$. They span its full kernel. For a difference $(a,b)$ in the kernel the coefficients of $P,D$ are
$$
             i=\frac{2ra+(r+1)b}{M},\qquad j=\frac{a-rb}{M}.
$$

Within either chart, points with margin at least $r$ and the same residue must have the same name. Push both once by $D$ on the right, or twice by $P$ on top. Walk from one shifted point to the other by the signed periods, doing margin increases before decreases. The whole walk stays at least as far inside as its closer endpoint, so the exchanges are legal in either direction. Undo the pushes. The right reference clique $K_{2r}(3r,0)$ uses every residue exactly once by the straight-side formula. Its columns $3r+1,\ldots,4r$ fill $rL$ consecutive integers under $LX+Y$, and the extra point gives the preceding integer.

## One top name conflicts with the entire right palette

Assume $r\ge2$. Put $g=\gcd(2r,M)$, one for even $r$ and two for odd $r$. For $\beta=0,g,\ldots,r-1$ choose an integer $b$ with $2rb+\beta=0\bmod M$. The point $q=(b-r-\beta,b)$ has top residue $r$ and so takes the name of $Q=(-r,0)$.

Take $\beta-r\le d\le r-1$, $0\le\alpha\le r-d$, $a=b-d$, and $p=(a,a-r-\alpha)$. Both $p$ and $q$ see $(a-r,b-r)$ earlier at exactly radius $r$. In the possible tie $d=-r$ the centre lies on the right before the top point. Compute
$$
 r\theta_R(p)-(r+1)\theta_T(q)\equiv1-E\pmod M,\qquad
 E=r\alpha+(r+1)\beta+(r-1)d.
$$

These $E$ cover all residues. Indeed with $h=\alpha+d$ we have $E=rh-d+(r+1)\beta$. At $\beta=0$, $h=0,\ldots,r$ and $-r\le d\le0$ give $[0,r^2+r]$. Use $h=-1$ with $-r\le d\le-1$ and $h=-2,d=-r$ for the rest down to $-r$. For positive $\beta$, take $h=\beta-1,\ldots,r$ and $\beta-r\le d\le\min(h,r-1)$. The successive integer intervals touch or overlap and fill
$$
             [2r\beta-(r-1),\ r^2+r+r\beta].
$$
Increasing $\beta$ by at most two leaves no gap before the last endpoint $2r^2$. The full interval $[-r,2r^2]$ has length $M$ in integers. Since $\gcd(r,M)=1$, every right residue is excluded for $Q$.

This obstruction fits a finite board. Choose representatives $|b|\le M/2$ and let $Z=M+5r$. The starting and reference coordinates in each comparison have absolute values and coordinate differences bounded by $Z$. The walk has coordinate variation bounded by $r|i|+2r|j|\le(5r^2+3r)Z/M\le3Z$ before including the pushes. A box $[-B,B]^2$ with $B=4M+28r$ also includes pushes, cliques and centres. Translate by $B+3r+2$ on both axes to keep every centre farther than $3r$ from the origin. Radius $2B+3r+3$ of the whole board suffices for either cut. The checked configurations use much smaller translations.

## A square-sum witness survives joint encoding

Associate a variable $z_v$ to each vertex, and write $l_K=\sum_{v\in K}z_v$. Each forced equality gives a formal difference of two clique sums. Take one crossing $(p_i,q_i)$ per right residue and the corresponding reference member $u_i$. Then
$$
 \sum_i z_{p_i}z_{q_i}
   = z_Q l_{\rm ref}+\sum_i (z_{q_i}-z_Q)z_{p_i}
                      +\sum_i(z_{p_i}-z_{u_i})z_Q.
$$
Expand each difference along its walk. Collect terms with identical clique and vertex and split integer multiplicities. This gives $T$ signed terms $\sigma l_K z_a$ on the right, with $\sigma=\pm1$.

Use the positive semidefinite matrix $W$ of the quadratic form
$$
                \sum_{(K,a,\sigma)}(T l_K+\sigma z_a)^2.
$$
Its cross terms after cancellation use only the specified edges. The clique squares are supported on edges and the diagonal. The trace is $T^3M+T$ and the sum of all entries is $T^3M^2+2TM+T$. Set
$$
 \rho_r=\frac{\mathbf 1^\top W\mathbf 1}{\operatorname{tr}W}
       =M+\frac{M+1}{MT^2+1}.
$$
For a positive semidefinite matrix with this support, take its Gram vectors. Within a colour the vectors are mutually orthogonal. By Cauchy–Schwarz the squared norm of the sum of all vectors is at most the number of colours times the sum of squared lengths. This proves the claimed lower bound at one copy. For independent copies $W^{\otimes n}$ has the same required support. A nonzero off-diagonal entry joins words which are equal or confusable in every coordinate. Every site used appears on some legal list. Both trace and total multiply.

The [reconstruction](fiftyfour/_cornercert.py) verifies the polynomial identity by integer coefficients, generates actual spiral indices in both placements and checks every needed clique and crossing against earlier centres. The remainder is the general proof. Some sizes are

| $r$ | $M$ | Sites | Distinct cliques in the expression | $T$ | Board radius sufficient in either placement |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 11 | 248 | 155 | 165 | 37 |
| 4 | 37 | 947 | 549 | 609 | 71 |
| 8 | 137 | 6,193 | 2,078 | 2,359 | 163 |
| 12 | 301 | 16,380 | 4,717 | 5,443 | 256 |

This lower bound is designed to certify a strict exponential difference. Its small excess is unlikely to estimate the exact rate closely. For $r=2,3$ a larger single clique already gives a stronger bound. The [smaller radius-12 whole board](campaign54_rings.md) at $r=4$ has a second certificate using just 76 signed replacements. The distinction between overlapping lists, their pairwise conflict graph and a linear readout on each list also matters in the [wire experiment](campaign54_wirelists.md).
