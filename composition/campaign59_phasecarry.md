# One bit now, the whole byte position before the continuation is named

[Prediction](fiftynine/phasecarry.md) · [Withdrawal of the byte width](fiftynine/flush.md) · [Physical prices](fiftynine/phasecarry.py) · [Extremal words](fiftynine/flush.py) · [Ledger](../artifacts/campaign59/phasecarry.json) · [All widths](../artifacts/campaign59/flush.json) · [Independent replay](../test_composition59_phasecarry.py)

A sender sees the bit position $r$ in the unfinished byte. A controller needs to preserve the **minimum worst excess** of an encoder with that information. The controller sees the predictor state and the cut location before encoding. The sender may or may not have this context at the earlier time of sending. The phase stays hidden from the controller after the message. In particular the controller cannot inspect a hardware flush response to obtain a free measurement.

**One bit suffices for every individual task. A single message useful on demand for the whole family needs three bits on either chart.** There are 16 physical predictors on the line and 24 on the square, each tested at two cuts. The following counts are exact numbers of messages when the sender is told the indicated information before writing.

| Chart | Both state and cut | Ordinary cut given | Crossing cut given | Neither given |
|---|---:|---:|---:|---:|
| Line | 2 | 6 | 4 | 8 |
| Square | 2 | 6 | 8 | 8 |

## An extremal pair of word lengths

