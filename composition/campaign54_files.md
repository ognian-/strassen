# Whole files, restarts and the price of selecting a representation

**The ranking depends on the access promise and what is being maximized.** Native XZ has the smallest sequential aggregate among individual methods on both unplanted tests. With a 64-byte replay limit the fitted subtable beats every single standard codec and raw. Giving the conventional controls the same right to pick a method per file reverses that aggregate comparison. Even then the subtable can recover more source bytes from a fixed storage budget. The [five-byte reversal](campaign54_fileturns.md) explains why directed transition counts alone cannot settle the choice of frame.

## Evidence and contracts

[Source registration](fiftyfour/compression_plan.md), [file protocol](campaign54_fileplan.md), [book options](campaign54_bookplan.md) and [motion options](campaign54_motionplan.md) preceded opening the two tests. The [generator](fiftyfour/_files.py) reads repository files at the registered revision. The [manifest and prices](../artifacts/campaign54/filetrial.json) cover every split's digests, the exact settings, 80 test streams including rearrangements, and 20 standard or raw methods on each. No source digest spans two splits. The 34 original test files contain 97,206 and 87,189 bytes by split. The 80 inputs contain 417,936 bytes in total. Files from the same project may share conventions.

The [standard writers and readers](fiftyfour/_filecontrols.py) produce ordinary native streams, and also the registered six-byte wrapper with independent encoded chunks and four-byte offsets after the first. The raw wrapper uses direct indexing. Each decoder checks a complete sweep and 128 independent lookups per source, with a new expansion from the designated entry at every request. The [benchmark](fiftyfour/_filebench.py) verifies the bytes before recording scores. The [panel](fiftyfour/filetrial.py) checks lookup and directory costs by a second calculation. Stream digests cover four-byte big-endian size followed by bytes for each output in generation order. Unframed raw is usable under all access promises.

The [comparison](fiftyfour/filereport.py) joins the three price panels on the exact same keys. It checks every book and motion selector against its individual methods including the amortized alternatives. See [book receipts](../artifacts/campaign54/bookfiles.json), [motion receipts](../artifacts/campaign54/motionfiles.json) and [totals, individual rankings, ties and retrieval subsets](../artifacts/campaign54/filereport.json). A price is a complete emitted byte count. Cold includes signalled profiles. Amortized assumes the specified profiles already installed by agreement and retains the selector bytes. Both assume the executable decoder and public tables available. Times and working memory are separate.

## Eleven unplanted originals in each test

The table gives cold stored bytes. Native standards are shown for sequential reading. The restart columns use the wrapped versions. Sequential wrapping adds exactly 66 bytes to each native aggregate.

| Method | Test 2 sequential | Test 3 sequential | Test 2 at 256 | Test 3 at 256 | Test 2 at 64 | Test 3 at 64 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Plain | 72,636 | 62,613 | 72,636 | 62,613 | 72,636 | 62,613 |
| Framed raw | 72,702 | 62,679 | 72,702 | 62,679 | 72,702 | 62,679 |
| Gzip | 31,032 | 29,546 | 48,357 | 43,636 | 80,473 | 70,726 |
| Bzip2 | 31,710 | 30,402 | 59,753 | 54,967 | 106,022 | 94,083 |
| XZ | 30,420 | 29,532 | 62,222 | 55,554 | 126,854 | 110,462 |
| Zstandard | 31,318 | 30,301 | 47,590 | 42,836 | 74,349 | 65,302 |
| Learned | 66,245 | 56,588 | 67,442 | 57,622 | 71,126 | 60,841 |
| Book selector | 65,941 | 56,310 | 67,127 | 57,333 | 70,798 | 60,531 |
| Motion selector | 72,935 | 62,178 | 74,051 | 63,137 | 77,507 | 66,139 |
| Wrapped conventional selector | 29,354 | 28,577 | 45,926 | 41,426 | 67,702 | 59,312 |

