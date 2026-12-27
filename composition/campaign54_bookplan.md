# LIV · Forward book grammar before the file tests

Use [the registered file splits and baselines](fiftyfour/compression_plan.md). M0 is the common raw framing. Keep the [uniform pilot](campaign54_bytebook.md) unchanged. Use only its forward 32-name alphabet and 6,544 supplied entries. Freeze this grammar before opening tests. All records reset completely, including both sides of any outlier.

**Header and restarts.** Four big-endian bytes give uncompressed length. One byte gives a row below, one gives $12s+4e+w$ for $s=0,1,2$ (sequential, 64, 256 original bytes per chunk), $e=0,1,2$ (gamma, flag, fitted), $w=0,1,2,3$ (one, two, four bytes, mixed). Learned transmits 32 zero-based public product ranks in 13 bits each. Then if fitted, send the named count in six bits, then each named correction in 16-bit two's complement, then six-bit canonical Huffman depths in the same order with escape last. Use high bits first, pad setup to a whole byte with zeros. Next send a four-byte unsigned byte offset from start of payload for each chunk after the first. Each chunk ends with minimal zero padding. Amortized accounting shares the two setup fields by prior agreement and still pays both selector bytes. Charge cold lengths for primary comparisons.

**Records.** In mixed mode prefix each record with `0` for four, `10` for two and `11` for one byte. Always pay `0` plus literal data or `1` plus address then correction. Words are big-endian. Fixed-mode incomplete tail bytes go verbatim without tags. Every address except rows 4 and 15 begins with `0`, `10` or `11` for tuple length one through three. Use truncated binary ranks starting at zero, shorter words first. Huffman ties go by creation order after initializing in increasing symbol order. Use canonical words by length then increasing symbol.

| Row | Name | Address after any length field |
| ---: | --- | --- |
| 1 | M1 | Each prime value in eight bits |
| 2 | M2 | Each zero-based label in five bits |
| 3 | M2rank | Colex rank within length, $\sum_j\binom{i_j+j-2}{j}$ on one-based labels |
| 4 | M2joint | Same plus counts of all shorter lengths, rank within entire book |
| 5 | M3 | First zero-based label in five bits, then positive gamma of one plus each gap |
| 6 | M3huff | Same first, then Huffman gaps trained by counting all gap occurrences in the public book |
| 7 | M4 | Huffman word for the sequence of changes of absolute square ring from label one by its population at that length, then truncated full ring offsets |
| 8 | M5 | Same observations as M4, then a single truncated lexicographic rank within legal tuples of that length and observation |
| 9 | M5hex | As M5 with hexagonal shells |
| 10 | M5tri | As M5 with triangular shells |
| 11 | M5local | As M5 with local square distances from previous point |
| 12 | M5perm | As M5, values reversed in product order |
| 13 | M5simplex | As M5, values one plus joint colex rank |
| 14 | M5grid | As M5, values $1+10i$ at zero-based product rank $i$ |
| 15 | Learned | Five-bit index within transmitted subtable |

**Corrections.** Ordinary signed gamma codes $2d+1$ for $d\ge0$, $-2d$ for $d<0$. Flag uses `0` at zero, otherwise `1` then gamma of $2d-1$ for positive $d$ or $-2d$ for negative $d$. For fitted use the named code if present, else escape plus ordinary signed gamma. Fit once per family using only its original training file, pooling all full aligned words at all three widths. Assign nearest value, smaller on ties. Learned takes the top 32 by frequency then product rank including zero frequencies. Refit nearest corrections on actual assigned values. Take up to 32 observed signed 16-bit errors by descending count, smaller absolute value then smaller signed error. Huffman weights are counts plus one including escape for remaining errors. Uniform calibration fits separately on the whole aligned two-byte census. Validation is observational.

**Selection.** Within each chunk minimize bits, then wider immediate record, literal first on a tie, else least absolute correction then smaller assigned value. Across options within each restart class take fewer emitted bytes, then lower unpadded bit cost including setup, lower mode and lower row. Keep tied option sets by rounded cost and a way to regenerate tied record paths. Book is the envelope of rows 1–15. Decode each cold row winner. Measure full sweep and independent lookup replay, including the chunk for bounded access. Timing and actual peak memory stay in sidecars.
