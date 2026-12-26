# Campaign LIV · Exact cut costs for two occupied positions

[Root model and prices](campaign54_roots.md) · [Proof and checker](fiftyfour/twopositions.py) · [Lengths through 256](../artifacts/campaign54/twopositions.json) · [Two separately priced channels](campaign54_rulers.md)

With an incoming endpoint the worst adaptive price of the complete profile is
$$
      D_n=\left\lceil\frac{n-1}{6}\right\rceil\quad(n\ge4).
$$
The worst fixed price is
$$
      F_n=\left\lfloor\frac{n-2}{3}\right\rfloor\quad(n\ge5).
$$
At four the fixed price is one too. The maximum is over legal residues. Both the fixed set and the strategy can depend on that residue. At lengths two and three the incoming information already resolves the profile. Without that information both prices are $n-1$ for $n\ge3$. At weight two each displacement is $2(n-g_i)^2$, so gap, displacement and joint questions are interchangeable at the same cut.

## Adaptive upper bound

Take cut zero. The first and second one are at $p,p+d$ in that order. The gap reading gives $n-d$. With $z=2^a\bmod 9$, $0\le a<6$,
$$
                     z=2^p(3+2^d)\bmod 9 .
$$
Thus the possible $p$ in $[0,n-d-1]$ form one progression of step six. With at most $D_n$ starts, at most $D_n-1$ further questions suffice. Some cut separates any two distinct remaining profiles, so a question eliminating at least one profile always exists. If $2d=n$ all starts give the same profile.

## Fixed upper bound

For each distance $d$, cut values are $d$ on $(p,p+d]$ and $n-d$ elsewhere. Include cut zero. The first row in the table gives the residue of $d$. The second gives that of $p-a$.

| $d\bmod6$ | 1 | 2 | 3 | 4 | 5 | 0 |
|---|---:|---:|---:|---:|---:|---:|
| $p-a\bmod6$ | 1 | 2 | 5 | 0 | 3 | 4 |

For the possible starts at $d=1$, buy all positions $p+1$ except the last. For the possible starts at $d=2$, do the same, again omitting the last. Within each family, only the last interval can miss this panel. For every $d\ge3$ the first $\min(6,d)$ positions of $(p,p+d]$ contain a position congruent to $a+2$. These positions are among the possible singleton answers. Two starts at the same $d$ are spaced by at least six. The earlier one's first such position comes before the next start's interval and cannot be the last possible singleton. This distinguishes the two whenever $2d\ne n$.

Write $n=6m+r$. The two list sizes before discarding their last positions are the counts of $p\equiv a+1\bmod6$ in $[0,n-2]$ and $p\equiv a+2\bmod6$ in $[0,n-3]$. Substitution gives at most $F_n$ purchases including zero, except at $(r,a)=(4,5)$. Here $n\ge10$. Buy
$$
      1,7,\ldots,6m-5\qquad\text{and}\qquad
      9,15,\ldots,6m+3.
$$
This takes $2m$ readings. The second list tests the **last** slot of every possible two-interval except the first. It remains to recover the reading at zero.

At this residue the endpoints $0,n-1$ cannot both be occupied, since their residue would be $3+2^{n-1}=2\bmod9$, while $2^5=5\bmod9$. Thus at least one of the purchased neighboring readings $g_1,g_{n-1}$ equals $g_0$. If they differ, the two explanations would be an occupied zero with internal distance $d=g_1$, or an occupied last slot with internal distance $n-d$ and first position $d-1$. The first explanation requires $d\equiv1\bmod6$. In that case the second would give residue $2^{d-1}(3+2^{n-d})=2\bmod9$. The correct side is determined.

## Lower bounds with a common incoming endpoint

A minority arc of length $j<n/2$ occurs either as an interior interval of that length or the complement of an interval of length $n-j$. Use the following residue choices. $L_1,L_2$ count the possible minority arcs of lengths one and two. The table follows by the same six-term progression, including the complements through cut zero.

| $r$ | $a$ | $L_1$ | $L_2$ |
|---:|---:|---:|---:|
| 0 | 0 | $m$ | $m+1$ |
| 1 | 2 | $m+1$ | $m$ |
| 2 | 5 | $m+2$ | $m$ |
| 3 | 0 | $m+1$ | $m+1$ |
| 4 | 1 | $m+2$ | $m$ |
| 5 | 0 | $m+2$ | $m+1$ |

All these arcs are disjoint, including across the two lengths. For the interior arcs the respective slot residues are $a+2$ and $\{a+3,a+4\}$. In rows 0 and 3 include respectively $\{n-1,0\}$ and $\{0,1\}$. In rows 1, 2, 4 and 5 include $\{0\}$. At least $L_1-1+L_2-1=F_n$ fixed purchases are necessary to leave at most one miss per length.

For the adaptive result the singleton family alone forces $D_n$ at remainders 1, 2, 4 and 5. At remainder 0 use $a=3$, giving $m+1$ singleton possibilities. At remainder 3 use $a=4$. Then there are $m+1$ arcs of each length. The singleton possibilities are $0,6,\ldots,6m$, while the two-slot possibilities are $\{6j+1,6j+2\}$ for $0\le j\le m$. A first cut must miss one entire family. After the corresponding answer the remaining $m+1$ alternatives require at least $m$ more questions. This completes the proof.

## Asking for the actual word, given weight alone

At an occupied position $G_i$ equals twice the clockwise distance to the other occupied position. Thus one hit completes the search. If the answers so far are zero all pairs of untested positions remain possible. The fixed and adaptive stem prices are $n-2$.

**Both channels at the same cut.** The optimum is $\lfloor n/2\rfloor$ with or without adaptation, for $n\ge3$. On the $n$ placements of two consecutive ones each query has the same answer off the two endpoints. Hence at most two of these candidates can be removed along the default branch. For the upper bound take every other cut starting at zero for $\lfloor n/2\rfloor$ cuts when $4\nmid n$. When $4\mid n$, take the even positions in the first half and the odd positions in the other half. There is at most one adjacent pair of omitted slots. Each purchased slot determines $g_i$ and $g_{i+1}$ by the marked update. This supplies at least $n-1$ gap readings, enough for the full profile. In even length the panel hits every antipodal pair except at most one, so even the constant profile is resolved.

**Two channels paid separately.** The adaptive price is $\min(n-2,\lceil n/2\rceil)$. To improve the preceding lower bound for odd $n\ge5$, follow the default branch of the consecutive-pair family. A profile-only question removes at most one candidate. A stem question removes at most two. To finish in $\lfloor n/2\rfloor$ each must be a stem question. On that same branch every pair of untested positions would remain possible.

For the upper bound spend one profile question at zero. The remaining candidates are the edges $(p,p+d)$ of a disjoint union of paths on $n$ vertices. Stem queries covering all but one edge suffice. On each component use alternate vertices, at most half the component size rounded down. For even $n$ this uses at most $n/2-1$ if any component is odd. If all are even, leave the first edge of one component uncovered and cover its remaining odd path, again saving one. For odd $n$ the ordinary cover suffices. For fixed questions the [distance problem](campaign54_rulers.md) gives a very different price.