**The last row is a supplementary matched control.** The conventional encoder can try the four wrapped codecs and wrapped raw, retaining the smallest complete stream. Every selected stream already includes its own distinct codec and access bytes, with a common reader. There is no unpriced switch. It pays the computation of trying all five. This stronger check matters at 64. On test 2 the conventional selector pays 2,113 bytes on the repeated word while Book pays 4,481. On sparse incidence the positions reverse, 4,101 versus 2,422. Quoting only a win over individual methods would obscure this selection effect. The aggregate evidence does not support a general geometric compression claim.

Amortized Book totals at sequential, 256 and 64 are 65,151, 66,345, 70,038 in test 2 and 55,452, 56,479, 59,673 in test 3. It still loses to the matched selector on both aggregates throughout. The fitted subtable accounts for nearly all of Book's advantage over unfitted methods at 64. The best individual cold rows at 64 on sparse incidence and the harmonic records are both Learned in both splits. Their respective prices are 2,422 and 7,215 in test 2, then 2,408 and 6,526 in test 3. These are conditional results on these particular files under these restart settings.

### Planted laws and rearrangements

* On the planted 6,544-entry book the joint linear rank wins among individual methods at all three access levels, starting at 1,989 and 1,987 bytes sequentially. On its regular-grid control the grid row wins, starting at 2,192 and 2,195. The margins over the next distinct price there are only four and five bytes. On the first-32 law Bzip2 wins sequentially. Learned wins with either restart requirement.
* Across the three planted book files the sequential Book prices 6,067 and 6,070 persist under whole-record shuffling. Byte shuffling raises them to 9,466 and 9,491. Restarting at 64 introduces a small difference even under record shuffling, from 6,908 and 6,911 to 6,910 and 6,914.
* All three planted movement laws prefer standard codecs sequentially and at 256. At 64 the square wins on both square laws and the signed line wins on its own law on each test, optimizing every model separately. Joint motion prices at 64 total 5,979 and 5,986 on these originals, 7,908 and 7,901 on same-transition trails, and 9,178 and 9,158 under byte shuffling.
* Holding the full directed pair table and both endpoints fixed changes between 1,636 and 2,405 three-letter occurrences by count in each of the six registered rearrangements. The ideal empirical costs of order zero and one are unchanged. At order two the increases run from 2,676.750 through 5,354.738 bits. These diagnostics give contexts their empirical law for free. They are separate from the emitted counts and the [exact uniform analysis](campaign54_fileturns.md).
* There is one strict change to the best motion model among all 80 inputs. In the byte shuffle of the planted book in test 3, square versus fixed costs 3,562 versus 3,563 sequentially, 3,638 versus 3,636 at 256 and 3,868 versus 3,856 at 64. No original file has disjoint sets of winners. Among the 40 inputs per split, 24 and 24 have multiple cheapest models sequentially, 24 and 25 at 256, 26 and 25 at 64. See the [retention analysis](campaign54_motion.md).

## Retrieval changes the comparison

At each limit choose a subset of complete original files, with no duplicates, for each method separately. The application supplies the identities of requested files. No directory of file names is assumed to be part of the streams. Exact choices maximize recovered bytes, then minimize stored bytes, then the subset mask. The computation discards a partial set when another set using the same prefix costs less and recovers at least as much. All remaining files are available to both. The [test](../test_composition54_files.py) independently verifies all 1,664 witnesses by splitting each instance in half and enumerating both lists of subsets.

Each entry gives reconstructed bytes for the eleven unplanted requests at the two budgets. All figures below are cold.

| Method | Test 2 at 4,096 | Test 2 at 16,384 | Test 3 at 4,096 | Test 3 at 16,384 |
| --- | ---: | ---: | ---: | ---: |
| Plain | 4,095 | 16,380 | 4,096 | 16,384 |
| Native XZ | 29,611 | 56,322 | 24,103 | 48,550 |
| Wrapped selector, 256 | 8,190 | 36,093 | 8,192 | 32,295 |
| Book, 256 | 4,095 | 19,230 | 4,096 | 20,195 |
| Wrapped selector, 64 | 4,095 | 19,230 | 4,096 | 18,360 |
| Book, 64 | 4,095 | 19,230 | 4,096 | 20,007 |
| Motion, 64 | 4,095 | 16,380 | 4,096 | 16,384 |

