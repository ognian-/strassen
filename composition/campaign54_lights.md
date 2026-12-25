# Campaign LIV · When remembering the route saves one cell

[Plan](campaign54_plan.md) · [LIII](campaign53_readiness.md) · [Physical model](fiftyfour/_lights.py) · [Independent replay](../test_composition54_lights.py)

**One global table reaches the best date-dependent bill. Whether that table must give a merged mask the same value along every route matters.** At the posted price eight the same six cells suffice in both models. When the seed is cheap the third date separates them.

Take both L starts of program 1874 and all completable executions under 17 live slots. After resumption insist on the optimum remaining summed excess at capacities 14 and 15. As in LIII an addressed readiness question costs seven bits to name the gate and one answer. A retained cell costs one at installation. Charge every changed cell in the hidden prefix. The two starts can be distinguished at initialization for $\alpha\ge0$, using light 20. The date is public. Program logic and table storage are fixed in the controller, priced separately from retained state. We minimize the worst **same-history** sum across all dates up to the stated horizon.

| Dates | Unseeded | Buy seed, history allowed | Buy seed, one value per mask | Best pure raw lights at $\alpha=8$ |
|---|---:|---:|---:|---:|
| 1 through 2 | 16 | $9+\alpha$ | $9+\alpha$ | 18 |
| 1 through 3 | 17 | $10+\alpha$ | $11+\alpha$ | 23 |

Take the smaller of the unseeded and relevant seeded columns. The seed cutoffs are seven for the first two dates and seven or six for all three. Every upper bound uses a single transition table addressed by current code and executed gate. The matching lower bounds even give the updater the date. Both priced horizons permit independent installations. The unseeded six-cell table below attains both prices simultaneously.

## Information and flips

Rebuild the signed program, users, ready predicates and remaining optimum on 4,129 masks and 17,679 completable edges. The [incoming counts and proofs](../artifacts/campaign54/latched.json) keep all 14, 90 and 542 histories reaching 13, 42 and 95 masks. A question may see a feasible but suboptimal light. A common optimal execution removes one identical operation, so distinct masks stay distinct. All leaves have to identify the mask, even with unlimited common optimal moves between questions.

With no seed read there are 6, 17 and 33 disjoint pairs, each forced together by the very same incoming word on both starts. Thus at least one question is required. With one question per history each code holds at most two masks. A path spending two questions cannot improve the displayed prices. At width zero the cardinality bound already forces six or seven questions at the last date. At positive width two questions cost at least 17 including storage.

At date two five cells or more are necessary. The 17 common words require 17 different codes, each still owing a question. A radius-two ball about the initial code has only 16 vertices at width five. At width six radius one has only seven. At width seven at least one change is still required. This gives 16. At date three at least six cells are necessary. A six-cube has 22 vertices through radius two and a seven-cube has 29. At width eight radius one has nine. Thus 33 distinct pairs force 17, with equality possible only at width six. This proof accepts arbitrary non-linear rules and multiple values for a mask.

With a seed, any scheme leaving a question on some path costs at least the claimed direct price. At width three or more this follows from that one question. At smaller widths use the larger final count divided by the number of cells' joint values. Direct readout requires six or seven bits respectively. Even a single start gives 24 or 57 final masks. The radius-two counts above force at least three changes at width six or seven respectively, and the next width still requires two at date two and three at date three. At larger widths the radius-one or zero bound suffices.

There is one further obstruction for a function of the mask at date three. Attaining ten before the seed price requires seven bits and at most three flips. Every first successor has two distinct possible second masks, each with two distinct third masks. Direct readout forces a path with at least two more changes. So every first step costs at most one. The two starts have a common first successor. Their initial codes are therefore at distance at most two. The union of the two radius-three balls in seven bits has size at most 84, insufficient for 95. At distance one or two the intersection has 44 vertices by direct binomial counting.

## A six-cell map on the whole graph

Use the [mask construction](fiftyfour/sixtyfour.py) and [full 507-entry table](../artifacts/campaign54/sixtyfour.json). Name the fifteen labels in increasing order.

| Letter | a | b | c | d | e | f | g | h | i | j | k | l | m | n | o |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Gate | 20 | 21 | 23 | 25 | 27 | 30 | 32 | 35 | 38 | 42 | 44 | 45 | 49 | 53 | 55 |

For a current mask record which of these letters are missing from the union of the starts. Suppress the initial choice between $a,c$. When both are missing put in one $a$. Ignore $f$. Remove both $k,o$ when $o$ occurs. Sort the remaining set. Through date three this leaves 63 names in total, and 7, 25 and 62 on the three individual dates. At any one date losing these labels costs no additional distinction beyond the seed pairs. The date does real work. An empty name can represent the start, $f$, $ko$ or $fko$.

