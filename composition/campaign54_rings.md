# LIV · From a complete ring to the whole ordered spiral

[The question](campaign54_shells.md) · [Distant turns](campaign54_corners.md) · [Pricing](fiftyfour/ringcharge.py) · [Rules](fiftyfour/_ringplans.py) · [Evidence](../artifacts/campaign54/ringcharge.json) · [Independent checks](../test_composition54_corners.py)

Write $\chi(R,r)$ for the least alphabet at public distance $r>0$ on the first $(2R+1)^2$ sites. The sender knows the destination, the reader alone has the earlier centre. Use the actual Chebyshev shell and the original spiral order. In this experiment a name may be reused exactly when two destinations cannot occur together on any one reader list. There is no charge here for evaluating a colouring.

**The first excess over a complete shell occurs three rings later.** For every $r\ge4$,
$$
 \chi(R,r)=8r\quad (r\le R\le r+2),\qquad
 \chi(R,r)\ge8r+2\quad(R\ge r+3).
$$
For $r=1,2$ the price stays $8r$ at every $R\ge r$. At three we obtain 24 through $R=6$ and a lower bound of 24 thereafter. At the other end the exact answer for every $R$ is
$$
 \chi(R,r)=
 \begin{cases}
  12R-4r-1 & R<r<2R,\\
  4R+1 & r=2R.
 \end{cases}
$$
In the limit of arbitrarily many rings the leading cost as $r$ grows is $2r^2$, even with unrestricted joint encoding of independent instances, in the sense of the number of names to the power $1/n$.

## A uniform upper bound

Put $q=r+2$. Identify lattice points whose difference has both coordinates multiples of $q$ with quotients of the same parity. This relation is quarter-turn invariant. Send $(x-y\bmod 2q, y\bmod q)$ **after adding** the following vector to the destination.

| Side in spiral order | Offset |
| --- | --- |
| Right | $(0,0)$ |
| Top | $(q-1,2)$ |
| Left | $(q-3,q+1)$ |
| Bottom | $(-2,q-1)$ |

A corner belongs to the side ending there. Consecutive offset differences, including the wrap, are quarter turns of $(q-1,2)$. There are $2q^2$ names.

Suppose two distinct later destinations at distance $r$ from one centre have the same name. Their coordinate differences have magnitudes at most $2r$, and their absolute ring numbers differ by at most $r$. Rotate the first side to the right. This preserves the geometry and the offset differences. The following contradictions only need that a centre has ring number at most that of both points.

* On the same side the two first coordinates must agree because $q>r$. The second coordinates must then agree modulo $2q$.
* For consecutive sides take the second on top. Its displacement from the first would be $(1+aq,-2+bq)$ where $a,b$ have opposite parity. Both lie in $\{-1,0,1\}$, and the second component must exceed the first because the points lie on the two specified sides. This leaves $(-r-1,-2)$ or $(1,r)$. In the first case the top point is strictly smaller in both coordinates. To hit it while remaining near the other point the centre would have to be $r$ above this smaller point in some coordinate. Its first coordinate plus $r$ is one below the first point's ring, still strictly above the top point's ring. Its second plus $r$ is also too high. In the second case the right point is strictly smaller. Adding $r$ to its first coordinate is too high, and adding $r$ to its second reaches the top point's strictly larger ring.
* Opposite sides have offset difference equivalent to $(-3,1)$. Write the displacement as $(3+aq,-1+bq)$ with $a,b$ of the same parity. Its first coordinate must be negative and at least $-2r$, so $a=-1$. But then the magnitude of the second component is at least $q-1$, exceeding the horizontal distance $q-3$. This is impossible between the right and left sides.

Together with the [turn obstruction](campaign54_corners.md) the number on the unbounded spiral for $r\ge4$ lies between $r(2r+1)+2$ and $2(r+2)^2$. For independent copies the lower base is $\rho_r>r(2r+1)+1$ from that proof. There is no assertion of equality at either bound.

## How long the origin price lasts

At $R\ge r$ the origin itself forces $8r$. A colouring of one board remains valid on every prefix. The following constructions use [finite tables](fiftyfour/_ringtables.json). They are existence certificates. Search and table storage would have to be priced to use these as codecs.

### Radii one and two

Write $F(a;k,p)$ for leaving a magnitude $a<k$ unchanged and otherwise returning $k+((a-k)\bmod p)$. For one use the signed $F(\cdot;1,6)$ of each coordinate, indexing the $13$ by $13$ table in increasing order of $x$ and then $y$. For two use

* the two negativity flags and the indicator $|y|>|x|$,
* $F(||x|-|y||;3,7)$ and $F(\min(|x|,|y|);1,6)$.

The second table has 490 keys in this order, with the name last. Only reachable destinations need entries.