At 64 on test 3 the book selector has the larger aggregate cost. It nevertheless retrieves 20,007 bytes of incidence, digits and harmonic records in 16,007 stored bytes. The conventional selector uses 16,009 to retrieve 18,360 bytes from the repeated word, text and digits. Test 2 ties in recovered size. Sharing installed fits leaves both Book recovery totals at 64 unchanged for the eleven. It raises test 2's recovered bytes at 256 from 19,230 to 20,692. The [archive](../artifacts/campaign54/filereport.json) includes the seventeen-file results separately. For example, with 4,096 stored bytes and 64-byte replay, motion can retrieve two planted files in each test while Book and the conventional selector each retrieve only one.

## Actual access and resource costs

For the unplanted aggregates a complete sweep visits 72,636 and 62,613 source bytes. Across 1,408 independent reads per split the raw reader touches 1,408 bytes. The sequential standard readers expand 9,297,408 and 8,014,464. Restart at 256 reduces the work to 359,972 and 360,013. Restart at 64 visits 90,095 on each split. The full selected chunk is charged including any suffix past the requested byte. These are counts of source bytes visited, separate from compressed bytes fetched, instruction counts or device latency.

[Two local measurements](../artifacts/campaign54_filetimes.json) accompany the deterministic receipts. Each codec family ran in its own fresh interpreter over the 80 test inputs. Within each family a fresh encoder handles each file or independent chunk. No training or persistent decoder table is required by these standard formats. The timing records give the first call and total separately. For sequential native and all wrapped modes, the total includes input materialization into a stream, complete expansion and comparison, plus separate timing of the 10,240 cold reads. The figures below illustrate the 64-byte mode. Columns for writes, sweeps and reads are elapsed seconds in the first measurement. The last two columns give separately traced allocations in bytes on the longest input, including temporary objects and materialized results.

| Method | Write | Sweep | Reads | Write peak | Sweep peak |
| --- | ---: | ---: | ---: | ---: | ---: |
| Framed raw | 0.00030 | 0.00059 | 0.0061 | 33,837 | 35,072 |
| Gzip | 0.471 | 0.148 | 0.242 | 316,741 | 102,011 |
| Bzip2 | 0.525 | 0.347 | 0.551 | 7,572,000 | 66,335 |
| XZ | 57.473 | 0.254 | 0.406 | 97,660,723 | 8,486,137 |
| Zstandard | 0.036 | 0.178 | 0.291 | 45,036 | 66,335 |

The second XZ write took 56.925 seconds. The high cost here includes initializing thousands of independent preset-6 streams. The time receipts also give process high-water KiB before the family starts and after all modes. Peaks over all five workers range from 23,944 to 37,440 KiB across both measurements. Process high water includes the interpreter, sources and shared libraries. The allocator tracer may miss native allocations and count large reservations whose pages are never resident. It does not isolate a compressor's internal tables. Reader and writer comparisons with the project grammars must also account for their distinct languages, installed tables and temporary search space.

## Scope and next test

The experiment uses small files, four generated variants of each law across fit, validation and two tests, and closely related repository files. A marginal price with preinstalled profiles assumes an agreement that would itself need pricing in other applications. A restartable native format here means independent members with the stated offset directory. The experiment leaves open better native seek arrangements, hardware cache behaviour, generalization to independent corpora, and mixed-format portfolios across the two project grammars. The standard selector and exact fixed-transition calculations are supplementary controls.

The next prospective comparison should give both the conventional and project encoders a common finite table budget, read contract and paid file selector, then freeze independent files from new sources. Ask for the complete curve of recoverable bytes against storage, with checkpoints and installation also selected under that budget. Feed the exact reversal examples back into the state-merging search. Conversely, test whether the minimum observations from that search can certify a preferred frame when only part of the turn table is known.
