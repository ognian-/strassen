# Campaign XIX · Three early mixed Walsh gates

[Campaign](campaign19.md) · [Projected enumeration](nineteen/walsh.cpp) · [Library and replay](nineteen/walsh.py) · [Scores and circuits](../artifacts/campaign19/walsh.json)

**The minimum stays at 56 core gates.** Keep the [XII producer library](twelve/walsh.py), free signs, two independently chosen suffixes and the sixteen explicit final scale restorations. Allow up to three early mixed gates. Each starts with one raw name from each side or adds a signed raw name to one earlier mixed gate. Require both components to be nonzero. A crossing can use the two ordinary raw names, one mixed gate and a single raw correction, or a matching mixed gate directly. An early gate earns at most one credit for a crossing it supplies directly. Combining two mixed parents and arbitrary raw producers are outside this model.

The [XVI](campaign16.md), [XVII](campaign17.md) and [XVIII](campaign18.md#d-chaining-early-mixed-walsh-gates) bounds cover zero through two early gates. The ordinary solution costs 56. A separate live example costs 59. On both raw arms use the first difference from producer 241. Starting at $X_1+Y_1$, add $X_2-X_1$ and then $Y_2-Y_1$. The first and last mixed gates supply the first two plus crossings and the middle one feeds the last. The replay verifies the whole ordered transform.

## Projection to one producer

Call the shorter and longer tails $s$ and $s+\delta$, counting crossings. Let $x,y$ be the scores for the short suffix on the two producers, each equal to $s$ plus **all** live raw gates on its side. Include all dependencies used anywhere, even when assigned the other suffix. The long scores are $x+\delta,y+\delta$. With three early gates and $M$ direct credits, cost at most 55 requires
$$
 x+y+\delta\le52+M.
$$

A name is missing on a side if it is required by that suffix but is absent from the live raw calculation there, up to sign. It must occur as the opposite component of a mixed gate. On the missing side a mixed component $P$ formed from $k$ signed raw terms lets the name $v$ be supplied by at most $k+1$ terms, or $k$ for a direct match. When a single gate must handle both signs for $v$, the live raw corrections must include both $P+v$ and $P-v$ up to sign, allowing a zero correction for a match. If $P=\pm v$, the opposite sign requires a live $2v$. If $P$ itself is raw, a direct match cannot concern a missing name.

### Finite bounds

Each table row gives a lower bound for one score. The list specifies the **entire** set of omissions of that suffix on this side. A numeral denotes a supply by at most that many signed raw terms. The final column indexes the zero-based XIX score array.

| Omissions | Additional requirements | Bound | Scan |
|---|---|---:|---|
| None | | 28 | XVI |
| One | Unrestricted | 27 | 0 |
| One | Both signs from one raw parent | 30 | XVIII |
| 2 | Live double | 30 | 1 |
| 3, 3 | | 25 | 2 |
| 3, 3 | One takes both signs from one raw parent | 28 | 3 |
| 2, 3 | First has a live double | 28 | 4 |
| 2, 2, 2 | | 25 | 5 |
| 2, 2, 2 | One takes both signs from one raw parent | 28 | 6 |
| 2, 3 | | 26 | 7 |
| 3, 3 | One takes both signs from the same sum of two raw terms | 27 | 8 |

Enumerate 350,457 boundaries against 242 raw arms. Use twice the coefficient vectors, with coordinates of magnitude at most two. Balanced radix 17 distinguishes all vectors in the sums and differences tested. For a chosen omission set, include the union of all dependencies of the remaining required names. Add the dependencies of every possible signed representation of each omitted name and take the smallest population count plus tail. A two-term parent used for both signs is the **same sum** in the two corrections. Counting a name as omitted even if its computation becomes live can only weaken the bound. For two or three omissions discard fixed costs already above 27, so an empty minimum (sentinel 99) gives 28. The scan does not require the separate relaxations to agree across gates or sides.

**Useful consequence.** Suppose a side has at most three candidate mixed parents, each with a raw component on this side. A short score of 25 and long score at most 27 are impossible. The short suffix must miss three names, the long one at least one, and their common name has a unique parent, contradicting scan 6. Two scores of 26 are also impossible. Both suffixes miss at least two names. If their union has size three all have unique parents and the omissions intersect. If it has size two both names occur twice and at most one can have a duplicate parent. Use scan 3 or 6. With only two candidate parents the same argument excludes 26 followed by 27.

## Exhausting the dependencies

Write a mixed gate as its pair of components, up to the signs used in the chain. $A,C$ and $v$ at roots are raw, as are the increments $h,k$. When a match is indicated by equality of names, equality up to sign suffices. Exchanging sides is allowed throughout. A credited independent root uses raw copies of its name on both sides. Any correction from it can be replaced by an ordinary crossing at the same price, so it reduces to the earlier two-gate case.

1. **Three independent roots.** Without a credit both sides satisfy the useful consequence. Under the budget 52 a score of 25 forces the corresponding long score to be at most 27, and otherwise both scores must be 26 with $\delta=0$. Both possibilities were excluded.

2. **A pair and a separate root.** Write $(A,v),(B=A+h,v),(C,w)$. The $X$ side can miss $v,w$ with supplies 3 and 2, so $x\ge26$. The $Y$ side has three raw parents. With no credit the useful consequence excludes $y=25$ or the remaining equality at 26. If only the first gate matches, $v$ on $X$ and $A$ on $Y$ are live, so $x\ge27$ and $y\ge26$. Equality forces both $Y$ scores to be 26 with only two candidates. If only the second matches, $B=v$ is live on $Y$. Both short scores are at least 26. A short 26 on $Y$ would be followed by at most 27 with two parents. Otherwise both $X$ scores must be 26 and $w$ needs both signs from the separate root, excluded by scan 3. If both pair members match, only the separate root can cover omissions. Both scores would have to be 27 on both suffixes, requiring both signs from one raw parent.

3. **Two updates of the same side.** For either a chain or a fork write $(A,v),(B,v),(C,v)$. Only $v$ can be missing on $X$, giving $x\ge27$ even if it takes four terms. At most $3-M$ names can be missing on $Y$, each from a raw parent, since a match makes that component equal to the raw $v$. For $M=0,1,2$ the lower bounds on $Y$ are $25,26,27$ respectively. Equality is required throughout. Each uncredited name must be missing in both suffixes and has a unique parent. The two-sign bounds exclude each case. With three matches the first match also makes $v$ live on $X$.

4. **Alternating chain.** Write $(A,v),(B=A+h,v),(B,w=v+k)$. The two possible omissions on $X$ have supplies 3 and 3. On $Y$ the supplies for $A,B$ are 2 and 3. With no credit, $y\ge26$ forces both $X$ scores to be at most 26. Both suffixes must miss $w$ using the same two-term parent $B$, excluded by scan 8.

   With just the first match there is at most one omission per side. With just the middle match $B=v$, the supplies on $X$ reduce to 2 and 3 and only $A$ can be absent on $Y$. Equality at $26+27$ would force both signs for $A$ from the first gate.

   With just the last match $B=w$, the supplies on $X$ are 3 and 2, and on $Y$ they are 2 and 2. Thus $x,y\ge26$. Two scores of 26 on $Y$ would force both signs for $A$ from the first gate. If $y\ge27$, both $X$ scores are 26, so $w$ needs the matched gate and its raw double, excluded by scan 4. The only other case is $x=y=26$, $\delta=1$. The long suffix must still miss a name on $Y$ and it cannot miss $A$ again. It therefore needs $B=w$. This name is absent from the live $X$ calculation because the short suffix misses both names there. Thus $w$ still needs both signs on $X$, giving the same contradiction.

   With two matches the first and middle together eliminate all omissions on $Y$ and leave at most one on $X$. The first and last together leave only $w$ on $X$ and $B$ on $Y$. The two 27s required on each suffix force a raw double for the unique matched $w$. The middle and last together give $B=v=w$ and leave only $A$ on $Y$ and $v$ on $X$. Again $A$ would need both signs from the first gate. Three matches leave no omission.

5. **Opposite updates from one root.** Write $(A,v),(B=A+h,v),(A,w=v+k)$. On each side the supplies are 2 and 3, with $w$ on $X$ and $B$ on $Y$ each having a unique raw parent. With no credit both scores would be 26 on both suffixes. Scan 3 excludes this. Matching only the first leaves at most one omission per side. Matching only $B=v$ leaves just $A$ on $Y$, so both $X$ scores must be 26 and $w$ needs both signs. The last match alone is symmetric.

   With two matches including the root, at most one omission remains in total. With the two children matched, $B=v$ and $A=w$. Only $v$ on $X$ and $A$ on $Y$ could be missing. Both must be missing for both suffixes at scores 27. For $v$ the second gate supplies the matching sign. The first can supply that same sign with the live increment $h$. The other sign requires either the double of $v$ or both signs from the raw parent $A$, each costing at least 30 for a single omission. Three matches leave no omission.

These exhaust the forests with three mixed vertices under the one-mixed-parent rule. Coincident names only reduce the omission sets. Cases using two distinct missing names already require them to be distinct up to sign.
