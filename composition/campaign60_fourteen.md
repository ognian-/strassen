# Fourteen boards with one lost bit

[LIX question](campaign59_shiftcaps.md#returning-the-neighbourhood-bound-to-fourteen) · [Forecasts](sixty/fourteen.md) · [Geometry of Context](context/README.md) · [Main evidence](../artifacts/campaign60/fourteen.json) · [Pivot evidence](../artifacts/campaign60/fourteen_pivots.json) · [Tests](../test_composition60_fourteen.py)

**The unrestricted price is still 24 or 25 bits.** One side of the assignment problem now disappears. For every relabelling at fourteen, once enough requests fit the odd addresses the rest always fit the even addresses. This holds through 22 boards. There are also exact answers for two restrictions and an improved physical construction.

* Any split into independently labelled nonempty groups costs **25** at fourteen. The corresponding restriction costs 14 at seven. At twelve a split into one board and eleven attains the unrestricted minimum **21**.
* Permitting only pairwise disjoint neighbourhoods at the used odd addresses costs 25 at fourteen. Their exact contribution at 24 bits, maximizing over all such installations, is **262,144** requests. This bound is attained.
* Overlapping the neighbourhoods gives a 24-bit table serving **4,534,661** of the 4,782,969 clients, including all 16,384 extreme clients. The remaining deficit is 248,308. No upper bound on the best unrestricted table follows from that deficit.
* In the [reliability control](campaign60_fourteen_alert.md), one extra bit before transmission says whether any of seven specified early positions will fail. Then 24 ordinary message bits suffice for **all** clients. With affine labels the alert must cover thirteen positions. With disjoint ambiguous neighbourhoods it must cover eleven. Counting the external bit brings the total back to 25.

The [common-parity proof and the twelve-board return](campaign60_fourteen_hall.md) include a pivot where advance knowledge of a single change of axes is worth one bit. [The installations](campaign60_fourteen_stars.md) use exterior products of three-bit indices to make the same positions work in several neighbourhoods. [The exclusions](campaign60_fourteen_bounds.md) use the opposite implication. Inside a request with seven Z entries, no actual corner belongs to three of the nearly full four-faces. This gives a sharp local duplication bound.

## Physical contract

Keep the [sixteen-site walk](campaign59_shiftcaps.md#two-choices-for-the-middle-service) on each independent board under inversion cap thirteen. A client wants its exact optimum on every board. In Q, rational recovery takes 32 paid swaps. In Z, integral recovery takes 33. In H, integral recovery after one lost reading takes 35. H losses are independent of damage to the message. The first sender knows the entire request, gives exactly $n+1$ bits before move five, then sends the balance after a predetermined move from 5 through 28. There is no feedback or free timing information. At most one message bit is erased, with position known to the reader.

The [physical replay](sixty/fourteen.py) checks the two Z routes. At zero take the Q word through move 28 and use the replacement $4,3,1,2,10$ for Z. At one use the H word and, for Z, stop after 33 moves. Both start with $0,1,3,2$. Their next moves are 10 and 3. The lower bound against *any* shared fifth move for Q and H uses [the earlier exhaustive exclusion](campaign57_crossing.md). The replay verifies the signed lattice at peak thirteen, including all 35 physical losses for H. Neither sender needs to know which reading might fail.

Write a ternary request as a face of the binary $n$-cube. Q fixes a zero, H fixes a one, Z is free. A binary corner in the face prescribes a legal movement prefix. Complete message histories must distinguish clients because the stopping lengths reveal all requests. Put

$$
 V=2^n,\qquad B=\lceil n\log_2 3\rceil,\qquad
 C=2^{B-n-1},\qquad D=3^n-VC .
$$

At least $B+1$ transmitted bits are needed by counting after one erasure. At this width every early word has $B-n$ late bits and at most $C$ usable suffixes because the erasure can fall there. At $B+2$ the even addresses alone suffice, for *any* chosen labelling. Split every face's unit demand uniformly among its corners. Each corner receives $(3/2)^n\le2C$. Hall's theorem gives an integral assignment. The code below protects it. For fourteen the values are $B=23,C=256,D=588665$.

## An exact test with just one matching

Consider any service population containing every extreme Q/H request. Give each extreme its early word. Distinct extremes require distance at least two since erasing their only difference would force one prefix to serve an incompatible pair. Thus the $V$ words are a whole parity class. Indeed an independent set this large in the $(n+1)$-cube accounts for every edge by regularity, and the cube is connected and bipartite. Complement one position if necessary, so the extreme words are even. Delete the parity position to identify each parity class with an $n$-cube.

Let $\pi$ send each even address to its extreme corner. This is a permutation. A request going to that address must contain its corner. An odd address $y$ has $n+1$ possible even neighbours after one early erasure, indexed in the projected cube by the closed radius-one ball $N(y)$. Define

$$
 L_y=\operatorname{hull}_{\rm face}\{\pi(x): x\in N(y)\}.
$$

Every request at $y$ must contain $L_y$. The restriction arises one erased position at a time. In the converse direction each damaged prefix is completed to even parity, and the resulting corner always serves. For an intact odd prefix choose any one of the neighbouring corners. Give each occupied word distinct seats numbered in $B-n-1$ bits and append the parity of the whole preceding message. At the second date the full word can be reconstructed after any erasure. This uses exactly $B+1$ bits and completes the actual movements.

For any allowed set $T$ of odd words let $\nu(T,\pi)$ be the largest assignment of distinct requests to these words, at most $C$ per word, respecting face containment. Equivalently it is the minimum over $A\subseteq T$ of

$$
 C(|T|-|A|)+\left|\bigcup_{y\in A}\{F:F\supseteq L_y\}\right|.
$$

The first term caps the addresses outside $A$, the second counts clients available to $A$. Equality follows from the bipartite matching cut, or by following alternating paths from the underfilled words. The [native verifier](sixty/fourteen_seats.cpp) builds every allowed edge for each stated population. In the last search every neighbour of a reachable word is assigned to a reachable word, and all unreachable words are full. The verifier checks this and reads every purchased face back from its ternary digits. The archive gives the number of reachable words and the size of their request union as the two entries of the cut.

**Theorem.** For $1\le n\le22$, for every such $T,\pi$, the largest service population at $B+1$ containing all extremes, with this labelling, has size

$$
                 VC+\min\{D,\nu(T,\pi)\}.
$$

The upper bound follows from the two seat counts. For attainment take any legal opposite assignment of the smaller number. The [even-address theorem](campaign60_fourteen_hall.md) fills every even seat from the remainder while keeping all extremes. In particular at fourteen one need only reach $\nu\ge588665$. There is no additional global feasibility condition on the clients left over.

One can also defer choosing $\pi$. Suppose a designer first proposes distinct odd clients and addresses. At each even vertex intersect the faces proposed at all its odd neighbours, using the whole cube for an empty list. A permutation exists precisely if those intersections admit distinct representatives. This is a second way to search. It separates the **geometry of the addresses** from the automatic final seating step. Pairwise agreement alone need not supply distinct representatives.

## What the actual tables serve

The first address column counts deliberately installed opposite words. The next columns measure their distinct eligible clients and their optimum after the 256-seat cap. Then restore **all** other odd addresses of the very same permutation and solve again. In all seven cases the union size stayed unchanged when the remaining words were admitted.

| Installation | Chosen odd words | Distinct eligible | Assigned to chosen words | Assigned using all odd words | All clients served at 24 bits |
|---|---:|---:|---:|---:|---:|
| Parallel four-faces | 1,024 | 59,049 | 59,049 | 59,049 | 4,253,353 |
| Varying axes, disjoint | 1,024 | 311,138 | 262,144 | 262,227 | 4,456,531 |
| One additional syndrome | 1,152 | 323,039 | 294,912 | 295,096 | 4,489,400 |
| Two, fixed edge direction | 1,280 | 291,921 | 291,921 | 291,921 | 4,486,225 |
| Two, varied edges | 1,280 | 315,106 | 315,106 | 315,106 | 4,509,410 |
| Two, duplicated vertex bits | 1,280 | 337,258 | 327,680 | 328,073 | 4,522,377 |
| Three, exterior product | 1,408 | 340,357 | 340,357 | 340,357 | 4,534,661 |

The disjoint installation gives a counterexample to treating union as capacity. When every odd word is admitted, its 15,360 additional words can serve only **83** clients between them. The 1,024 initial words can serve at most 262,144. Both terms of this cut are attained even though 311,138 different clients are eligible. In the last installation, every eligible client can be seated.

The [disjoint upper bound](campaign60_fourteen_bounds.md) of 1,024 addresses is independent of the labelling. Thus 4,456,448 is exactly the most clients possible when all used odd neighbourhoods must be disjoint. The 83 extra clients in the fourth numerical column of the disjoint row already require dropping that rule.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

* A matching obligation about physical continuation rights turns into a question on the size of a union of families of faces. The extremal binary-integer order proves that **every** small enough selection leaves enough clients for the even words. Conversely the 83-client cut shows why an incidence search must retain multiplicities even when the visible union never changes. Return that cut to the [installed windows](campaign60_instruments_windows.md) by imposing a separate usage cap on each reused name. In the other direction, test whether forced identifications on tight subsets can reduce the distinct-representatives search here.
* The [exterior-square calculation](campaign60_horizons_integral.md#the-exterior-square-test) suggests tracking three simultaneous pairings. In the new construction these pairings describe exactly what changes at one toggled pair of positions. Returning from the installation gives an obstruction to adding a fourth syndrome even with nonlinear readouts. Next allow a different triple of high axes per *primary address*, keeping the literal capacity and erasure tests.
* [The pivot return](campaign60_fourteen_hall.md#one-undisclosed-change-of-axes) changes just two leaves of an installed partition. The two surrounding tables both serve all clients. Choosing their odd clients before learning which table will be used loses the advantage. Test the same timing change on the two optimal [angular assignments](campaign60_planar_angle.md), then ask whether late disambiguation can recover any of those 55 missing reservations here.

## Reproduction

From the repository root with the archived dependencies and a C++17 compiler, run the following. Both passages through each of the three panels gave byte-identical evidence.

```bash
python -B -m composition.sixty.fourteen --out /tmp/fourteen.json
python -B -m composition.sixty.fourteen_pivots --out /tmp/fourteen_pivots.json
python -B -m composition.sixty.fourteen_alert --out /tmp/fourteen_alert.json
python -B -m unittest test_composition60_fourteen
```

## Research omissions and constraints

### Policy restrictions

None affected the erasure experiment.

### Interrupted investigations

A short physical import and replay probe hit its 0.65-second cap. A test pilot likewise hit its 0.9-second limit. Both full paced replays and both paced test runs subsequently finished. An initial alert archive export used a scalar key for a tuple and was corrected before the two clean passes. The exploratory arithmetic probes also needed a corrected minus sign and an out-of-range binomial guard.

### Mathematical obstacles

The 24–25 interval remains open with arbitrary joint labellings. The construction leaves 248,308 clients outside its best installed table. Its cut is specific to that permutation. The first three failed dyadic tests at 23 boards do not disprove automatic seating there. The four-syndrome exclusion keeps the slot layout and the three tests per primary syndrome.

### Technical limitations

A preliminary byte counter wrapped at high multiplicity. For example it reported 340,418 eligible clients in the last design. A widened counter, the independent assignment verifier and a direct set count give 340,357. The stored evidence uses the verified count. A separate exploratory equal-split and greedy comparison at two seeds and final supports of four through seven axes gave incomplete seatings in some cases. Those were lower witnesses only. The final calculations solve the stated integer assignments exactly. Full permutations and flow assignments are regenerated by the sources. The archive retains the totals, layer counts, cuts and the actual pivot sequence.

### Scope deviations

The common reservation deadline, the independent block rule and the extra reliability alert are controlled interventions. The original controller can choose any permutation and does not have to reserve a batch before learning a changed installation. The original sender has no reliability signal. The least coverage in the nonlinear alert control remains open. Partial service counts include every extreme client and maximize the rest. No success on a partial population is counted as a proof of the required 24-bit controller.
