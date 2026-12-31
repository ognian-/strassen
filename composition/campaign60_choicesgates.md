# A shared opening and the last useful quote

[Predictions](sixty/choices.md) · [Boards, 506 and 539](sixty/choicescompiler.py) · [Every opening, quote and certificate](../artifacts/campaign60/choicescompiler.json) · [Window experiment](sixty/choicesboxes.py) · [Windows and all failed cuts](../artifacts/campaign60/choicesboxes.json)

## The same debt at two different instants

On all nine [506 scripts](campaign59_gocstep.md#a-physical-square-and-a-higher-arity), beginning with the same occurrence numbering as in LIX, change the order of $92,97$ and of $116,121$. The archive retains the exact reordered occurrence list at corner $00$ and the two transposition positions. Every swap preserves the signed ledger, retiming fixed calls greedily and respecting the 31-place guard. The dynamic program for each script charges one per visible auxiliary action, hiding intervals returning to the same full state without call progress and with at most two axes, excluding the initial and final boundaries. Divide by two for the base. For swap bits $a,b$ it recovers
\[
    p+a+b-ab,\quad p=163,163,160,159,159,146,146,141,139.
\]
Compare the two routes from $10$ to $01$ through $00$ or $11$. One interior quote costs $p$ or $p+1$. Inspection at an outer script loses this answer completely.

There is also a clock **inside** the intermediate script. Comparing all live terms, debts and call position after every occurrence yields exactly two decisive dates, **57 and 85 actions completed**. Both still have five fixed calls completed. At the changed position the debt 2672185 gives way to 3276857 and six live terms change. Date 85 is the last chance to read the bit from current inventory alone. Even if the reader is told only that the reading occurred at one of these two dates, the two middle scripts have disjoint possible debts. For the two endpoints the sets of possible *entire physical states* intersect at those same unnamed dates. A free read of that state cannot in general identify the submitted endpoint. Revealing the date afterward suffices. This distinguishes knowledge of occurrence order, knowledge of the fixed call index and knowledge of the quoted price.

## Can one paid bit release the same first batch?

Keep the [28 physical boards and eight deadlines](campaign59_decisions.md#what-must-be-preserved), including mandatory continuation, scratch allocation before freeing inputs, disjoint simultaneous merges and the live/occurred distinction. Priorities may rank requests that accept any one of up to $k$ events. Use the [all-eight comparison test](campaign59_gocstep.md#encoding-all-deadlines-by-one-order) to obtain the exact feasible tuples of greedy winners. Each realization must still choose actual merges.

Partition the deadline set **before priority is known**. An early message identifies the cell. The sender then sees priority, the receiver still does not. Choose the same opening batch for every deadline in that cell at this priority. Announce the exact deadline after the opening. The quotation experiment has three separate information contracts.

1. With priority disclosed after opening, only the batch has to be conveyed. In each cell, hit the sets of possible common openings over every priority.
2. With priority kept private, convey the answer tuple on that cell and choose a common opening. Distinct tuples must be distinguished. If the checkpoint comes *after* opening, two tuples may share a private message only if they also share a legal first batch.
3. If even the sender lacks priority when choosing the opening, one batch must meet the entire family before restricting to a tuple. Already question zero has several forced singleton batches. No protocol can implement every answer in this stronger timing, regardless of how many messages arrive afterward.

We count distinct complete private messages, with different early cells distinguished in those messages. The checkpoint uses an independent copy of the actual 506 square, on any one of the nine scripts at a time. This is a joint channel test. The square does not execute binary-board merges. In **audit** mode the received order is an independent demand. Each possible answer needs either the low or high quote reported, doubling private message counts when the quote cannot be read. In **control** mode the informed sender may select either path, the receiver can see its interior once and the high choice costs one additional physical unit. A cap of $p$ disables the extra bit. With cap $p+1$ and the read available immediately, two messages share a private index. With the read delayed beyond opening, they must agree on the opening. An encoder that must choose the path before learning priority cannot exploit this control.

| Boards | Priority width | All-eight answer count | Early deadline cells | Opening messages | Private priority | Control before opening, private priority | Control after opening, private priority |
|---|---:|---:|---:|---:|---:|---:|---:|
| 25 ordinary | 1 | 4 | 3 | 6 | 6 | 3 | 6 |
| 25 ordinary | 2 and up | 5 | 3 | 6 | 6 | 3 | 6 |
| 24 and 27 | 1 | 19 | 3 | 10 | 15 | 8 | 11 |
| 24 and 27 | 2 | 114 | 4 | 12 | 16 | 9 | 13 |
| 24 and 27 | 3 and up | 144 | 4 | 12 | 16 | 9 | 13 |
| 28 | 1 | 3 | 2 | 5 | 5 | 3 | 5 |
| 28 | 2 and up | 4 | 3 | 7 | 7 | 4 | 7 |

The all-eight count permits unrelated openings. Only two feasible all-eight tuples on ordinary boards, **none** on 24 and 27, and one on 28 have even a single common opening across all questions. The counts hold at every width, although the identity of the vector is chart dependent. Early priority alone cannot cure the obstruction. As a witness on 24, begin priority by masks $3,16,1$. The eight winners are $(1,33,18,18,1,33,33,33)$. Questions 2 and 6 can no longer share an opening. For singletons they could. On 28 use $3,4,2$ to separate questions 0 and 2. Hence adding product alternatives can raise the number of deadline classes even before one studies the cost of representing priorities.

For the proof list all 255 nonempty question cells. On cell $C$ and tuple $x$, intersect the openings of all required winners $x_q$ for $q\in C$. Record the first impossible tuple if this fails, otherwise collapse equal restrictions of tuples. The opening-only cost is the minimum hitting set on those intersections. With private priority let $r$ be the number of surviving distinct restrictions. The ordinary cost is $r$, the early control cost $\lceil r/2\rceil$. For the late control form the graph joining restrictions whose opening sets intersect. Its exact price is
\[
                         r-\nu ,
\]
where $\nu$ is maximum matching size. Each pair saves one private index and a common opening is sufficient since the later quote identifies the entire restriction. Conversely each paired index needs an edge and repeated alternatives cannot improve on a partition into pairs and singletons. The actual program takes the first uncovered restriction and tries a singleton and every available pair, recording a batch for each slot. On the displayed optimal partitions this forces four high quotes among the fifteen distinct cell answers of 24 at width one and three among the sixteen at width two if every answer must be demonstrated once. Those are physical surcharges in different trials. There is no frequency prior. If priority becomes public immediately after opening the delayed read does not reduce the opening price.

Finally partition by taking the cell containing the first remaining deadline and minimizing the sum over that cell plus the remainder. For 24 and 27 the optimal cells $04,15,2367$ become $04,15,23,67$. The two-round winners now require separate occurred and live openings. In the first partition the last cell has eight possible tuples pairable into four slots after opening. In the second the two last cells have four and five possible tuples, each needing three slots. This is the earlier physical checkpoint distinction returned to the cover calculation. Waiting changes the cover relation itself.

## Two comparisons on hidden rules

For each of the 1,497 codes in the [14-bit window census](campaign59_gocstep.md#decisions-on-public-supports), inspect all real binary comparisons of the three execution rules. Two comparisons suffice to identify the response type. There are 40 single-type cells, 312 with two types and 1,145 with three. On each, two rule names have the same complete comparison profile exactly when their 16-flag functions agree. Split off a distinct class and then split any remaining two. One can now run the best interval strategy for that type. No binary comparisons of any kind can beat the cost with type disclosed at the start. Thus **the single-tape comparison gap disappears on every public support**. This includes codes 13 and 162.

To test reuse of this calibration take two consecutive copies of the [actual 162 transfer](campaign58_choices.md#three-words-already-force-an-adaptive-gap), each with hidden rule and possible words $569,313,570$. The two rules may vary independently and all flags still have to be supported. A real count reads one interval in one tape. Totals are public. Spend up to two questions about the hidden rules during the interrogation, either real comparisons on either tape, or arbitrary bits of the joint rules. Allow both comparisons to be spent on one tape. Use every nonempty public subset of the nine word pairs. The price is the worst total count.

| Public support size | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Supports with a strict gap | 0 | 0 | 0 | 0 | 25 | 78 | 36 | 9 | 1 |

Every gap has exact prices two versus three. A smallest example is bit mask 94 in lexicographic pair order with positions numbered from zero. The words are $(569,313),(569,570),(313,569),(313,313),(570,569)$. The cheapest arbitrary test need only identify whether each rule is reverse. The response partitions of the other two rules coincide on this support universe. Testing all pairs with fully revealed rules gives the same cost as revealing just those two bits. This is both a lower bound and an implementable upper bound for arbitrary questions.

For the literal test a state consists of the remaining words, remaining rule pairs and the number of comparisons left. Stop when every coordinate of the flag response is constant over remaining words for each remaining rule pair. For each of the 105 actual intervals on either tape, intersect the word set with every count class. Here every such test is at most binary. For a comparison instead intersect the rule set with its answer classes. Minimize the maximum continuation value plus one for a count only. Constant questions can be removed. The archive retains the resulting prices on all 511 supports and complete trees for the first gap. The comparison threshold five concerns this paired population alone.

## Which individually safe bills are jointly safe?

Take the [three-job fork](campaign59_gocstep.md#several-bills) with job 0 first and uniform contiguous displacement windows. List positions by job, in order $012,021,102,120,201,210$. A bill at a fixed cap is a set of cheap assignments. Of all 64 sets, **33** preserve legal endpoint reachability when used once. Of their $33^2$ ordered pairs, **72** fail when both are used.

A stronger classification covers arbitrary length. For $c$ equal to $012$ or $021$, consider the maps sending the six assignments in order to
\[
                        012,021,012,021,c,c.
\]
Both fix the legal assignments and preserve every elementary window relation. A family preserves endpoints under arbitrary repeated uses exactly when **one map takes every set in that family into itself**. Sufficiency follows by projecting the entire history. Necessity follows already from the one- and two-bill check. A safe individual set admits one of the two maps. If no map is common, two sets force opposite choices of $c$. These are exactly the 72 ordered failures. This leaves arbitrary travel length and permits arbitrary repetition and ordering of the chosen bills.

To check necessity start with each legal endpoint. Track the unrestricted and legal reachable sets and how many designated bills have been used. Update both sets by each of the four physical windows, restricting the legal set at every step. Optionally enforce the next bill on both sets. After the last bill require at least one further step and check the legal endpoints for a missing legal path. Breadth-first closure terminates on finite states. Each failing pair retains the actual windows, bill flags, an unrestricted word of assignments and the complete failed legal reach. The idle relation would not affect the tests, since it is enough for the negative witnesses to have the listed positive windows and the two maps also preserve identity. This statement concerns every use of a family. Fixing particular bill dates in advance can avoid a failure.

## Return to signed stock

At date two on 539 rebuild all 176 legal paid orders. Maintain peak one and runs of at most three positive readings. Forbid success address `DCABbacd` or `DCBAabcd`. Either separately retains four of the original eight optimal routes, each costing six positive visits and twelve swaps. Both deletions together still permit passage, now at nine positive visits and fifteen swaps. The archive retains a literal route for each surviving pattern. Removing all 42 DC successes prevents passage even without the run limit. These are physical permissions. Erasing a quote leaves the actual edges in place. The earlier projections thus point to different return experiments. Try common-map classification on larger signed dependency forks, and on 506 ask whether two individually dispensable intermediate quotes can jointly remove every cheapest implementation under a shared deadline.
