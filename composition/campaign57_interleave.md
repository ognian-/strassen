# A delay cost growing with the number of independent boards

[Design](fiftyseven/walltest.md) · [One board](campaign57_crossing.md) · [Extended traversal](fiftyseven/_crossing.cpp) · [Block calculation](fiftyseven/interleave.py) · [Exact words and tables](../artifacts/campaign57/interleave.json) · [Tests](../test_composition57_interleave.py)

Use $n$ copies of the sixteen-site line at cap thirteen. A move acts on one board. Moves on different boards can be interleaved freely. One request governs all boards. With advance notice the prices are $32n,33n,35n$ for rational (Q), integral (Z) and integral with any one erasure (H). One erasure anywhere forces the one-loss condition on **each** board because the rows of the other boards have zero projection there.

What happens if the common request is learned only after $32n$ moves?

| Clients | Last free disclosure | Least worst excess at $32n$ |
|---|---:|---:|
| Q and Z | $28n$ | $\lceil4n/9\rceil$ |
| Q, Z and H | $4n$ | $\lceil7n/9\rceil+\mathbf1_{n\equiv9\bmod18}$ |

In particular the penalty for $n=9$ with all three clients is eight, despite a continuous lower bound of seven. A simple product of independent last-minute decisions costs nine. The possibility of choosing **which board** should overrun an advertised price matters.

## Local calculation

Let $\alpha_j$ be the greatest length of a prefix of some optimal Q word that can also be followed to service H for at most $35+j$ moves. For the two-client calculation use Z and $33+j$ instead. For Z the values are 28 and 32. For H the following bounds suffice.

| Excess $j$ | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| Greatest possible common prefix | 4 | 4 through 10 | 18 | 22 | 32 |

The endpoints are [the first deadline](campaign57_crossing.md) and [the seven-step continuation](campaign57_insured.md). For the three new upper bounds test prefixes of lengths 11, 19 and 23 respectively. The 384 normalized Q words retain all possible linear seams. To merge two prefix tests it suffices to have the same counts of each swap and the same order on every pair sharing a site or an observation gate, up to a circle symmetry carrying the possible seams. These data describe the partial order on occurrences. Adjacent exchanges of independent letters leave the physical endpoint and the multiset of answers unchanged, up to the induced coordinate transformation. So the two *already legal* histories have the same available continuations. This test asserts no permission to carry out the exchanges through an illegal intermediate height.

The suffix traversal uses the [cap-aware rule](campaign57_crossing.md) and the binary relation test. At a binary success it also checks the span after each deletion modulo small odd primes. For a full-rank matrix there is a spanning list after deletion of row $i$ just when some relation has nonzero coefficient at $i$. Testing the union of supports of a basis of the relations suffices. Failure at a prime eliminates that **current** success, leaving longer suffixes in the search. At 22 moves and allowance 38, six binary completions fail at three. The surviving word passes every integer deletion test. For each lower witness at 18, 22 and 32 we verify a Q word, a Z completion by 34 and all deleted Hermite forms for H. A cheap Z continuation for each is needed for simultaneous attainment.

**Update at close.** The [five-move certificate](campaign57_earlycaps.md#five-early-choices-at-one-extra-move) raises the lower endpoint in the second column of excesses to five. The proof below applies to the whole earlier interval.

## A general allocation identity

Let $E\le n$ be the allowed excess on **each aggregate price**. The longest common prefix, capped at the shortest advertised price when asking the disclosure question, is given before capping by
\[
 K_n(E)=33E+\max\left\{\sum_{\ell=1}^{n-E}\alpha_{j_\ell}:
                  j_\ell\ge0,\ \sum_\ell j_\ell\le E\right\}.
\]
An empty sum is zero. Higher $j$ may be truncated when $\alpha_j=32$.

Indeed, select a Q completion of the shared prefix. At most $b\le E$ boards take more than 32 moves in it. Their prefixes together account for at most $32b+E$ moves. On every other board the local prefix has an optimal Q completion. Allocate to those boards the actual excess on the other client (H or Z), of total at most $E$. Each contributes at most $\alpha_{j_\ell}$. Discard any $E-b$ of these terms at cost at most 32 per term. This gives exactly the displayed upper bound. The argument permits adaptive placement of the expensive boards.

For attainment commit $E$ boards through the 33rd move of [the combined word](campaign57_crossing.md). Stop there for Q and Z, or finish at 35 for H. Assign the remaining boards the indicated common prefixes. For the three-client problem the zero-excess prefix also serves Z at 33. At most $E$ positive-excess boards need the extra Z move, and all have a completion by 34. This pays each aggregate bill. Taking any prefix of this schedule works for earlier disclosure.

For two clients this gives $28n+5E+4\min(E,n-E)$, proving the first row. For three clients $\alpha_j\le4+7j$, with equality at $0,2,4$ and strict inequality at $1,3$. Thus $K_n(E)\le4n+36E$. To attain the late price put $E=\lceil7n/9\rceil$, $m=n-E$. If $E\ge4m$, saturate all $m$ boards at 32. If $E<4m$ is even, distribute it in twos and fours for equality. If odd, $E\ge3$ in this case. Use one three and distribute the rest in twos and fours, losing exactly three moves from the upper bound. If $9\nmid n$ the rounding slack is at least four. If $n$ is an odd multiple of nine, the upper bound has zero slack and equality would require **an odd sum of even expenditures**. One more unit of excess suffices by the even construction or saturation. The capacity at zero gives both free deadlines.

## Three senses of sharing a defect

After a Q optimum on each independent board the missing quotient of the row lattice is $\mathbb F_2^n$. If arbitrary integral linear combinations may be stored, a single additional sum of $n$ odd rows buys the diagonal class $(1,\ldots,1)$. It serves a request for the sum of the $n$ unknown vectors. A request for each vector separately needs $n$ independent classes. Restricting to single-board readings forces $n$ purchases even for the sum, since each summand is needed in its own projection. At the actual 14 possible orders the first useful odd row costs two swaps on each board. Computing the combined reading at those positions still requires all $2n$ movements. It changes the number of stored answers.

For a **promise** that all unknown vectors are identical, one local odd reading suffices. If the combined reading is purchased instead and all summands have odd class, its class for the shared unknown is $n\bmod 2$. At even $n$ it buys nothing. This distinction between diagonal input, diagonal requirement and independent recovery precedes any price calculation. The [single ring construction](campaign57_wallpairs.md) realizes a different source of a shared parity on growing dimension.
