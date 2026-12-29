# Seven menus for every translate of a half-size hexagon

[The question](fiftyseven/sixorbit.md) · [Count-only walks](campaign57_ninecuts.md) · [Exact grids](fiftyseven/hexrange.py) · [Native subset search](fiftyseven/_hexrange.cpp) · [Data](../artifacts/campaign57/hexrange.json) · [Checks](../test_composition57_ninecuts.py)

In the plane $x+y+z=0$ write $H=\{\max(|x|,|y|,|z|)\le1\}$, using any two coordinates for area. A menu is a measurable subset of $2H$ of area at most six. For each center $c\in H$ **one menu must contain $c+H$**. Menus may be disconnected. The exact minimum is **seven**.

On the triangular lattice with $H$ scaled by $h$, charge at most $12h^2$ elementary triangles for each menu. With every integral center in $hH$ the minimum is again seven for $h\ge9{,}000$. The proof gives a conservative threshold. Small grids have genuinely different answers.

| Radius $h$ | Centers | Most centers on one panel | Minimum panels |
| ---: | ---: | ---: | ---: |
| 2 | 19 | 5 | 5 |
| 3 | 37 | 8 | 5 |
| 4 | 61 | 14 | 6 |

These translates are the central slice of the range experiment, with $m=2h$, $p_i=h-c_i$ and $\sum c_i=0$. Requiring whole translates is a stronger obligation than recovering a specific walk. The theorem supplies a lower bound for universal *range* panels. The [nine-menu construction](campaign57_ninecuts.md) uses additional information from an auxiliary Euler tour.

## A central hexagon and six trapezoids

Set $r=\sqrt2-1$. Serve $rH$ with $(1+r)H$. Split the rest into the six sign sectors. One is
$$
 x,y\ge0,\quad r\le x+y\le1,\qquad z=-x-y .
$$
For each sector take its sum with $H$. Adding $H$ to a convex polygon increases its area by three plus the sum of its three coordinate widths, by the segment calculation below. The trapezoid has area $(1-r^2)/2$ and widths $1,1,1-r$, hence the menu costs $6.5-r-r^2/2=6$. The central menu also costs six. On the grid, round the central radius down to $\lfloor rh\rfloor$ and take the outer lower threshold $\lfloor rh\rfloor+1$. The prices only decrease. All cuts follow lattice lines.

## An area and boundary inequality

Let $S\subset H$ be a nonempty compact set of served centers. Use ordinary length along each of the six sides of $H$, normalized so each side has length one. Put
$$
 A=|S|,\qquad B=\operatorname{length}(S\cap\partial H).
$$
We will prove that if $|S+H|\le6+\epsilon$ with $0\le\epsilon\le1/100$ then
$$
 \boxed{6(A-\epsilon)+B\le4.}
$$
If $0\in S$, the right hand side drops to **$4-1/20$**. Both the boundary and the exceptional center matter. For example $|x|\le1/2,\ 1/4\le y\le1,\ -1\le z\le-1/4$ gives $A=1/2,\ B=1,\ |S+H|=6$. Thus the general coefficient is attained.

Write $a=A-\epsilon$, and denote the largest two coordinate widths of $S$ by $W\ge V$. Let $p$ be the **measure** of the third projection. Its gaps are allowed, and $p\le V$. Then
$$
 a+p+\min(V,1)+W\le3. \tag{1}
$$
Indeed, $H$ is the sum of the three centered unit segments in directions $(0,1,-1),(1,0,-1),(1,-1,0)$. Add the segment preserving the third coordinate first. Along each nonempty fiber this adds at least one unit of length, hence at least $p$ of area. For the next segment the projection preserved by it has already grown by a unit interval. The two endpoints of a span $V$ alone give projected measure at least $1+\min(V,1)$. For the last segment the original projection of width $W\le2$ has grown by an interval of length two and hence covers $W+2$. These gains give (1). For a convex set every fiber and projection is an interval, giving the equality used above.

Two further estimates follow by slicing along the third projection. In a rectangle of widths $W,V$ the available length at each value of the coordinate sum is a trapezoid in that value. The central plateau has height $V$ and width $W-V$, with slopes $1,-1$ on either side. An arbitrary set of projection measure $p$ gathers at most the integral over the centered interval of that length, since moving any portion farther from the middle cannot help. In particular
$$
 A\le pV-\frac{(p+V-W)_+^2}{4},
 \qquad A\le Wp-\frac{p^2}{4}. \tag{2}
$$
The second bound enlarges the rectangle to a square.

### Two widths at least one

Suppose $V\ge1$. Then $B\le2W-1$. Here is the boundary count.

* At $W=2$, (1) gives $p\le\epsilon$. At most two sides have constant third coordinate, the other four contribute at most $p$ each.
* At $W<2$ no opposite pair of sides is touched. One side contributes at most one. Two adjacent sides project onto intervals with disjoint interiors on the remaining coordinate, so their combined length is at most $W$.
* For three consecutive sides, say $x=1,z=-1,y=1$, the outer sides contribute at most their transverse widths minus one apiece, since the opposite outer contact reaches coordinate one. The middle side adds at most one. This count also works for two nonadjacent sides with the middle omitted.
* For three alternating sides, say $x=1,y=1,z=1$, the three contributions sum to at most $3W-3\le2W-1$. For instance along $x=1$ the coordinate $y$ ranges from at least $1-W$ up to zero.

