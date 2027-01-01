# How far can the six return regions move?

[Movement study](campaign64_movement.md) · [Prediction](campaign64_movement_predictions.md) · [Exact comparisons](sixtyfour/movement_strip.py) · [Rational witnesses](../artifacts/campaign64/movement_strip.json) · [Checks](../test_composition64_movement.py)

## Exactly 33 words, even with other destinations

Use the [six compulsory height components](campaign63_movement_contact.md#moving-or-dropping-components), in this order.

$$
 10^{-4}\big([10107,10154], [10160,10231], [10240,10346],
             [10360,16094], [16135,16670], [16785,17958]\big).
$$

A chart must work on a neighborhood, with one public initial zero, a six-drop and horizon fifteen. At each new chart a common low offset has to defeat **every** earlier or tied competitor. Count distinct committed reference words over all charts and the two prescribed first moves. **The minimum is 33.** This remains true when the installer may add back any of the other sixteen original height components. They need no extra charge in the lower test.

The proof uses the actual height projection of a word. With $n$ letters and $s$ ones, it is
$$
      T_u(x)=(3^s x-g_u)/2^n .
$$
For each length at most fifteen take the [old library](campaign61_movement_zero.md#geometry-of-the-choice) with $s-t_u=6$. Intersect its open region with the inverse of each open destination. Remove the closed intervals on which a competing prefix is already unavoidable. Indeed among the $t_u$ companion ones at least $\max(0,t_u-(n-j))$ occur in the first $j$ positions. At a prefix threshold even that few force an earlier stop. In this relaxation all other offset constraints are donated.

At each distinct arrangement endpoint within a required closed source, including its ends, list every **word** admitting that height. When the destination intervals are open, a word selected there also works up to the next endpoint on either side. Supersets of other demands can be discarded. There are 44 incomparable sets, even granting all 22 destinations. Select sets in increasing cardinality and lexicographic order, skipping those that meet an already selected one. This produces **33 pairwise disjoint sets**, 24 singletons, six pairs and three triples. The archive records a component and exact rational height for each. These are unit point masses pricing the inverse branches. Every word can collect at most one unit across the entire union, even if it is called repeatedly at different offsets. This strengthens the uniform length bound of 17. The previous lower test retained only the witnesses of the larger source problem. A witness discarded there because of a smaller obligation in a *removed* source need no longer be redundant.

The same lower certificate method survives arbitrary endpoint motion by at most $10^{-4}$ for the six regions. Contract each required source by that amount and expand each permitted destination by it, independently. The second list of 33 disjoint demands is checked under exactly those more permissive conditions. This is a lower bound even for a controller informed of every endpoint, whenever its chart system exists. To use the result for further *deletions* from the original family, recall that [deleting even one of the six](campaign63_movement_contact.md#moving-or-dropping-components) kills every nonempty invariant subfamily.

## A sharp clearance for all twelve moving endpoints

The common controller must now work for every displacement of absolute size at most $d$ independently at each endpoint. Keep the two preassigned first moves. The sharp tolerance, with strict inequality required, is
$$
 d_*=\frac{539633}{531441}-1.0154
     =\frac{39043}{2657205000}=0.0000146932585\ldots .
$$

At $d=d_*$ include the endpoint $x_*=539633/531441$ by extending the right end of the first component. Its 13-letter candidate $01^{12}$ exits at one. The 14-letter candidate $01^{13}$ is already lost at the same seam. The strict prefix screen has **no word** at $x_*$ into even the allowed 1 to 1.8 strip. This obstruction also applies if the endpoint is known to the controller, or if arbitrarily many fifteen-letter reference states are provided.

Conversely expand every source by $1469/10^8$ and contract every destination by the same amount. Mandatory first words are $01111111011111$ and $011101111111011$. Include them before minimizing the remaining word cover by trying every word in the next uncovered set. At a leftmost uncovered point extend a selected chart to the furthest reachable right edge. Overlap the next one by a positive interval. Subdivide a chart before changing words when its simultaneous offset test fails. The result has **47 charts, 467 stored companion residues and 33 words**. Every chart is used with a continuous height variable throughout. The code checks the minimum and maximum of every intermediate limiting height, including between visits, using the two ends of the interval. These extrema lie strictly between $1/250$ and $5.45$.

The $10^{-8}$ grid gave the prediction, with a failure already at the next step. To reach the exact tolerance inspect the rational margins. All other components have coverage clearance at least $1479/10^8$ on both sides. Every image has greater clearance than $d_*$ inside the unperturbed destination. Only the two ends of chart zero need work. Take its left end to $1.0107-d_*$ and its right end to $x_*$, both open. The word there is $01^{13}$. Its limiting image is $(3/2)^{13}(x-1)/2$ with the appropriate power of two, equivalently $3^{13}(x-1)/2^{14}$. At the endpoints these values exceed $1.036+d_*$ and equal $3/2$, respectively. Both lie inside the robust fourth destination. The initial halving after subtracting one stays above $1/250$ and all subsequent heights increase by $3/2$. The [independent test](../test_composition64_movement.py) checks the absence of an intersecting competing interval up to length fourteen, the threshold of the chosen word and the open height guard. Thus one enlarged chart with companion residue 1 suffices throughout the remaining strip. The supremum is not attained.

The [odd numerator lift](campaign61_movement_zero.md#actual-integers) is unchanged. Before an $n$-letter word choose a listed companion residue $z$ at even level $k$ so that every other admissible word $v$ of length $m≤n$ satisfies
$$
 W_m((z+V(x_v-x_u))\bmod 2^m)<t_v,\qquad V=3^k.
$$
Here $x_u$ is the reference cylinder and $W_m$ counts the companion ones. The one offset is $z-Vx_u$ modulo $2^n$. The archive covers every required $V≡1\bmod8$. For each finite number of transitions, the old terminal congruence fixes the low digits and permits an arbitrarily high initial level. The actual correction $M3^{-k}/2^j$ can therefore be made smaller than every strict margin on this finite path. Both actual paired starts $X,(X+5)3^K-1$ are replayed for 32 further drops, lengths 502 and 498. The archived replay checks each shorter and each tied offer with its actual common offset. Neither the [two exits followed by failure after 16, nor the absence of a length-fourteen exit after 17](campaign62_movement_contact.md#fifteen-is-sharp-with-one-public-zero) changes. Without the public zero the old full first-stop lists of one and 86 still give best drops zero and four. No fixed infinite integer trajectory is asserted.

## What must a digit instrument report for this action?

Use the [eight actual signed tails](campaign63_observations_dates.md#two-mixed-readings-but-eight-early-calibration-messages) as the calibration of a level sensor. The controller knows its chart and needs just a **legal offset**, valid on that chart. Give it the higher part of $(V-1)/8$ and take $m$, the next nine low bits, through the old sensor. With $m=\sum_{j=1}^9 b_j2^{j-1}$ it receives
$$
              y=\sum_{j=1}^9 w_j b_j2^{j-1}\pmod{1024}.
$$
The selector-zero case gives exactly this reading. A publicly known selector contribution can be subtracted first. This tests the whole advertised chart domain of even powers. The small state of the two frozen initial entrances alone is not being substituted for that domain.

Could the instrument tell less than the full inverse, since many different offsets may work? **The exact price is still eight calibration messages before the reading, seven after.** The previous inverse supplies both upper bounds with lookup. For necessity use just chart 45, on the sixth source, word $011101111111011$ and the zero high part. All $V=1+8m$ used here are possible even powers modulo $2^{15}$ since 9 generates the $1\bmod8$ subgroup there. The lower test enumerates every possible companion residue of the required weight, keeping all 25 rival constraints throughout the chart, including those from distinct last-date offers.

At $y=118$ the distinct $m$ values in increasing order are $78,90,202,218,266,314,442$. Their complete sets of legal offsets have sizes $4,5,1,5,9,10,15$ and are **pairwise disjoint**. For the early case each of the 28 pairs of tails has a common reading with disjoint offset sets. The archive lists the two input integers at each such witness. These prices concern one declared transported sensor on a chart. They do not charge a controller that already knows $V$ or assert that all these combinations recur on one prescribed orbit. They also allow arbitrary table readout after the calibration.

The cross-test goes both ways. The digit inverse predicts the worst possible price even when the desired answer is a set. The actual Collatz action returns a reason the lower price cannot be reduced just by optimizing among equivalent legal offsets. Conversely [late Pascal contact](campaign64_movement.md#what-survives-a-late-reversal) uses two possible corners with one common transcript. Three circular arcs can be pairwise compatible with no common placement, while the disjoint offset sets and word witnesses here are obstructions already at pairs. The pricing unit is the branch covering a height, not merely the number of branches available. The broader problem allowing an arbitrary union of intervals in the original strip, without these six compulsory source regions, retains the lower bound 17.
