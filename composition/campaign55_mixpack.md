# LV · A message that changes which rows to read

[Prediction](fiftyfive/instruments.md) · [LIV bill](campaign54_packing.md) · [Algorithm](fiftyfive/mixpack.py) · [Subset minima](fiftyfive/_mixpack.cpp) · [Exact prices](../artifacts/campaign55/mixpack.json) · [Tests](../test_composition55_mixpack.py)

At unit prices a single separation question followed by receiver tests improves the better pure strategy on four of the original cases. The prediction miscounted the original grid. Five pool sizes times four inspection budgets give **twenty** cases. We kept all twenty, including the four size-two controls with no nonconstant possible question.

| $n,t$ | Better pure | With a first question |
|---|---:|---:|
|5,5|28,692|28,677|
|7,4|48,236|47,888|
|7,5|56,452|55,832|
|9,5|87,778|87,764|

At $(9,5)$ ask whether the ordinary distance between the missing second candidates belongs to $\{3,5,6,7,8\}$. A yes starts the receiver at row 1, a no at row 4, numbering from zero. The initial question costs 1,836 responses and eight setup bits. The entire tree takes 5,508 responses and reads, with 173 setup bits. Across the 456 wrapped records its service charges are 25,028 for internal sorting, 15,263 in complete inspections, 21,857 in partial inspections and 19,935 in fallback. The pure scan spends only 4,335 reads and 95 setup bits but 83,348 on service. Asking the same question without an adaptive follow-up would miss the saving.

## Exhausting the decision class

Keep the [original literal service model](fiftyfour/_pack.py). Hidden pool names force a common order per leaf over every pool. A leaf pays $1+\lceil\log_2 n!\rceil$ bits, a receiver node $1+\lceil\log_2 n\rceil$. Sender nodes partition the $r$ remaining distance classes, using $r$ bits including the flag by fixing a side for one class. The protocol family and line or circular convention are agreed, with no price for training, table indexing or sender inference. The two pure instruments allow arbitrary depth. The mixture requires a nonconstant first binary question then only receiver tests, with early stopping throughout.

For a mask of pairs use the minimum over all permutations **after** adding its entries over all pools and pairs. At size nine this uses 362,880 orders for each of 32,023 reachable receiver masks. The native kernel subtracts per-pair minima, bounds the total excess by the sum of per-row maxima before accumulation and restores the offset. Partition each mask on every nonconstant length read. Add the setup and the charge for all visits to the two child optima, comparing also the leaf. The same induction works for pure disclosures using every subset of remaining classes. Trying every first question against the receiver values concludes the proof. A whole-pair unrestricted oracle still beats one order per pair by 18 at $(5,2)$ and 22 at $(9,2)$.

We price both traffic types at $p$ or keep disclosures at 1 and vary the read price $p$. Each fixed strategy gives an affine line. Optimize at zero and in the minimum-traffic limit. At the intersection of two candidate lines either they are optimal or a lower line splits that interval recursively. Affinity proves the stopping rule, with ties to lower traffic. Intersect the two resulting subdivisions and solve the strict linear inequalities on each piece. In the archive `weights` follows that tariff order. `gain` lists both endpoints then their inclusion flags. `unit` lists pure and mixed strategies as traffic, intercept, installation, mode, tree and literal bill, with sender masks in lexicographic pair order. The intercept includes installation and any fixed-price responses. At some nonnegative price the mixture wins in 15 cases under common pricing and four with fixed disclosures. At $(9,5)$ the exact regions are $[0,1187/1173)$ and $(649/663,53/34)$ respectively.

## Exchange control

The [frozen seeds](fiftyfive/instruments.md) yield 32 eligible comparisons per perturbation. Permuting entire pools preserves the multiset. A common column permutation transports the service matrix but changes the available distance splits. The frozen mixture beats frozen pure 14 times and refitted mixture beats refitted pure eight times. The frozen mixture beats refitted pure five times. With columns permuted independently inside each pool the counts become 13, 12 and two. The improvement depends on what the sender can name. Repricing the actual service in reverse tests where transport of a representation ceases to transport its value. General interleaving, extra side information, and populations outside the original records remain open.
