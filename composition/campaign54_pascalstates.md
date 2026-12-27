# LIV · A Pascal checkpoint that can be read from its own data

[Prior layouts](campaign54_passages.md) · [Registered calls and controls](fiftyfour/pascalstates_plan.md) · [Prices](../artifacts/campaign54/pascalstates.json) · [Writer](fiftyfour/_pascalstates.py) · [Reader](fiftyfour/pascalstates.cpp) · [Analysis](fiftyfour/pascalstates.py) · [Tests](../test_composition54_pascalstates.py)

**On the existing two-length Pascal plan, carrying one of eight shears cuts the pinned files from 733,080 to 661,640 bytes. Paying for the best shear per block takes 639,072.** The dynamic part accounts for only some of the saving. A single shear fitted per file already reaches 666,224. These comparisons keep every original boundary. The original plan optimized storage before changing the coordinates.

Two kinds of information can be read back. One previous endpoint suffices to derive the carried state. The long or short flag of every nonfinal block can also be derived, with an exact worst-case primary-probe bound in the local model below. These two alternatives have very different costs.

## Legal coordinates and records

Use all 363,353 pairs across the twelve [streams](../artifacts/campaign54/pascaldata.json), including inactive entries. The hulls contain lines with coefficients $(t-1,-u)$ or $(-t,u)$, where $t$ is a snapped increment. This suggests moving the first coefficient toward zero using the second. For $1\le s\le7$ replace $x$ by
$$
       x'=\operatorname{wrap}_{10}\bigl(x+\operatorname{nearest}(y/2^{s-1})\bigr).
$$
Round halves away from zero. Wrap into $[-512,511]$ modulo 1,024. Keep $y$ unchanged. Subtraction and wrapping recover $x$ exactly. State zero is the identity. Use the identity on block one and the final record of every block. The ordinary and exceptional widths still apply to this new pair. The separate active mask drives queries and is never needed to reconstruct a pair.

Freeze the uniform and two-length storage schedules from [the exact search](../artifacts/campaign54/twosizes.json). Price all 144 primary width choices separately in every block for each state. For $h$ records and $K$ exceptions, minimize
$$
         D=\lceil(h(u+v)+22K)/64\rceil,\qquad K\le2^v.
$$
The first signed field reserves its most negative value for an exception ordinal in the second. The exceptional pair has signed widths 10 and 12. New ties choose lower state, then lower $u,v$. For state zero retain the original width witness after checking optimality.

* **Restart** uses state zero everywhere.
* **Carry** uses the state minimizing $|x'|$ on the previous final pair, ties by state. The last update of the file has no consumer. There are exactly 310 transfers across the 322 two-length blocks.
* **Select** pays to name the minimizer of $D$ per block. All future endpoints are absolute, so these independent minima jointly minimize the payload in this family.
* **Static** pays three header bits for one state minimizing total rounded payload per file.
* **Own** restarts from the current block's absolute last pair by the carry rule. It can reuse the requested descriptor, but a sequential writer has to see the entire block.

The last two controls were added after seeing the first replay. On the 310 noninitial blocks, carry agrees with the selected **state** 225 times, with the selected **price** 235 times. Own agrees on 218 states and 237 prices. Its 73 strict losses cost 2,328 words, against 2,821 for carry. A higher frequency of guessing the same label need not give the better file.

## What is actually stored and read

The eight-byte little-endian header gives $a,b,n$ in 16 bits each, then block count and configuration in a byte each. Files start on a 64-byte line. The body remains aligned to eight-byte words. Each descriptor holds a 16-bit body word offset and the two four-bit widths. Keep the prior colex rank of the boundaries unless deriving it. Across the two-length files this is 280 bits, or 40 bytes rounded separately. The active mask, full source, fitted widths and state sequence in the audit are unavailable to the native reader.

