# A local ambiguity of unbounded size and a global inverse with two degrees

[Movement](campaign61_movement.md) · [Prediction log](sixtyone/movement.md) · [Reconstruction](sixtyone/movement_singular.py) · [Checks](../test_composition61_movement_singular.py) · [Evidence](../artifacts/campaign61/movement_singular.json)

In the interval experiment at deficiency three an omitted job can have **arbitrarily many** local explanations with the same first and second power sums, even with the number of extra singletons disclosed. A different observation on the *whole population* gives a short exact inverse. Preserve each job's degree and just the **number of other jobs with which it occurs**. These two integers reconstruct the entire omission system up to permutation, at every size. Both have a physical implementation using the same operations on intervals.

## Where the local moment problem is singular

As in [the three-number test](campaign61_movement_moments.md), omit the marked job. The feasible partner pairs form a complete multipartite graph, apart from isolates. The two largest classes have sizes $a≥b≥1$, with $t$ further singletons. Write $N=a+b+t$ for the number of positive partners. A partner in a class of size $j$ contributes the count $m=N-j$. Put $X=a+t$, $Y=b+t$, $K=XY$, $S=X+Y$ and $p=t(t+1)$. The first two power sums of these counts are
$$
 P_1=2K-p,\qquad
 P_2=(K-2p)S+2tK+t(t+1)^2.
$$
This follows by expanding $(X-t)Y^i+(Y-t)X^i+t(S-t-1)^i$ at $i=1,2$.

Thus **at known $t$ only the surface $K=2p$ can fail**. Else the product and sum recover the two numbers. On the surface instead
$$
 P_1=3p,\quad P_2=p(5t+1),\quad
 P_3=p((9t+3)S-S^2-8p-(t+1)^2).
$$
Here $t>0$. Since $Y≥t+1$, one has $X≤2t$ and $S≤3t+1$ by monotonicity on $X≥Y$ at fixed product. Thus $P_3$ increases strictly with $S$. Either endpoint of the positive counts also resolves this singularity, the least being $Y$, the greatest $S-t-1$. Adding one more singleton to the contracted graph changes $P_1$ by exactly $2N$, giving another way to recover $S$.

The smallest common populations at fixed $t$ are as follows. In each row the first job is marked.

| Jobs | $t$ | Possible $(N,a,b)$ |
|---:|---:|---|
| 18 | 8 | $(16,4,4),(17,8,1)$ |
| 42 | 20 | $(38,10,8),(39,15,4),(41,20,1)$ |
| 72 | 35 | $(66,21,10),(67,25,7),(68,28,5),(71,35,1)$ |

The census checks all $1≤t≤150$ and $1≤a≤t$, covering all smaller populations by the bound on $X$. Through 65 positive partners this surface accounts for twelve of the [160 unordered moment ties](campaign61_movement_transfer.md) when one insists that the two models have the same $t$. The table gives minima with $t$ disclosed.

**Actual intervals at any common size.** Use $M≥N+1$ jobs and $M-3$ occupied sites. Give the marked job the whole interval. Give $a$ jobs $[1,N-b-1]$, $b$ jobs $[a,N-2]$, and $t$ jobs their common interval $[a,N-b-1]$. Add one job restricted to each site $N-1$ through $M-3$. This works also at $t=0,b≥2$ with the middle group absent.

When the marked job is omitted each added singleton must stay. The leftmost $a-1$ sites need jobs from the first class and the rightmost $b-1$ of the first $N-2$ sites need jobs from the second. Deleting two from one class is impossible. Otherwise fill both strips and the remaining $t$ jobs can all use the common interval. Every job is active. To omit a padding job instead of the mark, put the mark at its site. The replay checks every pair of additional deletions at the marked job on the three boards above.

## Arbitrarily large classes at a single reading

Take $q≥8$ a power of two. Let $L$ be the least common multiple of the odd numbers $i$ with $3q/2<i<2q$. Choose $q<j≤2q$ with $jL≡1\pmod q$ by Bézout. Set $t=jL-1$. Then
$$
 X_i=it/q,\qquad Y_i=2q(t+1)/i
$$
are integers satisfying $t<Y_i<X_i$ and $X_iY_i=2t(t+1)$. Indeed $X_i>3t/2$ and $Y_i<4(t+1)/3$, with $t>8$. The $q/4$ distinct ordered pairs give distinct values of $N$. The interval construction puts every one on the same board of $2t+2$ jobs, or any larger board.

There is a useful direct Pascal bound here. Let $D_r$ be the least common multiple of $1,\ldots,r$. Then
$$
 D_{2r}\mid D_r\binom{2r}r.
$$
For $r<d≤2r$ expand the central binomial by choosing $h$ elements of a fixed $d$-set, then $r-h$ of its complement. Every contributing $h$ lies between one and $r$, so $d$ divides $D_r\binom dh$ by $h\binom dh=d\binom{d-1}{h-1}$. This proves the divisibility. Iterating at powers of two gives $L≤D_{2q}≤2^{4q}$. Hence $2t+2≤4q\,2^{4q}≤2^{6q}$. For any $M≥2^{48}$ choose the greatest power of two $q≤(\log_2 M)/6$. One local reading then has **more than $(\log_2 M)/48$** explanations.

No fixed finite supplement can recover a single star in isolation, even allowing an arbitrary lookup after the first two moments and $t$. This result by itself says nothing about whether *all* the ordinary degrees together suffice.

## Two numbers per job globally

