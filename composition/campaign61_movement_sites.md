# Hidden partners and one marked row

[Movement](campaign61_movement.md) · [Prediction log](sixtyone/movement.md) · [Two positions](sixtyone/movement_sites.py) · [Mark](sixtyone/movement_anchor.py) · [Position records](../artifacts/campaign61/movement_sites.json) · [Mark records](../artifacts/campaign61/movement_anchor.json) · [Tests](../test_composition61_movement_sites.py)

The [moving slot](campaign61_movement_singular.md#getting-the-second-degree-by-moving-a-slot) gives the union of possible pairs with at most three physical positions. **Two positions suffice even if only counts survive, and one with a marked row.** The reconstructed answer is the entire omission system up to permutation. The extra row mark can be supplied by an anchor at the chosen cut. These are upper bounds for reconstruction. The minimum number of positions needed for the literal union is a different question.

Use the same full board at deficiency three after restriction to occupied sites. A designer with the intervals chooses the positions once. Keep the number of inactive jobs separately. For each of the $n$ active jobs keep its old degree $d$ and the counts $N_c$ of accepted pairs involving it for each chosen cut $c$. These counts are read by omitting the new job together with the old pair. Anonymize the **whole** rows. The order of the cuts and the number of readings are public. There is no matching of pair identities between positions. Choosing the positions without knowing the board is outside this protocol.

## Two positions without an anchor

Write $w$ for the parallel multiplicity of the job and $R_c=n-N_c$. If the jobs touching a cut span rank three, one such cut gives $R_c=w$ directly. If they span rank two, let $L$ be their entire rank-two flat and $M$ its total weight. For a job outside $L$ again $R_c=w$. For one inside, $R_c=M$. Indeed the valid independent pairs suppressed at this cut are exactly those contained in $L$.

Use two cuts spanning distinct rank-two flats whenever the first option is unavailable and such a pair exists. The upper estimate
$$
 u=\min(R_1,R_2)
$$
is exact apart from at most one simple point, the intersection. Its true weight $h$ is strictly less than its estimate. Within each bin $(d,u)$ all correct jobs occur in multiples of $u$. The one overestimated weight can therefore be read as the remainder of the bin size modulo $u$. Replace exactly that many copies by weight $h$. This recovers the [two degrees](campaign61_movement_singular.md#two-numbers-per-job-globally).

It remains to justify the fallback when all rank-two cuts span the same flat or none exist. Choose an active point outside that flat or any active point in the second case. Every cut touching it sees only its parallel class among active points. This class belongs to a separate summand of the omission matroid.

To see the last statement, first fix all compulsory jobs to their positions in any maximum matching. This retains every possible basis. Overlay a second maximum matching. Components are alternating cycles and even paths. A path changing which active jobs are matched cannot pass through a compulsory job, since one could switch only up to that job and thereby omit it. Thus the paths needed to change the matched job set leave all compulsory placements fixed. The remaining jobs split over connected components of their support graph, each with its own maximum matching and independent choices. In particular any class sharing no cut with another active point lies in its own summand, as parallel jobs cannot belong to separate summands.

For this rank-one class of weight $q$ choose any cut touching it. It reports $N_c=0$ on exactly those $q$ jobs. For all others $R_c=q+w$, because any two independent points off that summand can be extended by its point. Thus one position again suffices. The two one-position cases can be distinguished by the presence of a zero count.

## No long line requires no further reading

There is a useful exact result under the promise that the simplification is uniform. In this case **ordinary degrees alone** determine all weights at every size. Let $P$ denote the number of independent pairs. Then
$$
 d=P-w(n-w),\qquad 2P=\sum_{\text{jobs}}(n-w).
$$
Different weights give strictly reversed degrees since any two leave positive weight outside their union.

Suppose two explanations have $P'>P$. By the sum identity there is a degree with $w'<w$. Then $w'(n-w')>w(n-w)$, hence $w+w'>n$. The unique mass $w>n/2$ accounts for the entire least-degree group in its explanation. The other explanation splits this group into equal weights $w'$, so $w'≤w/2$. In that explanation the given degree is at least $(w-w')(n-w)$ by pairing another point of that group with an outside one. But $w-w'≥w'>n-w$, while the original degree was at most $\binom{n-w}2$. This is impossible.

