# Returning a failed first choice to the release games

[The walk](campaign60_walkcells.md) · [LIX coalition prices](campaign59_retirement.md#4-a-price-of-waiting-that-survives-the-whole-game) · [Disclosure at retirement](campaign60_observations_dates.md) · [Code](sixty/walkcellsseats.py) · [Seat signatures](../artifacts/campaign60/walkcellsseats.json)

A messenger sees one of the $2^{11}$ surcharge masks in the grouped release game. Send one label. Disclose the game, choose the first legal seat, then **disclose the entire mask immediately after seating**. Each game retains its actual calendar, stock, displaced-name memory, objective, and time of announcing a possible second loss. Demand its full-information price exactly.

* If the game is already known to the messenger, one or two labels suffice, two being necessary in 24 games.
* With the game unknown to the messenger, **exactly three labels** suffice over all 148 games. LIX needed sixteen when there was no subsequent disclosure. The [first-retirement protocol](campaign60_observations_dates.md#1-two-messages-one-game) waits longer and fixes the game before encoding.
* If the messenger can only see a fixed list of binary linear measurements of the mask, the minimum rank is four. Among minimum-rank observers, two require three labels while another requires **five**. This changes the communication bill even though all three observers can answer every game in isolation.

## Which seats survive?

Let $S_g(t)$ be the set of base-minimizing first seats in game $g$ allowing the correct price after learning mask $t$. If the root price rises, all base-minimizing seats qualify. Otherwise retain just those at which the price stays fixed. The LIX unit-cost argument gives this rule and ensures that restricting to these seats loses nothing. If an assigned class contains any unraised mask then it forces a base seat, and if all are raised then every base seat works.

In 124 games the earlier archive gives a seat working on every mask. For the other 24 games rerun the [original min/max recursion](fiftynine/_retirement_union.py) only for the two shortest active calendars. Retain the whole truth table of every tied seat and verify its number of unraised masks against LIX. For every longer active stock, the two-copy release word is a prefix with the identical initial inventory. A player attacking the shorter calendar can still use the same attacks and then stop attacking. In the told version a reported future attack is still a valid attack at its original time, and reporting no second attack stays valid. Charges to date cannot decrease and the terminal type is unchanged. Hence every fixed-seat price is weakly increasing on extension. The identical seat lists, base prices and counts of costly masks in the archives imply equality of the actual bit sets by inclusion. This reduces 24 games to eight columns. Two repeat.

The controls 144 and 640 admit a common policy even without the later disclosure in all 148 games. On the ABBA stock with the hidden-move minimal costly mask 1888 one seat already works for every question, though five labels were necessary for a whole policy. These controls check both sides of the claimed timing distinction.

The active seats are 0, 8, 64. Use masks with respective weights 1, 2, 4 to encode their surviving sets. In every active column the only nonempty signatures are among $2,3,4,5,6,7$, and 2 and 4 both occur. Thus seats 8 and 64 suffice when the game is known, and some mask pair forces both.

| Column order | Calendar | Second loss | Objective | Masks giving signatures $3,5,6$ | Inclusion-minimal coordinate queries |
|---|---|---|---|---|---|
| 1 | ABABA | Hidden | Moves | 48, 136, 256 | 120, 240, 1928, 1968 |
| 2 | ABABA | Hidden | Names | 48, 168, 264 | 120, 128 |
| 3 | All repeated counts including one | Told | Moves | 272, 136, 384 | 48, 136, 160 |
| 4 | Same | Told | Names | 304, 168, 384 | 16, 128 |
| 5 | Two through six | Hidden | Moves | 48, 136, 256 | 112, 1288, 1328 |
| 6 | Two through six | Hidden | Names | No signature 5 | 16, 104, 1288 |

A coordinate query numbered $D$ returns the individual digits selected by that bit mask. Sufficiency means that every fiber admits a seat. Unions of individual survival sets within a fiber would give the wrong answer. Take intersections.

## A linear reading can miss a whole obstruction

In column 5 let the measurement kernel on the eight relevant digits be the span under XOR of 392 and 704. The mask bits of weights 1, 2, 4 are globally irrelevant and may also be discarded. For **every** pair of masks in any one fiber, there is a common seat. In particular each of the three nonzero differences $392,704,840$ preserves pairwise compatibility at every translation. Nevertheless one whole fiber is

| Mask | 584 | 136 | 256 | 960 |
|---|---:|---:|---:|---:|
| Surviving signature | 3 | 5 | 6 | 7 |

Its first three columns have empty total intersection. There is no seat even with complete subsequent disclosure. The twelve recorded triples on the eight digits with this property are exhaustive for column 5. A pairwise-compatible obstruction on three seats must include signatures 3, 5 and 6. Enumerate these triples and keep the ones for which every difference preserves every pair. No other column has one. In contrast, **every** failed pure coordinate observer in every column already fails on a pair. This corrects the prediction about coordinate submasks and isolates the difference made by a parity.

This is the discrete return of the [walk obstruction](campaign60_walkcellstriple.md). There, the third law forces a split that makes the other two first choices incompatible. Here the history at which no digit change occurs beyond that measurement still carries three competing seat requirements. Dropping seat 0 destroys the pair test itself since signatures 3 and 5 then have no shared seat.

## Communication after measurement

For any observed cell, intersect the seat sets separately in each of the six columns. One label must choose a tuple of seats, one per column. For the identity measurement three masks $136,784,1440$ already force distinct labels. The first conflicts with the second in column 1 and with the third in column 3. The second conflicts with the third in column 2. Three legal tuples covering all masks are the all-8 tuple, the all-64 tuple and
\[
                         (8,64,8,64,8,64).
\]
In fact the query $240$ suffices for precisely these three tuples. The archive gives a second three-tuple solution when the full mask is read.

To classify linear observers work on the eight bits of weights $8,16,\ldots,1024$. Each signature is constant when only the lower three bits change. If a rank-four observer on eleven bits were to spend rank on them, the effective rank after quotienting its output by their image would be at most three. This quotient must still be sufficient because arbitrary changes of those three bits leave the demands unchanged. So at the minimum rank one can classify kernels on eight bits.

A necessary condition for a kernel is that every nonzero vector in it give pairwise-compatible translates simultaneously in all columns. There are 39 such directions. Starting from the zero subspace, adjoin a direction only if every vector in its new coset survives. Deduplicate subspaces. This yields respectively 39, 108, 44, 3 and 0 candidates in dimensions one through five. Every one of the last three surviving four-dimensional subspaces passes the **whole** set test. Their full transmission prices are

| Kernel generators on eight digits | Equivalent observation | Minimum labels | Incompatible observed cells, named by least member |
|---|---|---:|---|
| 128, 256, 512, 1024 | Mask 120 | 5 | 8, 16, 32, 72, 104 |
| 8, 256, 512, 1024 | Mask 240 | 3 | 0, 16, 160 |
| 72, 256, 512, 1024 | Weights 16, 32, 128 and the parity of 8 with 64 | 3 | 8, 16, 160 |

For every row the certificate supplies a covering list of seat tuples and the indicated pairwise-incompatible cells. To find the list, delete coordinatewise weaker obligations, compute coverage for every one of $3^6$ tuples and combine distinct coverage masks. The two other inclusion-minimal coordinate readings, 1928 and 1968, have prices five and four respectively. Thus larger acquisition can cost more to encode if it changes the directions observed. Refining a given observation can never hurt.

A prospective test back on the walk is to change the two frequency intervals to oblique strips while retaining their count and the later correction. The price test must compare the *intersections* of feasible first channels on the resulting cells before taking their cheapest union. The rank-four examples show why separately charging measurement count and disclosure count can change which observer is optimal.
