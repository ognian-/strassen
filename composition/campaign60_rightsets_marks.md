# A choice of the first count saves contacts only on some arrivals

[Overview](campaign60_rightsets.md) · [Prediction](sixty/rightsets.md) · [Search](sixty/rightsets_marks.py) · [Entire policies](../artifacts/campaign60/rightsets_marks.json) · [All branches](../test_composition60_rightsets_marks.py)

## Moving the very first mask

Use the [162-state game](campaign59_jacobipuncture.md#which-seven-reached-the-fifth-count). Select any legal first logical count and any active branch of four counts, with mandatory disclosure the first time either disclosure condition holds. The designated fifth count is 596 or 636. It must still be undivided on arrival. After answering it both disclosed games must be finished on every surviving branch.

Write $V$ for the original seven states reached on ordered answers $1,0,1,1$ to 516,129,768,556. Compare keeping exactly $V$ with keeping any seven. Price peak contacts, total marks and edits across **every** instruction in the tree, and the number of times a single ordinal register is written. In totals a shared prefix is paid once. A contact bound must hold on every path. With zero marks and no saved ordinal, the new minima are

| Fifth | Any seven after 516,129 | Any seven, free first count | Named seven after 516,129 | Named seven, free first count |
|---|---:|---:|---:|---:|
|596|15|13|18|18|
|636|17|16|20|20|

The first count 530 attains the cheaper unnamed minima in both cases. The logical routes are 530,1,32,128,596 and 530,1,128,6,636. The first count uses the initial warm 512 then releases it. The next three keep neither flag. The last uses 512 cold. The former naming premium of three rises to five and four, respectively. Keeping the number of histories on a branch while changing their identities becomes an even worse guide to the possible downstream costs.

### Lower bound without naming

A designated route uses four distinct informative masks before the requested count. Once a singleton was read, it cannot vary on the surviving branch. The fifth read still needs all its positions live, and it lacks the always-allowed position 256. Thus no earlier singleton may overlap the fifth read.

Relax the other prefix restrictions. Enumerate unordered sets of four masks by increasing total population count of their bits. Split the whole game on each and keep only cells of size at least seven. If the fifth mask already has a dead position, further restrictions cannot restore it. Require a terminal split of a seven-state cell on the fifth test, in the same game and with the same disclosure conditions. Up through total width six this gives four cells for 596 and fourteen for 636, all of width six. For 636 there is also no solution with total width seven using ordinary bits alone.

Each use of a flagged mask costs an extra slot. Using the always-allowed 256 also entails a cold charge at least once. The last count costs at least its width plus two including the slot and the cold 512, unless that name stayed warm throughout. In the latter case each of the five counts has a slot charge, enough by itself. In the width-six list 596 needs at least one prior slot and 636 at least two prior slots or one prior slot and cold 256. Hence the respective lower bounds are $6+4+1+2=13$ and $6+6+2+2=16$. Width seven also requires at least one prior slot for 636. Wider prefixes cannot improve the bounds. This relaxation rules out even different choices of the arrival set, kept flags and sibling subtrees.

### Exact lower bound for the named set

Only 31 of 1,023 nonempty masks are constant on $V$. Start with all 162 states. For each such mask with all positions live require an informative fork and take the unique child containing $V$. Reject the second mask if it reuses a position, and reject premature disclosure anywhere on this designated branch. Use the actual reset rule. The resulting 2,588 routes reach $V$ exactly. Keep the full set of possible initial counts, including those different from 516.

At each date try every subset of flags to keep. Record current warmth, its reset certification, the remaining due count, and mark budget up to one. For each such state retain the least contacts then least edits, adding the widths of ordinary positions. With successive resets, a saved earlier count $y$ is usable at $x$ only under the [physical count rule](fiftyfive/_receiptcheck.py) and only for a strict reduction with the same ordered partition up to reversal. The fourth and fifth reads can redeem the same ordinal. If different and both used, the second has to be 4. In all cases write only **after** the recorded answer, on the reached branch. It remains written and charged if a later answer sends service to a sibling.

The named minima at zero marks and one write are 16 and 18, unchanged with a second write. With one mark and two writes the cost at 636 becomes 17. These are route lower bounds across all possible first counts. They become full-tree optima by the separate replays.

## The full branch charges

The following are full-tree **attainments**. Each row gives the prefix on the designated branch. A write list gives the date of the stored ordinal, each used at read five unless both are shown, when the first is used at four. The entry $1$ in the second row, for example, is paid when the first answer selects the continuation, even on paths that subsequently separate from it. Edits before and after the sibling optimization include the common prefix.

| Prefix | Fifth | Arrivals | Marks | Writes | Peak contacts | Edits before | Edits after | Leaves in both games |
|---|---:|---|---:|---|---:|---:|---:|---:|
|530,1,32,128|596|Any|0|–|13|41|39|113|
|516,129,40,768|596|Named|0|1|16|20|15|81|
|516,129,40,768|596|Named|0|–|18|20|15|81|
|768,40,516,129|596|Named|0|–|18|39|34|143|
|530,1,128,6|636|Any|0|–|16|44|37|126|
|516,129,40,768|636|Named|0|1|18|20|15|81|
|516,129,40,768|636|Named|0|–|20|20|15|81|
|768,40,516,129|636|Named|0|–|20|39|34|143|
|768,129,556,40|636|Named|0|3|18|32|28|125|
|516,129,768,556|636|Named|1|1 then 4|17|16|12|71|

An attempted 596 prefix $768,40,129,516$ with receipt 4 attains the route bound 16, but the sibling search failed to finish it. This excludes no policy. The second row attains 16 legally. The fresh named comparison has two ways to reach the same peak with different first addresses, at 15 versus 34 edits on these implementations. Changing the first count can therefore preserve the optimum peak while substantially changing the cost of the full tree. The [earlier two- and three-edit optima](campaign59_jacobipuncture.md#reversing-the-third-and-fourth-counts-changes-who-pays-the-edits) omit a fixed outside tree and optimize the entire replacement under that prefix. The charges above include the outside tree as well.

The auxiliary search proposes honest sibling continuations using a bounded list of promising splits. A failure there has no force as a lower bound. After obtaining an entire legal tree, fix its logical masks and answer branches, the values retained on the designated path and the register actions. On each other node minimize the sum of edits at the stipulated height by allocating any permitted flags without new marks. The two disclosed games are both charged, and all children inherit the same flag choice for their incoming read. At a fixed node and inherited state keep the smallest total over its four choices, adding the minima of the children. The archive records the improvement over immediate release, the final policy on every child and the full ledger. This is optimal for the stated fixed masks and designated decisions. It does not minimize edits over arbitrary decision trees.

The [common-count study](campaign60_rightsets_witness.md) gives a reverse experiment. Keep 530 as a physical device but precommit the fourth-count address before the first answer. Test how many designated sets still admit the same cheapest policy. Conversely ask in the witness game whether changing the protected site after a first answer can replace the one late client bit. The common distinction is between purchasing an observation and retaining a usable choice of what to do on its several outputs.
