# Which common answer survives a puncture?

[Forecast](fiftynine/jacobipuncture.md) · [Calculation](fiftynine/jacobipuncture.py) · [Archive](../artifacts/campaign59/jacobipuncture.json) · [Checks](../test_composition59_jacobipuncture.py)

## Three punctures determine each paid graph

[LVIII graph recovery](campaign58_choices.md#every-minimum-color-dictionary-recovers-its-graph) · [Complete recheck](fiftynine/_jacobipuncture.py) · [Four original completions](campaign57_choices.md#the-price-of-merging-punctured-colorings)

An observation at a puncture is its *entire minimum dictionary*. Count a puncture as forcing a nonedge only if **every** such dictionary contains a coloring that displays both endpoints equal, with neither omitted. The dictionary must satisfy the original four completion clients. Delete all such equality witnesses before any dominance pruning. If a demand is then orphaned, failure is immediate. Otherwise compare the new minimum with the original. A strict increase certifies necessity too. The full graph test needs all nonedges except terminal pairs. It is exact because a client can realize a surviving counterexample at each puncture independently.

Here are all sufficient families in compressed form. In a decimal integer $m$ let bit $v$ indicate puncture $v$ with numbering from zero. A family must intersect **every** mask in its row. The listed masks are the inclusion-minimal nonedge certificates after redundant supersets are removed.

| Graph | Required masks | Sufficient families | Minimum size, number of ties | Minimum dictionary cost, ties | Example at least cost |
|---|---|---:|---|---|---|
|0|4, 8, 593, 3411|3,824|3, 3|11, 1|2572|
|1|4, 32, 1034, 2393|3,536|3, 1|8, 1|44|
|2|7, 67, 256, 1026, 1088, 2129, 2130, 2242, 4177, 6214|3,952|3, 1|9, 2|322|

In graph 0 the unique least-cost witness is $\{2,3,9,11\}$, using **four** punctures despite a minimum count of three. The prediction using orphaned requests alone fails. Pairs $(5,9),(6,7)$ in type 0 and $(3,12)$ in type 2 have **no** such certificate, even after checking every puncture. In type 1 the orphan test gives the full answer. The calculation keeps all 63, 64 and 63 individual certificates, and independently recovers the 9, 8 and 10 failed elimination tests on the original graphs and the three-way obstruction on the short stock tape at date 43.

### A larger paid graph with no obstructing triple and no possible first elimination

Take the old type 0 graph $P$ and replace edge $xt=(3,4)$ by the following construction. Add vertices $y,a,b,c,d,v=14,15,16,17,18,19$ respectively. Add both triangles $xab,ycd$, join $v$ to $a,b,c,d$, and include edge $ty$. These are paid edges. Preserve the three old free pairs.

This enlargement obeys the contract. With $v$ present the two triangles force $x=y$ since all neighbors of $v$ must avoid its color. Conversely $x=y$ extends by giving $v$ their color and using the other two on each neighbor pair. Hence the new graph imposes precisely $x\ne t$. Its original paid colorings are monochrome on the terminals, and deleting any surviving old edge still admits a rainbow witness. Deleting $ty$ allows $x=t=y$. Deleting one of the ten edges of the two triangles and the four-star permits $x\ne y$ by the direct seven-vertex color check. Take an old rainbow coloring with $xt$ deleted, hence $x=t$. This supplies the remaining deletion witnesses.

Now puncture at $v$. Each of the four completions forces $x=t$, hence $x\ne y$. Every legal local assignment at distinct $x,y$ extends even for the full free triangle. Thus one assignment serving that triangle can serve all four versions of each covered request. The two neighbor pairs have different missing colors. The repeated color occurs once in each pair. A split into two pairs always works. For singleton tips and their complements the feasible singleton names on a given coloring are exactly the other two positions, one from each pair. All four such choices occur.

Consequently the compatibility graph on the four singleton requests is $K_{2,2}$, a chordless four-cycle. Complements and completion copies duplicate these vertices. The two-against-two requests are universal. Every pairwise compatible triple has a common witness, but **no request** can be eliminated by the LVIII neighborhood test. For a singleton the two opposite-side neighbors cannot both use one coloring. For a universal request the entire set cannot use one. The archived 56-bit coverage calculation checks that the first elimination step is empty. Furthermore on every induced subpopulation the optimum is the larger of the numbers of distinct needed singleton types on each side, raised to one for any surviving universal demand. Pair opposite types and buy any missing partners. The same number is a packing, witnessed on one side. Thus even hereditary equality of packing and covering need not supply this form of elimination. This is a new stopping rule for the stock search. After duplicated and universal clients are removed, an exact bipartite pairing model can certify a successful case even when its first local elimination fails.

## Which seven reached the fifth count?

[Route enumerator](fiftynine/_jacobimarks.py) · [LVII one register](campaign57_rightsets.md#marks--the-first-answer-can-choose-the-only-writable-ordinal) · [LVIII changed prefix](campaign58_rightsets.md#marks)

In the same game of 162 candidates freeze the first two counts $(516,1),(129,0)$ and change only the branch with ordered answers $(1,0)$. The entries of a pair are the logical mask and kept flags. The two counts together cost five, with the three uses of the second name still due. The outside tree has height at most 15. Use any legal third and fourth counts. Require a live undivided node on which the fifth count is the specified $y$ and after which both disclosed games can finish immediately. Keep mandatory disclosure at the first opportunity everywhere.

For each $y$ try three conditions on that node. Require only $y$, also require exactly seven candidates, or prescribe the **same seven** $V$ that the old counts 768, 556 on children 1, 1 leave. Denote the designated route's contacts, marks, edits and receipt writes by $(H,M,E,W)$. The last three count decisions once on the route, including those paid before a sibling is announced. In particular a write after count one is possible on its answer 1 even if the second answer later leaves this route. Receipt charges use one rewritable register.

There are 4,144 possible pairs of counts with chosen children before any budget test for 596. Of these 222 leave seven and 14 leave $V$. For 636 the numbers are 5,873, 574 and again 14. Reject any mask outside the live positions, non-informative count, premature disclosure on the specified path or nonterminal group after the required count. Enumerate all $4^3$ kept-flag choices. For either later consecutive reset try every earlier ordinal admissible under the [receipt rule](campaign55_receipts.md). The two redemptions may use the same ordinal. If they use different ordinals the second must be 4, since after the first redemption that is the only new answer. The legal differences partition the same candidate groups, possibly in reverse order. Thus savings only change the contact bill. For fixed numbers of writes keep the greatest saving on that route. This is a lower bound for full trees even if the sibling completion would need a different earlier choice. The archive keeps the undominated route vectors, covering every nonnegative linear price on the four resources and every lexicographic priority.

| Required fifth | Any seven, minimum fresh contacts | Any seven, minimum with writes | All efficient route vectors for the exact seven, height at most 18 |
|---:|---:|---:|---|
|596|15|12|$(16,0,2,1)$, $(18,0,2,0)$|
|636|17|14|$(17,1,2,2)$, $(18,0,2,1)$|

Every displayed price has an actual tree. For **any seven** use $(2,0)$ on read three. On child 1 finish by $(872,1)$. On child 0 use $(84,0)$ and on its three children use $(272,2)$, $(y,1)$ or stop respectively, disclosing and finishing whenever required. These routes have three edits, no marks, and saving three by storing 84 after its answer. The sibling continuation costs at most 15 including its prefix and needs no additional edit. Thus the original forecasts of a compulsory write for a seven-member group and fewer than seventeen fresh contacts for 636 both fail.

If just the count matters without the cardinality condition, the fresh minima on the forced routes are unchanged. The two-write lower bound for 636 drops to thirteen on the forced route. This alone cannot certify a full tree of height thirteen since the outside and sibling costs still apply.

For $V$ use $(40,0),(768,2),(y,1)$ on successive children 1, 1. This is the order opposite the earlier 768-then-40 proposal. Only the fifth count redeems 516, if stored. The fresh cost 18 for 596 falls to 16. The same change takes 636 to 18. To get 17 on 636 one mark is necessary, and the original $(768,1),(556,1),(636,1)$ works with 516 then 556 stored and redeemed. In each case the complete sibling instructions in `exact` meet the stated height and use no additional marks or writes. In that array $-1$ continues along the designated route and lists beginning with $-2$ split the two disclosed games. The [test](../test_composition59_jacobipuncture.py) independently visits every sibling, rechecks both games, charges the full masks before redeeming and compares the physical count partitions.

The pricing distinction is visible even at zero marks. At height 18, free edits, 636 requires **one** write for $V$ and **zero** with its size alone. For 596 the corresponding strict jump occurs at height 17. This is an instance of the [two-erasure phenomenon](campaign59_jacobisearch.md) at a decision node. An observation can have the correct size yet lose which named objects must survive to the next step.

### Reversing the third and fourth counts changes who pays the edits

[Further prediction](fiftynine/jacobiorders.md) · [Independent optimization](fiftynine/jacobiorders.py) · [Detailed branches](../artifacts/campaign59/jacobiorders.json) · [Full replay](../test_composition59_jacobiorders.py)

Fix each contact, mark and write budget from the efficient route table. Minimize **total edits over the entire replacement subtree**, including *both* disclosed games whenever reached. Previously inherited instructions outside it are fixed and omitted as a constant. This is a stricter objective than edits charged on the specified arrival path.

| Required fifth on $V$ | Contact cap | Mark cap | Write cap | Minimum total edits | Third and fourth count | Kept flags on reads 3–5 |
|---:|---:|---:|---:|---:|---|---|
|596|16|0|1|3|40, 768|0, 0, 1|
|596|18|0|0|2|768, 40|1, 0, 1|
|636|17|1|2|2|768, 556|1, 1, 1|
|636|18|0|1|3|40, 768|0, 0, 1|

Here is the certificate. Keep all fourteen pairs of third and fourth masks giving $V$. Enumerate **also the dominated route bills** within the three budgets, including their reset statuses and all register choices. In every row every admissible route spends the entire mark cap, so no additional mark is allowed on a sibling. For each sibling with one or two steps left, minimize edits recursively over every informative mask and retained subset. Disclosure adds the two optimal edit counts. A mask adds its edit charge and the sum of child minima, taking the minimum over masks. At zero steps only a resolved client succeeds.

For a lower bound give all siblings unlimited contacts. In the calculation a spare allowance of 100 covers two fresh counts of even the largest mask. A receipt can change the contact bill only. For the upper bound spend the actual remaining contact allowance, with no sibling receipts, and save the attaining tree. In all four cases these two optima agree. For pruning, charge one for every remaining count omitting bit 256, since quota equals remaining depth on every one of these branches. Ignoring all other prices, all fourteen pairs permit zero such sibling omissions. Thus this cheaper logical relaxation alone misses the extra payment.

In particular it can be optimal to **spend a third edit on the designated path**. After $40,768$ keeping 2 at 768 gives the two-edit route witness. On each of two siblings an extra count is needed. With no spare mark, using 256 would cause an uncertified reset of that warm name. Omitting it costs one edit on each sibling. Releasing it immediately costs one edit at the common node and lets both branches use the names they need. The archived siblings actually use 258 and 272. Reversing 40 and 768 buys the two-edit solution for a fresh final count of 596. Compare the decision date in the [coordinate duel](campaign59_jacobichiral.md#closing-the-two-unit-gap-by-revealing-a-duel-one-vote-later). Which two alternatives must still be served after the first move determines the value of preserving an otherwise usable mark.

These optima fix the inherited two-count prefix, the exact arrival identities and the displayed contact, mark and write caps. Jointly optimizing a new root, or permitting more marks and writes to compete solely on total edits, defines a larger problem.
