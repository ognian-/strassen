# A broken hint before buying a lag or choosing a shelf

[Forecast](sixty/lag.md) · [Physical lag check](sixty/lag.py) · [Contact check](sixty/lagstock.py) · [Lag receipts](../artifacts/campaign60/lag.json) · [Stock receipts](../artifacts/campaign60/lagstock.json) · [Tests](../test_composition60_lag.py)

**Six ambiguous pairs of real interval records and six lost slots on the 1,430 instrument give the same six failures of a common decision.** Their prices agree for every number of substitutions and erasures on a binary hint. The agreement ends if the installer can add just one more action. Another way to break it is to charge nothing for requests already resolved.

Two returns extend the experiment.

* [Three overlapping five-way failures](campaign60_lagsections.md) give exactly the same common decisions on **all 64 subfamilies** of six positive Jones prescriptions and six further physical loss requests. They cost more to signal than any single one of the five-way failures.
* [Two warning dates](campaign60_lagwarning.md) have exact noisy prices on both signed Jones installations. Preserving the best early warning can consume the entire benefit of waiting. The [full price curve](campaign60_lagcurve.md) has one exceptional alphabet size and recovers the LIX pentagon from the optimal two-use decision.

## The decision date

A sender knows the request. Before learning it, the installer must choose one action from a binary word, allowing up to $f$ substitutions and $e$ known erasures anywhere on that word. Use fixed length, no feedback, arbitrary deterministic encoders and decoders. After committing, learn the request and perform the permitted correction. The signal cannot select the true member of an ambiguous pair. The sender knows only the pair. All clients consistent with a received word must admit the same action. Costs in bits below are **additional**, independent of physical measurements and any errors on them.

Write $D=2f+e+1$. Two sent words can give a common report precisely at distance less than $D$, by erasing differences and splitting the others between them. For three binary words, let $d$ be the largest pair distance and $m$ the number of columns on which they are not all equal. A common report exists exactly when

$$
d\le 2f+e,\qquad m\le3f+e.
$$

At every differing column one word is odd. Order the three counts of odd positions as $x\ge y\ge z$, so $d=x+y$ and $m=x+y+z$. Necessity follows by adding the mismatch budgets. If $z>f$, erase each count down to $f$. If $z\le f<y$, reduce the first two to $f$. Otherwise trim only $x$ to at most $2f-y$. In this last case switch from the surviving majority to the first word on its excess above $f$ odd positions. The other two counts stay within budget. This proves sufficiency, including $f=0$.

## The actual clients

