# One reactive winding, 79 fixed at length 157

[Forecast](fiftyseven/power.md) · [Earlier reflection theorem](campaign56_powerfibres.md) · [New fibres](fiftyseven/reflected.py) · [Counts, digit paths and exact slips](../artifacts/campaign57/reflected.json) · [Uncovered pairs](fiftyseven/windprice.py) · [Certificates](../artifacts/campaign57/windprice.json) · [Independent checks](../test_composition57_reflected.py)

The forecast **157** is correct. The exact coefficient recurrence from LVI finds no distinct equal-power pair at 151 through 156. Length 157 has
$751615638209232215158267102288$ unordered pairs. The other lengths with collisions through 180 beyond the former census are 162, 167 and 176. The initial cutoff on the projection predicted 157. Its use as a complete criterion would also require a converse, which this test does not provide.

Use the same closed $4k+1$-departure path, chronological switches $x_i$, chord $-4k$, consecutive middle marks $2^j,2^{j+1}$ and $z=(1+i\sqrt{15})/4$. The scalar is the normalized squared magnitude on the entire lap, with the marked origin fixed. The previous proof gives at most two words in any fibre and identifies a distinct pair $x,y$ exactly by
\[
           2T^2-T+2\ \big|\ \sum_{i<k}(k-d_i)T^i,\qquad
           d_i=y_i+x_{k-1-i}-1 .
\]
This test includes the cross term in the complex power. To count the pairs, the panel uses the [two-ended integer quotient recurrence](campaign56_powerfibres.md#counting-without-enumerating-the-words) with its diagonal subtraction. Every twofold answer needs one bit. A receiver who can invert the fibre first can ask for one differing winding. A literal request also names a site in $\lceil\log_2 k\rceil$ bits unless a public rule at both ends supplies the index.

## Winding installation without seeing the power first

A winding at site $i$ reads the sign of that switch. Group the two ends of the word into mirrored pairs $i,l=k-1-i$, treating a possible centre as one group. There is a universal upper bound of $\lceil k/2\rceil$ installed sites. Buy one member of each pair and the centre. If a collision persists then $|d_i-d_l|\le1$ in every pair. Subtract the reversed divisibility test from the original one. Its polynomial now has coefficients in $\{-1,0,1\}$. Removing any initial zeros leaves a constant divisible by two, impossible unless the difference vanishes. So $d$ is symmetric. For equal opposite digits the remaining unbought bits must also agree, giving identical words.

For lower bounds consider palindromic $d$. A zero on both sides of a mirrored pair permits the two underlying choices to differ at exactly that pair, if the middle is absent or nonzero. A central zero alone forces the centre to differ. For all other palindromic groups we can choose equal inputs. Thus such an isolated distinction forces one purchase from that group. The half recurrence keeps the union of possible zero positions at each integer state. On an even lap take states with equal entries. At odd length either the central zero is forced or the other zero positions on the half supply independent lower bounds. The table counts a group only when its isolated difference occurs on a complete path.

The last step is essential. On 21 tested lengths all but one group have already been forced. At that price one would have to select exactly one end in each forced pair and nothing on the last group. For its index $j$ search for a quotient path with
\[
 |d_i-d_{k-1-i}|=2\quad\text{exactly at }i=j\text{ on the first half},
\]
and all earlier differences zero. If the centre is selected, keep it nonzero. Search from both ends simultaneously, keeping the previous two integer coefficients on each side and joining in the middle. At every other pair, distance at most one permits equality at **either** selected endpoint. This follows by assigning the four bits with sums $1+d_i,1+d_l$. Choices for different groups are independent. At $j$ both positions must differ. Each of the 21 searches succeeds. The certificates also realize two opposite choices of the paid ends as actual word pairs and recompute the exact powers independently in field coordinates. This proves the upper bound sharp on all 21 cases, including all three of the new lengths 157, 162 and 167. The matching lower bounds there are 79, 81 and 84 respectively. At 176 the palindromic certificate alone gives 67 through 88.

On the first five collision lengths a separate enumeration lifts **all** coefficient choices, counting the difference masks of actual word pairs. After removing masks that contain another, branch on a still-unmet mask, trying each of its unpurchased sites. Requiring two hits in each mask protects against a single lost purchase disclosed at readout.

| $k$ | Distinct masks | Inclusion-minimal masks | Installed | Installed with one loss |
|---:|---:|---:|---:|---:|
|5|3|3|2|Impossible|
|14|15|5|4|7|
|19|5,434|265|10|Impossible|
|24|3,639|75|12|22|
|29|479|174|5|11|

The price at 29 is much smaller than at 24. A mask of size one defeats every single-loss set if repetitions of the same question are forbidden.

## The same collision under actual slips

At 157 the saved pair differs only at switch **78**. Its two closed windings there are $-1,0$. With the usual marks the complex readings and the calibrated first log differ while the powers agree. Slip that switch's first middle phase to its partner. Even the complex readings now agree, since the two middle velocities sum to two. The purchased winding on the original drawing still succeeds. Move the two physical indices together instead and the paths now have identical windings there. The site test fails even with an exact answer.

At 162 the selected pair differs at **0 and 161**. The first phase slip now breaks the power collision. Collapsing the physical index at zero removes only the first winding distinction, leaving the other one available. In both tests the final chord is retained. The usual one-lap marked clock and the alternating two-lap shortcut clock are separate experiments. For the latter every departure meets each value once because the period is odd, so closure makes the wave zero even on the slipped physical path. The power and log comparisons use exact integer coordinates for the real and imaginary field terms after scaling by $4^k$. No small floating gap is used to infer equality.
