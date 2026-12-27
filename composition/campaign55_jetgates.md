# LV · Predicting predecessor reuse from the paid keys

[Prior polynomial](campaign54_shears.md) · [Frozen choices](fiftyfive/operations_plan.md#predecessor-exchange) · [Signed distances](../artifacts/campaign55/jetgates.json) · [Physical counts](../artifacts/campaign55/predecessors.json) · [Key partitions](../artifacts/campaign55/jetpaths.json)

The frozen rule improved on direct service in all four aggregate timing passes, but the simpler count filter beat the rule every time. **Even the full 512 initial keys leave seven groups with conflicting installation decisions** at a unit tariff. In the fixed roster of tasks, allowing two addressed reads resolves every conflict. With one wrong answer, six fixed reads are necessary and sufficient. Four suffice adaptively, and three are impossible.

## Exact distance from the first jet

For the [LIV polynomial](campaign54_shears.md#the-common-polynomial) retain

$$
(f,x,y,z)=(a+3b\bmod6, a\bmod7,b\bmod7,P'(1)\bmod7),
$$

where $a,b$ count digits $A,B$ and $z$ counts ordered $BA$ subsequences. For a suffix with $p$ letters $A$ and $q$ letters $B$ let $Z$ be the attainable inversion residues of the suffix. A zero reading leaves the moving label unchanged, so delete such steps for minimum length. A free signed continuation produces nonzero discrepancy exactly when

$$
p\equiv-x,\quad q\equiv-y\pmod7,\qquad f+p+3q\equiv0\pmod6,\qquad
Z\setminus\{xy-z\}\ne\varnothing.
$$

Indeed the final derivative is $z+py+z_{\rm suffix}$. Minimize $p+q$ using the following all-count test.

A signed shear reads one coordinate of the label in $\mathbb F_3^2$ and when that digit is nonzero it moves the other to either alternative value. Call a label pure $A$ if its only nonzero digit value is 1, pure $B$ for 2, and mixed otherwise. Switching digits forces use of the other axis. Immediately after a switch the old axis cannot have kept its previous digit. Therefore every internal run has length at least two. The initial run must read an available digit. It too must have length at least two if a switch follows and the starting label is mixed. These conditions suffice. A run of length at least two can end with the other coordinate at any desired value. A one-letter first run from a pure label can switch because the required new value was absent. The final run has no endpoint condition.

For a pure $A$ start the inversion test is as follows.

* If $q=0$, the only residue is zero. For $p=0<q$ the set is empty.
* For positive counts the only residue is zero when $p=1$, $q=1$, or $p=2$ with $7\mid q$. With two $A$ letters any split of them places all the $B$ letters between them, since a single internal $A$ is impossible.
* Otherwise at least two residues occur. Use $A^pB^q$ and $A^{p-1}B^q A$ when $7\nmid q$. For $7\mid q$, $p\ge3$, use $A^{p-2}B^2 A^2 B^{q-2}$ for inversion residue four.

For a pure $B$ start interchange the two counts and replace each residue $s$ by $pq-s$. For a mixed start, one absent digit gives residue zero, $(1,1)$ is impossible, $p=1<q$ forces residue $q$, and $q=1<p$ forces zero. With both counts at least two, the two pure runs in either order give residues zero and $pq$. If $p$ alone is divisible by seven, move one $A$ to the end of $A^pB^q$ to get $q$. Use the interchanged argument when $q$ alone is divisible by seven. With both divisible, use the four-inversion word.

[The verifier](fiftyfive/jetgates.py) separately recurses on signed first letters to check the residue test for every count pair through total 37 and all eight labels. Testing the congruences through 37 already finds a solution at every one of the 16,464 states. A reverse search in the original transition system gives the same distances. Omitting both the label and the inversion test leaves the exact distance at 15,321 states. It underestimates by 14 at 884 and by 28 at 259. Differences are multiples of 14 because two solutions change counts by $7i,7j$ with $i+3j$ divisible by six.

For each of 2,058 blocks, store the triple of distances for pure $A$, mixed and pure $B$. Exactly 105 distinct triples occur, so seven bits per block are necessary and sufficient for an independent fixed-width index to the triple. The packed stream uses 1,801 bytes plus 315 for the dictionary at a byte per distance. This readout cannot update a word on its own. Original zero-based moving-state indices 121 and 233 have the same triple and label, both at distance 24. A common shear $-1$ gives distances 23 and 37.

## Six-step simplification

Nonzero final discrepancy requires both digit counts positive and divisible by seven. Write them $7u,7v$. Then $u+3v$ is divisible by six. The smallest total comes from $(u,v)=(3,1)$, giving 28. The next possible total is 42. A six-step prefix has $x,y$ still equal to ordinary counts. The count test therefore admits a key at length $28+t$ only if $x+y+t\ge6$. Opposite labels lose the same number of zero readings.

After six signed steps there are exactly 276 reachable moving states. The count bound $28-x-y$ is exact except for **eight**. When $y=6$ all five possible final labels fail it. When $x=0,y=5$ the three pure $B$ labels fail it. These cases need a further 14 steps. In both, the total-28 continuation is forced to have inversion zero, exactly the forbidden residue. The total-42 choice $(3,3)$ supplies alternatives. All shorter prefixes are checked too. The literal polynomial and that single correction reconstruct the [native eligibility counts](fiftyfive/jetpaths.py) at every active layer, before any predecessor answer is supplied.

## Actual lookup payments

The [native hook](fiftyfive/_paidjets.hpp) replaces only the measurement component of the LIV graph solver. On 28 graphs keep all 18,750 nonbacktracking six-step prefixes, split into 3,750 sparse and 15,000 dense requests, with all eight labelled keys per prefix. The solver retains even the work on disabled arcs assigned prohibitive cost. Start with 22 certified empty rounds. A direct scan audits the certificate. Twenty-four graphs have one remaining measured round, four have five. Each round extends the actual map of the two cheapest eligible suffixes with distinct first successors. Every strategy returns the same chosen suffix index on every prefix. The [driver](fiftyfive/predecessors.py) compares both invocations' witness streams and validates the legal paths and charges against the old solution. There are 401,860 winning prefixes at length 28 and a further 13,672 at 29 in the longer trials.

The selector spends 512 key inspections on the first 64 paths of each order, separately from any later scan. It takes an index when at most 128 pass the count test. It commits before observing suffix answers. This happened in 21 of 56 deployments. The indexed treatment materializes five masks per path and keeps a pointer slot per labelled occurrence until the cap runs out. Each successful map lookup in a covered slot stores the stable address of its mutable pair. Rehash leaves references to elements valid. This map never erases during a deployment. Missing answers are queried again. Every retained pointer is checked against the live map at every layer. The measurement harness keeps alternatives together for verification.

The count decoder uses 2,058 bytes and a temporary 4,116-byte queue. Including five mask bytes per path and one eight-byte slot per covered occurrence, the retained index is 260,808 bytes on sparse orders and 262,138 or 1,037,058 bytes on dense orders. The two budgets are 256 KiB and 1 MiB. The exact calendar control uses the prior 16,464-byte distance table plus masks and pays for its reverse search. The newer packed triple table was derived after the forecast and is checked separately. No timed advantage is assigned to it.

| Method | Actual map probes | Failed probes | Successful pointer writes | Reused pointers |
|---|---:|---:|---:|---:|
| Direct after empty rounds | 6,600,000 | 4,104,039 | 0 | 0 |
| Exact calendar | 2,524,183 | 28,222 | 0 | 0 |
| Count only | 3,346,816 | 850,855 | 0 | 0 |
| Count with 256 KiB | 2,928,133 | 850,855 | 461,076 | 418,683 |
| Count with 1 MiB | 2,162,191 | 850,855 | 1,311,336 | 1,184,625 |
| Selector with 256 KiB | 5,374,267 | 3,050,201 | 172,338 | 171,895 |
| Selector with 1 MiB | 5,171,452 | 3,050,201 | 378,359 | 374,710 |

All rows traverse 4,909,157 nonempty suffix options. The count-only gate makes 822,633 extra failed lookups compared to the exact calendar. At 256 KiB the unconditional index also sends 2,161,995 requests outside its pointer range. At termination 1,026,704 and 2,888,664 reserved pointer slots, respectively, were never filled. The 315,614 and 901,048 writes made on the final layer of their own deployments have no later use. All allocation and installation clocks remain charged.

### Measured time

Each [first run](../artifacts/campaign55_replay/predecessors.a.json) and [second run](../artifacts/campaign55_replay/predecessors.b.json) built the instrumented binary once and invoked it twice in new processes. Columns below show the lookup component in milliseconds. Each method pays the empty checks and relevant construction on every graph and order. The selector pays the decoder and sample even on direct orders. A cold customer must additionally pay the common compilation charge of 10.411 s for A or 7.878 s for B. Reusing the executable removes that charge. Both invocations rebuild the physical graph and map.

| Strategy | A cold | A reused | B cold | B reused |
|---|---:|---:|---:|---:|
| Direct | 783.3 | 665.9 | 578.9 | 821.0 |
| Exact calendar | 452.1 | 402.6 | 393.4 | 505.6 |
| Count only | 453.9 | 341.5 | 362.9 | 500.4 |
| Count with 256 KiB | 489.9 | 414.1 | 415.1 | 568.3 |
| Count with 1 MiB | 492.4 | 397.0 | 402.6 | 515.7 |
| Selector with 256 KiB | 695.5 | 599.8 | 508.2 | 772.6 |
| Selector with 1 MiB | 701.3 | 584.1 | 503.4 | 764.8 |

The prediction of aggregate improvement on direct service holds. The ability to forecast the better action on an individual graph is weak. Across passes the selector picked the faster action before sample charges in 27, 26, 30 and 28 of 56 cases at the lower cap and 32, 30, 33 and 32 at the higher. Extra pointer work lost to the count gate in all eight one-active-round aggregates per cap. In contrast, the 1 MiB index won all eight five-round aggregates against the count gate. The four graph executions including common map construction, alternatives and audits took 363.8, 324.4, 310.5 and 304.2 seconds. They ran on a shared host. These component clocks do not measure separate end-to-end deployments.

## What the paid keys can tell us

Consider the installation decision alone, given the count filter. One retained pointer costs one unit, a later pointer hit saves one unit. Include an optional further unit per allocated slot, filled or empty. Both tariffs give exactly the same decision on every lane under either cap. All 48 one-round deployments lose. All eight five-round ones win, by at least 3,370 after the extra slot tariff. The frozen selection's total pointer returns fall short of its installation charges by 443 or 3,649 even before slot costs. The gain against direct service comes chiefly from avoiding ineligible queries.

Treat lane size as known and withhold the graph identity, horizon and answers. [The independent reader](fiftyfive/jetpaths.py) reconstructs the whole sequence of physical keys from signed paths including the current graph node. On the first 512 keys the uncorrected count, corrected count and entire corrected eligibility vector each induce 16 classes. The exact keys induce 20. For example sparse graphs $(0,1,0,70)$ and $(0,1,0,106)$ have identical first 512 keys. The first spends 6,015 installations for no return. The second spends 24,329 for 61,322 returns.

For each prefix class, the least aggregate regret of a fixed action is the smaller of total positive and total absolute negative margins in it. At 512 the seven conflicting classes force regret 125,067 or 412,486 before slot costs. The first prefix length allowing zero regret is **2,713 keys on sparse and 10,041 on dense**. To verify these minima sort the complete key sequences, locate every first disagreement of adjacent strings and regroup at just those lengths. Each prefix class is an interval of the sorted order, so no change is missed. These minima concern a known finite roster. The observable graph horizon, if supplied separately, resolves the tariff decision immediately. No forecast of a new graph follows.

## Scattered reads and one damaged answer

There are 96 opposite-decision pairs per order. A query covers those pairs differing at its key position. Enumerating all positions yields 179 distinct masks on sparse and 231 on dense, with respectively two and three inclusion-maximal masks. In each order there are two obligations with **disjoint sets of possible separating positions**. This remains true if an entire eight-key path is read at once. The archive identifies the two pairs in each setting. A fixed panel needs two positions. A single arbitrary corrupted answer demands at least three differences on each obligation, hence six positions. The following zero-based addresses attain both bounds, using the first from each column for the clean case.

| Lane | Questions for side zero | Questions for side one |
|---|---|---|
| Sparse | 1,704 · 1,744 · 3,504 | 7,688 · 9,488 · 16,688 |
| Dense | 1,363 · 1,384 · 2,800 | 29,968 · 30,016 · 30,618 |

**Adaptive theorem.** Each [answer table](../artifacts/campaign55/paidquestions.json) identifies the first graph coordinate, its side. A question of the matching side also identifies the decision. For up to $e$ corrupted answers, allowing repeated paid requests with a corruption budget counting individual replies, fixed and adaptive query counts are exactly $4e+2$ and $2e+2$.

For fixed questions repeat each side's first address $2e+1$ times. The disjoint obligations prove necessity. For adaptive questions a first address misses some opposite-decision pair. Give their common truthful reply. The next $2e$ questions can always be answered as one candidate for the first $e$ and the other for the last $e$, maintaining both within budget even when the questions depend on the transcript.

For sufficiency ask side zero first, then follow the side reported by the last reply. Interpret an unknown reply as reporting zero. Stop when every candidate within the error budget agrees. Candidates on opposite sides disagree at every question. For two opposite decisions on the **same** side, every correctly addressed question incurs at least one mismatch across their two transcripts. Every response reporting the wrong side incurs two mismatches, thus at least one additional mismatch beyond the correctly addressed count. Each incorrectly addressed question except possibly the first has its own preceding wrong-side report. Consequently the sum of mismatches after $n$ questions is at least $n-1$. At $n=2e+2$ both candidates cannot still be possible. This argument applies to any family with this disclosure property and the two disjoint obligations.

For one error [exhaustive replay](fiftyfive/paidquestions.py) uses distinct positions even adaptively. On each lane 18 truthful paths finish after two reads and 10 after three. Among the single-error branches, 70 reach the fourth read. The test tries every allowed replacement symbol and the class of unknown answers. Repeating the same position under a permanently damaged input is a different model. The six-address version already uses six distinct paths.

These are paid query counts on preexisting arrays. For example a literal response table of 28 rows, six 24-bit values and a one-bit decision each, plus six 17-bit positions, costs 4,162 bits per order before any navigation or framing. This part is retrospective. It gives the [window experiment](campaign55_windows.md) a converse test. Adaptive addressing saved two even after allowing a damaged answer. Restricting every read to an early position can erase that benefit. A next trial should charge gathering the addresses and building the response table on a held-out roster, keep the prefix minima and the two disjoint obligations as controls, and check whether the side continues to be disclosed.

## Reproduction

Run the LV panels `predecessors`, `jetgates`, `jetpaths` and `paidquestions` in order with separate timing files. The first compiles the original suffix solver under GCC C++17 and executes both graph passes. From the repository root, `python -B -m composition.fiftyfive._deployment predecessors artifacts/campaign55_replay/predecessors.a.json` audits the receipt and prints per-graph as well as grouped fees in nanoseconds. Run with the B receipt or a fresh `--seconds` file for the corresponding measurements. Group actions are direct, exact calendar, count, both unconditional caps and both selector caps. Job totals exclude the common binary fee. The retained outputs are exact comparisons on this roster. Neither the timing nor the decision margins are estimates of a general search exponent.
