# Harmonics under two simultaneous faults and under edits

## The price of a safe second removal

[Signals and both graph colours](fiftyfour/siteprices.py) · [6,258 graphs](../artifacts/campaign54/siteprices.json) · [Faults and scheduling](fiftyfour/outage.py) · [Optimal books and installations](../artifacts/campaign54/outage.json)

Use the [LIII physical task](campaign53_information.md#harmonic-removals-with-a-missing-bit). Each of the twelve roots has a removable triple $(a,i,i+8)$ with $a$ equal to 7 or 40 and $i$ one of 33, 34 and 36. Each triple occurs twice. Keep all 105 common insertions. The three trials remove $(a,i),(a,i+8),(i,i+8)$ respectively. In all eleven different price profiles the second and third actions cost fourteen and the first costs at least thirteen. The 55 insertions in the first profile achieve thirteen on the first action **at every root**. Use $(15,19)$, which weakly dominates every alternative. This checks costs before optimizing the channel.

Commit to $a$ as before, and lose any one later date or none. One arbitrary bit of a $b$-bit suffix is erased with its position known. Prices exclude the common first action, first signal and a fixed public book. Consider three timings.

* **Public** announces the outage after coding the group $i$.
* **Early** codes the group before a hidden failure.
* **Late** lets the encoder see the failure and name a survivor. The receiver still does not know which site failed.

A query costs one. Site queries check availability for the actual root before any destructive action, including on spares. For comparison allow binary questions on the chosen surviving date. These need a party that can answer about that date. Immediate action allows neither.

| Timing | Least $b$ for an immediate action | Worst site questions at $b=1,2,3,4$ | Worst binary questions |
| --- | ---: | --- | --- |
| Public | 3 | 2,1,0,0 | 2,1,0,0 |
| Early | impossible | 5,3,1,1 | 3,2,1,1 |
| Late | 4 | 5,2,1,0 | 3,2,1,0 |

To see sharpness fix a lost bit. This partitions the transmitted symbols into at most $2^{b-1}$ cells. Any such partition works simultaneously for every erasure by giving the cells distinct even words. With a public fault take the cheaper remaining site in each possible group. With a hidden fault, **each** of six dates can be the sole survivor for the true root. Early coding keeps pairs together. Late coding can partition the six independently. A double survivor introduces no harder case since one can encode a selected survivor. An affirmative site reply may also end the search earlier. Under early coding both possible affirmative sites were already included in the cell. Even access to duplicated roots cannot improve the lower bound obtained by choosing one representative per group.

Charge $d_j$ for ending at site $j$. For any cell with $r$ possible final dates in decreasing price order, site tests attain

$$\max_{j=1}^r (d_j+\min(j,r-1)).$$

An adverse singleton can keep answering no, eliminating at most one date per question. Testing in price order is optimal by exchange. For integer prices arbitrary binary questions attain $\lceil\log_2\sum 2^{d_j}\rceil$ by the binary prefix inequality. Immediate action requires singleton cells. These formulas explain why a list of two from the previous campaign is insufficient with a hidden failure. If even $a$ may fail before commitment, the remaining two are forced on such a root. With free order and a known failure this requires all eight physical sites in aggregate and worst graph price fourteen. A commitment to an unavailable $a$ is infeasible.

### Paying for the installation

Allow $h$ hot sites and charge $p$ per hot site up front. A cold site can be activated for $c$ after selection. Use $d_j=[j\text{ is high}]+c[j\text{ is cold}]$. Add $13+b+hp$ to each entry below to get the joint bill. Minimize over $h$ and $b$ if free. Six hot sites are required to rule out cold service entirely. The archive stores every optimum for integer $c=0,\ldots,6$, with the minimizing hot set, erasure cells and, for the unrestricted site policies, actual words verified under all faults. Entries here use $b=2$, site tests and $c=2$.

| Timing | 0 hot | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Public | 4 | 4 | 3 | 3 | 3 | 2 | 2 |
| Public, three distinct words | 4 | 4 | 4 | 3 | 3 | 3 | 2 |
| Early | 5 | 5 | 4 | 4 | 4 | 3 | 3 |
| Early, three distinct words | 5 | 5 | 4 | 4 | 4 | 4 | 3 |
| Late | 5 | 4 | 4 | 4 | 3 | 3 | 3 |

The distinct control takes all 24 injections as in LIII. Their cells from different erasures overlap. At $c=1$ the minimum public bill before $hp$ needs two hot sites with pooling and three with distinct words. All nonnegative real tariffs are recoverable from the archive. For a fixed strategy the value is the maximum of hot and cold terms with slopes zero and one and integer intercepts at most six. Empty terms can be ignored. A useful binary tree on six possible names has depth at most five after suppressing unary steps. All crossings are at integers, so interpolate on each unit interval. Use a left endpoint minimizer on a rising interval and a right endpoint minimizer on a flat one by monotonicity and the unit slope bound. Above six add $c-6$ for $h<6$ since some cold date can always be forced. This is a minimax charge, with no probabilistic outage assumption.

## Paying to lose the first Walsh coefficient

[Cheap swaps and cyclic Gray words](fiftyfour/graywords.py) · [Depths 3 through 20](../artifacts/campaign54/graywords.json) · [Binary output bases](fiftyfour/updatebasis.py) · [Supported prices](../artifacts/campaign54/updatebasis.json)

Use $N=2^k$, $M=N/2$. In raw lower and top coordinates the last chronological shortcut parity has sign $s(x,t)=(-1)^t h(x)$. By [LIII](campaign53_collatz.md#why-partial-parity-coordinates-do-not-buy-a-smaller-walsh-support) the negative count in $h$ is odd. Any common permutation of both lower halves preserves this. Every lower-half character changes an even number of signs for $k\ge3$, so all $M$ coefficients carrying the top bit are 4 modulo 8. The rest vanish. The computation includes all $8!$ common permutations at depth four.

Allow **any** address bijection and ask for strictly less than $M$ support. Let $F$ count changed address bits over all $kN$ directed raw edits and $S$ over all $N$ cyclic increments. Two lexicographic optima hold at every tested depth.

| First priority | $F$ | $S$ | Depth 14 support of the given construction |
| --- | ---: | ---: | ---: |
| Single bit edits | $kN+4(k-1)$ | $2N-2$ | 8,016 |
| Increments | $(2k-1)N$ | $N$ | 8,023 |

Here the geometric lower bounds hold at **all** depths $k\ge3$. The decrease of spectral support is verified through 20.

### Proof of the edit threshold

For a set of $a$ vertices in the $d$-cube write $\partial$ for the number of crossing undirected edges. The character expansion gives $\partial\ge 2a(1-a/2^d)$ by charging each nonconstant coefficient at least one unit of degree. Thus $\partial\ge\min(a,2^d-a)$. Every nontrivial cut also has $\partial\ge d$ by splitting into two slices. Two proper nonempty slices cost at least $2(d-1)$, one such slice needs at least one additional crossing, and opposite constant slices cost $2^{d-1}$. This proves by induction that for $d\ge3$ equality requires a singleton or its complement.

For $0<a<2^{d-1}$ one has $\partial\ge a+d-1$. Split into sizes $x\ge y$ with $x+y=a$, and charge $x-y$ vertically. If $y=0$ use the cut bound on $x$. If $x<2^{d-2}$ and $y>0$ use the stronger induction on both. Otherwise use $2^{d-1}-x$ on the larger slice and $y+d-2$ on the smaller. This gives $2^{d-1}+d-2\ge a+d-1$. The first two dimensions are immediate.

Each output bit is balanced and costs at least $M$ undirected crossings. If it is not a raw coordinate up to sign, its cost is at least $M+2(k-2)$. Indeed either every axial split is balanced in both slices, so all degree-one coefficients vanish and the cost is at least $2M$, or the slice sizes are $a,M-a$ for $0<a<M/2$. Apply the stronger bound to the smaller set in each slice and add $M-2a$ vertical edges.

If two bits are noncoordinate the excess is at least $4(k-2)\ge 2(k-1)$, strictly larger for $k>3$. If none are, the spectrum is just permuted up to sign. A single exceptional bit must have form $t\oplus g(x)$ after identifying the unused input axis. Its excess is $2\partial g\ge2(k-1)$. Double to get the directed threshold. At equality for $k\ge4$ every candidate is therefore a transposition across one cube edge up to output isometry. At depth three all 40,320 relabelings give 8,064 strict drops and the same two optima.

A lower-axis transposition either does nothing to the sign or makes $N/4$ previously zero coefficients nonzero and can remove at most $N/4$. For a top transposition at $x$ put $A=\{\alpha:|\widehat h(\alpha)|=2\}$ and $z=1_A\widehat h/2$ with unnormalized transforms. Flipping $h(x)$ removes exactly

$$\frac{|A|+h(x)\widehat z(x)}2$$

coefficients, by matching the sign of the outgoing character contribution. The swap at zero works throughout the test. Swapping at either end of the lower half changes two internal steps by $+1$ and two seam steps by $-1$. Else the change is $+4$. At depth 14, swapping at 2,582 buys the best support at minimum $F$, namely 7,844 for $S=32,770$. At depth 20 one top swap fails to reduce support, so attainment cannot follow from the cut calculation alone.

### Reversing the priorities

A cyclic Gray labeling has $S=N$ and address parity alternating along the raw cycle. All flips except the low bit then cost at least two by parity. For equality start with $U_3=(0,1,3,7,5,4,6,2)$ and set

$$U_k(x,t)=U_{k-1}(x)\oplus (t\oplus [x=M-1])(M+M/2).$$

This exchanges the last pair of a doubled bijection. Every raw flip incident to the last address changes the highest output bit, directly in the base and inductively by the formula. Thus in either copy the extra XOR at the last vertex replaces one changed high bit by the new high bit on each incident edge. Other horizontal distances are unchanged and vertical distance is two. The two seams cancel the extra XOR, retaining the old wrap distance one. This proves both edit counts. The same calculation does not force spectral improvement for a general sign.

### Reaching a single character

For the specific top parity bit and an arbitrary common permutation of the lower coordinates, its changes are fixed. The remaining contributions have separate minima $N(k-1)$ and $N$, attained with raw and cyclic Gray lower bits, respectively. At depth 14 these two encodings give $(327748,38226)$ and $(524356,21846)$, compared with chronological $(869252,107034)$.

For either the chronological address or raw lower bits with top parity, also allow any invertible binary output basis. A character mask charges one on each edge difference on which it is odd. A Walsh transform of the two edge histograms gives these costs for every mask. Greedy independent rows minimize $F+\lambda S$ by basis exchange. Reprice at each successive chord slope until no point lies below that chord. This gives the supported vertices, omitting collinear interiors. Both families have seventeen at depth 14, with minimum $F$ of 858,300 and 325,324 respectively. The one-character signal survives each change of basis.

The comparison charges bit changes. A table implementation can store both permutations in $2kN$ bits, look up backwards and forwards on a raw edit, and transmit $\lceil\log_2 k\rceil$ bits to name a flip. The [chronological arithmetic bill](campaign53_collatz.md#why-partial-parity-coordinates-do-not-buy-a-smaller-walsh-support) and [priced binomial readings of individual digit words](campaign54_sender.md#the-first-visible-moment-fails-as-an-individual-encoder) are separate. A single surviving character does not imply a cheap implementation.