Use [the 1,894 starts](campaign60_horizons_cyclic.md#earlier-discrimination-on-the-1894-true-starts) on the hidden-sign panel. The program rebuilds every length-fourteen word from its radius and start index. Quotient by rotation and global sign, keep the terminal product, then collect all four diagonal packets on lengths $0,2,4,6$. This gives 26 resolved classes and 34 ambiguous pairs. Only the sender sees the class before acquisition. Buy one mixed packet, then tolerate one transposition and one known omitted scalar in it. For now the permutation is disclosed before answering. A distance at least two on the fourteen reported lags is necessary and sufficient on an ambiguous pair. Packets touching length zero distinguish none of them.

Select one of stocks $0,1,5$ from [LIX](campaign59_sendstock.md). After the precise slot is disclosed, require repair by at most one contact. The [calculation](sixty/lagstock.py) reconstructs the actual residue map and checks every single and every required double contact on all sixteen stocks and all 776 obstructed slots. If the missing slot generates a cyclic quotient of order $g$, a contact is sufficient exactly when its residue generates that quotient. Here each displayed bin is a physical address witnessing that test. A dash means all five residues failed. The pair names are the least binary rotation representatives including sign reversal. The lag columns are distances in the order $24,26,46$, where $24$ abbreviates lengths $(2,4)$.

| Class | Pair | Distances | Slot | $g$ | Stock 0 | Stock 1 | Stock 5 | Added stock 12 |
|---:|---|---|---:|---:|---:|---:|---:|---:|
|35|1389,1461|0,4,4|44|462|—|1693|1534|1680|
|47|1691,1739|0,2,4|76|12|—|1642|1534|1694|
|20|827,883|6,0,4|137|6|1457|—|1560|1521|
|15|733,749|2,4,0|201|6|1441|1441|—|1521|
|41|1451,1709|4,2,0|288|6|1441|1441|—|1521|
|50|2411,2477|4,4,0|343|30|1441|1441|—|1680|

Choose one row from each refusal type to get $2\cdot1\cdot3=6$ minimal triples. Every pair shares an action. Every other ambiguous class accepts all three useful packets. On the full shelf population, the same three stocks still have disjoint refusal sets.

**Exactly $D$ bits** suffice on either population. Repeat a choice between any two actions. At length $D-1$ the three sent words for any minimal triple have a common report by the two inequalities above. This applies to every code, including ones assigning a different word to each client. Shorter lengths could be padded.

The same price applies to the [three walk laws](campaign60_walkcellstriple.md). Send the law label through this channel before the first common channel is fixed. Then allow the law-specific second decision. For the first action use, in order of the excluded laws A, B and C, the B,C channel $(.5,.5,.95)$, the A,C channel $(.5,.5,1)$ and the A,B channel $(.4,0,1)$. The replay checks the bounds with the actual refinements and the projection of all 38 physical prefixes. The converse uses the whole-parent obstruction there. It prices this three-law problem only.

**Reverse controls.** Stock 12 rescues all six displayed slots by itself. On the full population slot 10 rejects it. Those four stocks then give [the shorter four-choice code](campaign59_sendstock.md#four-choices-a-different-reason-to-use-a-code) for $f\ge1,e\le1$. On the interval population adding any of the other individual packets never helps. Authorizing *two* packets makes $24,26$ together universal with timely disclosure. Whichever of these two domains is used, a hint delivered after the purchase cannot repair a failed common choice.

## The extra price of buying nothing

Require the timely acquisition to cost exactly zero on each resolved class, one on every ambiguous class. This adds a client forcing the empty menu. The exact length becomes

$$
D+t,\qquad t=f+\left\lceil\frac{e+1}{3}\right\rceil .
$$

Normalize the empty client's word to zero. At length $D+t-1$ each ambiguous word has at most $t-1$ zeros. On a forbidden triple, $d\le2(t-1)\le2f+e$ and $m\le3(t-1)\le3f+e$. For $e\ge1$ choose three words whose disjoint zero sets each have size $t$. They fit since $2t\le D$. Their weights are $D$ and $m=3t>3f+e$. Assign one word per rejected packet and any of them to an unrestricted ambiguous pair. Every nonempty ambiguous report rules out at least one type, so buy its omitted packet. At $e=0$ use three ordinary words at distance $D$ from one another including the empty client's zero. Two nonzero words of weight $D$ with intersection $f$ fit in $3f+2$ positions. They name two usable packets.

For example, at one substitution and two erasures this costs seven bits, against eight to distinguish three unrestricted names. The shortened construction still charges all 56 diagonal scalars and the terminal answer separately.

## Late permutation disclosure changes the code problem

Keep the same classes and mixed packet prices, permitting repetitions. Now a single permutation exchanging two labels anywhere in the entire second purchase is disclosed **after** answering. One scalar is still omitted. Demand the individual minimum for each class. The replay compares all six physical packets and all multisets up to each minimum. If the initial distance exceeds five the two replies cannot collide, since two separate swaps repair at most four mismatches. Otherwise a histogram difference requiring two deletions on one side also excludes collision. The program checks distinct swapped records for the remaining nontrivial cases, including swaps of initially agreeing positions. A single deletion leaves one half unchanged, so both half-indexes suffice to retrieve all pairs to compare. In both histories the omitted address has to agree.

| Minimum packets | Classes | Underlying starts | A covering list of menus | Classes pairwise requiring different menus |
|---:|---:|---:|---|---|
|0|26|606|empty|0|
|1|20|776|$24$, $26$, $46$|4, 13, 26|
|2|13|456|$(24,26)$, $(26,46)$|15, 47|
|3|1|56|$(24,24,24)$|57|

The right column requires seven pairwise separated messages, six on the ambiguous classes alone. The covering list attains each number. Thus any binary protocol now pays the ordinary minimum length of a distance-$D$ code of that size. The distinction between a menu such as $(24,26)$ and a single length pair matters here.

For six and seven names respectively the lengths are

$$
\begin{aligned}
N_6(6q+r)&=10q+(0,3,4,6,7,9)_r,\\
N_7(4q+r)&=7q+(0,3,4,6)_r .
\end{aligned}
$$

Sum all unordered pair distances. A binary column separates at most 9 of 15 pairs or 12 of 21 pairs respectively. For odd distance append a parity bit before applying that bound. The resulting integer bounds give both tables. Use all ten balanced cuts on six names for distance six, or the seven nonzero linear forms on three-bit names for distance four. For the remainders use the three name bits, those bits with parity, the distance-four block punctured once, the whole distance-four block, or the distance-six block punctured once, as needed. For $D=5$ the two prices are nine and ten. This reversal depends on insisting on the minimum bill at each class. Buying the common $24,26,46$ menu everywhere avoids the signal and spends more packets.

## A decision that can be called in either domain

Suppose the sender knows both the lag class and the shelf request. Charge one hint before announcing which decision is needed. The decoder must be able to supply a safe action for either call. The same proof applies to requiring both choices at once. For equal types the earlier price $D$ holds. For independent requests all nine pairs of types occur. Write $n_2$ for the least bit length. Then

$$
 3f+e+2\le n_2\le\lceil3D/2\rceil,
 \qquad n_2=3f+e+2\quad(0\le e\le2).
$$

For the upper bound protect three distinct names by a distance-$D$ code and use a diagonal pair of actions with a label avoiding both forbidden types. Use $\lfloor D/2\rfloor$ copies of the three singleton splits of the names and, for odd $D$, two distinct extra splits. This also proves optimality among schemes restricted to the three diagonal action pairs, since each pair is forced by one mixed client and any column separates at most two pairs of names.

For the lower bound erase $e$ fixed coordinates. On the nine senders join two vertices if their remaining words have distance at least $2f+1$. Any three cells meeting all rows, or all columns, must contain an edge. Otherwise all three pair distances are at most $2f$ and $2m$ equals their sum, giving $m\le3f$. They have a common report yet fail a whole coordinate. On a three-by-three board every graph meeting those 48 triples contains a triangle. Here is a small exhaustive proof. Order the 36 edges by their endpoints. Start with none fixed. Forbid the final edge of every triangle with two fixed edges, rejecting a completed triangle. Choose a still unhit required triple minimizing the number of remaining legal edges. Branch on its first included edge, excluding earlier alternatives. An empty set of alternatives closes the branch. All 181 nodes close without a triangle-free solution. The [check](sixty/lag.py) includes all 84 candidate triangles. On three words at distance at least $2f+1$ the column bound gives $3f+2$ surviving positions, proving the claim.

The bounds already agree for zero and one erasure. At **two erasures** concatenate a four-bit block and $f$ copies of a three-bit block. Here are the blocks in decimal, each read with leading zeros.

$$
 A=\begin{pmatrix}0&0&7\\1&8&11\\6&13&14\end{pmatrix},
 \qquad B=\begin{pmatrix}0&0&3\\0&5&6\\3&5&5\end{pmatrix}.
$$

Of the 48 transverse triples, 43 contain a pair at distance at least three in $A$ and at least two in $B$. Each remaining triple has at least three nonconstant columns in $A$ and all three nonconstant in $B$. In the second case $m\ge 3+3f$. Thus the possible senders of any received word omit at least one row and one column. Select these two missing labels, even if they differ. This saves one bit over insisting on identical labels.

As a further erasure control, with $f=0$ the lower bound $e+2$ is attained precisely through $e=3$. At that length any two retained columns must have no transverse triple constant on both. Normalize the last cell of each column to zero by complementing it. Each of the 256 columns is constant on some transverse triple. Counting subsets with disjoint sets of constant triples gives $1,256,3735,9705,1992,72,0$ at sizes zero through six. One five-column example uses masks $15,83,109,149,198$ in row-major order with the first bit least significant. Longer lengths and general $e\ge3$ remain open outside these controls.

For a third independent request from the walk, five clean responses suffice and four fail. Use $000,011,101,110,222$ as triples of action labels. If no coordinate forbids 2 choose $222$. Otherwise at least one binary coordinate is free to fix even parity. In a list of four, some first label repeats. Forbid it and use the other two coordinates to forbid the remaining entries. This concerns three simultaneous choices, each with its own legal continuations. The obstruction does not identify a common physical operation across the three domains.

## Replay and next tests

From the repository root run the following for each of two empty output directories, then compare files. The stock command rebuilds the full 1,430-coordinate arithmetic. It is the only substantial numerical step. The unit tests use the archived residues.

```sh
for panel in lag lagstock lagsections lagwarning lagpure lagcurve lagfive lagwalsh
do
  python -B -m composition.sixty."$panel" --out "$OUT/$panel.json"
done
python -B -m unittest test_composition60_lag
```

Try three erasures and one substitution on the nine independent requests. Then use an independently changeable pair of legal shelf and lag refusals on the same address list. Compare the full set of acceptable choices before looking for a map of charges. The next warning test is the interior trade between the dates, where neither bill is forced to be optimal. Keep separate the earlier unrestricted first-stage walk, unresolved interior laws, and recovery of general phases from frequency support.
