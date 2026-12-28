# Which directory words certify all block lengths?

[Prediction](fiftysix/continuationfees.md) · [LV count obstruction](campaign55_sloperefit.md) · [Probe engine](fiftysix/endletters.py) · [Physical bytes and all prefix masks](../artifacts/campaign56/endletters.json) · [Independent check](../test_composition56_endletters.py)

On the twelve original selected-shear files, **94 of 124 descriptor words** suffice to recover every length and hence the rank. Those reads leave 121 length flags locally undecided. The public total fixes all of them. With no trained probe order or stored subset, early stopping still saves seven reads. Reading a stored compact rank is cheaper at 17 aligned words, costing 40 bytes of separate trailing storage. The new schedules make the same distinction.

## Contract

Compare compact rankless layouts, retaining the aligned body and each three-byte descriptor in the [original format](fiftyfour/_passages.py). The endpoint reading has no access to the primary or exception fields. Charge opening the public header once on all sides. Its $a,b,n,k$ give short and long length, total records and block count. The known file length and format determine the number of body words after subtracting the directory and any separately stored states. The first offset is zero. Each paid read returns an aligned eight-byte word of the directory, counting a final partial word once and using only valid bytes. Keep all bytes read. Ordinal, state and value accesses after recovering the boundaries are separate.

A local test may use the two complete 16-bit offsets enclosing a block. If either is missing the oracle allows either length. Their difference $D$ gives the body words. With the width byte available, test that the interval
$$
\max(0,1+\lfloor(64(D-1)-h(u+v))/22\rfloor)
\le K\le\min(h,2^v,\lfloor(64D-h(u+v))/22\rfloor)
$$
is nonempty. Without it allow all 144 possible width pairs. The final block uses its real length given by the header and the count of longs. Ignore constraints from wider gaps and partially known offsets. This defines the exact information available to the following certificate model. Subtracting more distant offsets or inspecting the body may allow stronger inferences.

The first $k-1$ flags cost zero if the public total already forces them. Otherwise retain all possible counts $t$ with $0<n-(k-1)a-t(b-a)\le b$ and a possible final block. Subtract known longs and intersect with the count range of the remaining undecided flags. Every way of placing each such count among those flags is possible in the local oracle. A particular unresolved position can be fixed only if the range has become a singleton at zero or at the full size. The same test applies to a prefix when the count outside is hidden.

## Optimal certificates in this oracle

For a fixed actual file every individual refutation of an incorrect length has a **least** word set. Require both endpoint offsets. Require the width word too if any widths could have worked. If even the observed widths permit the alternative there is no such certificate. This applies also to excluding a wrong total using the final block. Write $q$ for the true number of long nonfinal blocks. To certify a prefix of $j$ nonfinal bits, test just three masks.

* Require local refutations at every position up through $j$.
* Force all actual shorts locally. Exclude every header-compatible count below $q$ by the final block.
* Force all actual longs locally. Exclude every header-compatible count above $q$ by the final block.

Take the union within a choice, reject any choice needing an impossible refutation, then minimize word count. In the last two choices only one type of flag can remain unknown. Conversely if any requested flag remains undecided locally, eliminating all swaps forces exactly this property. If a smaller count than $q$ can still pass the final test with only longs unknown, a **neighboring** smaller count must also pass. Indeed the feasible final lengths for fixed $D,u,v$ form an interval by the monotone minimum and maximum body sizes, with every intermediate word count attainable since varying $K$ moves at most one word. If the width is hidden this interval argument for the union need not hold. Here the last offset occupies two bytes starting at $3(k-1)$ and the width is its immediate successor. We check the hidden-width issue separately below.

For the **48 measured layouts** there is no intervening gap. In 47 layouts at most two consecutive totals pass the header in the first place. For the only exception, $a=1000,b=1408,n=37511,k=29$, the last offset occupies directory bytes 84 and 85 and its width is byte 86 in the same word. Whenever the final offset is known so is the width there. This also covers the reverse argument with the roles of shorts and longs exchanged. Thus on these layouts the three-way minimum is exact in the oracle for every prefix. On other layouts where the hidden-width union is disconnected these masks still furnish **upper bounds** on feasible probe costs whenever successful.

## Actual openings

| Schedules | All words | Forward stop | Reverse stop | Certificate | Locally undecided | Certificate bits | Rank bytes | Rank words |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Original selected | 124 | 117 | 117 | 94 | 121 | 125 | 40 | 17 |
| LV storage | 168 | 160 | 154 | 130 | 127 | 158 | 53 | 16 |
| LV storage and sweep | 167 | 155 | 154 | 136 | 91 | 150 | 54 | 19 |
| LV own endpoint | 123 | 118 | 111 | 104 | 51 | 90 | 39 | 17 |

Masks are instance certificates. The certificate column assumes those addresses are supplied, which matters if a search for the mask is also charged. The next price encodes a subset of $s$ out of $W$ words with $\lceil\log_2(W+1)\rceil+\lceil\log_2\binom Ws\rceil$ bits per file. Decoding the chosen locations then requires an additional access to this information, for example one separate word per file on these sizes. This amount is charged separately from rankless descriptor reads. The proof of uniqueness uses only the actual probed bytes, so it remains valid without treating the mask choice itself as evidence. Forward and reverse scans stop when the reader can infer the answer and need no certificate transmission. Stored rank uses the original colex encoding, placed immediately after the descriptor bytes. Its word count includes splits at that alignment. All values isolate rank access before charging common state or body work.

At $a=575,b=944$ on the first stream, descriptor words 1,2,3 (from zero) suffice instead of all five. Six flags remain undecided before applying the count. The first file in each family is also tested by enumerating every possible word subset. A negative control uses $a=1,b=2,n=4,k=3$ with all primary widths two. The unit word spacings cannot tell which of the first two blocks is long. Counting alone does not determine the rank. Distance constraints involving more than adjacent descriptors are the next place to try improving the count without buying a mask.