Record the number of inactive jobs separately. On the $n$ active jobs let $d$ be the number of valid triples through a job, $N$ its number of positive partners. Keep the unordered list of $(d,N)$ and the common nonempty color. Use [the rank-three interval bounds](campaign60_movement_search.md#the-third-omission-changes-the-problem). After simplifying the omission matroid, each point has a multiplicity $w=n-N$ because all and only pairs of nonparallel points extend to a basis. All jobs at a point have the same $d$. Divide the multiplicity of each observed pair by $w$ to obtain a list of points $(w,d)$. No assignment of names is needed.

Write $P$ for the sum of products of weights over all pairs of distinct points. For a point $i$ the defect
$$
 D_i=P-w_i(n-w_i)-d_i
$$
is the sum, over its long lines, of the pair products on that line with $i$ removed. Long lines have at least three simple points. Hence positive defect detects the union of the long lines.

Recall there are at most two such lines. If two, each exclusive side has at most one heavy point (weight greater than one), by contracting an exclusive point on the opposite side. With one line there are at most two heavy points on it by contracting an outside point, which exists by rank three. Work within the positive union, writing $H$ for its number of heavy points and $T$ for its number of lights. Write $C(k)=\binom{k}{2}$.

* **One line or two.** For a single line every positive point sees the full pair sum on all the other positive points. With two lines an exclusive point misses a pair involving the opposite side. Thus the cases cannot coincide. An empty positive union needs no line.
* **No heavy points.** With two lines the unique strict maximum detects a common point, when present. Its defect adds both contributions. Each exclusive defect $C(k-1)$ recovers its line size $k$. Each exclusive side has at least two points, so the maximum test cannot give a false intersection.
* **One heavy point $h$.** If common to the lines with $u,v$ lights, it sees $C(u)+C(v)$, with $u+v=T$, fixing $u,v$ up to exchange. Otherwise it sees $C(k)$ from its own line's $k≥2$ lights. If both explanations were possible then $k>\max(u,v)$. An exclusive light on its line would have defect $h(k-1)+C(k-1)$, exceeding every light defect of the shared explanation. In the exclusive case a shared light is the unique strict maximum among lights because it adds both line contributions. The ordinary line has at least two exclusive lights and the heavy line has at least two if there is no intersection. Therefore the intersection test is exact and the other size follows from $T$.
* **Two heavy points.** Without a heavy intersection they are exclusive on opposite lines. Each defect $C(k)$ determines that line's light count. The sum of the two counts exceeds $T$ by one exactly for a shared light. Alternatively let heavy $h$ be common and $x$ exclusive. If their joint line has $u≥1$ lights and the other $v≥2$, then
  $$
  D_x=hu+C(u),\qquad D_h=xu+C(u)+C(v).
  $$
  The first determines $u$, then $v=T-u$. The exclusive-only explanation would require at least $u+2$ and $v+1$ lights respectively before identifying a possible shared light, since $h>1$. This exceeds $T$ even after the identification. Nor can $x$ be common instead. The equation for $D_h$ would force a larger joint light count, making $D_x$ too large.
* **Three heavy points.** One is common, the others exclusive. If $h$ is common between the lines with $x,y$ and $u,v≥1$ lights respectively, then $D_x=hu+C(u)$ and $D_y=hv+C(v)$. These fix both counts. If $x$ were common instead, then $D_h=xu+C(u)+yv+C(v)$ would require a larger light count on the joint line of $h,x$, contradicting the original value of $D_x$ again.

This determines the lines, parallel classes and hence every valid triple, up to relabeling. Equal-weight choices in the argument merely permute indistinguishable points. The decoder enumerates only these possibilities and compares the resulting degree pairs. It checks every guarded model through nine active jobs. The earlier degree-only test through 57 remains relevant. **Neither $P_2$ nor the sizes of individual positive counts are needed in this global reconstruction.**

## Getting the second degree by moving a slot

Work on a full occupied board with $r$ sites and $r+3$ jobs. This may be the restricted board of the earlier matching argument. A cut $c$ after $c$ sites, including either outside cut, allows inserting one site. Extend exactly the old intervals incident on that cut, meaning $a-1≤c≤b$ for $[a,b]$. Add one new job **restricted to the new site**.

Old omission triples retain precisely their previous legality. When the new job is also omitted, an old pair is accepted exactly when the pair extends to a valid old triple by some job incident on that cut. Indeed this third job takes the new site and the rest use the old ones. Thus the union over a menu of cuts, counting every pair once, gives $N$ per job exactly when the jobs incident on **some** cut in the menu contain a basis *in their union*. A spanning union extends every independent pair. If it has rank at most two, extend a basis of that union to an independent pair in the old matroid. This pair gains no completion.

Three cuts always suffice by touching the three jobs of any basis. Two suffice on an all-active occupied board. Otherwise the jobs touching each cut would have rank at most one, since a cut of rank two needs only one further job. All sites are used, so neighboring cuts share an active job and all these rank-one classes must coincide. This contradicts rank three. Two copies of each singleton interval on three sites require two cuts. Insert a compulsory job between each successive pair of sites and move the doubled jobs to positions $1,3,5$. Three are now necessary. Both price witnesses and both seven-job moment ties replay on actual matchings, including every choice of up to three cuts.

The price measures installed cut positions with access to the named union before counting. Simply adding the degrees of separate replies can double-count a pair. [The hidden-partner test](campaign61_movement_sites.md) removes the named union altogether. In reverse, ask whether one paid endpoint test in the [four-letter reservation problem](campaign61_movement_transfer.md) can be replaced by two anonymous counts whose difference is physically available at one cut.
