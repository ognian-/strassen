# Campaign LVI · Marked returns and the first missing joint section

[Closed domain](campaign55_lapdomain.md) · [Radii](campaign55_ringhistory.md) · [Prediction](fiftysix/measurement_protocol.md) · [Panel](fiftysix/interfaces.py) · [Exact data](../artifacts/campaign56/interfaces.json) · [Tests](../test_composition56_interfaces.py)

**No fixed finite collection of marked continuations separates all return matrices by repeated ranks.** The shortest useful suffix can exceed the word length. Conversely one continuation tailored to two distinct matrices always suffices. A different observation, imposing an endpoint line chosen before the words arrive, recovers the first failed integer join.

## An exact growing price

Use the [two physical cuts](campaign55_holonomy.md) with $A=\left(\begin{smallmatrix}1&1\\0&1\end{smallmatrix}\right)$ and $B=\left(\begin{smallmatrix}0&-1\\1&0\end{smallmatrix}\right)$ as row transports, denoted 2 and 4. Each letter is one positive block. Retain the marked start. For $T=A^5B$ take
$$X_k=T^k A,\qquad Y_k=A T^k.$$
The two words are rotations, so the weighted periodic traces agree at every power, as do the metric dimensions under the [LV conventions](campaign55_periodic.md). They have different marked matrices. Append the same positive word $C$ and read every $\dim\ker((XC)^m-I)$, $m\ge1$. The shortest distinguishing lengths are
$$
      1\quad(k=1),\qquad 10\quad(k=2),\qquad 10k-14\quad(k\ge3).
$$

For comparison, if arbitrary tailored continuations are allowed, take the inverse of one matrix. The other product cannot be identity and the first-lap fixed dimensions differ. This is a positive word since $B^{-1}=B^3$, $A^{-1}=BABAB^3$. A finite preassigned bank has a maximum length, so the growing price excludes it. The distinction concerns repeated fixed-space ranks. A different sensor such as the raw matrix has a different price.

### Proof of length

Work up to central sign for a lower bound. Let $s=B,t=AB$ and use syllables $s,1,2$ for $s,t,t^2$. They satisfy $s^2=t^3=1$ projectively. Reduce to alternating types. Every nonempty reduced word gives a nonidentity projective matrix. Indeed cyclic reduction by conjugation leaves a single nontrivial syllable or an alternating circular word. The latter is a product of the upper and lower positive unit shears $ts,t^2s$ up to sign. It is hyperbolic exactly when both occur, by positivity and trace. This also proves uniqueness of normal form by reducing the quotient of two forms.

A reduced word costs one per syllable 1 and three per syllable 2, **plus** one if it starts with $s$ and one if it ends in a $t$ power. This is the least positive length up to sign. Lift $1s,2s$ by $A,ABA$, with a leading or trailing $B$ as needed. For necessity multiply by $s$ or $ts$ on the right. Toggling a final $s$, appending $ts$, merging $t$ with $ts$, or cancelling $t^2$ against $ts$ increases the price by at most one.

The normal forms for $k\ge3$ are
$$
 X=(1s)^4(2s1s1s1s)^{k-1}2s,\qquad
 Y=(1s)^5(2s1s1s1s)^{k-1}1 .
$$
Let $W$ charge three per 1 and one per 2, the internal price of the inverse. The two forms cost $10k+3,10k+8$ in $W$. At least one continued matrix must cease to be hyperbolic for ranks to differ.

On the corresponding circular product with the reduced $C$, cancel adjacent inverses at both seams until neither is possible. If the original is gone, its full $W$ is paid. Otherwise write $R$ for the original part left and $D$ for what remains of $C$. The saving before endpoint charges is
$$
 W(R)-W(D^{-1}).
$$
A single original syllable saves at most three. If both parts have at least two syllables, merge any equal $t$ powers at the seams. Nothing else cancels. In a nonhyperbolic product the resulting $t$ exponents must be uniform. The original runs of 1 have length at most five, of 2 at most one. For a final run of 1, each merged boundary replaces a 2 using another 2 and decreases the saving. For a final run of 2 at most two merged 1s can contribute two apiece. Thus the saving is at most 15.

It remains to test $D$ empty or a single syllable. No relevant $R$ has more than 13 powers of $t$. To see this, eliminate the extra syllable at an end if possible. It can involve at most two original powers before either leaving a contiguous original word or yielding a cyclically reduced one. In a contiguous original subword cyclic cancellation can strip at most two pairs of $t$ powers. Three would require a length-three exponent block and its reversed complement in these words. Every such block has at most one 2. A final fusion can use two more original powers, and a uniform run at most five. Thus $2+4+2+5=13$ suffices. If the single extra syllable cannot be merged or cancelled, the circle is already reduced.

[The short enumeration](fiftysix/interfaces.py) tests all these contiguous strings with $k=3,4,5,6$. This covers larger $k$ since the middle repeats with period four in the exponents and at six already has twenty powers. A window of at most 13 can touch at most one exterior end there, and every interior phase occurs. For each string and each of the four possible remainders test absolute trace at most two. The only savings above 16 are 19, with $D=1$ and
$$
 R=1s1s2s1s1s1s2s1\quad\text{or}\quad 1s2s1s1s1s2s1s1 .
