# The two clocks of an earliest Collatz return

[Movement](campaign60_movement.md) · [Predictions](sixty/movement.md) · [Arithmetic and policy code](sixty/movement_collatz.py) · [Exact intervals, seeds and prices](../artifacts/campaign60/movement_collatz.json) · [Checks](../test_composition60_movement_collatz.py)

**Any prescribed finite number of six-drops can follow the known entrance if the reference parity string is fixed and one takes the earliest successful prefix of each block.** In contrast, the first available date across the entire library forces a zero-drop immediately after the first six. The difference is which references are still admissible at an earlier stop.

## The full menu at each date

Keep the [actual offset $R_0=5\cdot3^{K_0}-1$](campaign58_movement.md#how-to-lift-a-prescribed-entrance), the prescribed 22 letters, the failed length 17 and 18 controls and the 42 progressions modulo $2^{37}$. Use the [rate and library](campaign57_movement.md#a-sharper-calendar-with-a-bounded-loss-of-level) unchanged. At date $n\le17$ each offered reference $u$ gives a parity cylinder $x_u$ modulo $2^n$, an entry interval and a minimum companion count $t_u$. A negative net drop is allowed. At fixed entry and level $k$ choose the first eligible date, then the published generator order on that date. Also keep every tied winner separately.

The companion count is the shortcut weight of $(3^k x_u+R)\bmod 2^n$. After the entrance the only winning references are $0111011111101111$ and its one-letter extension. Both give a six. The longer reference loses the earliest-date test. Preserve it as a separate frozen control.

| Frozen first length | Second terminal residue classes | Tied second outcomes | Largest second drop | Largest third drop | Largest sum of second and third drops |
|---|---:|---:|---:|---:|---:|
| 16 | 1 | 1 | 0 | 4 | 4 |
| 17 | 61 | 86 | 4 | 4 | 7 |

The maxima over all ties agree with the published-order maximum for the sum. In the first row the next word must be $1$ with companion $1$. Thus it reaches **exactly the same arithmetic state** as the frozen 17, one block later. The row at 17 gives the complete third-block calendar of the true earliest policy at 16. The length-ten reference $1010111111$ can contribute four toward the seven in the control. No selected six from the [17 and 6 second references in LIX](campaign59_renewals.md#the-exact-entrance-followed-by-two-blocks) survives the earlier full menu.

Here is the finite enumeration. At the second start there are $f=1,0$ forced offset bits in the two rows. All 42 roots agree in them and in the power through 17 bits. Grow the offset one bit each date beyond $f$ and remove a cell as soon as its first reference succeeds. A terminal class at length $n$ accounts for $2^{17-n}$ of $2^{17-f}$ cells. After each such stop the next offset has all its bits free, because fixing $n$ letters refines the period to $2^{m+n-2}$ where $m=38,39$ and $m+n\ge39$. The remaining power is fixed through 17 bits and depends on the drop. The limiting entry height depends on the reference alone. This yields only 22 distinct reference/drop cases at the second stop after 17, including ties. Replay all third calendars there. The code checks the full intervals against the limiting heights, excluding any coincident endpoints. It retains examples lifted through the selected dates with the signed correction. The charge in this comparison is elapsed letters and the number of block commitments. Evaluating all references on an offered date is an additional computation. A single physical reference cannot have incompatible parity prefixes at the same time.

## Restricting the first stop to a real reference branch

Choose one reference and permit stops only at its prefixes. Among the LIX second references allowing six, **7 of 17** and **5 of 6** now survive. Every survivor admits a third six, with respectively 65 and 69 pairs of second and third reference words. For example after length 16 take $0111111110111$ then $101011111101111$ with $K_0=16897639684802714488$. The checker enumerates all shorter eligible prefixes at each allowed offset, retains the late digit classes meeting the exact drop, and replays one such two-step extension of each surviving word at each of the 42 roots. The original prescribed entrance itself remains an assumption.

### Why there is no finite bound on the number of chosen repetitions

Write the limiting entry as $h$, and set $I=[101/100,179/100]$. For a reference $u$ of length $n$ with $s$ ones, the limiting exit is
\[
                        h'=(3^s h-q_u)/2^n ,
\]
where $q_u$ is obtained starting at zero by multiplying by three at a one and adding $2^j$ at a zero in position $j$ starting at zero. Retain the offers permitting drop six. Move all $s-6$ companion ones to the **end**. This jointly minimizes the number of companion ones at every earlier prefix. If the preceding offer would stop this choice, it would stop every other companion of this count at the same limiting entry.

Intersect each open offer interval with $h'\in\mathrm{int}(I)$ and subtract the closed intervals of all earlier offered prefixes meeting their thresholds for this companion. This subtraction is conservative at endpoints. The [archive](../artifacts/campaign60/movement_collatz.json) contains 23 rational open intervals covering $I$, using words of length **at most 15**. Starting at the left endpoint, among intervals containing the current point take one extending furthest to the right, and continue at that right endpoint. The strict-overlap check finishes at $9/5$. With length at most fourteen this same test stops by $539633/531441$, short of the desired right endpoint. This does not exclude other strips or policies.

After the first 16 the limiting height is about 1.160879 and the forced low bit is zero. Start with $01111111011111$ and the late-ones companion, whose first bit is also zero. This returns inside $I$ and removes the remaining digit constraint. The frozen 17 has entry about 1.741318, already with complete freedom. From either point choose the first covering interval containing the current height. Repeat any finite number of times.

For a proof on actual integers let $P,M$ denote the [two prefix numerators](campaign59_renewals.md#the-exact-entrance-followed-by-two-blocks). At total length $j$ the true height equals $(P+M3^{-k})/2^j$. The numerator $P$ remains odd after the initial zero reference digit. The nonnegative correction has $M\le3^j-2^j$ by induction. At any length $N\ge39$ the terminal condition
\[
                     3^{K_0-\text{total drop}}\equiv -M/P\pmod{2^N}
\]
forces the entire companion string by successive divisions, as odd subsequent multipliers cannot hide the first wrong bit. Agreement through 39 bits follows from the entrance and the forced digit in the first case. Starting at any of the 42 roots, each new target bit can be fixed uniquely by adding zero or $2^{j-2}$ to the initial exponent at current precision $j$. Repeated squaring gives $v_2(3^{2^{j-2}}-1)=j$. Consequently all earlier digits remain fixed. Increase the final lift by multiples of $2^{N-2}$ until all strict tests hold with the actual correction. All chosen entries, earlier rejections and exit heights have strict margins, and every fixed prefix stays strictly inside the physical guards. The height bound and positivity therefore survive. The reference parity cylinder has positive representatives and a positive companion.

The archive gives two 217-letter examples with twelve additional six-drops each. Tests recompute **both** parity strings directly, taking the positive reference $X$ and companion $(X+5)3^{K_0}-1$ modulo $2^{217}$. The start varies with requested depth. This is a finite realizability statement, without an infinite integer orbit or a global rate conclusion.

## Widening follows the pair of shifts at every horizon

Keep [the same 228 four-letter pasts](campaign59_renewals.md#a-common-prefix-on-the-actual-odd-ray), then impose each of the five laws on the suffix alone, including the first transition. The language is the set of whole suffix words. The last column counts histories where taking the union of the two signed languages gives the wrong widened language.

| Length | Old | No adjacent odds | Wider | Signed pair | Pair plus wider | All five | Union errors |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 3 | 4 | 3 | 7 | 7 | 21 | 0 |
| 2 | 14 | 13 | 12 | 40 | 40 | 69 | 80 |
| 3 | 77 | 55 | 36 | 105 | 105 | 113 | 194 |
| 4 | 111 | 78 | 99 | 119 | 119 | 120 | 223 |
| 5 | 120 | 87 | 119 | 120 | 120 | 120 | 228 |

The retained pair predicts widening even when **every** union is wrong. To prove the all-length result, store the final residue and the exact list of strict offset intervals after the common history. There are 120 different such states. They determine every future because $x'=3x/2+d$ with $d\equiv2h'-3h\bmod4$, clipped to the next band, is the full transition. The same midpoint and backwards lifting argument as in LIX realizes every finite legal extension on adjacent odd-cylinder starts, increasing the initial radius as necessary. At length five the signed pair distinguishes all 120 states. Longer signed languages refine it. For each nonempty open interval, taking both parities of $h'$ allows the full parity class of $d$ with spacing two. The shifted open bands have width two and their translates leave only isolated missing points. Some open piece therefore continues. Iterating proves the projection assertion. The old law itself also reaches 120. The successor ban need not have this extension property.

The pasts $1321$ and $3123$ are still tied on the signed pair at length four. Only the former permits $02201$ under the positive shift. The retained physical starts differ by $4^8$ and their final values differ by $9^8$. The calculation checks all strict bands by integer squares. Slope alone remains insufficient. An exploratory expansion beyond depth five was unnecessary once saturation and the continuation proof were available.

## Charging a gate and a stopping decision

Keep all 17,986 requests, the two [installed layouts](campaign59_renewals.md#selective-directory-use-and-the-first-sensor-commitment) and the 805 type matches from the actual starts. Preserve every installed hit. Charge one per opening, including misses, and a fifth per tested bit of the last key. Minimize over decision trees testing those eight bits. At any node with a hit left, either open for the entire node or split on a nonconstant bit, paying for every arrival and both children. No-hit nodes bypass the directory. Bits are numbered from zero. The charge excludes control storage and treats the existing type as public.

| Capacity | Hits | Opens | Bit tests | Saving after the two fees |
|---|---:|---:|---:|---:|
| 1424 | 42 | 42 | 1,395 | 207 |
| 1488 | 129 | 172 | 1,397 | 444.6 |

Both start on bit 7. A further fee $c$ to classify each request and $r$ per routed match reduces either saving by $17986c+805r$. At 1488 tolerating 43 misses beats perfect screening at this sampling price. The earlier six- and seven-bit perfect screens are independently rechecked.

For the [fee calendar](campaign59_renewals.md#selective-directory-use-and-the-first-sensor-commitment), let earlier bits control the next purchases. Keep the final fee total available at decoding. The minimum worst numbers of sensors are **5,5,6** for four, five and six fees when known from the start. Six suffice even when that duration is announced only at decoding. Ask at positions $3,4,5,8,9$ and add **6 if the response at 3 was positive, otherwise 7**. The first three readings therefore pay for the steering bit without an extra horizon message. The checker replays all 1,053 fee strings. For necessity retain all 1,754 conflicting pairs of equal duration and final total but different required answers. At each position skip or pay one and keep only the pairs with two yes or two no responses on each corresponding branch. A pair whose last differing position has passed makes that branch impossible. Minimize the maximum over the two responses. The six-fee lower bound holds before any delay is imposed. The fixed-panel jump at date six survives under its original contract.

A return test is to ask how much of the reference word must be fixed in advance to retain the six-drops. In the opposite direction fix the sensor menu before the first reply but allow one chosen intervention on the physical trajectory. Test whether a 23-interval cover can be replaced by fewer intervals under that commitment while pricing the intervention itself.