Thus $P$ is unique. At the same $P$ only complementary weights could differ, requiring one weight greater than half and therefore more than half the observations in a single bin. Only one bin could change and this would change the sum identity. This proves uniqueness. This uniform promise is essential to the argument. Ordinary degrees with unknown long lines remain under study.

## One position with an anchor

**Any long line can be exposed by a physical cut.** Choose three of its distinct simple points and omit representatives. As in the [interval Hall test](campaign60_movement_search.md#the-third-omission-changes-the-problem), there is an overloaded interval of sites $I$ after the omission. All three representatives extend outside $I$, and every active job extending outside lies on their line. Two of the three extend to the same side. Choose one exterior position from each on that side. These jobs belong to a common circuit and hence to the same support component after fixing the compulsory jobs. Consequently every site between the positions has active support. If two incident active jobs at a position are independent, choose a neighboring cut on the exterior side there. Otherwise consecutive sites must change parallel class somewhere between the two positions, and that cut sees two independent jobs. In both cases the incident active jobs all extend outside $I$. They span precisely the desired line. At a shared exterior position the incident independent pair already suffices.

The protocol uses no position on a uniform simplification. Otherwise choose a position exposing a long line and mark the row of one active job touching the cut. This supplies $M=R_c$ there. The receiver can also be given the index of the marked row within the list sorted by its readings, at most $\lceil\log_2 n\rceil$ bits plus the presence flag. One can instead supply just the marked value.

Recover the members of this line among rows with $R_c=M$. Each outsider in this bin belongs to a class of weight $M$, so reducing multiplicities at each degree modulo $M$ recovers all inside counts unless they share one degree. If they do, take the largest degree in the bin. To justify this tie rule let $T=n-M$, and $Q$ be the sum of pair products on the outside points. An outside candidate of weight $M$ has degree at most $Q+P_L$ where $P_L$ sums the pair products on the line. In this case $T≥M$. An exclusive point on the line of weight $w$ has degree $Q+(M-w)T$. This strictly exceeds that bound since
$$
 P_L≤w(M-w)+\binom{M-w}{2}<M(M-w).
$$
An exclusive point exists because a second long line can meet this one at only one point.

Once the outside is known, $2Q=T^2-\sum_{\text{outside jobs}}R_c$. An inside job has degree
$$
 d=Q+(M-w)T-E,
$$
where $E$ vanishes except at a possible intersection with a second long line. There it is the pair sum on the rest of that second line, hence positive. Estimate the inside weight by
$$
 u=M-\left\lfloor (d-Q)/T\right\rfloor.
$$
This repeats the earlier situation exactly. At most one simple point is overestimated. Recover its true weight by the same multiplicity remainder. No knowledge of the other line was needed.

## Physical controls

The check enumerates all 462 multisets of six nonempty intervals on three sites and retains the full boards. It reconstructs the two-degree answer using only the posted rows, compares the actual new matchings with the implied counts and exercises every exposed long line. Of the 397 full boards, 379 admit a spanning cut. Ten use a pair of different rank-two flats in this protocol and all ten require the multiplicity correction. Eight use a separate summand, obtaining the answer from one cut despite needing two for the union. There are 185 uniform boards, 171 with one long line and 41 with two.

For an intersection of weight $h$, take two jobs restricted to each endpoint of $h+1$ sites and $h$ jobs covering the whole board. Each feasible omission takes at least one endpoint job on either side. The two long lines each have two light points and the shared heavy class, with $h=1,2,7$ tested. The anchor must be corrected even when $h=1$. At an outer boundary cut, the shared class's degree is four and the estimate is $h+1$. The residue of its multiplicity gives $h$ exactly.

This transfer uses the same idea as the [oriented starts](campaign61_movement_transfer.md). A small amount of geometric context can be retained *before* aggregating counts. In reverse let a reservation reveal a single marked triple in place of a whole group of endpoint labels, and require the mark to be selected by its visible payment data alone. On interval boards hide which position generated each column of counts. The two-position inverse uses only a minimum and so already survives independently swapping these columns on every row. Permuting the rows of one column independently is the next stricter test.
