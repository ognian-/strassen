# A different representative advances the first attainable date

[Preselected bands](fiftyseven/contact.md) · [Earlier lift](campaign56_radiallag.md#crossing-the-two-thresholds-at-fourteen) · [Population panel](fiftyseven/supply.py) · [Proofs and labelled records](../artifacts/campaign57/supply.json) · [Integer verifier](fiftyseven/_records.py) · [Independent tests](../test_composition57_contact.py)

The order-21 defect requires exactly **665 records on each side**. There is only one minimizing diagram up to sign. It works one date earlier than the 1,029-record example on **both** old bands. It also works at that earlier date on both fresh bands and both origins with room for a loss. The previous price of the representative was real. Inferring the first possible date from it would have been wrong. My predicted factor-of-two reduction in supply was too large.

## The lattice and its physical price

On fourteen positions keep the LVI signed odd, rotation-invariant lattice with every six-site marginal fixed. Each labelled record supplies all fourteen cyclic starts once. For the 22-coordinate basis let $A$ be the rows at one necklace in each of the 113 distinct reflection pairs. The opposite necklace has the opposite sign. Each nonzero row occurs at an orbit of size fourteen. For an integer vector $u$ the necessary and sufficient charge per side is $\|Au\|_1$. Use $|(Au)_i|$ records from each of the two reflected necklaces in pair $i$, assigning them to opposite sides in the required order. Signed responses can therefore be realized by disjoint nonnegative populations. Any extra cancellation within a necklace can only cost more.

At fifteen raw bits per lag the joint readings at 2 and 8 have rank 22 with one nonunit Smith factor 21. The dual congruence kernel is cyclic. Let $v$ be the recorded generator in [LVI](../artifacts/campaign56/radiallag.json). Every generator is represented, up to sign, by $u\equiv kv\bmod 21$ for $k\in\{1,2,4,5,8,10\}$. In particular a candidate must satisfy **all** the old bin congruences. Here are all the representatives costing at most 680 per side, after choosing the signs this way.

| $k$ | Cost | Largest multiplicity | Lag 1,2 bin (4,10) at eleven bits | Narrow slope 35 | Narrow slope 38 |
|---:|---:|---:|---:|---:|---:|
|1|665|35|2|22|72|
|5|680|26|−11|5|45|

The minimum representative is
\[
(7,-9,9,-9,4,0,-9,0,-17,-10,3,10,-17,-5,26,13,5,32,-23,-24,-20,-28).
\]
Its slope-35 response is congruent to **one**. At the separate fourteen-bit failure the last basis vector has slope-38 response exactly one and needs nine records per side. The two requests can use a common inventory by choosing the desired records after disclosure. In fact the minimum diagram already has enough copies for that entire last vector. The slope-38 responses of the two rows in the table are both divisible by three. Treating the two defects as one would fail.

## Proof of the minimum

The cost here is an integer sum of multiplicities. Put $y=Au$ and $r_i=(Akv)_i\bmod 21$ in $[0,20]$. Pick the first unit row ending at each column in the triangular diagram order, obtaining a unimodular submatrix $P=A[J,:]$. The code verifies the inverse on both coordinates. Hence the equations
\[
                 y_i=A_iP^{-1}y_J\quad(i\notin J)
\]
together with $y_i\equiv r_i\bmod21$ are necessary and sufficient. Write $Cy=0$ for those equations. This is where the shared geometry enters. Centering the residues independently would spend only 438 for $k=5$, but violates the equations.

For a proposed budget $b$, start every row in the finite interval $[-b,b]$ trimmed to its residue. Split one interval at $a$ into the part through $a$ and the part starting at $a+21$. For a terminal exclusion present an integral vector $w$ with $c=wC$ and $S=2^{23}$. The check is
\[
                \sum_i\min_{z\in I_i,\ z\equiv r_i\bmod21}
                     (S|z|+c_i z)>Sb .
\]
Only the endpoints and the two grid points bracketing zero can minimize a summand. The extra charge sums to zero on every actual vector. The other type of terminal fixes all pivot rows, so there is only one reconstruction to check. The verifier checks the split endpoints, all inequalities, the congruence and cost of every surviving lift, and independent bounds on the integer products. The archive gives every branch and multiplier. In a tree, four entries denote a split, a longer list is the row of multipliers, an empty list means the zero multiplier and a null entry marks a forced solution.

For discovery we use the convex piecewise linear interpolation of absolute value on this particular residue grid. In addition to $t\ge\pm y$ the connecting segment imposes $21t\ge(2r-21)y+2r(21-r)$. A linear solver proposes fractional split positions and dual coefficients. Rounding them and checking the displayed **integer** bound certifies the step. Invalid rounding can never provide an exclusion. The six small trees at budget 680 have 125 splits altogether and exactly two surviving pivot vectors.

## Motion and true observation dates

A unit of the cyclic quotient is stronger than a nonzero response. For the optimum, one swap at position 6 and cut 7 exposes mask 191 with coefficient $-7$. Every one-step possibility is its rotation, reflection, complement or an unchanged cut. These variants have the same divisibility by seven. The two swaps at 5 and 6 followed by cut 7 expose mask 223 with coefficient $-2$. Its residue is a unit. The nonzero and unit thresholds **one and two** therefore hold for every generator lift by congruence. Their raw offset changes at the optimum are $-28672$ and $-8192$. The complementary-union readings give 7 and 2, and the signed-walk readings give $-896$ and $-256$. We recomputed all three on the actual orders.

Use $h=4r/7$, $q=v_2(h)$ and both centres of the [positive progression experiment](campaign56_physicalodd.md). At each $s=0,\ldots,6$, even ideal shortcut parity at $q+s$ omits a required orbit of the reflected pair 191, 253. Its coefficient is 14 modulo 21 for $v$ and remains nonzero after any unit multiple. This excludes every earlier date, independently of radius or available multiplicity. For $s=7$ and $8$ the following entries are minimum excess counts on the 113 pairs, using the lesser supply of the two orbits. Both centres give the same displayed prices. Each band has 256 consecutive radii with the specified multiples of seven used.

| First radius | Old lift at 7, all orbits | New lift at 7 | Joint after one loss at 7 | New lift at 8 |
|---:|---:|---:|---:|---:|
|4096|−5|9|8|18|
|5120|−10|5|4|10|
|7168|−31|4|3|24|
|8192|8|5|4|35|

The first column includes the reflection-fixed zero rows to reproduce the earlier experiment exactly. On the fresh bands the archive lists 1,518 actual records per tested centre and date for the common insured inventory, giving radius, one-based start and low-first word. Each label is rechecked by a scalar shortcut recurrence on every individual site. Each orbit is then expanded at every cyclic start. This is an existence result for the specified integer readings. It also holds with the same ordered addresses on a line.

## The cheapest bank after damage

[Loss panel](fiftyseven/supplyloss.py) · [Enumeration through 759](../artifacts/campaign57/supplyloss.json) · [All axis requests](fiftyseven/allbank.py) · [Exclusion through 815 and attaining records](../artifacts/campaign57/allbank.json)

The reader stocks the two reflected orbits before one individual record is lost. After seeing the loss the reader may choose **any** surviving generator. The same stock must also be able to answer any one of a specified list of fixed diagrams. These are alternative requests. Let $f_i$ be the coordinatewise maximum absolute demand of the fixed diagrams. For any proposed roster of generators take $m_i,M_i$ to be the minimum and maximum of $|(Au)_i|$ over it. Write $a^+=a+[a>0]$. The exact inventory needed on **each** reflected orbit is
\[
             \max(M_i,m_i^+,f_i^+).
\]
Indeed every generator ever used must fit before the loss. On either side of pair $i$ a loss must still allow the cheapest choice there, and every fixed request. Conversely on losing from that orbit choose a minimizing generator at $i$. It still fits everywhere else. A zero minimum needs no extra record. Extra stock on only the larger side cannot protect the smaller.

* The 665 representative has 94 active pairs. Insuring it costs **759** on each side, even when the late unit is also required. This is optimal under adaptive choice. At that price the integral bound leaves just eleven possible lifts up to sign. All their nonempty subfamilies were checked. Within those eleven, using two distinct lifts costs at least 811. The latter is a restricted comparison.
* All 22 named axes by themselves cost 205 before loss and 317 after loss. To serve them and a freely chosen generator costs **816** per side after loss. The first representative attains it. At a hypothetical budget of 815 the same bound leaves 57 lifts, of which nine fit beside the protected axes even before protecting the generator. Just one pair among the nine still fits. Checking all those rosters with the formula excludes 815. The physical supply leaves at least three extra per orbit on every tested band and date.

The result depends on the specified requests. A common stock capable of answering the 22 individual axes has no obligation to supply every integer linear combination as a positive population.
