# LVI · An idle pair on just one arm

[Protocol and wide controllers](campaign56_idleclocks.md) · [LV dictionaries](campaign55_seedlookup.md) · [Three new constructions](fiftysix/interior.py) · [Evidence](../artifacts/campaign56/interior.json) · [Tests](../test_composition56_interior.py)

## Three exact interior prices

On all 3,740 reporting histories keep the direct decoder, the cap of four bit changes on each history and the requirement that a single deterministic update table continue on the complete physical graph. At fixed width minimize total changes counted with repetition on reporting paths. Give the two conditional reports $ei,el$ an optional extra multiplicity $\lambda\ge0$ each, on the first and second seed respectively. Use the other costs and requests of the [weighted experiment](campaign56_idleclocks.md) unchanged.

| Register | Width | Minimum total changes | Extra reports included |
|---|---:|---:|---:|
| Persistent seed | 9 | 12,066 | $\min(12066+4\lambda,12074+2\lambda)$ |
| One code per physical mask | 10 | 11,959 | $11959+\lambda$ |
| One code per physical mask | 11 | 11,905 | $\min(11905+4\lambda,11959+\lambda)$ |

At common width ten, one branch ignores $e,i$ while the other incurs one change on $e,l$. One extra cell changes **which dependency** is worth erasing. At eleven the first branch can ignore $h,m,n$ and the other branch keeps $h$ idle. Ignoring $m$ initially on both branches requires twelve cells. The conditional workload returns the optimum to the width-ten design at $\lambda=18$. At persistent width nine the switch is already at four. Compare with $223/3$ and $27/2$ at the wider settings.

### Explicit assignments

Use XOR and the two charts from [idleclocks](campaign56_idleclocks.md). For a persistent seed take the letters of the mask **since that start** in first-seed lettering, exchanging $a,c$ and $i,l$ at the second seed. Complement the nine output bits on the second seed. For a common mask code take **all** the physical letters, including the initial $c$ or $a$, then XOR with 2. A zero in the $c$ column of a persistent row is unused.

| Width | $a$ | $b$ | $c$ | $d$ | $e$ | $f$ | $g$ | $h$ | $i$ | $j$ | $k$ | $l$ | $m$ | $n$ | $o$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 9, $h$ | 1 | 2 | 0 | 4 | 16 | 8 | 256 | 0 | 64 | 256 | 32 | 256 | 64 | 0 | 128 |
| 9, $e$ | 1 | 2 | 0 | 4 | 0 | 8 | 256 | 16 | 64 | 256 | 32 | 256 | 64 | 256 | 128 |
| 10 | 1 | 4 | 2 | 8 | 0 | 32 | 256 | 16 | 0 | 512 | 64 | 512 | 128 | 512 | 256 |
| 11 | 1 | 4 | 2 | 8 | 16 | 32 | 256 | 0 | 128 | 1024 | 64 | 256 | 0 | 0 | 512 |

* At nine in either row set $bdfg$ to 12 in the first chart. In the $h$ row omit the $m$ contribution if any of $a,e,k$ occurs. In the $e$ row omit the $i$ contribution if any of $a,h,k$ occurs.
* At ten use 2 instead of 256 for $o$ whenever $c$ occurs. On $adfgk$ additionally XOR with $256\oplus64$. On $abefl$ and $aehlm$ XOR with 512.
* At eleven use 512 for $m$ when none of $b,c,k$ occurs. On $adefg$ XOR with $256\oplus16$.

The [replay](fiftysix/interior.py) and [conditional test](../test_composition56_interior.py) impose the complete physical updater by deterministic closure, then verify every edge and every dated report. Keeping an arbitrary zero table beyond the last date could invalidate these assignments. In the converse proof a few **six-letter** comparisons will matter.

## Prices on a single branch