Start from [the last useful edit date](campaign58_preview.md#6-one-visible-byte-hidden-rivals-and-pending-changes). In ordinary mode the head is $3,5,7,11,2$ on the line or $3,2,13,2,2$ on the square. In crossing mode the 3 has already been consumed. Follow by $k$ bytes of 255, $k\ge4$ divisible by four, then either of the chart's two [original endings](fiftyfour/_lagproof.py). Use $k$ bytes of preview and the entire mixed grammar. When the first byte of the ending becomes visible, the ending is known. Allow one replacement of the encoding of bytes already consumed since the cut. Preserve every flushed bit and the source cursor. The physical flag and strip before the cut are immutable. There is no charge for the edit in this test.

Take $b$ the shortest word reaching or passing the end of the head. Take $c$ the largest common prefix length of two optimal encodings, one per ending, up to first reaching or passing that point. All 80 tests share three properties.

1. With no change the minimax excess is one. An optimal outward walk for each ending cannot be the same up to first exit.
2. One physical triple attains $b$ and $c$ together. The provisional encoding ends exactly on the cut at the end of the head. Both optimum heads end there too. All three agree on the first $c$ bits.
3. The difference $d=b-c$ is two on the line and four on the square.

The distinct values of $b$ are as follows.

| Chart | Ordinary cut | Crossing cut |
|---|---|---|
| Line | 23, 26, 28, 29 | 19, 22, 25 |
| Square | 22, 25, 28 | 18, 21, 23, 24 |

For **any** positive flush width $w$ the least worst excess is therefore
\[
       E_{b,d}(r)=\left[(r+b)\bmod w<d\right].
\]
Indeed a provisional string of length $b$ has locked $\max(0,b-((r+b)\bmod w))$ of its own bits. This is nondecreasing in its length. If the count is at most $c$, the extremal triple realizes both optimum endings. Otherwise every provisional exit locks more than $c$. Even a change after an overshoot cannot work. The original two optimal parses must diverge within their first exits since identical exits would serve without change. A shorter first exit cannot be a strict prefix of a longer one, since parsing is unique and the exit rule is the same. Hence the bound applies even if the replacement would move the earlier record boundaries. Keeping the unchanged strategy gives one in the remaining cases.

For reproduction, compute shortest suffix costs by predictor, date and ending. At the disclosure boundary use the larger of the two residual costs after subtracting their respective whole-input optima. Recurse backwards by minimum over the ten actions and all fitting widths to obtain the no-edit value. The [first enumeration](fiftynine/phasecarry.py) also checks each cheaper integer budget by retaining all end-specific prefixes at each possible cursor and intersecting their bit prefixes. A provisional prefix with more than seven bits beyond the longest common part is impossible at width eight. Nested locked prefixes imply one pair of actual completions works for all phases passing the same provisional test.

The [second enumeration](fiftynine/flush.py) retains every optimal first exit and verifies the simultaneous extrema independently. It checks at every predictor and ending that optimal prices for five through eight remaining pad bytes equal those for one through four plus 35. For longer pads take the same first action at the two lengths. All three widths fit in both pads. Induction carries the increment forward. A first exit may consume up to three pad bytes, so these checks preserve the price comparisons and entire set of optimal first exits for all stated $k$.

## How many continuations expose the directory?

A fixed strategy has a single loss on the two endings for every phase where it is legal. Hence two phases giving different values of $E$ cannot share an exact strategy. Conversely a common zero uses the same extremal triple, and a common one uses the unchanged program. The exact menu size for any collection is the number of distinct rows of the binary table of $E$ indexed by phase. This explains why the late demand on its own can force all three bits. It also gives a physical instance of a [measurement problem](campaign59_packetfront.md), with the direction reversed. Now select continuations to reproduce all distinctions among the rows.

| Flush width | Names for both charts | Fewest physical tests preserving all distinctions |
|---|---:|---:|
| 1, 2 | 1 | 0 |
| 3, 4 | 3, 4 | 2, 2 |
| 5, 6, 7, 8 | 5, 6, 7, 8 | 3, 4, 4, 4 |
| 9, 10, 11, 12 | 9, 10, 11, 12 | 5, 6, 6, 6 |
| 13, 14, 15 | 13, 13, 13 | 8, 7, 8 |
| At least 16 | 14 | 8 |

At eight bits a smallest list of $(b,d)$ is $(18,4),(19,2),(23,2),(24,4)$. A lower bound follows without enumeration. Each of three interval tests changes at most twice around the circle. Distinguishing eight neighbors needs eight changes. The other minima use all subsets of the fourteen distinct tests, retaining the union of separated phase pairs. All bad intervals are reductions of the integer intervals $[-b,-b+d-1]$ in $[-29,-15]$. From width sixteen on there are no collisions in this window and there is always a phase outside. Both minima therefore stabilize. The cost of learning a position can keep growing when the cost of deciding how to act at the position has already stabilized.

## Returning to the unpadded prefix

Restore the two [physical flag prefixes](fiftyeight/previewphase.py). Retain either setting of the reset flag and either leave the predictor unchanged on entry to the final segment or restart it at START. There are $n\ge1$ preceding high bytes. Use literal singles and pairs there. The optional crossing is a public literal pair of the last high byte and the first head byte. The fee and token constraints of LVIII are lifted. For this comparison charge the actual prefix, the larger of the two offline body lengths for this entry and the guaranteed excess above the corresponding body on each ending. This is a conservative budget, with separate allowances for body and regret.

Keep a shortest prefix per physical state and phase, charging the flag bit itself. For crossing indicator $i$ and prefix length $l$ through the flag experiment, the new bit count is
\[
  t=l+10(n+i)-\lfloor(n-i)/2\rfloor-i.
\]
Using as many pairs as possible minimizes it. Losing a bit can save at most a bit on the last decision, and all strip literals leave the predictor unchanged. Use $r=t\bmod8$. Thus increasing $n$ by 16 adds 152 bits and preserves comparisons. The [archive](../artifacts/campaign59/phasecarry.json) records the first sixteen cases, the actual emitted prefixes and the fixed-cut and no-edit controls. The crossing loses strictly in all 128 comparisons, by one through twelve bits. For example, on the line without either restart and at $n=1$, the optimal prefix through the flag experiment spends **29** bits even though 28 are possible. It reaches START, which pays for the extra bit. Its total budget is 122 against 129 with the crossing. Thus both phase and state are required before optimizing the preceding installation.

This experiment restricts the strip to literals, makes the cut public and changes only the final segment. Joint editing across the prefix and all legally predicted strip records would require another test.

## What changes if a phase test can be wrong?

[Prospective transfer](fiftynine/phasewindows.md) · [Measured dictionary](fiftynine/phasewindows.py) · [All decision lists](../artifacts/campaign59/phasewindows.json) · [Tap comparison](campaign59_sixmessages.md)

Take the fourteen distinct $(b,d)$ types. A purchased test tells whether its best edit still incurs one bit of excess. A client wants the entire **response class** of the position. For $e$ wrong binary answers and $s$ flagged erasures the required Hamming distance is $k=2e+s+1$. If closer, erase up to $s$ differing positions and split the remaining disagreements between two possible answers. Conversely, after erasing at most $s$ positions, balls of radius $e$ are disjoint.

| Width | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | $\ge16$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| One erased answer | 4 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 14 | 13 | 14 | 14 |
| One wrong answer or two erasures | 6 | 6 | 8 | 10 | 11 | 12 | 14 | 16 | 17 | 18 | 21 | 20 | 21 | 22 |
| Minimum distance buying each type once | 3 | 3 | 4 | 4 | 3 | 3 | 2 | 2 | 1 | 1 | 1 | 1 | 1 | 1 |

The first two rows permit independent repeated purchases. For each distinct pair of response rows form the set of tests distinguishing them. Delete duplicate sets and supersets. Assign $k$ outstanding units to each surviving obligation. For any unfinished obligation branch on every member of it and decrement every affected positive count. The first useful purchase on that obligation may be placed first since the panel is fixed in advance. This proves the recursion, including repeated purchases.

At width eight take every type except $(25,4)$ and $(28,2)$ for twelve distinct measurements with distance three. This survives even one permanently faulty type. At width nine phases 1 and 2 differ only on $(25,2),(25,4)$. A shared fault in a type can mimic the other answer even after buying repetitions. At eleven phases 5 and 6 differ only on $(29,2)$ and even a single erased type is fatal.

### The law for freely translated measurements

Permit a public shift of one fixed test before each purchase. In the following comparison the offset is free. This is a separate instrument model. Take a nonconstant interval on $n$ positions and complement the answers if needed to give length $d\le n/2$. Suppose $k\ge2$.

* For $d\ge2$ and $g=\gcd(n,d)$ the exact number of readings is
  \[
                 g\left\lceil\frac{kn}{2g}\right\rceil .
  \]
* For $d=1$ the count is $\lfloor k/2\rfloor n+(k\bmod 2)(n-1)$.

For the first claim take $x_i$ copies of the test beginning at position $i$. To separate the neighboring positions $i-1,i$ requires $x_i+x_{i-d}\ge k$. Adding along each orbit of step $d$ gives the bound including rounding. Take $\lfloor k/2\rfloor$ copies of every shift and, when $k$ is odd, one more at alternate vertices on each cycle, closing odd cycles with one extra adjacent vertex. All neighbors pass. At cyclic distance $a\ge2$ the complete set of shifts distinguishes the pair $2\min(a,d)\ge4$ times. Even before the extra tests this provides distance $k$. For $d=1$ impose the sum constraint on every two multiplicities. If the smallest is $x\le\lfloor k/2\rfloor$, every other count is at least $k-x$. Optimizing gives the stated result, also attained by assigning the smallest count just once and rounding all others up.

At distance one the neighbor argument can fail. For $n=8,d=2$, four edge tests meeting the neighbor bound may still give two uncovered positions the same empty answer. In general with $d=2$ the selected edges of the circle must have at most one isolated vertex and no component consisting of one edge. These conditions suffice since the only common incident edge at distinct vertices joins them. Every nontrivial component needs at least three vertices, giving a minimum of $\lceil2(n-1)/3\rceil$ edges. Leave one vertex isolated and partition the remaining path into as many pieces of at least three vertices as possible. Thus at eight, disclosing two different edit lengths saves a clean test over arbitrary shifts of length two. Once errors are admitted at the two tested distances, the installed mixed family matches the neighboring lower bound for either length.
