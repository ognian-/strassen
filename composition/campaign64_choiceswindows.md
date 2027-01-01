# Windows known in advance, placements and bills still hidden

[Forecast](campaign64_choicesforecast.md) · [Bounded-preview theorem](campaign63_choicespolicy.md) · [Declared-window recursion](sixtyfour/choiceswindows.py) and [tests of the old failures](../artifacts/campaign64/choiceswindows.json) · [All minimal exclusions](sixtyfour/choicesall.py) and [symmetry classes](../artifacts/campaign64/choicesall.json)

A contiguous window, including its displacement bound, is given for **every** step in advance. Future unrestricted placements and bills are announced only as each step arrives. Require the original legal start and end, every visit and any compulsory bill. A billed interior step may be undone immediately for free. Through four jobs the exact criterion is still a **single comparator priority** preserving all bills, even for an arbitrary finite family of bills. The maximum size of a minimal failure is therefore six at four jobs. This extends the timing result for these sizes. Whether the converse holds at every size remains open.

## A backward game without inverse transitions

It suffices to study the stronger variant in which each visit satisfies *all* bills containing the unrestricted placement immediately, with no undos. Any such strategy serves the original dates. Conversely, after each announced window except the last, schedule one extra stationary test window $[0,1]$ of displacement one. It can be publicly scheduled in advance. Make the actual move unbilled and choose an applicable bill **after seeing the legal reply**, on the stationary unrestricted step. Every legal transition there is the identity even with undo. Endpoints already agree. This forces the intersection of bills. The intervening public windows do not tell the operator which unrestricted move is about to be made.

Write $G$ for legal placements and $F(x)$ for those satisfying every bill applicable at $x$. For each suffix let $D$ consist of unrestricted starts admitting an unrestricted completion to any legal endpoint, and $R(x)$ be all legal states that can serve every such continuation. At the empty word $D=G,\ R(x)=\{x\}$ on $G$. On prepending a public window with symmetric transition relation $A$, put
\[
  D'=\{x:A(x)\cap D\ne\varnothing\},\qquad
  R'(x)=F(x)\cap\bigcap_{z\in A(x)\cap D} A(R(z)).
\]
Here $A(S)$ is the union of neighbors of members of $S$. Drop entries outside $D'$. Different next placements may receive different legal replies. Waiting allows every legal $x$ to complete, and a word fails if $x\notin R(x)$ for such a start. This is a finite decision test at all sizes. For the same $D$ keep pointwise smaller relations when looking for failure. Monotonicity carries every later failure of a discarded relation to the retained one.

## The earlier single bill already fails

Number four-job placements lexicographically from zero. The [whole-word-safe bill 77862](campaign61_choicesboxes.md) still fails from 0123 with the following four announced moves, before inserting the three stationary tests.

| Move | Window | Displacement |
|---:|---|---:|
|1|0–3|3|
|2|0–2|2|
|3|0–3|1|
|4|0–2|2|

The two-bill family adding 4097 already fails on two copies of the second window. The [six lexicographic exclusions](campaign61_choicesboxes.md#a-word-forcing-the-entire-obstruction) fail with window indices $5,2,0,3,0,2$ in archive order. Every proper subfamily admits its corresponding map, as checked on all 64 choices. Announcing the placements too changes the single-bill answer to success by the [stationary expansion](campaign63_choicespolicy.md#reveal-the-route-but-withhold-the-bills). Changing that disclosure leaves the actual sixth-visit restriction on 539 intact. In particular undoing the sixth move of any of its eight shortest scripts still records that visit.

## Exhausting every family, including overlapping bills

For each illegal $x$ and legal $y$ mark all priorities taking $x$ to $y$. Forbidding this pair is equivalent in the stationary game to the single bill $\{x\}\cup(G\setminus\{y\})$. Any family excluding every comparator covers the priorities by these marked sets. Legal $x$ cannot exclude the map there. Choose an inclusion-minimal subcover. There are at most as many pairs as priorities since each chosen set has a private priority. Multiple pairs marking the same set are distinct placements to test but cannot both be indispensable.

For every minimal cover of the priority masks the verifier chooses every realizing pair at each position. It quotients only by a simultaneous renaming of jobs other than zero. This renaming preserves the whole alphabet of windows. The following counts are exact.

| Jobs | Pair families | Orbits | Failure words by length in orbits |
|---:|---:|---:|---|
|3|6|4|2 at two, 2 at three|
|4|1,410|252|2 at two, 1 at three, 103 at four, 94 at five, 52 at six|

At four jobs the respective family counts by one through six pairs are $6,12,560,576,192,64$. Every orbit has an explicit failed public window word. This is a bound on witness length, with stationary tests appended separately. It establishes necessity because the actual bills exclude at least those same pairs. Sufficiency follows from [prefix geometry](campaign61_choicesboxes.md#all-projections-are-forced-by-prefix-geometry).

The proof returns a question to [the reservation experiment](campaign64_choicesstock.md). There too one can simplify a large family by retention of undominated subsets. But the backward game shows why two identical-looking states need the same legal suffix domain $D$ before this operation is justified. In the reservation table, announcing which late date has actually survived carries information beyond its price.