For the 34 names using only $b,d,e,h,k,m,n,j,g$, give those letters the contributions $1,2,4,8,16,32,8,32,32$ and sum, except that $hmn$ has value 32. For the other 29 names use the published codebook. At later dates if the name is absent try deleting $k$, then fall into the spare value 59 if still absent. This handles an outstanding $k$ whose later cancellation might otherwise require recovering the previous name. Testing **every** edge confirms that the resulting next code is constant on every occupied pair of old code and executed gate. The spare is absorbing. There are 3,745 masks in that class. This late collapse is only used to verify maintenance. Identification is required through date three.

To choose the 29 codes, branch on $a,ab,ad,ae,ah,ak,ei,el$. Only these occur before the end of one of the remaining paths. Given their values, each other name needs its own unused vertex obeying all incoming path budgets. Filter by the known prefixes and require a matching into the remaining vertices even during branching. Dropping constraints on unfinished paths gives a valid pruning test. Check all paths again after assignment, including returns. With the 34 codes and injective assignment fixed, a five-flip bound fails and six works. This is a restricted optimum for writes. The total price above is unrestricted. A path with six flips never pays for a question. The per-date maxima of writes plus questions are 9, 10 and 11. The respective totals of changed cells are 14, 192 and 1,898.

## Two forms of paid initialization

[Construction](fiftyfour/seedbills.py) · [Addresses and witnesses](../artifacts/campaign54/seedbills.json)

For this paragraph restore both $a,c$ and all the retained letters. A name includes the letter already absent at initialization. The two seeded designs giving one value per mask start at codes 0 and 3. For the ordinary letters use $b,d,f,h,k$ at $4,8,16,32,64$ and suppress $e$. Give a missing $a$, $c$ or both the values $0,3,1$ respectively and add the ordinary fields. At width seven through date two use the seven overrides in the evidence including $chk=3$. At width eight use $ael,ahm,ako,cei,chm,cko$ at $0,34,192,2,163,195$. Assign the third-date masks by bipartite matching. Each legal value must meet the incoming flip bound **from every predecessor** and repeat any transition already addressed. The final choices identify all masks on their own date.

Extending a partial implementation is a separate problem. Merge equal assigned colors. Whenever two merged vertices can take the same label, merge both successors as well. A conflict with assigned colors would disprove that extension. After closure keep each component with a route back into an assigned component. The remainder is forward closed and may occupy one absorbing code. The computations leave 71 and 178 components respectively plus the absorber, fitting in 128 and 256 values. Full replay gives a single code per mask everywhere.

To see the benefit of remembering the route, take complementary initial words 0 and 127. In the branch missing $a$, assign unit bits in order to $b,d,e,f,h,k$. Ignore the other initial letter $c$ when it runs. The extra second-date states $ael,ahm,ako$ add bit 64 to the corresponding $e,h,k$ values. Match third-date destinations under the same earlier-address and path constraints. Every value lies within distance three of zero. For the opposite branch interchange $a,c$ and $i,l$, then complement all bits. The two regions are disjoint, so the single table can combine them. Leave unused transitions unchanged and traverse the full product with the graph. The 95 final masks now use 114 codes. All 19 coalesced masks have two codes each. Remembering the seed this way makes a smaller device possible.

## Testing the mixed correction in reverse

A product of two coordinates repairs the [Jones square](campaign54_jones.md). Does a small correction buy the same benefit here? Use the unseeded letter convention before removing $f,ko$.

* [Three linear controls](../artifacts/campaign54/latched.json) attain 16 through date two with either five or six cells and 18 through date three with seven. A six-cell table with twelve exceptions to literal XOR also attains 17. It uses six nonzero pair corrections on the short histories, one for each order of each affected pair. It gives consistent readings on the priced masks, then permits multiple values later. In contrast the 63 names above permit a single value throughout.
* [Gray counters](../artifacts/campaign54/toggles.json) exhaust the replacements of zero through three pairs of bits by additive counters modulo four in cyclic Gray order, with all other cells XOR. Each step has constant Hamming cost, the sum of Lee distances and binary weights. The first six common letters need distinct weights of cost at most one, since a continuation on two more common letters can force two changes and still require a question. Test every such assignment and all subsequent weights. A code on a path already spending more than three flips must be a singleton, and a code with two masks admits no third. All four searches fail even before adding $g,j,n$.
* [One product](../artifacts/campaign54/doublegate.json) allows any six-bit vector times any product of two distinct indicator coordinates, added to the linear XOR. The second of those letters flips the corrected weight. Charge the worst occupied order for each mask. The first six common weights still have cost at most one. This time one of each bit permutation orbit suffices. On $b,d,e,f,h,k,o,m,a,i,l$ there are $55\cdot63$ nonzero choices of pair and coefficient. Only 24 partial assignments remain after these letters. None extends even to $g$. A product involving a later letter would leave the failed pure XOR restriction on the eleven unchanged. Thus a single product cannot close the gap in this coordinate model.