For either rule checking every centre in $[-21,21]^2$ suffices. For radius two write the ordered coordinate magnitudes of a centre as $u,u+d$. Reduce $u$ by six repeatedly while leaving it at least 3. This moves the two magnitudes together. All affected sites of the shell have positive magnitudes in their original signs, their coordinate comparisons and relative ring numbers stay fixed, and their table keys are unchanged. Where the original $u$ is smaller make no such move. Next reduce $d$ by seven while leaving it at least $3+2r=7$. The dominant coordinate remains the same throughout that shell. The tied order on its side is unchanged. Now the smaller magnitude is at most 8 and the gap at most 13, giving 21 in total.

For one, the same argument works by six on the two magnitudes together, then by six on the greater alone once the gap stays above two. In both tests include zero and tied magnitudes explicitly.

### Through two further rings

The included assignments at board radius six cover $r=3,4$. For $r\ge5$ consider $R=r+2$. Write $a=\max(|x|,|y|)$ and $b=\min(|x|,|y|)$. Inside the part
$$
                    b>2,\qquad a-b<r-4
$$
use one name per signed quadrant and difference $|x|-|y|$. These $4(2r-9)$ names are safe. Along one such diagonal both magnitudes increase strictly. At an extreme of the smaller point a centre cannot lie $r$ farther out, since that coordinate would exceed $R$. Standing $r$ inward would place the larger point out of range.

This leaves 36 names. Rotate the **notation** by swapping coordinates if vertical dominates, retaining the swap bit $v$. Let the major coordinate have sign $s$, and let $y'$ be the signed minor coordinate. The 200 rows of the arms table are keys followed by the name.

