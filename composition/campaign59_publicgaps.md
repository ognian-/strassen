# Can known positive cycles account for the price of preview?

[Prediction](fiftynine/publicgaps.md) · [Line refinement](fiftynine/gaplimit.md) · [Byte game](fiftynine/publicgaps.py) · [Certificates](fiftynine/gaplimit.py) · [Literal checks](../test_composition59_publicgaps.py) · [LVIII controls](campaign58_preview.md#6-one-visible-byte-hidden-rivals-and-pending-changes)

**The six square cycles contain two distinct witnesses to the unrestricted one-byte rate. All three other rates need a different source of uncertainty.** This latter conclusion is restricted to the experiment below, where the orbit and starting point are public. Even with fresh arbitrary choices of gap on every visit, a controller beats the unrestricted lower bounds in the other three trials. The list includes every reachable strictly predicted positive orbit. Cycling by prediction alone on the line produces one sixteen-step cycle.

## The physical question

Use the [mixed grammar](campaign54_lagproof.md#contract), starting at the original state. There is no revision, no alignment cut, and no terminal pad charge. At preview $d$ the decision sees the current byte and the next $d$ bytes, if present. A record must fit inside the visible part. Offline may still use all three widths. Both parties know the total length. Compare the worst excess above offline, divided by length, as length grows along legal lengths.

Start at the displayed phase of a known periodic list of positive bytes. Before each positive, independently choose a run of 0, 1 or 3 zeros. End at a whole piece. Compare $d=0,1$, with a second trial in which the number of zeros is supplied as soon as the first byte of that piece is visible. A third trial bans online pairs beginning on a positive byte. That last intervention applies at $d=1$.

| Cycle | No preview | No preview, disclosed run | One-byte preview |
|---|---:|---:|---:|
| Line 2,3,5,7,11,13,17,19,23,19,17,13,11,7,5,3 | 457/64 | 57/8 | 215/61 |
| Square 2,3,2,13 | 27/4 | 27/4 | 47/16 |
| Square 2,7,2,19 | 29/4 | 29/4 | 3 |
| Square 3,5,3,23 | 29/4 | 29/4 | 3 |
| Square 5,7,11,7 | 29/4 | 29/4 | 7/2 |
| Square 11,13,17,13 | 51/8 | 51/8 | 18/5 |
| Square 17,19,23,19 | 55/8 | 55/8 | 18/5 |

The no-preview unrestricted floors are $201/28$ and $651/88$, respectively. Both exceed their whole column of known cycles. With one visible successor the line floor $147/40$ exceeds $215/61$. At that preview the table is unchanged under **either** intervention, including on the four extra menus per cycle in the [full ledger](../artifacts/campaign59/publicgaps.json). At zero preview exactly two of the 35 comparisons change under disclosure, both on the line and both by $1/64$. The second has just gaps 1 and 3. Thus disclosure can pay when the run starts while being useless with a single additional byte. This does not resolve the unrestricted value of positive-start pairs.

## A forced second byte is a separate state

For offline, charge four bits per positive and one extra per nonempty zero run. This gives the optimum up to a bounded initial change of predictor. For a lower bound place that extra unit on the **last** zero of its run. A zero-only record can meet at most one unit. A positive by itself costs at least four. A wider record ending in its only positive costs at least five and includes at most one charged zero. With a single positive earlier, its value is at least 512 and even a pair literal pays the six units possibly required. With two or more positives the value is at least 514 and the cost at least 19. At width four even charging one per zero plus four per positive fits this floor. For the upper bound write each piece in one record by its positive label. After the first change of label, the previous and current distinct labels determine the predicted successor. All adjacent labels in the lists differ. Thus the initial discrepancy is bounded on every orbit.

Move the extra unit to the first zero of the piece, preserving the total. Make one graph edge per emitted byte with charge $c_i$. A vertex specifies the positive phase and how many zeros have passed. Take another zero if some longer run remains possible, or the positive when the current count is allowed. At early disclosure split each run into its own path from its very first edge. These are exactly the observations of the two trials. In particular with gaps 0 and 3 alone the first byte already identifies the gap.

Write $i\to j$ for consecutive edges, $x_i$ for the byte and $a$ for the predictor state. Let $a_k$ be its successor with label $k$, including literal 0, and let $P_a(x,k)$ be the bit length for the given byte tuple. At zero preview take
\[
 V'_i(a)=\min_k\{P_a((x_i),k)+\max_{i\to j} V_j(a_k)\}-c_i .
\]
At preview one the next byte is revealed before choosing the record. Use a second array $Q$ for a byte already included in the preceding record. With that record's state change already applied,
\[
\begin{aligned}
 V'_i(a)&=\max_{i\to j}\min_k\min\left\{
 P_a((x_i),k)+V_j(a_k),\
 P_a((x_i,x_j),k)+Q_j(a_k)\right\}-c_i,\\
 Q'_i(a)&=\max_{i\to j}V_j(a)-c_i.
\end{aligned}
\]
Remove the second option where a pair would be illegal. The order of maximum and minimum is essential. The adversary sees previous choices, and for each deterministic strategy the resulting path is itself a permitted input.

Every update $T$ preserves order and commutes with adding a common constant. Start with zero terminal arrays and run for $k$ bytes. If two whole array pairs differ by a common additive constant $p$ at lag $q$, then every state has value $kp/q+O(1)$. The terminal arrays can allow one pair crossing a provisional horizon. This changes only a bounded final cost. A public length gives the same rate. For the upper bound stop preview one byte early and finish with singles if necessary. For the lower bound reserve a fixed final interval, for example twelve bytes. Complete the last already revealed piece and fill the remaining length by whole pieces. Every menu containing 0 has pieces of length one. For the menu 1,3 the remaining length is even after completion and for 3 alone it is divisible by four. Thus for every legal large length the finite adversary can enforce the same first part without contradicting the announced length. All charges on the reserved interval and the initial state change are bounded independently of length.

## Two inequalities in place of a long cycle

Six of 175 comparisons failed the original full-array repeat test by layer 1,024. To put the line rate between two games, let the adversary use only 0 and 3 while allowing every online pair for the lower bound. Let the adversary use 0,1,3 while forbidding positive-start pairs for the upper bound. These orders also cover early disclosure. In the lower game the disclosure is redundant and in the upper game it can be ignored.

The [integer arrays](../artifacts/campaign59/gaplimit.json) use prices in sixty-firsts of a bit. For the lower game they satisfy $T(H)\ge H+215$ entry by entry. For the upper game the other array satisfies $T(H)\le H+215$. Iterating proves the common slope. To find the first array, iterate $T-215$ from zero until the current pair dominates the pair 61 steps back. Take the coordinatewise maximum over the preceding 61 layers. By monotonicity its image dominates all 61 successors, including the replacement for the first layer. Reverse the comparison and take the minimum for the other array. Subtract the smallest entry to normalize. The independent test checks both inequalities directly by emitting the actual words for every label and legal width. This also removes any dependence on the large penalty used for unavailable pairs.

The rate on an arbitrary byte stream remains open in the three stated cases. The negative transfer points to a new experiment in which the observer has to learn a changing positive cycle as well as a changing run length.