Now $p\le2-W-a$. Set $a_*=(5-2W)/6$ and $p_*=2-W-a_*$. At the proposed threshold the second bound of (2) has a strict deficit
$$
 a_* - Wp_* +p_*^2/4
 =\frac{112W^2-272W+169}{144}\ge \frac{3}{112}>\frac1{40}.
$$
If $a\ge a_*-1/120$ then $0\le p\le p_*+1/120$. The quadratic $Wt-t^2/4$ is increasing up to $2W$ and the increase from $p_*$ to $p_*+1/120$ is at most $(W+1/240)/120$ when $p_*<0$, at most $W/120$ otherwise. Even subtracting $(3+1/240)/120$ leaves a positive deficit. Thus $a<a_*-1/120$, giving $6a+B<4-1/20$.

### At most one width at least one

Suppose $V<1$. Only one side or two adjacent sides can carry boundary length. In fact nonadjacent contacts across one intervening side require two widths of at least one. Opposite contacts force $W=2$ and the other widths must sum to at least two. Thus $B\le W$ by the same adjacent projection argument.

Put $q=p+V$. If $q\ge W$, the first bound of (2), $pV\le q^2/4$ and (1) give
$$
 a\le Wq/2-W^2/4\le W(3-W-a)/2-W^2/4.
$$
This yields $6a+W\le4$ with gap at least $8(W-1)^2/(2+W)$. If $q<W$ and $a\ge(4-W)/6$, then
$$
 (4-W)/6\le q^2/4 \le \min\{W,(14-5W)/6\}^2/4.
$$
For $W\le13/10$ the right side is at most $169/400$ and the left at least $9/20$. From $13/10$ to $2$ the difference using the second term is convex and negative at both endpoints. This proves the claimed bound in all cases.

When $0\in S$ and $W<1$, $B=0$. The bound $6a+W\le4$ suffices for $W\ge1/20$, and $A\le W^2$ covers smaller widths. For $W\ge1$ a contact requires that very axis to have width at least one. Only one side is available, so $B\le V$. If $B\le.95$, use $a\le.5$. Otherwise $V>.95$. Assuming $a\ge.49$ would imply $W+p\le1.56$ and $p\le.56$. Equation (2) gives
$$
 A\le1.56p-1.25p^2\le.4816 ,
$$
a contradiction. This proves the center deficit.

## Passing to all centers and back to the lattice

For a finite set $D$ of centers and $d\ge0$,
$$
 |D+(1+d)H|\le(1+d)^2|D+H|.
$$
Assign each point to a nearest center in the hexagon norm with a fixed tie order. Contract each assigned part about its own center by $1/(1+d)$. The triangle inequality preserves the assignment along each segment, including the tie rule. The disjoint contracted pieces fit in $D+H$.

For any measurable menu take the closure $S$ of the centers served. For every $d>0$ take a finite $d$-net of this closure from the served centers. Its unit translates cost at most six in union, so $|S+H|\le6(1+d)^2$. Let $d$ tend to zero. If six menus covered all centers they would have $\sum A\ge3,\ \sum B\ge6$. At least one contains the center among its clients. The inequality would give $24\le24-1/20$. This proves the continuous lower bound.

For integral translations divide by $h$ and enlarge each assigned set of centers by $dH$ with $d=1/h$, clipping to $H$. They now cover $H$. To see this, round the three scaled coordinates down and give the missing units to the largest fractional parts until the sum is zero. This preserves $[-h,h]$ and makes each error at most one. The finite dilation estimate permits
$$
 \epsilon=6(2/h+1/h^2).
$$
At $h\ge9{,}000$, $36\epsilon<1/20$. The same summed contradiction proves the discrete bound. This argument uses no convexity of the serving menus.

## Small exact instances

Each center requires every triangle in its translate. Record the union of those triangles while adding centers in increasing order and stop at the cap. A feasible set is maximal precisely when no unused center can be added. In searching for five panels at $h=4$, any panel in a successful cover would have to contribute at least $61-4\cdot14=5$ centers. It is safe to omit smaller sets. The six-panel upper bound only needs one witness.

In the resulting cover search select an uncovered center and try every retained maximal set through it. Reject choices leaving too many for the remaining panels, and on the last panel measure the union directly. All successful masks are independently checked in Python. At $h=2$ removing **any one** of the nineteen centers gives a four-panel witness. Thus this obstruction is inclusion-minimal. At $h=4$ the 72 panels attaining the largest capacity still cannot be supplemented to a five-panel solution, even allowing smaller panels and arbitrary overlaps.

The sharp continuum question for the entire three-parameter range family and the size at which the translated subproblem first needs seven remain open here.