Write the other branch in identical lettering. Use $F(V)$ for the code after the ideal $V$, normalize the start to zero, and suppress braces in sets of letters. Suppose one of $z=e,h,k$ is initially idle with its child $p=i,m,o$, respectively, changing after that first step. By [the first-omission rule](campaign56_idleclocks.md#clock-free-constraints-and-an-interior-obstruction), every path avoiding $z$ changes one bit at every step. Write the six ordinary roots other than $z$ also for their six different unit vectors, and put
$$
q=F(zp),\quad C_x=F(zpx),\qquad S=\{x:C_x=x\},\quad s=|S|.
$$
An equality of two codes propagates along **every common legal continuation**. In particular if $x\in S$, inserting $p$ at $zx$ is free and the resulting equality propagates.

The baseline bill for one change on every letter except $z$ is 6,111 for $e$, 6,129 for $h$, 6,150 for $k$. We bound the saving from this baseline. When $s>0$ the saving is at most
$$
21s+4|S\cap\{e,h,k\}|+
\begin{cases}
25 & z=h,\\
0 & z=k,\\
3 & z=e,\ a\in S,\\
4(5-s)+1 & z=e,\ a\notin S.
\end{cases}
$$
When $s=0$ it is at most $14+25,14,14+59$ in the cases $h,k,e$. The [table of minima](../artifacts/campaign56/interior.json) first varies $S$ freely at each size. The width and cross-branch restrictions below will further reduce that freedom.

### Ordinary words and two simple children

The three orders of $zpx$ cost at least five together if $x\in S$. The two through $zx$ pay one each. The order $zpx$ pays at least three, since $q\ne0,x$ and its total has odd parity. For $x\notin S$ the first two pay at least two each. The last also pays at least two except for $C_x=q$ with unit $q$. In this case the first two pay three each. Thus only members of $S$ can save one here.

At most one $x$ has $C_x=q$, and none does if $s>0$. Indeed for $y\in S$ one would obtain $F(zpxy)=y$ by continuing from $q$, but $F(zpyx)=F(xy)$ by continuing from $y$. The latter has even parity.

For $zpxy$ with different ordinary roots there are six paths adding $p$ last and two groups of three passing through $C_x,C_y$. The baseline costs 36. If the final code is $F(xy)$, the first six pay two each. Each of the other groups must change on its last edge because $F(xy)=F(zxy)$ is occupied on date three. In the group through $C_x$ the final bill has even parity on each path. The group pays at least eight if $x\in S$, at least twelve otherwise, with the sole exception $C_x=q$ where ten suffices as a lower bound. If the final code differs from $F(xy)$ neither $x$ nor $y$ belongs to $S$. At even parity the first six pay four each, and every other path pays at least two. At odd parity each path pays at least three except possibly the single route through an unchanged $q$. This proves a saving of at most four per endpoint in $S$, or two for the exceptional endpoint. Over the fifteen pairs this gives $20s$ or at most ten for empty $S$.

If $y$ is instead a simple child of $x$ among the other two of $ei,hm,ko$, the same argument applies with three paths ending in $p$ and three passing through $C_x$. This gives the term $4|S\cap\{e,h,k\}|$. For empty $S$ allow four in total here. All other paths avoiding $p$ and any further dependencies of $z$ meet the baseline by the first-omission rule.

### The two exceptional dependencies

For $z=h$ the route $hmn$ already spends at least one, saving at most one. For each of six ordinary $x$, three routes to $hmnx$ come through $C_x$ and one through $hmn$. If the last code differs from $C_x$ the three cost at least eight together. Otherwise the route through $hmn$ must change on the last edge. It pays at least two, and at least three by odd parity if $x\in S$. In either case the saving from twelve is at most four per $x$, giving $1+6\cdot4=25$.

For $z=e$ the additional letter $l$ needs $a,e$. When $S$ is empty, the two paths to $eal$ save at most two. Each $eaxl$ for one of five further roots saves at most ten, since six routes pay two before $l$ and two pay at least one. On $eail$ the two routes through $eal$ spend at least two together, and the three through $eai$ at least five. At least one group changes again, so a saving bound of seven suffices.

Suppose $S$ is nonempty. The code $F(eal)$ cannot equal $a$. If $a\in S$ this follows on date three. Otherwise extend by any $x\in S$ to get the forbidden equality with $F(eaxi)$. Thus the two paths to $eal$ each pay at least two. At $eaxl$ the six paths ending in $l$ can save only when the final code equals $F(ax)$. This requires both $a,x\notin S$, or else $F(eaxi)$ already uses that code. In this case the two paths through $eal$ must change, thus pay four each by parity. The saving is at most four. If the final code differs, odd parity gives no saving, while at even parity the six paths pay four each, enough alone.

If $a\in S$, the three paths to $eail$ through $C_a$ must change by propagation to the code of $eal$, paying at least eight together. The two other paths pay at least four, saving at most three in total. Otherwise all five paths have already paid at least two each by date three. At odd parity none saves anything. At even parity at least two pay four, saving at most one. This proves the claimed formula.

## Nine cells force at most three free contexts

Suppose $s\ge2$. The following properties are local to a single branch.

1. No ordinary pair can return zero. For a pair of roots the code is a common neighbour of its two units, hence either zero or their XOR. For a root with its simple child the code differs in one place from that root. If either pair returned zero, an $x\in S$ outside the pair would produce its unit by one further step, colliding with $C_x$. If the pair contains a root $x\in S$, insert $zp$ at that root and complete the pair to produce zero. Doing the pair first, then $zp$, produces $q\ne0$ at the same mask.
2. Ordinary root sets are XORs, since a set of size three or four now has at least three immediate predecessors with unique common neighbour. Each of the two remaining simple children must add a fresh axis outside the six roots. Any other choice would hit a pair already occupied.
3. For such a parent and child $x,y$, adding a further ordinary root $t$ gives the XOR or returns $x$, by common adjacency with $xy,xt$. Returning $x$ would collide with $C_x$ if $x\in S$. Otherwise take $u\in S$ outside $x,t$. Following the return by $u$ then collides with $F(zpxu)=F(xu)$. Thus the XOR holds, and extending by one more ordinary root again uses three common neighbours to force the XOR. In particular the two simple children require different axes, by adding each to the pair of their parents.
4. Adding $g$ to $df$ or $j$ to $bf$ uses a fresh axis too. An ordinary third axis would hit an ordinary triple. A return to one parent gives the same contradiction as the preceding return to $x$.
5. Consider $dfg$ extended by a further ordinary $t$. There are two possibilities by adjacency with $dfg,dft$. Use the four-term XOR or return to $df$. **Returning excludes $d,f,t$ from $S$.** The first two exclusions follow by comparing with $F(zpdf)$. For the last, suppose $t\in S$. Continuing $ztp$ by $dfg$ would give $F(dfg+t)$, since $F(ztp)=F(t)$. But continuing $dfg+t$ by $zp$ gives $F(dfzp)$. Equality at that common six-letter mask forces a four-letter collision. The [path list](../artifacts/campaign56/interior.json) checks both orders in the physical graph, with $t$ the other joint parent, either other simple parent or the special letter $a$. The same argument applies to $bfj$.

The four fresh axes cannot be distinct at width nine. If a joint letter shares with a simple child, take that child's parent as $t$. Only the return in step 5 can avoid collision with the XOR in step 3. If both joint letters share, then at least one of $dfgb,bfjd$ returns. Thus at least three of the six roots are excluded. None of those three is $a$. Hence at width nine, $s\le3$ and equality requires $a\in S$.

Now the savings estimate gives at least 6,033 on $h$, 6,037 on $e$ and 6,079 on $k$. The double omission is impossible below ten by the [two-step obstruction](campaign56_idleclocks.md#the-two-step-omission-costs-at-least-ten-cells-on-one-branch). The first-omission table excludes cheaper choices elsewhere. The conditional charge is at least one on $e$, two for any other first omission, and at least one without a first omission. This proves the persistent row.

## The two common-mask widths

The seeds begin with different codes. At competitive prices they both have a first omission among $e,h,k$. Indeed no idle first move costs at least 6,165 and any other first omission costs at least 6,148, against a minimum of 5,868 on the other side. Even counting just one conditional change among both seeds this is sufficient. No controller can pay zero on both conditional routes by comparing $acei$ with $acel$.

The first omissions must match. If $z$ is omitted on the first seed, the shared $acz$ has the code of $ac$. On the other side if $z$ changes initially, both $c,z$ are ordinary, so adding $z$ to $c$ changes the code. This is impossible. Normalize the starts to 0 and 3, with $ac$ at 1. This is possible since the two different codes have that common neighbour. For each of the five other ordinary roots $x$, comparing $acx$ gives the same axis on both sides, since the non-special increment is the change from the common $ac$. To check the last point when a root pair returns zero, observe that $acx$ could not equal the first start 0. From the second it would require the first response to $x$ to be 1, equal to the first response to $c$. The other start 3 is excluded symmetrically. Thus two special axes and five ordinary ones have been used.

### One branch omits $hm$ completely

Suppose the first side omits $hm$. The other cannot also omit both at width eleven or less. In second-side lettering, its special root $c$ belongs to $S$ since on both sides $achm$ must have the code of $ac$. The first branch needs four fresh distinct axes, for $i,o,g,j$. **None can be the second special bit 2.**

Indeed let $v$ be the first-side parent set $e,k,df,bf$, respectively, with child $y$. If the axis were 2, the shared physical mask $acvy$ would have code $3\oplus F(v)$ by the first-side XOR law. Here $F(v)$ is the XOR of those ordinary root units. This would be the second-side code after just $v$, since the ordinary pairs used here cannot return zero. For such a return, continuing with $c$ would collide with $C_c$. Continue both equal codes by $hm$. The shared mask keeps its code by the double omission on the first side, and the second-side mask with $v,h,m$ is on exactly the same reporting date as $acvy$. This contradicts distinctness. For $i$ the first-side parent set is $e$, and on the second side $c$ is already present before that physical child becomes legal. The panel checks the shared continuations through length six.

It follows that width ten is impossible for this omission. At eleven all four remaining axes are now assigned. If $s\ge2$ on the second side, its increments for $o,g,j$ agree with the first side by comparing the shared masks after adding $c$. The returns of step 5 at $t=c$ are impossible since $c\in S$. The second-side increment for $l$ cannot be the opposite special bit 1, as then $acel$ would have the code of the first-side $ehm$. It cannot coincide with the increment for $i$, by comparing $acel,acei$. Its own simple letter $o$ already uses a different axis by step 3. Thus it coincides with $g$ or $j$. Step 5 forces a return at $t=e$, excluding $e$ and the two corresponding parents. Hence $s\le3$ with $e\notin S$ in this case. The largest saving on this second side is $63+4+25=92$, also valid for $s<2$. The total is at least $5868+6037=11905$. Both conditional routes pay two.

### Remaining possibilities

* A double omission of $ei$ on one side costs at least 11,959 over both sides by the [conditional route bound](campaign56_idleclocks.md#lower-bound-when-one-two-letter-route-is-free). A double omission of $ko$ costs at least 5,939 on that side. The other side cannot also omit the same pair and must pay at least $6150-126-8=6016$. This gives 11,955 at first. In fact the $ko$ double omission is **impossible at width ten** by the same four-axis argument as for $hm$, now using $m$ instead of $o$. At eleven this first estimate already suffices with four conditional changes.
* If neither branch has a double omission, the unrestricted savings bound gives at least 5,970 on $h$, 5,974 on $e$, 6,016 on $k$ per branch. At eleven this proves the minimum. The only two-change alternative, $e$ on each side, gives $11948+2\lambda$, which lies above the stated envelope even at $\lambda=18$.
* At width ten both sides cannot have $s\ge4$. Each would then need four distinct fresh axes, since any collision forces a return excluding at least three ordinary roots. The three common spare axes do not suffice. A simple letter common to both sides cannot use the opposite special bit by comparing the shared masks. A joint letter using it would force the return of step 5 after adding the other side's special root, impossible with $s\ge4$. For $z=h,k$ there are also different children $i,l$ of $e$. If $i$ uses the opposite special bit, $acei$ has the code of the second-side $e$. If $e\in S$ on the latter side this collides with its $zpe$. Otherwise extend by any nonspecial $x\in S$ there. Then $aceix$ collides with its $zpex$, by the four-letter XOR for the simple child. The $l$ case is symmetric. Thus one side has $s\le3$, giving at least 6,033 for $h$ or 6,031 for $e$ even allowing all three-element subsets. Combining with the other unrestricted bound suffices.

The witnesses attain all three prices, with both asymmetric assignments using only a single code per physical mask. The distinction between a label and a history from [metasearch](campaign56_returns.md) matters twice. Reusing an axis at two separate receivers looks harmless until a common continuation is enforced. Conversely equality of prices on a single branch does not authorize applying the same omission to both. The $ac$ comparisons provide explicit tests of both mistakes.