* **Pinned** keeps four-byte descriptors. In the spare byte use the low three bits for a stored state and the high five for consecutive rank bits. Without states all eight bits carry the rank. The rank fits everywhere.
* **Compact** keeps three-byte descriptors followed by the rounded rank and, when needed, packed three-bit states for all noninitial blocks. These consume 122 bytes across the two-length files. Read one state on demand, remember the most recently needed block and state, or load all state bytes on opening. On the two-length plan the latter requires at most 18 bytes per open file. The unpacked boundary mask has at most 47 bits, held in a 64-bit register. A remembered entry needs one block identifier and three state bits plus an empty convention.
* **Replay** omits the states. Read the previous descriptor and final pair on demand for carry, or just the current final pair for own. Neither needs another predictor lookup. The remembered version keeps the most recently needed block and its resulting state. The last pair itself and every first-block call bypass the predictor.

Configuration bit 0 selects compact. Bits 1 and 2 as a field name restart, carry, select or an extra control. Bit 3 requests endpoint replay for carry or picks own in the extra controls. Bit 4 omits the rank. The last three bits give the static choice when applicable. Opening policy and private retention do not change the file.

## Recovering a boundary flag from ordinals

Let $w=u+v$ and derive $D$ by subtracting consecutive descriptor offsets. The final length will follow by subtraction from $n$. Suppose $(b-a)w\ge64$. Even before inspecting a primary, a long block needs $64D\ge bw$ and a short one needs
$$
 D\le\lceil(aw+22\min(a,2^v))/64\rceil .
$$
If both remain possible, put
$$
         L=1+\lfloor(64(D-1)-aw)/22\rfloor.
$$
A short block has at least $L$ exceptions. A long block has at most $\lfloor(64D-bw)/22\rfloor<L$ **in total**. Thus a count on the first $a$ primaries works. Both choices guarantee these primaries exist.

**Exact local probe bound.** With only $a,b,w,v,D$ known, permit a probe of any one of the first $a$ primaries returning its escape status and, on escape, its zero-based ordinal. Assume both lengths are feasible and arbitrary escape placements at the feasible counts are legal. The minimum deterministic worst number of probes is $a-L+1$.

Read backwards from primary $a$ through primary $L$, numbered from one. The first escape encountered gives the entire prefix count as its ordinal plus one. If none appears there are fewer than $L$. For necessity take any feasible long count $K<L$ and put all $K$ escapes at the start. A short block can have exactly $L$ escapes. After at most $a-L$ probes of the long instance, at least $L-K$ unprobed positions remain after the first $K$. Put the extra escapes there. The common initial ordinals and every queried nonescape agree. The two possible answers survive, even with adaptive choice. This local lower bound omits cross-block information from the public total, extra bits in the exception payload and simultaneous word reads.

On the two-length selected files all 310 flags were recovered. Offsets resolved 253 without touching a primary. On the other 57, counting forward costs 42,138 probes. The reverse rule uses 20,104 against the sum 20,546 of individual worst-case bounds. For the untransformed plan the totals are 33,370 and 17,114, the latter attaining its bound. For carry they are 40,922 and 19,604. The reverse rule was derived after the first forward comparison.

A width condition matters. Take $a=1,b=2,n=4,k=3$ and both primary widths two. Lengths $(1,2,1)$ and $(2,1,1)$ give identical padded payloads and offsets with all entries zero except the first pair of block two, $(1,0)$. Removing the rank makes those files identical but puts the nonzero pair at different source positions. The [test](../test_composition54_pascalstates.py) builds both files.

## The original orders and a fresh trace

Replay all seven [original orders](fiftyfour/passages.py) with their binary searches and 64-line LRU, including opening. The new strided trace was pinned before the first measurement. Its 128 episodes per file start independently of the records and boundaries, then take 32 cyclic steps with one signed stride of magnitude 1, 17, 257 or 1,021. Both local and strided columns have 49,152 calls. Local starts at zero as in the earlier report. The sweep has 363,353. Counts below include opening words. Warm tables reside in private memory and the word charge counts accesses to the stored file.

