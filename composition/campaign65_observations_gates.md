# Four public bits and a shared protected partner

[Prediction](campaign65_observations_forecast.md) · [Digits](sixtyfive/observations_digits.py) · [ANFs](../artifacts/campaign65/observations_digits.json) · [Sites](sixtyfive/observations_lifts.py) · [Witnesses](../artifacts/campaign65/observations_lifts.json)

## Only the lowest four bits of the public value are needed

Keep all eight [tails](campaign64_observations_dates.md), ten outputs including the true selector, and each of the three admissible pairs. For a nine-bit word $m$ the public value is $z=\sum w_i2^im_i\bmod1024$. The late adviser receives the tail and may query digits of $z$. The decoder sees the message and the two physical readings $2z+ab,2z+cb$ modulo 2048 for selector $b$ and installed pair $(a,c)$.

**Seven messages and four queried digits are simultaneously optimal.** One shared adviser works on all three pairs. Here are the messages at residues 0 through 15 in tail order.

```
4000000110000052
4121212112121212
4222262222322222
4533343333433354
4444444444444444
4555555555555554
4352151551512534
4666646666466664
```

All three message bits have Boolean degree at most four separately per tail. The archive gives each coefficient by monomial mask. Each of the seven decoders for each pair also has degree at most four. To reconstruct them, group all actual inputs by the table above. Evaluate every monomial of degree at most four on the two eleven-bit readings. Solve on its column span for ten right sides packed into $2m+b$. The archive gives the actual monomial masks and ten-bit coefficients and the independent replay tests every word, selector and tail. The twelve compulsory positions with seven distinct answers are all retained. No claim is made for computing $z$ or for substituting the message law into a single circuit of total degree four.

Seven is forced already at $z=793$. If no public query is allowed the full collision graph on tails is complete, hence eight early messages are necessary. For each public leaf collect all pairs of tails giving **different** $m$ somewhere at a common $z$ in the leaf. The union over these $z$ must miss a pair to permit seven messages. Testing all coordinate sets of size at most four leaves only mask 15. Even a common adaptive choice of the next digit by the previous public replies cannot reach depth three. In the small recursion return success on a leaf missing any pair, otherwise try each fresh digit and require success on both branches. This lower bound does not give the adviser tail-dependent queries. The four-bit witness applies to either query convention. The separately priced unrestricted integral ladder of LXIII is retained in the archive.

The difficult residue is 3. Tails two and six have disjoint domains there and must share one installation despite giving different translations. Simply adding all of tail six to a local chart can obstruct extension to the other residues. After the earlier packet allocation without six, move the old classes 5 and 10 out of chart two. The added common class then fits. The distinction between a compatible pair at one request and a simultaneous polynomial is exactly the constraint that reappears when fixing the protected partners below.

## Every shared degree, both ends pinned

Use the [same $k\ge3$ adjacent centres](campaign64_observations_lifts.md), each requiring $2n-3$ edges. All failures disjoint, $2k$ extra positive pairs, one private protected top per centre. Allow private leaves and shared leaves of degree **exactly $s$**, $2\le s\le k$. The first feasible size remains $9k$. At $n=9k+t$ the least number of shared leaves is
$$
 h_s=\max\left(0,\left\lceil\frac{5k^2+3k-8kt-t^2+t}{2(s-1)}\right\rceil\right).
$$
Allowing every lesser degree as well does not improve the answer. The designated partner of each protected site can be prescribed arbitrarily among the unprotected sites, **with repetitions**. At four centres the prices at 36 through 39 sites are

| shared degree | 36 | 37 | 38 | 39 |
|---|---:|---:|---:|---:|
| 2 | 46 | 30 | 13 | 0 |
| 3 | 23 | 15 | 7 | 0 |
| 4 | 16 | 10 | 5 | 0 |

In the LXIV lower bound replace the total sharing credit by the sum of the degrees less one over shared leaves. Its maximum at given centre degrees is still bounded by the sum of the available leaf incidences minus the largest individual count of such incidences. Thus the bound excluding $n\le3k$ is unchanged (a centre needs at least $d-k+1$ leaves, and each other centre has a private leaf outside this list). The triangle and zero-set argument forcing $n\ge9k$ involves no sharing assumption. Each shared leaf saves at most $s-1$ in the final count, proving the new formula. The old shortcut of charging only the degree of the smallest centre would be invalid for proper subsets.

For attainment relabel all partners into the first $k$ of the $5k+t$ ordinary lows. Keep the highs $A_i,B_i,C_i$, cross-centre zeros and directed four-cycles of LXIV. Their direction matters. Pairing like positions in both orders would bill the same top twice. Pin the edge $A_i x_i$ at the named partner $x_i$, with top $x_i p_i$ at its protected site $p_i$. No two such edges or tops coincide, even at a common $x_i$.

On each of the next $4k$ ordinary lows use consecutive groups of $s$ in the list $B_1,\ldots,B_k,C_1,\ldots,C_k$ until the required count is reached. Every group uses distinct centres and the same low. There is room since
$$
 4k\lfloor 2k/s\rfloor(s-1)\ge 4k(2k-s+1)(s-1)/s\ge (5k^2+3k)/2.
$$
For the last inequality the middle expression is concave in $s$ and both endpoints suffice. Keep all other edges private and use the old construction on the extra $t$ lows. Every low still requires between $k$ and $3k$ unassigned tops, even under full concentration of the pins. The same Hall inequality on all ordinary low pairs therefore realizes the count. At a pinned top the leaf now has weight 20 at its low and 7 at its protected site. A shared leaf has at most one weight 6 on each attached triangle. All margin and simultaneous-zero checks of LXIV persist. The tests reconstruct all sites and links, inspect every pair including those incident to protected sites, and replay both distinct and identical partners at the tightest two-centre sharing price.
