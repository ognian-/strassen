# Campaign LIV · When a retained direction pays for its checkpoint

[Registration](campaign54_motionplan.md) · [Model tables](fiftyfour/_motion.py) · [Optimizer](fiftyfour/motion.cpp) · [File writer and independent reader](fiftyfour/_motioncodec.py) · [Short certificates](../artifacts/campaign54/motionproof.json) · [File ledger](../artifacts/campaign54/motionfiles.json) · [Checks](../test_composition54_motion.py)

**Only one of the ten registered moving models can pay for a one-byte checkpoint with a strict space saving over restarting.** It is the reflected signed jump on the line. In that model copying the same record choices can lose an unbounded number of bits, yet changing one choice suffices to bound the loss by **14 bits**, sharply. The construction earns one byte at each access spacing. No strict repayment occurred on the registered whole files.

## The sharp price of a restart

Use the [registered nine names](campaign54_motionplan.md). Let $V_s(x)$ be the minimum **unpadded** body price of a suffix $x$ starting from state $s$, with a specified width policy and a common boundary at its end. Literal tails count. For any two reachable states, any suffix and each of the four width policies,

$$
 |V_s(x)-V_t(x)|\le
 \begin{cases}
  3 & \text{fixed or paid, on either board},\\
  6 & \text{square, line, matched, hex, triangle},\\
 14 & \text{delta}.
 \end{cases}
$$

