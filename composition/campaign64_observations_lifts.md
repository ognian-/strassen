# The protected top and the number of centres

[Prediction](campaign64_observations_forecast.md) · [Three centres](campaign63_observations_boards.md#three-mutually-adjacent-centres-and-three-protected-tops) · [Construction](sixtyfour/observations_lifts.py) · [Actual weights and assignments](../artifacts/campaign64/observations_lifts.json)

## Threshold and sharing price at every size

Take any $k\ge3$ pairwise adjacent centres with degree at least $d=2n-3$. A leaf joins just one or all $k$ centres. Use one protected vertex of the site set per centre, each incident to only one failure, the top of a prescribed private leaf. Require every vertex and edge inequality to have its own failure, none coincident, and exactly $2k$ extra failures. As before a vertex fails strictly above cap, a summed edge at equality too. Then the first feasible size is **$n=9k$**. For $n=9k+t$, $t\ge0$, the minimum number of leaves attached to every centre is
$$
 h=\max\left(0,\left\lceil\frac{5k^2+3k-8kt-t^2+t}{2(k-1)}\right\rceil\right).
$$
At four centres this gives **16, 10, 5, 0** at 36, 37, 38, 39 sites. The construction permits arbitrary distinct names for the protected sites by relabelling. The partner of each protected site is designated in the construction.

Write $d_i$ for the actual degrees. Counting vertices, edges and extras costs
$$
 2\sum_i d_i+3k(3-k)/2-(k-1)h\ \le\ \binom{n-k}2+k.
$$
Since $h\le\min_i d_i-k$, this first gives $(k+1)d+k(7-k)/2$ on the left. Equivalently $n^2-(4k+3)n+2k^2+2k+6\ge0$. This excludes $k\le n\le3k$, by checking both endpoints. In particular $n\ge10$.

Subtract half the cap at each site of a centre. Each edge witness needs a zero sum at both endpoints. Each centre already needs three strictly positive pairs. Indeed with only one positive site and fewer than three positive pairs there can be at most two zero sites, leaving at most $n-1$ zero pairs. With two positive sites and fewer than three positive pairs, no zero site is possible and $2(n-2)$ pairs fall short. There must be a positive site since the centre itself needs a failure. Thus all extras are spent. Exactly three positive pairs cannot arise with one or two positive sites either, by the same counts with at most three or one zero sites respectively. Each centre therefore has a triangle of positives. Every other site is at most the negative of its largest weight. Only maxima can furnish a zero pair, so three equal maxima are necessary.

Two triangles sharing a high site would have at least $2\lceil d/3\rceil-n>1$ common low sites producing zeros at both, hence more than one failure for their edge. All high triangles are disjoint. A cross-centre edge can use only a cross pair of highs. By uniqueness exactly one high in each triangle is an available low for the other. The $k$ protected sites are outside the triangles and cannot serve any edge. Hence $d\le3(n-4k+k-1)$, giving $n\ge9k$. The first counting inequality with all degrees minimal now gives the claimed bound on $h$.

## How to realize every minimum

In triangle $i$ name the highs $A_i,B_i,C_i$. Give its centre weights 2 on these, $-2$ at the other $A$ sites and on $5k+t$ ordinary low sites, $-4$ elsewhere, with zero cap. Use every $A_i A_j$ for its centre edge. For each unordered pair of triangles orient the four edges from $\{B_i,C_i\}$ to $\{B_j,C_j\}$ and back as a directed four-cycle. Each arrow $u\to v$ from triangle $i$ to triangle $j$ gives a private leaf at $i$ with edge witness $u A_j$ and top $uv$. This uses every remaining cross-centre zero.

Use all three highs per triangle on each of the first $5k$ ordinary lows, giving one edge each. At $h$ of these lows group all $B_i$ together into one shared leaf per low. There is room since $h\le5k$. Pin one private $A_i$ edge each at distinct ordinary lows, using the corresponding $A_i$ and its prescribed protected site as the top. On the extra $t$ lows take just the $A_i,B_i$ edges. Give the $A_i$ edge the top on the same low with $C_{i+1}$, indices cyclic. Each centre now has degree $3(k-1)+15k+2t=d$.

Every unassigned top must use its low and another ordinary low. There are $F=5k+t$ lows, each requesting between $k$ and $3k$ tops. Every other unprotected pair has been used already. Thus the original count gives at most $\binom F2$ remaining requests. For a set of $m$ lows, $m(F-(m+1)/2)$ pairs are incident. This is at least $3km$ when $m\le4k+2t-1$. Otherwise at most $k$ lows remain outside and their requests alone pay for every pair entirely outside. Hall's condition holds. This is the reverse use of a counting obstruction. The eligible destinations form a complete graph only after the cross edges have been paid by directed cycles.

Each leaf has weight 20 at the common site of its top and incident edge witnesses, 7 at the other top position, 6 on its other edge endpoints, zero elsewhere, with cap 26. Its only positive pair is the top with margin one. There the attached centre has margin at most $-2$. Its only zeros are the designated pairs. On an attached centre's positive triangle the leaf sums at most 20, so the positive centre cannot create another edge failure. Between two centres the only simultaneous zeros are the designated cross pairs and a positive triangle encounters at most $-6$ at any other centre. This checks all inequalities. The archive explicitly matches and checks three, four and five centres, including the recovered old threshold of fourteen shared leaves at 27. The theorem does not price leaves serving proper subsets of two or more centres.