### Even arbitrary recoding of the XOR state fails

Allow one fixed permutation of all 64 stored words, with updates in the new coordinates. We can discard the weights of $g,j,n$ in this lower bound. On the six common letters any even dependence would give equal sums of two sets of the same size, between one and three. Each set then forces its own two masks into that code. Thus these six weights are affinely independent. Normalize by translation and a basis change to $0,1,2,4,8,16$ in order $b,d,e,f,h,k$. Translation adds the same vector to every word at a fixed odd date. Use the first weight outside their affine span to complete the basis. In these coordinates the [collision search](fiftyfour/toggles.py) leaves just 8 possibilities on appending $o,m,a,i,l$. No metric assumption enters this enumeration.

For any survivor choose $X,Y$ in some order from $k,h$ and $I,L$ in some order from $i,l$. Write $Z_k=o,Z_h=m$. The eight rows give the same three relations on **sums of weights**,
\[
 X=Z_X,\quad a+X=e+I,\quad a+Y+Z_Y=e+Y+L .
\]
There are 64 choices for which normalized vector translates to the physical zero. Mark each date-two value already holding two masks and any date-two value that can extend by a nonzero weight to a two-mask value. The former have further common continuations by distinct letters, so both kinds must be within radius two of the start. In 62 choices at least 23 different values are forced into 22 places. The two exceptions occur exactly when the original zero weight is $X$ or $Y$. The test only uses the [explicit words](../artifacts/campaign54/toggles.json).

Center physical codes at the start. The five nonzero common letters occupy five unit vectors. The date-two word $XZ_X$ occupies the center. Every pair of the five letters must be the corresponding two-bit vertex since it lies within one step of both singleton codes and the center is taken.

* If $X$ is zero, $YZ_Y$ must move one step from $Y$ to the only remaining neighbor, using the sixth bit. Indeed $Z_Y$ is nonzero and this is a common pair. But $aY$ must also move there. It has a nonzero extension by $Z_Y$ to the paired value in the last relation. These date-two words cannot share.
* If $Y$ is zero, take $j$ in $b,d,f,X$. Then $aj$ has a paired continuation by $X$ when $j\ne X$, or by $b$ when $j=X$, using $a+X=e+I$. So $aj$ must take the sole free neighbor of $j$, using the sixth bit. The only possible common neighbor for $a$ is the sixth singleton. Now $YZ_Y$ must take the remaining radius-two vertex, the pair of $e$ and the sixth bit. Its five extensions by the other common letters are all distinct, nonzero moves and all force two masks. Two neighbors are already taken by $eXZ_X$ and $aXZ_X$. This leaves only four.

Here $a$ is nonzero in the exceptional cases because its first response cannot occupy the zero-weight common letter's paired code. The argument uses the realized sums and adjacency, so permuting the cube before storing them provides no escape.

## Raw sensors

[Every subset](../artifacts/campaign54/rawlamps.json) · [Feasibility search](fiftyfour/rawlamps.py)

Only fifteen lights vary across these horizons. A chosen lamp 32, 38, 42 or 45 requires its two outstanding helper lamps, respectively $(25,30),(23,27),(21,30),(20,27)$. For each missing helper two physical states agree on **every other lamp** and disagree on the destination of the retained one after the same label. The evidence gives the states. Including the two suffices on every edge. The other eleven update independently. Thus 5,408 of 32,768 choices are maintainable and no extra constant lamp helps.

For each choice group by date and sensor values. For a trial price subtract the width, any seed read and each mask's worst incoming writes, then divide the remainder by eight and round down. Search a binary question tree under these individual allowances. A split decrements allowances. A common optimal execution preserves them. Reject when the sum of binary Kraft weights exceeds one. A singleton runs its full optimal suffix. The independent replay walks every advertised decision and completion. Without buying the seed the best bills are 23 and 26. With a paid seed the best raw alternatives cost $10+\alpha$ and $15+\alpha$. They use eight and ten lamps respectively and need no later questions.

One concrete next comparison is to price the update program itself. The table for the six-cell map has 507 occupied inputs. The seven-cell XOR needs only a list of label weights. At fixed setup, the latter already spends fewer total flips on the third date. Peak cost and total work need distinct witnesses, as in [LIII](campaign53_readiness.md) and the [fold experiments](campaign54_folds.md).
