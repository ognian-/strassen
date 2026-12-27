# Geometric compression · prospective comparisons

Registered on resumption of [LIV](../campaign54_plan.md#geometric-compression), 27 December 2026. All [pilot observations](../campaign54_compression.md) including the [moving-centre follow-up](../campaign54_flows.md) are calibration. Never use a test result to select an unpriced model. These are small, controlled comparisons. They measure complete finite descriptions.

## Whole files

Use splits $t=0,1,2,3$ for fit, validation, first test and second test respectively. A source, its rearrangements and all its slices stay in one split. No window-level transfers. Repository sources are separate entire files in revision `8bf4de459a409ae49642ba0c027a1db4914e79e6`. They share project conventions, so treat them as related examples. In each list use the entry in position $t$, counting from zero.

| Source | Entries in order |
| --- | --- |
| Text in `composition/campaign*.md` | `10_digits`, `20_walsh`, `24_matrix`, `26_extraction` |
| Code in `composition/*.py` | `exchanges`, `geometry`, `grafts`, `ownership` |
| Existing digit records in `artifacts/campaign*/digits.json` | 29, 32, 38, 39 |
| Existing harmonic records in `artifacts/campaign*/walsh.json` | 20, 22, 23, 26 |
| Already compressed | gzip level 6 of `composition/campaign*.md` with entries `8`, `9`, `11_math`, `12_math` |

For synthetic family $f$, use Python 3.14 `random.Random(540000+100*f+t)` independently and truncate to $4093+t$ bytes. Use unsigned big-endian fields. Sample uniformly unless a law is given. Treat the planted cases as diagnostics. They may establish performance on their specified law only.

| $f$ | Source |
| ---: | --- |
| 1 | Independent uniform bytes. |
| 2 | Repeat one random word of $11+t$ bytes. |
| 3 | Unsigned byte walk starting uniformly. Add a uniform choice among $-1,0,1$ modulo 256 at each step. |
| 4 | Independent 64-bit incidence rows with three distinct positions sampled without replacement. |
| 5 | Low bytes of Pascal rows starting at $100+200t$ in increasing column order. |
| 6 | Low bytes of trinomial rows starting at $50+80t$ in lexicographic order on the first two exponents. |
| 7 | Planted arithmetic book. Uniform name in the product-sorted book of 6,544. Add one of $(-1,0,0,0,1)$, emit four bytes. |
| 8 | Planted regular book. Same rule with values $1+10i$ at zero-based name $i$. |
| 9 | Planted small subtable. Uniform choice among the first 32 product-sorted names, plus the same correction, two bytes per record. |
| 10 | Planted square motion. Emit the prime at a uniform initial label among the first nine, predict from heading east. Follow the [inherited rule](../liv_pilot/frames.py) with probability $7/8$, else choose any of the nine uniformly. Preserve the direction on a repeat. |
| 11 | Planted line motion. As for 10 on the line, initially heading toward larger labels. |
| 12 | Persistent straight runs on the square. As for 10 with $31/32$ and an independent uniform byte instead of a prime every 127th position. Advance the underlying walk even on those positions. |

For every file use a separate byte permutation, `random.Random(5410000+100*g+t).shuffle` with $g=f$ or $g=13,\ldots,17$ in the repository order above. For planted arithmetic sources also shuffle whole records with seed increased by 10,000, preserving a literal tail. For the motion sources make a second sequence by randomly permuting each vertex's outgoing list and taking an Euler trail from the same start, with seed increased by 20,000. Verify all **directed** transition counts including loops, both endpoints and the actual change of three-letter counts. Preserve byte counts in every byte shuffle. Report the two test splits separately, even on a miss.

## Instruments and budgets

* Compare the same files with plain bytes, framed raw, zlib 1.4 gzip level 6, bzip2 1.0.8 level 9, liblzma 5.8.4 XZ preset 6 and Zstandard 1.6.0 level 3 through Python 3.14.10. Use one fresh encoder per file, default checks and no external dictionary. Check actual library versions on replay. Compare total emitted bytes including final padding. No file names in any format. Keep mathematical code lengths distinct. Count framing, dictionary/model fields, the decoder's live tables and the encoder's temporary witness space separately. Time the actual writer and reader, including materialization and validation. Separate first construction and reuse. Repeat measured decisions.
* Keep the 32 public primes and the nine-name moving grammar. Compare tagged literals and records at one, two and four bytes with a literal tail. Compare mixtures with a prefix width field. A fixed mode chosen by the encoder has a paid identifier. Give the line every reset and escape available to the spiral. Include the sign predictor, a last nonzero displacement predictor, a table transported through the coordinate permutation and a fixed predictor. Compare inherited and paid orientation. Use both fixed records and an exact joint choice. Compare greedy and finite lookahead on short streams. Preserve the optima obtained only after padding.
* For fitted laws use fit data alone, pooled over the 17 original sources or within the named source family. No online updates to a fitted law. At most 32 named corrections plus one escape and at most 32 named entries in any learned subtable. Count the transmitted model even if a rule picks it deterministically from the training set. Fit increment lengths from the same sample or the whole public book. Permit validation to select one fit per role by emitted bytes then fixed identifier. Price a file-dependent selector explicitly. Freeze the grammar and tie order before opening either test. Any changes thereafter require a separate exploratory label.
* Compare sequential decoding, reset per block, a forced restart before an outlier and access within 64 and 256 original bytes. Charge a restart directory and every carried state. Verify decoding from checkpoints. Count actual replay for a full sweep and for a separate list of 128 uniform byte offsets per nonempty source, `random.Random(5440000+100*g+t)`. Compare complete reconstructible source bytes within 4,096 and 16,384 stored bytes. Use the same candidate files for each method and state whether files can be skipped. Show cold and amortized results. Do not mix a smaller stream with a free lookup table.
* A general compression claim requires beating **each** raw, standard and matched control on the aggregate of the eleven unplanted families separately on **both** test splits, cold, with a successful independent decode. For a conditional claim require the same on that family alone and state the law. Count ties as ties. For a coordinate claim hold records fixed and use a memory-matched linear competitor. For a search claim let both optimize from scratch. A mathematical separation can stand even if every test of practical benefit fails.

## Forecasts

1. The model transported freely through a permutation gives identical bits, even after joint search. A disagreement means stop and audit. The ideal conditional ring and rank prices add to the joint price.
2. On square persistence the advantage expected over the sign predictor should decrease against a linear predictor retaining the last nonzero displacement. Compare unshuffled, rearranged and equal-transition cohorts independently. Test whether a directional advantage survives conditioning on the last pair.
3. At least one fresh file changes its preferred retained frame when the access distance is tightened. Require a strict change, report ties separately. Expect the learned subtable to repay its address on the planted small-book law. Do not expect a general win.
4. Predict equal largest lists with different minimum menus on complete tuples. Test both hardwired and disclosed centres. After a single site is lost, test replacing the missing ordered observation with a phase or edge sample under both information orders. Count sites installed and readings actually requested.
5. The nearest disagreement, unbounded first-choice delay, five fixed windings and two-site ordered readings are solved pilot controls. For mixtures I expect a uniform comparison of partial path costs at common cuts to need a boundary term. Test adversarial commitment at several delays and a retrospective patch.

The [adopted obligations](../campaign54_compression.md#proposed-addition-on-resumption) also cover other shell geometries, the analytic interval bound, failure examples and transfers to existing searches. Register any further choices before their outcomes.