| Two-length policy | Bytes | Sweep words | Local words | Strided words | Local misses | Strided misses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Restart pinned | 733,080 | 797,954 | 107,541 | 107,820 | 7,270 | 29,952 |
| Static pinned | 666,224 | 795,290 | 107,314 | 107,363 | 7,110 | 29,101 |
| Carry pinned | 661,640 | 792,975 | 107,203 | 106,973 | 7,072 | 28,994 |
| Carry compact, load on opening | 661,480 | 874,724 | 119,268 | 118,006 | 7,066 | 28,961 |
| Carry compact, replay and remember | 661,358 | 875,603 | 136,129 | 159,736 | 8,698 | 35,120 |
| Own compact, replay and remember | 657,414 | 874,454 | 129,731 | 143,668 | 8,688 | 34,923 |
| Select pinned | 639,072 | 789,718 | 106,667 | 106,545 | 7,020 | 28,670 |
| Select compact, load on opening | 638,912 | 871,467 | 118,732 | 117,578 | 7,008 | 28,626 |
| Select compact, reverse flags and load states | 638,872 | 895,453 | 142,718 | 141,564 | 7,588 | 29,204 |

On carry the remembered entry changes 354,721 endpoint replays to 310 on the sweep. The local reduction is 47,481 to 5,651. The fresh one is 47,744 to 13,961. On that last trace the extra retrievals without retention actually incur **fewer** misses, 34,981 against 35,120, while requiring 262,252 words against 159,736. Reusing the predictor and keeping lines resident are different objectives.

### Transfer prices

Each row below is a pairwise break-even. The first policy wins below the listed price, with both tied at equality. For word price $p$ use bytes plus $p$ times words. For predictor price $e$ use bytes plus words plus $e$ per requested state, including a zero state when it must be looked up. For comparison price $c$ use bytes plus words plus $c$ per boundary comparison. These separate tariffs leave other charges at zero.

| Price and alternatives | Sweep | Local | Strided |
| --- | ---: | ---: | ---: |
| $p$, carry replay with one entry then carry loaded on opening | $122/879$ | $122/16861$ | $61/20865$ |
| $p$, carry replay with one entry then identity restart, both compact | Replay dominates | $4465/1033$ | $470/269$ |
| $p$, selected reverse flags then stored rank, both compact with states loaded | $20/11993$ | $20/11993$ | $20/11993$ |
| $e$, pinned carry then pinned restart | $76419/354721$ | $3418/2261$ | $72287/47744$ |
| $e$, pinned select then pinned restart | $102244/354721$ | $94882/47481$ | $95283/47744$ |
| $c$, pinned select two lengths then uniform | Uniform dominates | $876/230651$ | $810/230579$ |

At unit word price the selected uniform pinned plan pays 640,048 bytes and 788,626 sweep words. It beats the selected two-length plan by 116 before charging any of the latter's 1,802,568 sweep comparisons. Locally the nonuniform plan retains a margin of 876. On fresh calls it retains 810. The [archive](../artifacts/campaign54/pascalstates.json) gives the complete lower envelopes including ties for all eight orders and separate miss prices. The boundaries, tariffs and menu of policies are fixed across files. The thresholds are exact within those comparisons.

## Limits and next test

The native reader reconstructs every stored pair, verifies every requested answer against its sweep, and returns all pairs for source comparison and an independent Python re-encoding of each body. For all original layouts retained, the base bytes after clearing the configuration, opening, traffic, comparisons and misses match the passage archive. Trials include 47 layout and service combinations. The first replay protocol, the two additional controls and the subsequent ordinal deduction are distinguished above. Only the access order is fresh. No general file-compression conclusion follows.

This is a transfer in both directions. The geometric predictor supplies a concrete state worth carrying even on aligned arrays. The directory supplies an ordered count invisible to a mere mark of exception membership. A useful next test is a common mask search over the ambiguous blocks using the known total and word-level probes, retaining the exact local lower bound as a restricted control. In the other direction, compare predictor recovery from a later absolute record on files with paid random access. Pricing that replay requires the actual query order and the latest usable record, including the block's own endpoint when legal.

This pass retains the storage-optimal **boundaries** and hence leaves joint reoptimization with geometry open. It prices the complete files and the specified word, comparison, state and miss tariffs. It gives no processor-time ranking, robust corruption guarantee, or optimal decoding theorem outside the stated local oracle.

Replay with `python -B -m composition.campaign54 pascalstates` and `python -B -m unittest test_composition54_pascalstates`.
