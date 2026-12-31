# What a cheap fourteen-board controller would have to contain

[Physical question](campaign60_fourteen.md) · [LIX bounds](campaign59_shiftcaps.md#returning-the-neighbourhood-bound-to-fourteen) · [New counting certificates](sixty/fourteen_bounds.py)

Every 24-bit solution must place at least 588,665 distinct requests on odd early words. Every such word can host at most 256 of them, so at least 2,300 of these words are occupied. This chapter allows the labelling of the even words by all 14-bit physical corners to be an **arbitrary permutation** except in the final conditional tests.

## Disjointness, integrality and the next spectral level

For $t$ marked odd words let $E$ count unordered pairs with intersecting neighbourhoods. Each neighbourhood has fifteen even vertices. Two distinct ones have either zero or two common vertices. After deleting the parity position let $A$ be the sum over a closed radius-one ball of the fourteen-cube. The indicator $f$ of the marked words gives the multiplicity $Af$ at even addresses. Write $V=16384$. Then

$$
           \sum Af=15t,\qquad \|Af\|_2^2=15t+4E.
$$

Put $C_0=(A^2-I)/2$. Its diagonal is 7 and its other entries are zero or one. A Boolean character supported on $i$ bits has eigenvalue $15-2i$ for $A$, by counting which flips change sign. Thus $C_0$ is positive semidefinite, has eigenvalue 112 on constants, and has all other eigenvalues between 0 and 84. On removing the constant part of $f$ we obtain

$$
     7t+2E\ge 112t^2/V .
$$

At $E=0$ this gives $t\le1024$, improving the volume bound 1,092. The [tree construction](campaign60_fourteen_stars.md#disjoint-and-overlapping-choices) attains 1,024 and fills every seat. At $t=2300$ this recovers the earlier lower bound 10,032 on intersecting pairs.

One can retain more information before the spectral average. The vector $C_0 f$ has **integer** entries summing to $112t$. Among integer lists with this sum, the least squared distance to the constant mean is $z(V-z)/V$ where $z=112t\bmod V$, by equalizing any two entries differing by at least two. On the other hand each nonconstant eigenvalue satisfies $\lambda^2\le84\lambda$. Thus

$$
 \frac{z(V-z)}V\le84\left(7t+2E-112t^2/V\right).
$$

This forces **10,051** intersecting pairs already among any 2,300 occupied words. The checker also balances the integer entries of $Af$ itself. At 2,300 this alone gives 9,924. It becomes the stronger bound at the smaller counts used below.

## In one seven-face, multiplicity is at most two

Call an odd word tight here when its fifteen neighbour labels span a four-face. Such a neighbourhood fills its hull except for a single missing corner. Work inside one physical seven-face $F$ and take all marked tight words whose hulls lie in it.

Suppose three of their actual label sets met at a corner $x$. Each pair of hulls then intersects in an edge or a square. Indeed a pair has exactly two common actual labels and removing two corners from an intersection of size eight or more cannot give two. Let the free four-subsets of the three hulls be $A,B,C$ and put $r=|A\cap B\cap C|$. Their union lies in the seven directions of $F$. Thus the three pairwise intersection sizes, each at most two, sum to at least $5+r$.

* If $r=0$, at least two pair intersections are squares. Each square requires the two missing corners to be distinct members of that square. The hull participating in both such squares must therefore miss a corner in the intersection of all three hulls, which here consists only of $x$. But $x$ is an actual label.
* If $r=1$, all three pair intersections are squares. The three missing corners would have to be distinct on the two-point common edge.
* Larger $r$ violate the sum bound.

This proves the assertion. It uses both the two-address intersection law and the single missing corner. Counting the dimensions of the hulls alone loses it.

## A sharp charge for duplicate requests

Let $v$ be the number of these tight words in $F$, and $e$ the number of their intersecting pairs. The multiplicity bound gives

$$
                 v\le\lfloor 2\cdot128/15\rfloor=17,
                 \qquad 15v-2e\le128 .
$$

For any cut at one of the fifteen address positions, the crossing pairs are a matching. Indeed if two edges out of the same word flipped that position, its neighbour there would be in three neighbourhoods. Thus $e\le h(v)$ where $h(1)=0$ and

$$
 h(v)=\max_{1\le a\le v/2}
 \{h(a)+h(v-a)+a\}.
$$

Use a coordinate on which the words differ, then apply the same bound inside both parts. The recurrence gives $h(8)=12,h(10)=15,h(11)=17,h(16)=32,h(17)=33$. In particular $v=17$ fails the union bound. The [check](sixty/fourteen_bounds.py) then takes $v=2$ through 16. The largest possible $v$ remaining is 10, and

$$
                        e\le\frac{12}{7}(v-1)
                        \quad(v\ge1).
$$

This last ratio is **attained locally**. Choose a base odd word and toggle any of three disjoint pairs of its first six bits. The eight odd words have the three-cube as their intersection graph, with twelve edges. At the physical end take three row bits, three column bits and a shared last bit. Use four distinct row values for the even part of the three-cube. Use the same four column values for the other part, matching each vertex to its antipode. Each row or column is a four-face. In the diagonal cell remove the zero endpoint from its row and the one endpoint from its column. The eight resulting fifteen-point sets meet twice exactly on the graph edges. Neither side has triples. Assign corresponding shared pairs bijectively and then the remaining private labels. Extend the resulting 96-label bijection arbitrarily to the rest of the board. This gives the claimed equality for that family in that seven-face.

Return to $t$ marked tight words on the full board. Every intersecting pair is together in at least one seven-face. Their hulls meet and have at least one free direction in common. Within each seven-face carrying $v>0$ marked words, counting the face $v$ times overcounts it by $v-1$. Summing the local inequality shows at least $\lceil7E/12\rceil$ duplicates among seven-dimensional requests.

There are only 275,577 requests of dimension eight or more. At least 313,088 smaller requests must therefore go to odd addresses. Each tight word offers at most $1+10+45+120=176$ such choices. Any other word offers at most $1+9+36=46$. Consequently a solution using $M$ odd addresses with $t$ tight ones requires

$$
      313088\le46M+130t-\lceil 7E(t)/12\rceil ,
$$

where $E(t)$ can be any of the three lower bounds above applied to the tight words alone.

| Total used $M$ | At least this many tight $t$ |
|---:|---:|
| 2,300 | 1,613 |
| 2,400 | 1,576 |
| 2,500 | 1,539 |
| 3,000 | 1,356 |
| 4,000 | 993 |
| 5,000 | 640 |
| 6,000 | 286 |

At 2,300 the old component argument gave 1,600. The new price depends on where a pair lies inside a request. One should keep this distinction when transporting the bound to a different dimension.

## Which coordinate changes cannot work?

A physical bit that varies on every odd neighbourhood forces every opposite client to request Z there. Two such bits already allow only $3^{12}=531441$ clients. With just one such bit at least 423,590 of the required clients must still have dimension at most seven, by counting those with at least eight free bits including the specified one. Replace 313,088 by 423,590 above. The right side is largest at $t=M$ through the range used here, as checked by its integer differences. This forces at least **2,447** used addresses. If in addition there is no tight hull, each odd word offers at most ten clients through dimension six, below the required 203,942 in aggregate. For example an affine nonconstant output on the projected address cube with weight outside $7,8$ cannot work. It always varies and splits the fifteen labels in proportions different from $7+8$.

There is also a two-way restriction on low-degree Boolean readings. Use algebraic normal forms over $\mathbb F_2$ for the physical bits of $\pi$. Let $q$ of them have degree at most two. A nonconstant such bit is constant on a closed ball exactly where its fourteen single-flip differences all vanish. For a nonconstant affine bit this never happens. In the quadratic case the linear part of this vector of differences is a nonzero alternating matrix, hence has rank at least two by a principal two-by-two minor. There are at most 4,096 centres per bit. A hull of dimension $d$ consumes at least $q-d$ such incidences when $d\le q$.

If $q=13$ or 14, each nontight word contributes at most $46/(q-5)$ choices through dimension seven per incidence. Dimensions six and seven offer at most nine and one, respectively. The total budget is $4096q$, with at least $(q-4)t$ already spent. The resulting necessary inequality is

$$
 313088 \le 176t-\lceil7E(t)/12\rceil
       +\left\lfloor\frac{46(4096q-(q-4)t)}{q-5}\right\rfloor .
$$

Thus at least 56 tight words are needed for thirteen quadratic-or-lower bits, and at least 161 for fourteen. But **one tight hull** forces every address bit of the inverse to have degree at least three. Restricted to its sixteen corners the bit on the fifteen actual labels takes its minority value exactly once. Including the hole gives weight one or two after a possible complement. Any nonzero Boolean polynomial of degree at most two in four variables has weight at least four. To see the general lower bound $2^{m-d}$, split on a variable. Equal restrictions double the inductive bound. When they differ, their sum has degree at most $d-1$ and its weight is bounded above by the sum of their weights. The same inverse obstruction applies to the sum of any two distinct address bits, which has minority count two on the fifteen labels and at most three after filling the hole.

Consequently, a permutation with at least thirteen forward coordinates of degree at most two and even one inverse coordinate of degree at most two cannot achieve the saving. This is a restriction on the two descriptions of a single labelling. It leaves unrestricted permutations open.
