# LV · A single alphabet across all four turns

[Distant turn](campaign55_distant.md) · [One finite board and two sequence models](campaign55_turnboard.md) · [Earlier bounds](campaign54_rings.md) · [Codes](fiftyfive/turnchart.py) · [Checks](../artifacts/campaign55/turnchart.json) · [Independent replay](../test_composition55_turnchart.py)

Let the jump $r$ be public. The sender knows the destination, the reader alone knows a strictly earlier centre at Chebyshev distance $r$ on the ordinary east-first square spiral. The code must work with that information at every centre. Write $\chi_\infty(r)$ for the least alphabet working on the unbounded spiral. The new bounds are
$$
25\le\chi_\infty(3)\le28,\qquad
39\le\chi_\infty(4)\le45,\qquad
\chi_\infty(r)\le2r^2+6r+5\quad(r\ge1).
$$
The lower bounds are from [actual placements](campaign55_distant.md) on boards of radii ten and fifteen. In particular 24 can no longer be the global price at three. The new upper bounds improve 50 and 72. At board radius twelve the [separate jump-four result](campaign55_turnboard.md) is 38–42. Neither its upper colouring nor the radius-fifteen lower witness automatically applies at the other radius.

## A uniform construction with no lookup table

Set $t=2r+3$, $C=2r^2+6r+5=(t^2+1)/2$. Number the right, top, left and bottom sides $0,1,2,3$, assigning each corner to the side ending there. Send
$$
 tx+y+w_j\bmod C,\qquad
 (w_0,w_1,w_2,w_3)=(0,-3r-4,-4r-7,-r-3).
$$
The value at the origin is irrelevant as a destination. Quarter rotation multiplies the linear part by $-t$, and the offset differences also rotate by $-t$. Thus rotating both destinations preserves equality. The argument below uses only distance and ring height. The centre has height at most either destination's height. No cyclic change of the tie order at the seam is being assumed.

For two destinations of a common list write $(a,b)$ for the displacement from the first to the second. Both coordinates have absolute value at most $2r$. On one side, rotated to the right, $|a|\le r$ since both heights are between the centre height and that height plus $r$. Then $|ta+b|<C$. Equality of names forces $ta+b=0$, so $a=b=0$.

For consecutive sides rotate to right then top. We need $b>a$, and
$$ta+b=3r+4+nC.$$
The coordinate bounds give $n=-1,0,1$. For $n=-1$ the right side is $-rt-1$, giving $(-r,-1)$ alone. For zero the possibilities are $(1,r+1)$ and $(2,-r-2)$, the latter violating $b>a$. For one the right side is $(r+3)t$, impossible under $b>a$. In the first surviving case the top point is strictly smaller in both coordinates. To hit it while remaining near the right point the centre would have to be $r$ above that smaller point in some coordinate. Adding $r$ to the first reaches the larger ring, adding it to the second exceeds the smaller ring. In the other surviving case the right point is smaller. Adding $r$ to its second coordinate gives the top ring minus one, which can equal the right ring when the top ring is one higher. But the top first coordinate is the right ring plus one, and on top it is strictly less than the top height. Thus the top ring is at least two higher and this case too is impossible.

For opposite sides rotate to right then left. Now $a<0$, $|b|\le-a$ and $ta+b=4r+7+nC$. The bounds and negativity give $n=-1$. The right side is $-rt+r+2$, allowing at most $(-r,r+2)$ and $(1-r,-r-1)$. Both violate $|b|\le-a$. This proves the uniform claim, including the wrap from bottom to right. The finite sweep through sixteen in the panel is a control.

## Gluing sharper turn codes

The key to the smaller alphabets is that a phase gained on one turn can be cancelled by the other three. Put
$$
 K=2r^2+2r+1,\quad s=-(2r+1),\quad A=r(r+1),\quad
 L(x,y)=(r+1)x-ry.
$$
Quarter rotation acts on $L$ by $s$ modulo $K$, and $s^2=-1\bmod K$. Give the four sides offsets $w_0=0$ and $w_{j+1}=w_j+s^j A$. In particular $w_4=0$. Use the four local coordinates in quadrant order

| Quadrant | $(u,v)$ | Added translation correction to the output |
| --- | --- | ---: |
| NE | $(x,y)$ | 0 |
| NW | $(y,-x)$ | 0 |
| SW | $(-x,-y)$ | 0 |
| SE | $(-y,x-1)$ | $r+1$ |

