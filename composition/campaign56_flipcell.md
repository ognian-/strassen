# LVI · One unflagged flip moves a site price in both directions

[Two flagged holes](campaign55_twodrops.md) · [Physical prices](campaign54_harmonics.md#the-price-of-a-safe-second-removal) · [Program](fiftysix/flipcell.py) · [Cells](../artifacts/campaign56/flipcell.json) · [Controls](../test_composition56_flipcell.py)

Keep the twelve roots, the same committed first site, six dates in three pairs, one possible unavailable date, eleven price profiles, 6,258 graphs and 105 common insertions. The [LIV record](../artifacts/campaign54/siteprices.json) still gives simultaneous prices 13 for a low date and 14 for a high date with insertion $(15,19)$. A word now arrives with **at most one unmarked flipped bit**. Compare every price to the same deployment with two known holes.

Group encoding comes before the failure. A public decoder knows the failure, a hidden early decoder does not. A late encoder can name an individual surviving date after learning the failure, still hidden at the decoder. Permit either pooled words or require distinct words in each named alphabet. Compare direct action, arbitrary binary questions and single-site questions. Pay the original $13+b+hp$ for $b$ transmitted bits and $h$ hot sites at fee $p$ each. The residual terminal charge is $d_j=[j\text{ high}]+c[j\text{ cold}]$. Use every $b=2,\ldots,6$, $h,c=0,\ldots,6$ and a separate free-terminal control.

## The reversal

Across **4,410** weighted cells there are exactly 84 changes. Every change is one unit. All involve a late encoding. Every direct price agrees, as do all public and hidden early prices.

| Question | Bits | Pooled, flip cheaper | Pooled, flip dearer | Distinct, flip dearer |
|---|---:|---:|---:|---:|
| Binary | 2 | 21 | 0 | 0 |
| Binary | 4 | 0 | 8 | 2 |
| Site | 2 | 41 | 0 | 0 |
| Site | 4 | 0 | 9 | 3 |

**Two bits.** Both holes erase the entire alphabet. A flip can leave a list of five dates instead of six. Use words $1,2,0,1,0,3$. Every centre misses the opposite corner and all corners occur. Five is optimal by the volume bound $6\cdot3/4$. Thus at free terminals site queries fall from five to four. At $c=h=0$ the binary terminal masses $2^{d_j}$ sum to nine and every list has mass at most eight. Their maximum is at least $27/4$. So the binary price falls from four to three.

**Four bits.** At free terminals, under either distinctness convention, the late site and binary prices both rise from one to two. The volume bound alone would permit two dates per list. Here the Walsh characters give a sharp obstruction.

Write $r(y)$ for the number of dates within distance one of $y$, counting repeated words. If every $r(y)\le2$, the nonnegative integer deficits $e(y)=2-r(y)$ sum to two. The convolution by the ball has eigenvalue $5-2|J|$ on the unnormalized character $(-1)^{J\cdot y}$. For $|J|=1$ the character sum of $e$ is divisible by three. Its magnitude is at most two, hence it vanishes. The two deficit units therefore occupy opposite vertices. For $|J|=4$ the eigenvalue is $-3$, yet opposite vertices contribute a sum of $\pm2$. This contradiction forces a list of at least three. The six distinct words $0,4,3,11,7,12$ attain three. The two-hole control achieves two by the [prior enumeration](campaign55_twodrops.md#simultaneous-solution).

With $c=1,h=3$ each hot placement has total mass at least 12, attained by heating all three high dates. The mass argument requires care because $5\cdot12\le16\cdot4$. At that placement a two-unit binary bill would require every ball to have at most two dates. The character argument excludes it. Every other placement has mass at least 13, so averaging over the 16 centres forces some list above mass four. Thus site and binary prices are both at least three. The archive gives attaining three-question bills, and two for both hole controls. This example separates a pure volume lower bound from the extra obstruction due to integer characters.

## Simultaneous solution

For each received word keep the corresponding radius-one list of possible names. Keep the union of the downward closures of the lists as a bit mask. Enlarging a list can never reduce the price. A book with a smaller family therefore dominates one with a larger family. A repeated physical root cannot improve on a fixed book since the adversary can select a single representative per name. The proof of the [underlying weighted question costs](campaign55_twodrops.md#simultaneous-solution) still applies. Unknown early failure expands a group to both sites. Public failure uses the cheapest surviving member in each group and maximizes over common failures. Late messages can be forced by taking out the other member.

Translate one row to zero. Modulo permuting bit columns and names, a least row-major word matrix has sorted rows and columns. Generate sorted rows, requiring any columns tied so far to stay ordered at the next row. Retain one representative per family, preferring distinct words whenever possible. Restore **every** name permutation before comparing prices or dominance with relabelled obligations. At length six the original distance-three book leaves only singleton lists. Index all surviving books by the subset obligations they have to pay, eliminate those meeting the heaviest obligations first and recover a minimizer. Hot patterns can be reduced under permutations of dates in the late case and of unordered pairs in the others, with their charges carried along. The checker evaluates the actual returned lists on all represented root types at $c=2$.

Archive rows give timing, mode, length, distinctness, then [flip, holes] in free-terminal order followed by lexicographic $(c,h)$. Free rows and changes also carry a flip witness [hot indices, charges, words] when feasible. The sentinel 1,000 means impossible. In reverse the [refresh installation](campaign56_refreshlist.md) realizes the smaller two-bit list on four exposed groups, whereas three coordinate directions together with zero share a flip ball even though no two holes erase their differences. Pair distances alone cannot predict the cost.