| Case | Key |
| --- | --- |
| $a<r-2$ with $2a\ge r$ | $(v,0,s,0,y')$ |
| $a\ge r-2$ | $(v,1,s,a-r,y')$ |

A point with $2a<r$ has no earlier centre. In the first row $|y'|\le2$, in the second $|y'|\le 4+a-r\le6$. Direct verification covers $5\le r\le14$. Here is why the check extends to every larger $r$.

Each of the 36 names uses just one major axis. In the inner case an earlier centre can only reach the prescribed distance on that axis since $r-|y'|\ge r-2>a$. Two inner points could therefore share a centre only at equal signed major coordinate, as their span is less than $2r$. The table distinguishes the minor coordinates at fixed sign. For an inner point with major $sa$ and an outer point of the same sign the centre would have major $s(a-r)$, too far from the outer point. For opposite signs the outer point must reach the distance on its minor axis, because the major distance $|a+(a_{\rm outer}-r)|$ is strictly less than $r$. Hence $a\ge r-6$ by the ring of the centre.

It remains to compare two points whose coordinates are each $0,\pm r$ plus an integer constant of magnitude at most six. For each choose the coordinate and sign at which the centre hits its shell. At least one centre coordinate is then fixed. If both are fixed, equality, order, the distance bounds and membership on the board depend only on comparisons of affine forms with integral slopes and intercepts of magnitude at most six. Include negatives and the board bounds. With a free coordinate, take the same comparisons and use the fixed expressions as breakpoints for that coordinate, including zero and both signs of the fixed centre coordinate. This suffices even for tied spiral order, which depends just on the side and its oriented coordinate. The order of these breakpoints and whether an open interval between neighbours contains an integer stabilize from $r=14$ on. Different slopes give gaps at least two or have already crossed, and identical slopes have constant gap. The inner magnitudes $r-6,\ldots,r-3$ satisfy $2a\ge r$ here. Thus any collision at a greater radius would occur at 14 as well.

### The third ring and beyond

For $1\le t<r$ take the radius-$r$ shell of $(0,-t)$, delete the middle $2t+1$ points of its top edge with $|x|\le t$ and insert
$$
          (x,-r-j),\qquad 0\le j<t,\quad |x|\le j .
$$
All retained boundary points follow the centre. The $t^2$ inserted points lie strictly inside the square. For an insertion $p=(x,-r-j)$ and a companion $z$, use these earlier common centres.

* For a vertical side use $(0,-j)$.
* For a retained top point $(u,r-t)$ use $(u-\operatorname{sgn}(u)r,-j)$. Its height is at most $\max(r-t-1,t-1)$, strictly below $\max(r-t,|u|)$ since $|u|>t$.
* For a bottom point use $(x\pm r,-t)$ with the horizontal sign toward the companion, either on equality.
* For another insertion of depth $k\ge j$ use $(x\pm r,-k)$ with the same sign rule.

In the last two cases the centre has height at most $r+j$. A tie puts it on a vertical side before the bottom points. Thus all pairs occur together, possibly on different reader lists. This gives
$$
                 \chi(r+t,r)\ge8r-2t-1+t^2 .
$$
At $t=3$ this is $8r+2$. At $(R,r)=(7,4)$ the 34-name [colouring](fiftyfour/_boardnames.json) is sharp. Monotonicity carries the lower bound forward. For $r=3$ the inserted triangle argument stops at two.

## Longer jumps than the board radius

For $R<r<2R$ set $a=r-R$. Start with the $8R$ boundary points. Delete the $2a+1$ points $(-R,y)$ with $|y|\le a$ and the $2a$ points $(x,-R)$ with $-a<x\le a$. The remaining boundary is a clique.

Two points on one side or adjacent sides can use an inner centre, with normal coordinate $-a$ opposite the positive face and $a$ opposite the negative face. The free coordinate for one face can be zero. On opposite vertical sides take the point of larger absolute transverse coordinate $y$. Its magnitude exceeds $a$. Use the other point's normal together with $y-\operatorname{sgn}(y)r$. This works because the transverse difference is at most $2R<2r$ and the centre is inside. On opposite horizontal sides the same proof works unless the largest transverse magnitude is at most $a$. Then the surviving bottom point has $x=-a$. Use the right side centre $(R,-a)$ before both points.

For the matching code, when both magnitudes reach $a$, increase them together until the point reaches the boundary. Points with the same projection cannot meet on a list, by the inward-extreme argument. For a strict central strip $|y|<a$ send $(R,y)$, and for $|x|<a$ send $(x,R)$. If both are small no destination is possible. Points in a strip with the same transverse coordinate could meet only through the major coordinate, which would have to be equal or differ by $2r$. On the boundary identify the deleted points with the corresponding point directly opposite. The strict strips have already done so. At the two vertical endpoints with $|y|=a$ a shared centre would have to be on the top or bottom, too late for the right point. At the horizontal endpoint $x=a$ it would have to be on the left, too late for the top point. These endpoint names have no further interior diagonal preimages. This proves $8R-(2a+1)-2a=12R-4r-1$.

At $r=2R$ a centre must already be on the boundary. The first possible destinations are on the left and bottom, including both ends. All $4R+1$ occur from $(R,R)$. At $r=R$ the origin list is the entire boundary. The same outward diagonal projection works off the axes. Project the axes straight out. Two different points on the same axial ray could share only through an extreme on the perpendicular axis, at height $R$ and hence too late for the inner point.

## What the finite searches establish

All 105 positive-distance cases through prefix length 32 match their lower bounds. At 32 the five prices are $8,16,15,12,7$ versus largest lists $8,16,11,11,7$. At all twelve full boards we know the exact maximum clique for **every** $1\le r\le2R$, and the exact alphabet in **136 of 156** cases. Here are all intervals outside the closed forms, including the singletons from the search. An entry $a$–$b$ includes both endpoints.

| Board $R$ | $r=3$ | 4 | 5 | 6 | 7 | 8 | 9 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 7 | 24–25 | 34 | | | | | |
| 8 | 24–27 | 35–37 | 43 | | | | |
| 9 | 24–27 | 36–39 | 47–48 | 51 | | | |
| 10 | 24–27 | 37–41 | 49–53 | 58–59 | 59 | | |
| 11 | 24–27 | 37–42 | 52–55 | 62–64 | 68 | 67 | |
| 12 | 24–28 | 38–43 | 54–59 | 65–71 | 75–77 | 76–78 | 75 |

The [clique routine](fiftyfour/_ringmax.py) chooses a first vertex of least remaining degree. Inside its later neighbours, partition candidates greedily into independent sets. A clique takes at most one member per set. Branch backwards by the last candidate used, discarding a prefix once its number of sets plus the current size cannot improve the bound. The discovery runs used saturation order, exchanges of colour classes, local conflict repair and bounded Boolean search. We retain [actual assignments](fiftyfour/_boardnames.json). A stalled improvement gives no impossibility certificate. The replay verifies every name on every list. The [archive](../artifacts/campaign54/ringcharge.json) indexes arrays and vertices from zero. Each full-board row gives $R,r$, largest list, maximum clique, lower and upper alphabet bounds, clique recursion calls when needed, the clique and the colouring.

### Where a clique misses the price on a small board

At $(12,4)$ there are 134 cliques of size 37. With only 37 colours, two such cliques differing in one place force an identification. Joining the resulting 55 independent equalities and retaining every original conflict exhibits **38 mutually conflicting classes**. This rules out 37. It does not force any of these identifications at price 38.

Here too the [square-sum method](campaign54_corners.md) proves a rate excess. Choose one representative $i$ of each of the $s=38$ classes and set $f=\sum_i z_i$. For each pair choose an actual conflict $(a,b)$ in the two classes. Write
$$
     z_a z_b-z_i z_j = (z_a-z_i)z_j + (z_b-z_j)z_a .
$$
Expand differences along forced exchanges as signed clique sums. Collecting all pairs leaves $T=76$ terms $\sigma l_K z_v$. With $\mu=1/144$ form
$$
                \mu f^2+\sum (l_K+\mu\sigma z_v)^2 .
$$
The mixed terms replace every representative pair by a genuine conflict. For $k=37$ the total to trace ratio is
$$
 \frac{\mu s^2+T(k^2+\mu^2)}{\mu s+T(k+\mu^2)}
             =\frac{28\,390\,321}{767\,305}=37+\frac{36}{767\,305}.
$$
By the same Gram argument the joint code on $n$ copies needs at least this ratio to the power $n$. The one-copy exact price, the size of the true rate excess, and the first obstruction beyond 24 names at radius three remain open.