With $h=\max(u,v)$ and $d=v-u$, the local name is $h+f_j(d)\bmod K$, except on two designated diagonals with private names $K,K+1$. Send the ordinary local name multiplied by $s^j$, then add $w_j$ and the correction. Private names stay unchanged. The table gives the phase list for $-r\le d<r$, with the two private diagonals in order. Outside, use $-rd$ below the interval or $A-(r+1)d$ above it. This is $L(u,v)$ on the first straight part and $L(u,v)+A$ on the second after adding $h$.

| Jump | Turn | Private diagonals | Phases, with a star for a private name |
| ---: | --- | --- | --- |
| 3 | NE | $-2,2$ | $9,*,6,3,4,*$ |
| 3 | NW | $2,-2$ | $9,*,6,3,4,*$ |
| 3 | SW | $2,-1$ | $9,6,*,3,4,*$ |
| 3 | SE | $2,-3$ | $*,9,6,3,4,*$ |
| 4 | NE and NW | $-4,3$ | $*,12,16,8,4,10,5,*$ |
| 4 | SW | $-3,3$ | $16,*,12,8,4,10,5,*$ |
| 4 | SE | $-2,3$ | $16,12,*,8,4,10,5,*$ |

Across an axis sufficiently far from the origin, the two expressions both give $L(x,y)+w_{\text{side}}$. In the southeast $s^3 L(-y,x-1)=L(x,y)-(r+1)$, explaining the correction. The order there is precisely lexicographic in $(h,d)$ on any shell strictly in the quadrant. The $u>v$ points are on the bottom at height $h$. The remaining points are on the right at height $h+1$. Within a tied actual ring the right side comes first. This accounts for both the shift and its inversion at the seam. The cancellation applies also to the [uniform exterior phases](campaign55_distant.md) having the same two straight parts for larger $r$.

A finite table covers all sites through heights 8 and 10 respectively. The [source](fiftyfive/turnchart.py) stores one symbol per spiral position starting at the origin. Decode by the index in digits, lowercase letters, then uppercase letters. The alphabets on this central patch use 28 and 45 names overall. I obtained these patches by fixing the outside rules and changing the conflicting central colours with a short restriction against immediately undoing moves. I also tested folding height and absolute coordinate difference periodically, reaching 32 and 50. Searches for a smaller patch alphabet leave the unrestricted problem open. All claimed codes are checked independently of their search.

### Why the finite checks suffice

At each centre through height $4r+2$ check the entire actual shell, even beyond the inspected square. This covers the central table and every boundary crossing, with 11,604 and 25,328 actual ordered arcs. Beyond this range all later destinations use the external rule.

* If the smaller centre magnitude is at most $r$, the whole shell lies on a single side well away from the turn bands, even with the one-unit seam correction. The linear side expression suffices and the straight half-shell is checked directly.
* Otherwise the shell lies strictly in one quadrant. Translate in local coordinates by $(-u,-u)$ to normalize the centre to $(0,v-u)$. The later order stays fixed. All ordinary names shift together while the private diagonals remain private. For gaps of absolute value at most $3r$ the panel checks every normalized shell and each of the four phase lists. At larger gaps the shell stays in one straight part.

Both the central table and the displaced southeast chart have a detectable role. At three, removing the patch makes $(-4,2)$ and $(-2,-4)$ collide at centre $(-3,-1)$. Omitting the seam shift makes $(6,-9)$ and $(6,-8)$ collide at centre $(3,-8)$. Both failures use the actual reader order. The [checks](../artifacts/campaign55/turnchart.json) give the corresponding failures at four.

## One jump, independent jumps and a moving path

Repetition gives joint upper bases 28 and 45 for the two unbounded codes. A scalar chromatic lower bound need not tensorize. For instance the weighted independent-set calculation alone does not establish a joint lower bound at 39. The [LIV square-sum argument](campaign54_corners.md) does tensorize and the [new finite-board comparison](campaign55_turnboard.md) strengthens it and exhibits a strict joint saving on a restriction. The leading cost in large $r$ remains $2r^2+O(r)$, with the smaller linear term in the upper bound here. A moving route where one destination becomes the next centre has fewer admissible strings and its reader learns different side information. On a finite board a strictly increasing route even has bounded length. The one-alphabet rates above are for independent coordinates.

Conversely, using the [17-read shell service](campaign55_shellcuts.md) at dimension 33 on each translated list shows how much the scalar condition matters. Integral readout prices are tested on actual lists. Replacing lists by all graph cliques there would impose spurious requirements. In the single-name test every conflicting pair must really receive distinct colours. The same geometry yields different prices under the two operations.