$$
Both are strictly interior in $X$. Saving 19 there forces cancellation at both ends, so $C$ begins with $s$ and ends in a $t$ power and pays both endpoint charges. This gives $10k-14$ for $X$ and at least $10k-11$ for $Y$.

In $X$ take the first displayed $R$, starting after four syllables. Write $X=PRQ$. Lift $Q^{-1}1P^{-1}$ by the positive rule. It has length $10k-14$, and $R1$ is parabolic. The other continued product is still hyperbolic. Either sign of a parabolic has a fixed vector by lap two. The panel verifies physical path products through $k=24$ at the listed sizes. For $k=1,2,3,4$ independent breadth-first search visits each suffix matrix at its shortest length. Traces $-1,0,1$ give full returns every $3,4,6$ laps respectively. At trace $\pm2$ distinguish the central matrices from their nondiagonalizable partners and keep the sign. This verifies the two initial values and checks the formula at lengths 16 and 26.

## A preselected line and a marked join

Return to LV's pressure-equal pair $22244244$, $22422444$, with row products $M=I+4E_{12}$ and $L=\left(\begin{smallmatrix}-3&2\\-2&1\end{smallmatrix}\right)$. Use the [same closed interval domain](campaign55_lapdomain.md#a-domain-independent-of-the-word), writing transports on columns. At the base vertex permit exactly the line spanned by $v=(a,1)$ tensored with the vertical complex. This is a closed trace restriction by the same trace inequality, and the zero-trace homotopy still applies. For $m$ even the residual norms squared on this vector are
$$
 \|(M^\top)^m v-v\|^2=16m^2a^2,\qquad
 \|(L^\top)^m v-v\|^2=8m^2(a+1)^2
$$
for real $a$. Divide by $1+a^2$ for a unit vector. The predicted upper-shear line $a=0$ selects the first loop and $a=-1$ selects the second. Other lines give zero fixed space on both. If the restricted fixed dimension is $q=0,1$, the total cohomology dimensions for one loop are $(q,2q+1,q+1,0)$, since the residual sends one vertex degree of freedom into two edge degrees in each of the two active vertical cohomologies. For odd laps the second matrix has no fixed vectors at all.

A phase $\chi$ per lap changes the first residual on the preselected unit line to $|\chi^m-1|$. Arbitrarily small positive errors can occur without any exact section, for instance by taking $\chi=\exp(2\pi i\sqrt2)$ and applying the pigeonhole principle to equally spaced multiples of its angle modulo a turn. In the second loop the horizontal component alone has magnitude $2m$ for any unit phase. Losing the line and observing only unmarked ranks at even laps erases this distinction. The equality of weighted periodic traces concerns finite counts. Metric dimensions are those of the corresponding closures under LV's hypotheses. A single orbit and the countable set of legal periodic points each have dimension zero.

Now realize the [first pairwise-supported false join](campaign55_ringhistory.md#a-higher-order-failure-returned-to-rdic) in a transmission problem. On both clocks fix four halvings, centre two and public radii $(3,2)$ modulo four. Require the remaining residues $(1,3,0)$, in order, at the three private dates. Use one two-dimensional summand for each **complete** row, with the same witness on every branch. The panel recomputes 17 rows from the finite theorem, and scans actual starts to obtain the least representative of each. Clip at height $H$ by keeping exactly the rows whose first start is at most $H$.

Install an anchor loop with transport $(M^\top)^2$ in every summand. For each required date add a loop whose block uses $(M^\top)^2$ for a match and $(L^\top)^2$ otherwise. These are actual two-cut path returns used as a block-diagonal test over the verified paths. The glued graph is a **construction**. The integer dynamics alone supplies neither these coefficient choices nor this Hilbert complex. The two returns fail to commute and have distinct fixed lines. At every positive number of laps on each arm the common endpoint subspace is exactly
$$
 \bigoplus_{\text{retained rows meeting all selected requests}} \mathbb C(0,1).
$$
It is the degree-zero answer after tensoring with the one-dimensional vertical degree-zero cohomology. Each row lost from the common subspace has a physical separating test, the failed date with the anchor. Removing the anchor would pass the row failing every date. A separate permutation of representatives on each arm would also invalidate the intersection.

| Requested dates after the public pair | Full dimension | First genuine start |
|---|---:|---:|
| First and second |2|7,232|
| First and third |1|32|
| Second and third |2|3,728|
| All three |0|None|

Thus clipping at **7,232** is the earliest simultaneous pairwise success. Deleting start 32 destroys the first-and-third join forever. Its full row $(3,2,1,1,0)$ is exceptional, absent from the large-start relation, and the enumeration through the LV bound 901 finds only that start. The three pair representatives cannot be exchanged for a single physical history.

For an individual history, membership in every possible common section for those three questions needs seven distinct hint values, all truth patterns except full success. A singleton query separates every unequal pair of such patterns somewhere. All alternative residue requests require 17 values. This prices a history hint before the questions, without charging the public table. Conversely the anchored noncommuting loops test the exact provenance a proposed hint must preserve. Any method that reconstructs unmarked one-arm ranks alone can accept all 17 histories even when the joint fixed space vanishes.