To see the first two bounds, replay a minimum path with its widths, labels, corrections and paid choices intact. Literals do nothing. Changing a prediction can cost three rank bits. In the first group the first model record fixes the same next prediction in both histories, even when the new label equals one of the previous centres. In the second group it fixes the same centre. None of their reachable predictions points to the current centre, as checked on the complete transition tables. Repetitions therefore pay equal prices. The first different name may cost three more bits, then both histories make the same move. Reversing the argument proves the absolute bound. This extends the [pilot comparison](campaign54_frames.md#a-sharp-pruning-threshold).

In the jump model let $i$ be the current label, $d$ the last nonzero signed jump and $q$ the reflection of $i+d$ into $[1,9]$. A repeat preserves $d$. There are four ways to arrive with $q=i$.

| Label $j$ | Predecessor $p$ | Value change $\lvert v_j-v_p\rvert$ | Extra gamma bits at most |
| ---: | ---: | ---: | ---: |
| 2 | 4 | 4 | 6 |
| 3 | 7 | 12 | 8 |
| 7 | 3 | 12 | 8 |
| 8 | 6 | 6 | 6 |

The states $(7,4)$ and $(7,1)$, written as centre and jump, can both read an arbitrary number of named 7s. With fixed records they differ by three bits **each time**. The second keeps predicting 8. The first keeps predicting 7.

Take a cheapest path and ignore literals in naming its first two model records. If it has fewer than two, or the two names differ, copying still costs at most six extra bits. If the first two are $j,j$ and the original path does not predict the repeat, continuing to copy repeated names cannot lose until a different label arrives. If it predicts the repeat and the other path also does, the common pair $(j,q)$ determines all future observations.

The remaining case is a predicted repeat on the original path that the other path misses. **Replace only the first name** by the indicated predecessor $p$ on the other path. Recompute its correction to recover exactly the same block. On the second $j$ the jump is now $j-p$ and the paths agree from then on. This works even if the first $p$ was itself a repeat. Each of the two prices rises by at most three rank bits. A correction $e$ has length $1+2b(e)$ where $b(e)$ is the binary length of $|e|$, with $b(0)=0$. Since $b(e+f)\le b(e)+b(f)$, the first correction costs at most eight more bits, for fourteen in total. The inequality follows from $|e+f|<2^{b(e)}+2^{b(f)}\le2^{b(e)+b(f)}$ when both are nonzero.

This argument applies to a larger family. A move between distinct centres must set its prediction from the pair alone. A repeat must preserve prediction. Every self-predicting centre must admit an incoming move that produces it. If the cheapest such predecessor in binary length of the value difference costs at most $D$ digits at each of these centres, then $6+2D$ bounds the price difference under the same rank and correction rules. The only required modification is to select that predecessor. A restriction on legal substitutions, including an independently constrained residual, needs a new check.

**Sharpness.** With width one and five copies of byte 17 the minimum is 15 bits from $(7,4)$ and 29 from the initial $(1,1)$. The [short panel](fiftyfour/motionproof.py) stores a full five-column certificate on the 73 states. From a zero column, replace each entry by the minimum over the ten record choices of its one-byte price plus the previous column at its successor. The [test](../test_composition54_motion.py) repeats this recurrence directly using the pilot record code and repeated end reflections. The 14-bit maximum is already attained by a five-byte suffix.

### What changes in a complete file

For each chunk restart at the public initial state and re-encode. A loss of at most six bits increases a rounded chunk by at most one byte. Dropping its carried state saves exactly one byte. The first chunk and the four-byte offset price stay unchanged. Thus for nine of the ten models a paid carry **cannot strictly beat** restart under this directory, even with arbitrary mixed widths. It can tie. The jump bound permits a net gain of one byte per boundary.

**The jump model attains this gain at every boundary of one file.** For $c\ge2$ full chunks of $d=64$ or $256$ bytes, take a single 5 followed by $cd-1$ copies of 17. Stay within the file format's integer limits. In a one-byte record stream the first two bytes cost at least 12 bits. Minimizing over the second record gives the following totals in order of the ten choices for the first.

$$
 15,\ 16,\ 13,\ 12,\ 13,\ 18,\ 17,\ 20,\ 20,\ 22 .
$$

Naming 3 then 7 costs 12 and sets jump $+4$. Every subsequent 17 costs three bits, the minimum possible. A fresh chunk of 17s costs $3d+14$ bits. The lower bound follows from its first five bytes. Naming 3 with correction 12, then using name 7 for the rest, attains it. Thus complete lengths are

$$
 \begin{aligned}
 \text{carry}&=6+3cd/8+1+5(c-1),\\
 \text{restart}&=6+3cd/8+1+6(c-1).
 \end{aligned}
$$

For two chunks the comparison is **60 against 61** and **204 against 205**. This remains strict with the full moving selector. Any width-two or width-four record on this data costs at least eight bits per byte, even before a width tag. The smallest possible values start with bytes 5 and 17, far outside the nine names. The mixed grammar costs at least four bits per input byte counting the width tag. For one-byte streams in the other nine models, each adjacent pair of 17s costs at least nine bits. A first price below six requires a predicted 7. After it no such model predicts 7 from 7. All corrections from other labels have magnitude at least two. Resetting at every byte also never predicts 7. Even ignoring the first two positions of the first chunk, these bounds exceed the jump model's restarted body in every chunk. The comparison is internal to the moving family.

## What must a checkpoint remember?

Group states by their current prediction. Refine the partition by the classes reached on all legal name and orientation choices. Equal predictions let the same bits choose any of those labels. Different predictions separate on one predicted exact record. Thus each strict refinement corresponds to an actual distinguishing continuation. A stable partition works at every horizon by induction. A literal adds a self-loop to every state. All states below are reachable by construction.

| Model | Stored states | One record | Two records and later | Packed table bytes |
| --- | ---: | ---: | ---: | ---: |
| Square | 24 | 9 | 24 | 249 |
| Line, sign | 16 | 9 | 16 | 249 |
| Line, matched | 24 | 9 | 24 | 249 |
| Line, jump | 73 | 9 | 60 | 739 |
| Fixed square | 9 | 6 | 6 | 99 |
| Fixed line | 9 | 8 | 8 | 99 |
| Paid square | 24 | 9 | 9 | 897 |
| Paid line | 32 | 9 | 9 | 1,193 |
| Hex | 32 | 9 | 32 | 329 |
| Triangle | 22 | 9 | 22 | 229 |

The jump update forgets the old jump as soon as the centre changes. The pair of current centre and reflected prediction therefore suffices. The two-record test shows that **all 60 such pairs are needed**. A six-bit state address would suffice if packed. This trial bills one byte, so this reduction changes no file length. In the paid models the next choice overwrites the orientation. The current prediction is already sufficient, although the charged tables retain more. The memory match is exact for square versus matched. The sign model reserves eight unused rows for the same byte budget.

## Why the encoder has to optimize padding

All complete files include six header bytes, boundary offsets and, where required, state bytes. Inside each chunk the backward recurrence tries each legal record at a byte offset and decoder state. A fixed tail is raw. For the primary byte price it suffices to round the successor value at a chunk entrance. Every candidate continuation from that entrance pays an integral number of bytes independent of the preceding chunk. To break ties by total unpadded bits, retain the eight possible incoming bit residues. At a boundary add the exact pad only to the primary cost, reset the residue and carry the indicated state. At a reset the chunks have independent minimum bit paths. Trace decisions in the registered order. The [witness generator](fiftyfour/_motion.py) can regenerate **all** paths meeting a given byte bound by the exact rounded suffix potentials. It does not impose the secondary tie rule. For one byte 2 the five-bit and six-bit records both give seven-byte square files.

A stronger reversal occurs with 63 bytes of 255, then 9 and 7, in the square, width one, carrying at 64. The optimizer ignoring padding ends with labels 5 and 4 for **580 raw bits** and a complete 85 bytes. The two byte winners both take **582 raw bits** and 84 bytes. Their last two choices are literal then 4, or 2 then 4. They hit the 64-byte boundary after exactly 576 encoded bits. In this example even a list of every minimum bit path would lose the file optimum. Every unpadded optimum begins with 63 literals because a named record there costs at least 19 bits and can recover at most six. For the two remaining bytes a 13-bit minimum uses 5 then 4. The [complete file witnesses](../artifacts/campaign54/motionproof.json) retain the two different checkpoint states.

### Short search

Test all strings over $(0,2,3,5,17,255)$ through four bytes. Compare the exact file with committing the first record of the cheapest one- or two-record continuation **per input byte**, stopping early at end of file. Break ties in decision order. Fixed-width tests here use one-byte records. The mixed test includes all three widths. Greedy and two-record byte misses on the 1,296 four-byte inputs are

| Grammar | Greedy | Two records | Worst extra bits, greedy / two |
| --- | ---: | ---: | ---: |
| Square | 67 | 17 | 4 / 3 |
| Line | 92 | 40 | 5 / 3 |
| Mixed square | 333 | 69 | 16 / 7 |
| Mixed line | 337 | 96 | 16 / 8 |

The first strict file gain from carrying over per-record reset is at length two. The initial states agree on a single record. The square saves a byte on $(2,2)$ and the line on $(2,5)$. The mixed square and line save a byte on $(3,2)$ and $(3,5)$ respectively. Each of these files occupies seven bytes against eight. The [finite panel](fiftyfour/motionproof.py) records all size totals and the first losses. The finite comparison measures local choices. It gives no uniform delay bound.

## Held-out results

The [source split](fiftyfour/compression_plan.md) and [model order](campaign54_motionplan.md) were frozen before the two tests. No fitted parameters or shared private tables. Model, width and access choices are billed in each file. Every selected file was emitted, decoded independently and compared with the source. Square transported through row-major addresses gave identical files for every fixed-record comparison and after joint search. The transport computation stores 240 row bytes and two nine-byte permutations when materialized, before compiling back to the wire table.

### The two directional controls

The first data column below holds one byte per record and all labels fixed. Choose the shorter of a literal and a full rank escape plus correction before consulting any prediction. The second data column lets each model minimize the complete sequential file from scratch. Entries are bytes in the order square, sign, matched, signed jump.

| Split and source | Fixed records | Joint search |
| --- | --- | --- |
| 2 square | 1709, 2574, 2589, 2682 | 1708, 2550, 2555, 2574 |
| 3 square | 1719, 2578, 2590, 2662 | 1718, 2550, 2553, 2558 |
| 2 line | 2479, 1724, 1773, 1838 | 2433, 1724, 1771, 1831 |
| 3 line | 2478, 1719, 1769, 1824 | 2431, 1718, 1766, 1821 |
| 2 persistent square | 1627, 2597, 2600, 2681 | 1626, 2571, 2572, 2571 |
| 3 persistent square | 1628, 2618, 2622, 2704 | 1627, 2609, 2610, 2571 |

The forecast of a shrinking advantage against the remembered jump fails as a general prediction. On the first two original square files the jump raises the optimized gap from 842 to 866 bytes and from 832 to 840. On the persistent files it leaves one gap unchanged and narrows the other by 38. Fixed records actually show a wider gap in all four instances.

The shuffle and directed-transition controls behave differently. Each entry below gives the optimized square price, then the **extra** bytes required by sign, jump and fixed east. A negative last entry favours fixed east.

| Split and family | Original | Byte shuffle | Euler trail |
| --- | --- | --- | --- |
| 2 square | 1708, 842, 866, 671 | 2756, 25, 25, 25 | 2471, 38, 91, −85 |
| 3 square | 1718, 832, 840, 655 | 2766, 46, 46, 46 | 2462, 58, 126, −84 |
| 2 persistent | 1626, 945, 945, 763 | 2757, 21, 21, 21 | 2464, 52, 104, −67 |
| 3 persistent | 1627, 982, 944, 787 | 2735, 111, 94, 77 | 2417, 203, 210, −17 |

All four Euler trails preserve every directed byte count, including loops, and both endpoints. In every case fixed east overtakes inherited orientation. This is a distinction beyond directed pairs. A second question is how much information the inherited prediction adds **conditional on the last pair**. In the chronological nine-name path any unequal last pair already determines the forecast. Only repeats can add information. For family 12 remove bytes outside the nine names for this diagnostic. The directed byte counts refer to the unfiltered data.

The file ledger records empirical conditional entropy totals in millionths of a bit, and their decrease when the forecast is added. Sparse cells can make that decrease look large on a shuffle. In an **exploratory** calibration after seeing the raw comparison, hold each previous-pair group of size $N$ fixed, then independently permute the outcomes within that group. A cell of row and column margins $r,c$ has probability

$$
 \Pr(K=k)=\frac{\binom rk\binom{N-r}{c-k}}{\binom Nc}.
$$

Substitute $\mathbb E[K\log_2K]$ for each cell contribution, with zero at $K=0$. All margins stay fixed. The exploratory block in the short panel stores the number of predictions in groups where both margins vary, observed decrease and expected decrease in millionths of a bit. This is a fixed-margin diagnostic. The permutations need not define legal walk histories.

For the square predictor in family 10, the original traces reduce conditional cost by 58.69 and 65.52 bits, against expectations of 24.76 and 24.96. The respective **excesses** are 33.92 and 40.56 bits. The two shuffles give −9.39 and 1.54, and the two Euler trails give −2.11 and 2.11. Persistent square originals leave only 4.70 and 5.48 excess bits. Evidence of information beyond a pair survives in the original square paths, but on a scale far smaller than the file differences. These figures concern an empirical frequency model. They do not measure transmitted bytes or establish out-of-sample predictability.

### Boundaries, reversals and replay

There was **one strict change of winning model** as access tightened, on the second test's byte-shuffled planted arithmetic source (3.7.shuffle). All winners below use mixed widths.

| Access promise | Inherited square | Fixed east | Line, sign | Preferred model |
| --- | ---: | ---: | ---: | --- |
| Sequential | 3,562 | 3,563 | 3,568 | Inherited square |
| 256 bytes | 3,638 | 3,636 | 3,643 | Fixed east |
| 64 bytes | 3,868 | 3,856 | 3,868 | Fixed east |

No other pair of optimum sets was disjoint. At 256 and 64 bytes all sets intersected. This is a narrow positive result on a **rearrangement**. No untouched original changed its winner strictly. A separate forced restart diagnostic at width one located the first outlier after position zero, paying a four-byte address even if the mark fell at the end. On persistent square it increased the square price from 1,626 to 1,631 and 1,627 to 1,631. In all 800 diagnostic comparisons the billed file grew by three to six bytes.

Summing the jointly selected moving files over **all 40 traces** in each split, including planted examples and rearrangements, gives the following workload. The reader decodes each chunk once on a sweep. Independent cold reads replay the containing chunk at bounded access and a prefix through the requested record for sequential use. The random column counts decoded source bytes over 128 requests per file. The ledger also gives body bytes read. Directory entries and the common header are billed in stored size. For a lookup the decoder reads six header bytes and either zero bytes for the initial chunk or one entry of four or five bytes.

| Split | Access | Stored bytes | Sweep bytes | Random replay | Named updates | Last unused |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2 | Sequential | 192,513 | 218,982 | 14,007,469 | 50,736 | 3,028 |
| 2 | 256 | 195,983 | 218,982 | 1,309,639 | 50,717 | 3,287 |
| 2 | 64 | 206,835 | 218,982 | 327,616 | 50,985 | 7,768 |
| 3 | Sequential | 171,197 | 198,954 | 12,672,908 | 51,655 | 5,181 |
| 3 | 256 | 174,362 | 198,954 | 1,309,850 | 51,816 | 7,008 |
| 3 | 64 | 184,301 | 198,954 | 327,646 | 51,921 | 7,998 |

An update is a named transition, even on a repeat. The final update before a reset or end receives no further named use. Trailing literals do not change that. Under per-record reset every update is last. The paid two-bit choice, including an unused one, is part of the body. The selector never chose paid orientation on these files. Of the 1,600 bounded model/file trials only the triangle tied a best restart with a carry, twice at 256 on family 8 in split 3. No carrier won outright.

On the **eleven unplanted originals**, the sequential selector totals 72,935 and 62,178 bytes against raw totals of 72,636 and 62,613. The first loss already rules out a general win. No compression advantage over standard codecs follows from the favourable planted law comparisons. The shared whole-file study handles those standards and common storage budgets. Cold and amortized file charges coincide here. The selected model has no private dictionary or fitted parameters.

### Work and replay instructions

Run the following at repository root in the registered environment. The two panels have no campaign-panel dependencies. Both archives reproduced byte for byte in two complete passes.

```sh
python -B -m composition.campaign54 motionproof --seconds /tmp/motionproof.time
python -B -m composition.campaign54 motionfiles --seconds /tmp/motionfiles.time
python -B -m composition.fiftyfour._motionmemory
python -B -m unittest test_composition54_motion
```

The table column counts packed forecasts and transitions, one byte each, and a nine-byte public value table. All ten together with common values take 4,251 bytes. Their construction took 6.4 and 6.8 ms in two runs. Building and loading the native search and lookup code took 2.99 and 3.43 s. Over the 2,400 model/file/access trials, width and policy search took 42.7 and 51.1 s, Python writing 6.57 and 7.87 s, strict full decoding with byte comparison 6.78 and 8.06 s, and native replay of the separate requests 2.88 and 3.45 s. The entire files panel took 83.5 and 99.5 s including diagnostics, transport re-search and independent fixed-record and forced-restart checks. Timings are local observations kept outside the deterministic ledgers.

For $n$ source bytes and $S$ active states the dynamic array takes $8(n+1)S$ bytes, multiplied by eight when resolving a competitive carry with exact bit alignment. Reset at every record uses $S=1$. The largest measured array was 9,848,576 bytes in the jump model. The optimizer returns one byte of witness per source position, including unused positions. The selector holds several paths while comparing policies. Its [separate Python allocation check](fiftyfour/_motionmemory.py) on the longest original, 16,863 bytes, recorded additional peaks of 156,973 bytes for search, 66,965 for writing and 45,056 for reading, including materialized outputs. Table construction peaked at 24,046 tracked bytes. These are Python allocations above pre-existing inputs and imports. They exclude the native array, compiler, static code and allocator overhead. They do not measure total process memory.

The native solver accepts up to one MiB per trial. The native random-access benchmark runs only on complete files already validated by the independent Python reader. The strict reader rejects truncation, surplus data, nonzero padding, out-of-width values, illegal boundaries and inconsistent directory entries. A structurally legal altered file can describe a different source. No channel error detection is assumed.

## What transfers to the next campaign?

* [Fold and search](campaign54_memory.md) distinguish contexts by future replies. That test reduces 73 jump states to 60 and both paid models to nine. For the reverse transfer, distinguish replaying an identical action sequence from realizing the **same output** with one changed witness. The first can have unbounded regret while the second has price 14. Test the same separation on labelled damage repairs with strict restoration of the future interface.
* [Exchange and transport](campaign54_transport.md) suggest retaining a last nonzero displacement across repeated sites. Its reflected fixed points explain both the divergent replay price and the exact boundary saving. Test whether a bounded number of legal exchange edits synchronizes two histories while respecting intermediate access constraints. Return a shortest nonrepairable pair when it fails.
* [Pascal and simplex access](campaign54_passages.md) give the two legal lengths and lookup accounting. Return the 580 versus 582 bit reversal as a regression case for any optimizer that rounds only its final answer. Next charge the actual packed directory, allowing six bits for the jump quotient and five for the matched line, then vary byte alignment and the required replay radius. A strict win under one-byte state pricing can change under bit packing.

The moving trial retains the pilot's single-name channel. No result here costs a mixed sequence of arbitrary multi-name tuples, adaptive fitted predictors, independent channel faults or a production implementation. The repeat calibration was added after the main comparisons, and its outcomes did not select a codec.
