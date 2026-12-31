# LX · Two high moments and four physical rings

[Index](campaign60_observations.md) · [Prospective tests](sixty/observations.md) · [LIX](campaign59_renewals.md#five-coordinate-suffixes-with-rotated-supports)

## A joint support cuts thousands of continuations, yet every rotation can miss an impossible one

[Code](sixty/observations_joint.py) · [Signed paths and rational certificates](../artifacts/campaign60/observations_joint.json)

Use the length-223 suffix of [LVI](campaign56_facetreset.md), including the fixing of every position above 208. The columns $V_j$ are the binomial moments of orders $3,9,26,89$ and the even and odd indicators. Start with the fixed residual $H$ and ask for coefficients from $\{-1,0,1\}$ with sum $\sum_{j=1}^{208} a_j V_j=H$. This experiment deletes **one** moment at a time. Both counts and all three remaining moments are exact. No six-row range changes.

After exposing the coefficient at $i$, put $m=i-1$. Project onto three coordinates $Q=(u,v,z)$, the highest retained moment, the ninth moment, and the original five-row supporting normal evaluated on the column. For a pair of offsets $a,b$ use
$$
     n=(Q_{m-a}-Q_{m-a-2})\times(Q_{m-b}-Q_{m-b-2}).
$$
The new price $n\cdot Q$ ties the two pairs of same-parity sites at once. For each parity independently start every letter at $-1$ and add units from the sorted prices, two copies per site, until its signed count is met. Descending and ascending orders give exact upper and lower bounds. This includes the case where a price is negative. The count-constrained support is identical for real bounded letters, since integer counts expose an integer endpoint in this sorting construction.

Retain the old modular and one-moment cuts at every old position before adding sixteen joint prices. The first eight tie near the outer edge. On omission 89 all eight still miss every rejection through the old range. The inward tests, especially $(20,110)$, materially change that result.

| Omitted | First fresh rejection | Last position | LIX | LX | Of these LIX rows, newly rejected at that position after propagation |
|---|---:|---:|---:|---:|---:|
| 26 | 196 | 191 | 12,683 | 12,674 | 7 |
| 89 | 202 | 198 | 16,126 | 12,557 | 2,236 |

The following obstruction survives **all real linear support cuts**, independently of the direction menu. Take the signed prefix in `strict`, from 208 down to $m+1$. The search rounded one exposed letter at a time from a bounded real continuation. For verification the archive needs only the last certificate. In the retained five rows use the normal to the four columns in the next table, take every other column with the sign of its supporting price, and solve exactly for four free letters and the radial multiplier $t$ in
$$
      \sum_{j=1}^m x_j V_j=t H_m .
$$
Here $H_m$ is the residual after that path. The checker verifies Cramer's numerators, a positive common denominator, $|x_j|\le1$ and $t>1$. Thus dividing every remaining letter by $t$ completes the five rows over the reals. Reinserting signed letters proves real feasibility at every preceding stage. Each path also passed the historical modular and count filters to their original cutoffs.

| Omitted | $m$ | Exposed | Free columns | $t$ rounded | First empty integer frontier |
|---|---:|---:|---|---:|---:|
| 26 | 168 | 40 | 56,65,149,168 | 1.51669 | 109 |
| 89 | 44 | 164 | 2,5,43,44 | 1.57299 | 33 |

There is **no integer continuation on either path**, even on just the highest remaining moment. At position $j$ branch from its residual $w$ to $w-a\binom jr$, where $a=-1,0,1$ and $r$ is that moment's order. Discard values outside $\pm\binom{j}{r+1}$, the sum of magnitudes at earlier positions. Both tiny trees die as indicated. The next comparison can return a short exact integer frontier to each surviving suffix before committing to another real price. Neither path settles existence on its entire projection. The all-six-row bracket remains 225–623.

## Two lists, disclosure and memory

[Tables](../artifacts/campaign60/observations_controller.json) · [Memory search](sixty/observations_controller.py) · [LIX physical anchor](campaign59_renewals.md#three-decisions-on-one-four-input-controller)

Keep the actual three readings 785, 809, 852 of list 189, and 916 of 190. In order write these as $a,b,c,d$, with mask weights $1,2,4,8$. Keep precision four and every four-ring cut having minimal obstruction 263. Besides the original four sites 0,1,2,8, allow one external mark or none on each of rings seven and eight. Exclude marks already forcing failure by themselves. There are 3,404 settings. These are external conditions. No list gains an extra sensor.

The decision indicates interpolation failure. Evaluate all sixteen edit combinations for every setting. The table word is the integer with the answer at bit $a+2b+4c+8d$. With the setting known and the sixteen edit combinations equiprobable, pay for the first list, and pay for the other exactly on a nonconstant residual. Entries below are in sixteenths of a list.

| Decision | Table word | Settings | 189 first | 190 first | States after 189 if the answer must wait |
|---|---:|---:|---:|---:|---:|
| $abcd$ | 32768 | 2,228 | 18 | 24 | 2 |
| $(a\lor b)cd$ | 57344 | 796 | 22 | 24 | 2 |
| $cd$ | 61440 | 60 | 24 | 24 | 2 |
| $abc\lor cd$ | 61568 | 92 | 22 | 32 | 3 |
| $c(a\lor b\lor d)$ | 61664 | 20 | 18 | 32 | 3 |
| $a\lor b\lor c\lor d$ | 65534 | 208 | 18 | 24 | 2 |

The three old words are present with the same prices. For the new word 61664, the failure at $c=1,d=0$ needs either earlier bit. The fixed Gray return is unchanged. For example terms 1,3,4,8,13 of the original correction to $abcd$ remain, to which one XORs the Boolean expansion of the new decision XOR $abcd$.

When the table is disclosed **after** 189 and the controller must still serve either value of $d$, two prefixes merge exactly when their residual pairs agree in every possible table. Thus one fixed memory requires the five states
$$ \{0\},\quad\{1,2,3\},\quad\{4\},\quad\{5,6\},\quad\{7\} . $$
A table-dependent advance label trades off against this memory. With three, four and five states respectively the fewest labels are three, two and one. For each subfamily of tables take the simultaneous partition above restricted to that subfamily. The code covers the six tables with the fewest admissible subfamilies by choosing the part containing the first uncovered table. Examples in the displayed order, numbered from zero, are $(0,3),(1,4),(2,5)$ for three states and $(0,3),(1,2,4,5)$ for four.

Now allow reacquisition of any forgotten list at unit charge. Buy one list, store a state, learn which table is needed and then stop as soon as the answer is determined. Use equal weight on the settings and on all edits. Here are the least total charges over the $54,464$ physical trials, allowing all stored partitions.

| Memory | 1 | 2 | 3 | 4 | 5 or more |
|---|---:|---:|---:|---:|---:|
| 189 first | 119648 | 81648 | 68984 | 66560 | 65184 |
| 190 first | 119648 | 82592 | 82592 | 82592 | 82592 |

For one stored block and one disclosed table, charge zero extra if constant. Otherwise try each list as next acquisition and add its branch sizes again exactly where the remaining answer still varies. Reading both lists is always sufficient. Sum the minima with their physical multiplicities, then optimize the partition by peeling its first block. The predicted reversal at low memory did not occur. Two states already make 189 strictly cheaper by 944. Five states are still needed to attain the fully informed bill even with reacquisition. The [clean numerator 135/40](campaign58_observations.md#clean-expected-depth-under-a-persistent-cap) belongs to its separate persistent-depth-eight contract.

## Precision and the timing of a hidden move

[Four-ring solver](sixty/observations_rings.py) · [Thresholds, prices and root masks](../artifacts/campaign60/observations_rings.json) · [Three-ring control](campaign59_renewals.md#a-third-physical-ring-and-the-north-request)

Add radius 8 to the five-site rings 5,6,7. Index seams by $c=(c_5,c_6,c_7,c_8)$ with each entry in $0,\ldots,4$. For each $r$ the sites have slopes $a=(-3,-1,0,1,3)$, nodes $x=1+4r^2+r(a_i+8[i<c_r])$, values $y=r^3[i=2]$, and addresses $5(r-5)+i$. The twenty fair independent request bits select a subset of nodes. Decide whether an integer polynomial has the specified values there modulo $5^p$. Each read asks for one bit. Knowing the cut is distinct from receiving that bit.

**The old north site 6 matters precisely on 315 of 625 seams**, at every positive precision. Its unshifted residue is 4, its shifted residue 2. Among nonzero sites the only possible meetings are with 12 and 17 before their shifts. Either such meeting forces failure on a pair already modulo five. Otherwise the entire residue class of 6 can use zero. As in LIX distinct residues combine by integer residue indicators. This gives
$$
     c_6\ge2,\qquad c_7\le2\ \text{or}\ c_8\le2.
$$
The three-ring count 45 was the first condition with just the first alternative, on the 125 old seams. The extra importance here comes from the same **pair** test. It gives no guarantee that a shared first action is sufficient.

**A finite precision ceiling.** All nodes are distinct and the maximum, over the complete grid, of $\sum_{x'\ne x}v_5(x-x')$ is eleven. Thus no new incompatibility can appear after $p=12$. Given a solution at twelve, interpolate its exact errors on the selected sites by ordinary Lagrange interpolation. Each error is divisible by $5^{12}$, each chosen denominator has valuation at most eleven. The resulting correction has coefficients integral at five, so subtract it and reduce the corrected polynomial to any further precision. This is a safe upper limit. The actual tests can stabilize sooner.

The checker builds the minimal infeasible masks by the residue and Newton test of LIX. As precision grows the upward-closed failure family only increases, so equal endpoints as sets of minimal masks prove constancy throughout. With $F$ the minimal masks, answer zero at $j$ deletes masks containing $j$. Answer one removes $j$ from those masks and removes supersets of any remaining smaller obligation. For each nonconstant family try each active next site and pay one plus the mean cost of the two residuals. Record every minimizing site. The recursion canonicalizes connected components of the incidence and tries one site per identical incidence column when it needs only the price. It still compares the **whole** set of components after every answer, so interleaving is allowed. All costs use units of $2^{-20}$ reads.

The first intervention conceals the whole cut until one address has been bought. In the second the two possible cuts are public and equiprobable. They differ by increasing one seam one step. The reader learns which of the two holds after one common action. A joint optimum costs no extra when the minimizing root sets meet. Otherwise minimize the sum of the two forced-action prices using one common address. In the return experiment first ask at $7,12,17,6$, then apply the same move test at the actual residuals of the **same** four answers on the two cuts. The decisions can use the answers. Two constant residuals may wait for disclosure. If only one is constant, it pays a read to share the other decision's first action.

In the archive `moves` is ordered by the four seam indices. At each seam there are 500 edges. The first three entries are the number forcing a surcharge, twice the aggregate premium and the worst such price with lower-cut index and first site. The remaining three entries give the corresponding values after four answers, now summing over the 16 transcripts, with both cut indices at the worst edge. Cut indices are lexicographic in base five. Thus the respective mean premiums divide the integer totals by $1000\cdot 2^{20}$ and $16000\cdot2^{20}$. The four fixed reads are common costs in the second comparison.

### Why higher precision can merge two different tests

[Independent local checker](sixty/observations_clusters.py) · [Thirty charts and the first merged pair](../artifacts/campaign60/observations_clusters.json)

There is a shorter structural answer for this particular strip. The only possible failures beyond pairs occur on the residue of site 2, the value $125$ at $t=101$ or $141$. Indeed the other three marked sites have distinct nonzero values modulo five. Any one of them meeting another selected site in its residue causes a pair failure. We can therefore assume that every other selected node in the class of $t$ has target zero. The nodes of that class are distinct modulo 125. No class modulo 25 has more than three zeros. These are direct checks of the physical coordinates.

**One marked site.** More generally prescribe value $5^d$ at $t$ and zero at a set of sites $Z$ in the same residue modulo five, with all the nodes distinct modulo 125. At precision $p>d$, let $s$ count the selected zeros congruent to $t$ modulo 25, and $m_j$ the counts in each other class modulo 25. A solution exists exactly when
$$
          2s+\sum_j \min(m_j,p-d+s)\le d.
$$

For sufficiency, buy every zero in the marked class and the indicated quota from each other class. Take the product of $T-z$ on bought sites. Its valuation at $t$ is exactly the left side $c$. Multiply by a constant of valuation $d-c$, choosing the unit to give the correct value at $t$. If $z$ is unbought in class $j$, the product gains a unit of valuation per bought site of its own class relative to the value at $t$, and loses one per site in the marked class. The net gain is at least $p-d$, as required.

For necessity recall that the highest divided difference on any subset of the nodes is integral for an integer polynomial. This follows by reducing modulo the product of the monic node factors and taking the leading interpolation coefficient. The divided difference is the sum of the values divided by their products of distances to the other nodes of that subset. If $2s>d$, use $t$ with all its own zeros. Every denominator has valuation $2s$. The term at $t$ alone has least valuation, which is negative. Otherwise, when the inequality fails, take all $s$ own zeros and exactly $d+1-2s$ others distributed within the displayed quotas. The denominators at $t$ and its own zeros have valuation $d+1$. Elsewhere a class represented $k$ times has denominator valuation $d+1-s+k-1\le p$. All terms except that at $t$ are integral and the latter has valuation $-1$. Either way interpolation is impossible.

In our strip $d=3$. The criterion stabilizes at six because $m_j\le3$. On all thirty distinct marked-site charts the checker also tests every subset of zeros by the earlier Newton procedure. For the whole panel at the step to precision four, 2,745 unordered pairs of previously equivalent cut words separate. The step to five **reunites 328 pairs**, all of which had just separated, and creates no fresh distinctions. The sixth changes individual decisions while preserving the entire partition of seams. No transition after six changes a decision.

For example, consider $(1,0,2,0)$ and $(2,0,2,0)$. Site 1 moves from 96 to 136. Select $1,2,3,4,11$, prescribing 125 at 101 and zero at the other four nodes. At the first cut, 96 and 246 coincide modulo 25. The other zero sites 106 and 116 are in different classes. At precision four the cost is three, realized by $2(T-96)(T-106)(T-116)$. At the second cut all four zeros occupy different classes and the cost is four. At precision five the cost is four at **both** cuts. At four exactly two extra minimal masks distinguish the second cut. The other mask is $\{1,2,4,11,19\}$. Optimal mean reads differ by $279/4096$ at four and agree at every other precision, with the same minimizing first sites 12 and 17 throughout. This gives a precise caution for the [physical list game](#two-lists-disclosure-and-memory). A sender grouping by the final high-precision answer may have discarded the information needed for a cheaper intermediate question.



The [individual-precision version](campaign60_observations_divided.md) gives a single order certifying both the price and the obstruction at arbitrary depth. For the first mask above, buying one extra digit at each of sites 1 and 11 is necessary and sufficient to reunite the answer. Upgrading the marked site itself cannot substitute for either purchase.

### The first advice is exactly stable, while the later advice changes

Means here use all 625 cut words uniformly. Values shown are rounded to six places. The endpoint comparison through twelve proves all further precisions.

| Precision | Different failure tests | Seams given | Seams hidden until one read |
|---|---:|---:|---:|
| 1 to 3 | 79 | 3.406235 | 3.424204 |
| 4 | 430 | 3.994797 | 4.012766 |
| 5 | 282 | 4.096177 | 4.114146 |
| 6 and higher | 282 | 4.099652 | 4.117621 |

In particular the total number of distinct tests can **decrease** even though each individual failure set grows. The equality of the last two counts conceals a further change in cost.

For each cut word the complete minimizing first-address set is independent of precision. The three-address menu $\{7,12,17\}$ hits every set, and each occurs alone on respectively 40, 25 and 265 cuts. These are simultaneous guarantees, requiring the precision only after the first read. Address 17 minimizes blind cost and belongs to 505 minimizing sets, the maximum of any address. The exact expected loss of using 17 is $23/1280$ reads. The three-ring optimum used two addresses and cost $3/50$ extra reads without advice.

For one prefix-free binary transmission, assign `0` to address 17 and `10` and `11` to the others. This costs $1+120/625=149/125$ bits on average. No shorter advice suffices for lossless first decisions, since at most one word can have length one and at most 505 cuts can use it. If the advice can be reused on independent trials at the same seam, under a six-bit read tariff (five address bits and the reply) the saving first beats the code at twelve trials, or 67 at a one-bit tariff with addressing already installed. This comparison charges only that early intervention.

The [1888 conflict](campaign60_observations_dates.md#the-same-three-incompatible-clients-at-two-different-dates) returns literally. At cut words $(0,1,4,0),(0,2,4,1),(0,0,0,1)$ the exact optimal first sets are
$$
          \{7,12\},\qquad \{7,17\},\qquad \{12,17\}.
$$
Every two have an answer and the three together have none. This persists across **all** precisions. The three outcomes can be substituted directly for the three late replacement types in the sixty-name installation. The hit test alone cannot determine the cost of delaying their disclosure.

### Which hidden seam change actually costs a read?

Each entry below gives the number of costly edges out of 500 followed by the mean surcharge in reads over the 500 possible moves. The first-read column is the same at every precision.

| Changed seam | First read | After four, $p\le3$ | After four, $p\ge4$ |
|---|---:|---:|---:|
| $c_5$ | 0, 0 | 0, 0 | 0, 0 |
| $c_6$ | 20, .00125 | 245, .055 | 245, .054375 |
| $c_7$ | 0, 0 | 155, .0403125 | 155, .038125 |
| $c_8$ | 60, .003037109375 | 155, .0403125 | 155, .0353125 |

The prediction that the four reads would reduce the disclosure premium fails. In particular every third-seam move allows a common first read, yet nearly a third of these moves charge extra after four. The largest premium for a single edge rises from $1/32$ to $3/16$.

Here is an exact check at precision one. Move $(4,1,2,2)$ to $(4,1,3,2)$. The first sets $\{12,17\}$ and $\{12\}$ share 12. Read $7,12,17,6$ and number the four binary replies as a word with the first bit most significant. On words 4 and 5 the two residuals are OR on $\{10,15\}$ and OR on $\{9,14,16\}$. Every first read wastes one step on at least one of the two, and a site from either set attains this bound. On words $6,7,14,15$ the first residual is constant and the other needs a read. Every other word permits a common minimizing action. The six losses of half a read average to $3/16$. Thus even an entirely stable first policy need not remain valid at the next disclosure.

## A complete high cylinder for ten switches

[Physical menus and XOR checks](sixty/observations_tail.py) · [Coefficient search](sixty/observations_tail.cpp) · [Ninth survivors](../artifacts/campaign60/observations_tail.json) · [LIX obstruction](campaign59_renewals.md#small-certificates-on-the-ten-switch-inverse)

Fix the five high weights of the previous nine-switch witness to $(3,15,11,7,3)$ in low-to-high order. At length $k$ use the actual measurement $y=\sum_{i=0}^{k-1}2^i w_i x_i\bmod 2^{k+1}$ with binary $x_i$. The observed word includes the top bit. For $k=6,\ldots,10$ prepend each of the $2k$ signed physical weights from the original recurrence. This covers $12\cdot14\cdot16\cdot18\cdot20=967,680$ ten-switch assignments in this cylinder.

We ask whether each input bit is a degree-at-most-four polynomial in the observed bits over $\mathbb F_2$. With the new low input zero, its former problem survives unchanged. Setting that input to one shifts the old output by $\lfloor w_0/2\rfloor$. Failure on either slice excludes the extension. Conversely a pair of legal answers need not have degree at most four after the new input is restored. In the two slices the low output itself is the selector since $w_0$ is odd. The difference of the two degree-four solutions must have a common choice of degree at most three on their joint domain of observed trailing bits, with values constrained separately on the respective images. The literal whole-word test implements this extra obligation without choosing separate witnesses first.

In the [earlier exact test](fiftyseven/_marktails.cpp), the low $k$ output bits already permute the $2^k$ inputs by triangularity. Regard the top bit as a Boolean function $g$ of those low bits. In each inverse coordinate remove all coefficients of degree at most four and ask whether the remainder lies in the span of the similarly truncated $g$ times squarefree monomials of degree at most three. This is equivalent to feasibility because any permitted polynomial is $a+g b$ for lower-bit polynomials of degrees at most four and three. The second verification chooses input rows whose XOR vanishes in every admissible monomial yet has nonzero input XOR. Each hexadecimal witness can be checked by direct evaluation.

| Switches | Fail on translated slice | Pass slices, fail jointly | Pass jointly |
|---:|---:|---:|---:|
| 6 | 0 | 0 | 12 |
| 7 | 0 | 11 | 157 |
| 8 | 139 | 1,974 | 399 |
| 9 | 5,700 | 1,474 | 8 |
| 10 | 160 | 0 | 0 |

Only extensions of joint successes are counted on the next line. All eight nine-switch survivors fail at **every** tenth extension just by the translated test. This includes the LIX nine-switch witness. For example, with ninth survivor $(525,279,27,1,3,15,11,7,3)$ and new weight $111$, the row certificates give input XOR $32$ on the translated nine-bit slice and $832$ on the full ten. A translated test alone would have lost substantial information at the three preceding levels. Compatibility across the two continuations is measurably a different question from the price of either in isolation.

### Exact union of the reflected obstructions

Apply both [LIX symmetries](campaign59_renewals.md#small-certificates-on-the-ten-switch-inverse) to all $N=967680$ excluded words. Negating the highest weight is free for degree purposes, since translation by 512 or a multiple is affine on eleven bits. For each word take the unique subset $A$ of positions $0,\ldots,8$ whose contribution is $-1\bmod512$. Complement those inputs, and negate the entire output as well. This negates the weights **outside** $A$ up to an affine output change, since the accompanying offset is congruent to $-1\bmod512$ and bitwise complement realizes $y\mapsto-1-y$. The map is an involution by uniqueness of $A$ and preserves the actual signed menus.

The doubled cylinder, both choices of sign at position 9, meets its reflection exactly when $A$ contains $5,6,7,8$. The four fixed terms contribute $160\bmod512$. Among the lower five positions, count by residue the number $G_j$ of signed choices with a selected input subset. Start with one empty choice at zero. At each position $i$ and each weight $w$ send every count to both $j$ and $j+2^iw\bmod512$. For every weight word exactly one subset sums to $31\bmod32$, by triangularity. The [small independent count](../test_composition60_observations_late.py) gives $G_{351}=66782$. Inclusion and exclusion therefore certify
$$
          4N-2G_{351}=\boxed{3,737,156}
$$
distinct ten-weight words lacking a degree-four inverse. This is a union of obstructions on the specified cylinders, only about 0.20 percent of the signed space. The unrestricted optimum stays four or five. A next test is to discard a short tail when the **same** low weight choices must realize several different viable translations at once. In the reverse direction, restrict a proposed advice scheme on the ring masks to multiple common-prefix replies and measure the cost of agreeing across their translated residuals.
