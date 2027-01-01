# LX · How much of the cap must arrive between purchases?

[Real receiver](campaign60_polelimit.md) · [Prediction](sixty/polelimit.md) · [Earlier informed menus](campaign59_gainmenus.md) · [Public tags](sixty/polelimit_cap.py) · [Drawings and exclusions](../artifacts/campaign60/polelimit_cap.json) · [Hidden law](sixty/polelimit_blind.py) · [Joint drawings](../artifacts/campaign60/polelimit_blind.json)

**Six public messages about the cap suffice to stay within one terminal history of the fully informed schedule. Five fail.** Hiding whether one or two erasures must be survived raises this minimum to eight. The final obstruction turns three separate pair coverages into one compulsory triangle.

## Protocol and what is paid

Start with the original phases and the open leading intervals of the [nine-site gain test](campaign60_polelimit.md). Call $k$ the number of opened *minimum* cross-radius pairs, from zero to 27. For a pair its minimum is tested with just that pair exempt from vulnerability. Nine internal pairs, within $adg,beh,cfi$, are always stable. The [calendar](../artifacts/campaign60/polelimit_front.json) verifies the same cross-pair order for all four error models at each fixed erasure count.

1. The sender knows $S$. Commit to one of **three** actual triples of helper sites, without knowing the cap. This choice must be the same for the same $S$ across budgets. Three is the minimum over the whole family because the top budget already needs three.
2. A public tag depending only on $k$ is supplied between purchases. The sender and installer have the same dictionary. From $S$ and tag alone the sender now selects a continuation to six helpers. It leaves a terminal triple $Q$ still available for omissions. Pay the number of distinct histories (first triple, $Q$) active for this tag. Charge the public alphabet separately.
3. After six disclose $S$, the exact cap and the operating law. Finish at the informed minimum product count in every case. The four-phase surcharge can be added here. This disclosure permits the final choice between omitting one helper and two whenever a specific placement clears inside a level.

In the first experiment the erasure law is known throughout. In the second the tag names a group of **normalized levels** of whichever law holds. Both the law and the numerical cap remain hidden until after six. The external source of the tag knows the operating law. Equal $k$ across laws need not mean equal numerical cap. All statements compare deterministic zero-failure policies.

Use as reference $P(k)$ the [LIX](campaign59_gainmenus.md#how-much-of-that-information-must-actually-be-sent) number of terminal histories keeping the *minimum informed first count*. This is seven on $k=0,\ldots,4$, then eight through nine, nine through 15, ten through 19, eleven through 21, twelve through 23, thirteen through 25, fourteen at 26 and fifteen at 27. The reference sometimes uses two parents. We charge the blind policy's three parents separately. Its reported excess is the worst over $k$ of the actual tag's terminal count minus $P(k)$.

| Public alphabet at most | 1 | 2 | 3 | 4–5 | 6–7 | 8 or more |
|---|---:|---:|---:|---:|---:|---:|
| Known law, minimum worst excess | 8 | 4 | 2 | 2 | 1 | 1 |
| Hidden law, minimum worst excess | 8 | 4 | 3 | 2 | 2 | 1 |

If the public dictionary cannot be reselected and one charges the **union** of histories across tags, 15 are necessary at the top alone and sufficient everywhere, even with no tag. This also covers a cap known privately to the sender with the whole terminal dictionary charged. Merely achieving the correct final product count at unbounded message price requires no middle disclosure.

## Why these are small finite questions

At the top every pair must be reservable, by taking exactly that pair exempt. No two first triples can meet. A common vertex and one vertex of the third would form a pair obstructed by all choices. Thus the first triples partition the nine sites, with 280 unordered possibilities. A pair across two parts has only one possible parent, the third part. This right to reserve both endpoints at the top forces that parent even when the pair is still closed. At a closed pair the terminal triple must retain at least one endpoint. For each parent its history list must therefore touch every vertex of at least one of the other two parts, else an uncovered pair crosses them.

For a fixed law the following 45 requests are necessary and sufficient. Assign each **one fixed parent**.

* Each of the 36 pairs requires a parent disjoint from it, and some terminal triple there retaining both endpoints when open or at least one otherwise.
* Each exceptional line requires some terminal triple retaining a pair on it. Exempt just the line to force this. All its pairs are then stable.

For sufficiency, any $S$ with an internal pair exempt can use that pair. An exempt exceptional line can use its line request. Otherwise take a cheapest eligible omission for $S$ independently of the cap. Its actual threshold cannot be below its minimum-pair threshold. Buying fourth phases on additional recipients can only decrease the optimized leading gain, and the same direction holds for the frozen extrema. Hence when this omission is needed its pair request already reserves it. When no pair succeeds, at least one of its endpoints is retained. A sole exemption can be extended to an internal pair through that vertex. With no exemptions use any terminal history. With $S$ empty use an internal pair whose terminal triple is necessarily noncollinear. The same argument for a tag covering several levels requires only the highest level, since the obligations on a pair become stricter.

Each parent has six free sites and twenty possible terminal triples. A local subset of triples is represented by the union of its edges. Starting from the empty union, insert the twenty triangles one by one, keeping a smallest drawing for each of the 6,115 distinct edge unions. The vertex condition leaves 6,033. The edge union determines every ordinary pair, endpoint and line answer. The code stores admissible unions as bitsets, intersects them as it assigns requests to parents, and prunes when the sum of the three cheapest remaining local drawings already exceeds any tag's allowance. All 45 requests are checked independently on every returned list. The [archive](../artifacts/campaign60/polelimit_cap.json) gives first triples, zero-based parent assignments, and terminal triples by parent per tag. Entry 0 is an additional two-budget control.

## The exact lower checks for a known law

At the nine plateau endpoints $4,9,15,19,21,23,25,26,27$ any three-parent policy costs at least $7,\ldots,15$ respectively by the LIX lower bounds. At four use the standalone terminal bound. Later three is already the minimum first count. One tag with excess $r$ can therefore cover at most $r+1$ endpoints. This proves the basic counting bounds.

Even *unlimited* cap information in the middle cannot attain zero excess. Consider eight histories at $k=9$ and ten at $k=19$. Only four of the 280 partitions permit both counts if assignments may be reconsidered. In each, a particular pair has incompatible owners. The parent tests here even relax the closed internal assignments and allow each line with an already open edge to use that edge freely.

| First triples | Exempt pair | Only owner at nine | Only owner at nineteen |
|---|---|---|---|
| $abd,egh,cfi$ | $ad$ | $egh$ | $cfi$ |
| $bcd,egh,afi$ | $eg$ | $bcd$ | $afi$ |
| $abe,cdf,ghi$ | $ab$ | $ghi$ | $cdf$ |
| $bce,adf,ghi$ | $ad$ | $bce$ | $ghi$ |

The cost of a **blind first assignment** survives knowing the whole dictionary of prices by date six. This obstruction also handles part of the five-tag lower bound. For excess one, five tags over nine endpoints must group them into four adjacent pairs and a singleton. If the singleton comes third or later, the first two tags require exactly the incompatible eight and ten counts above. For a first or second singleton, the remaining groups require respectively

\[
 (4,8),(15,9),(21,11),(25,13),(27,15)
 \quad\text{or}\quad
 (9,8),(15,10),(21,11),(25,13),(27,15),
\]
where each entry gives the largest level and its terminal allowance. Only two and seven partitions respectively pass the individual tests. Intersecting assignments over the five groups rejects all of them for each erasure order.

For upper bounds, the exact [witnesses](../artifacts/campaign60/polelimit_cap.json) have the following group ends and bills. Each list starts at level zero and continues just after the previous end.

| Tags | Largest levels | Terminal counts |
|---:|---|---|
| 1 | 27 | 15 |
| 2 | 19, 27 | 11, 15 |
| 3 | 15, 23, 27 | 9, 12, 15 |
| 6 | 4, 9, 15, 21, 25, 27 | 8, 9, 10, 11, 13, 15 |

For six tags the first triples in the returned schedules are $acf,beg,dhi$ under one loss and $acd,beg,fhi$ under two. At just the two extremes, the fixed first menu $abd,cfg,ehi$ can even achieve six histories through $k=2$ and fifteen at the top, taking advantage of the extra first parent at the bottom. The conflict lives at intermediate levels.

**Installed control.** Freeze the old 15 histories in the [LIX drawing](fiftynine/gainmenus.py) at $k=27$. Enumerating all $2^{15}$ active subsets gives minima 10, 11, 12, 13, 14, 15 through levels 7, 10, 12, 16, 22, 27 respectively. Parent assignments can be held fixed across those six smaller activation menus. Six tags are necessary and sufficient to attain this installed curve, since each differing minimum forces a different active count. Changing the terminal library matters even when the best high-cap bill stays fifteen.

## Hide the erasure law too

[Joint test](sixty/polelimit_blind.py) · [Exact exclusions and policies](../artifacts/campaign60/polelimit_blind.json)

With the same $k$, the two erasure laws swap the order of the first four openings and of $de,ef$ at 25–26. At $k=25$ their union already requires all 26 openings, costing at least fourteen histories. But counting pair requests alone loses another distinction.

Aside from an internal pair or an exempt line, the only way to have multiple possible pair omissions is to exempt a noncollinear triple meeting all three radii. Of the 18 such triples, 16 admit one common cheapest pair through both erasure laws and all four error models. For the other two the exact requirements on the terminal triple are

| Exempt | Keep one endpoint | Keep this pair | Then this pair | Finally either pair |
|---|---|---|---|---|
| $dfh$ | 0–12 | $dh$ at 13–20 | $fh$ at 21–25 | 26–27 |
| $bdf$ | 0–14 | $bd$ at 15–23 | $bf$ at 24–26 | 27 |

For each level and law take the first cap in the level at which a two-site omission is feasible. Reserve one of the pairs already feasible there. If none ever is, one free endpoint suffices. Intersect over the hidden contexts and over the levels receiving the same public tag. This computes the displayed requirements, including levels where only an interior cap enables the omission. The necessity already holds for the original one-error comparison. The displayed policies also work if the number and placement rule for errors are disclosed at the end.

A first parent for either exception must avoid the entire exempt triple, because it may need to reserve each of the two indicated pairs. Only 130 partitions permit both. For lower bounds take the nine previous endpoints and **also 20**. Group these ten levels arbitrarily into the allowed tags, including noncontiguous possibilities. A policy using fewer tags could be split without increasing a bill. Discard a group if the lower price at its top already exceeds the permitted excess above the reference at its bottom. For three tags and excess two this leaves one grouping, rejected by the joint assignment test. For seven tags and excess one, 48 groupings remain, of which 35 pass at least one individual partition screen.

The last four relaxed survivors all have parents $bcf,aeg,dhi$. All put **20 and 21 in a single tag**. For $dfh$ the same terminal history under $aeg$ must then leave $dh$ and $fh$ together. Initially the test only requires that all three edges of $dfh$ appear in the terminal list. Recompute the local edge-union prices at this tag starting with the *literal triangle* $dfh$ already present and costing one. Repeating the joint assignment with these costs rejects all four survivors. The projection to separate edge coverages was exact for the known-law problem but too weak here.

The [joint upper witnesses](../artifacts/campaign60/polelimit_blind.json) list the actual terminal reserve for each exceptional exemption in every tag. Their ends and bills are

| Tags | Largest levels | Terminal counts |
|---:|---|---|
| 1 | 27 | 15 |
| 2 | 19, 27 | 11, 15 |
| 3 | 15, 23, 27 | 10, 13, 15 |
| 4 | 4, 15, 23, 27 | 9, 10, 12, 15 |
| 8 | 4, 9, 15, 19, 21, 23, 25, 27 | 8, 9, 10, 11, 12, 13, 14, 15 |

In the eight-tag schedule the sender uses parent $aeg$ for both exceptional vulnerabilities. For $dfh$ it reserves $bdh$ at the tag ending at 19, $dfh$ for 20–21 and $cfh$ for 22–23. Thus distinguishable histories in the physical calculation come back as a whole-intersection obligation in the search. Conversely, testing which piece of the history must be paid for directs the real calculation to the two crossing pair preferences. An unmarked edge count cannot certify the seven-tag boundary.



## Return to equality and finite displacement

The same policies work at exact leading caps and with caps moving inside the small finite windows. Use the actual number of minimum pairs cleared in the hidden chart for the public tag. The [transfer check](sixty/polelimit_blind.py) orders each installation by its leading class and then by its signed correction, checking both signs alongside the leading order for both erasure counts and four error laws. In each of these 24 comparisons the pair prices with all other sites vulnerable remain minimal. The ordering of these minima is unchanged within each erasure law, as are the 16 common pair choices and the two special demand profiles. In particular the terminal histories above can be chosen without knowing the sign. Disclose it with the other physical data after six for the final purchase and decoder. The open cells still impose the same lower bounds. This result uses a tag indexed by the actual level. An instrument that rounds a numerical cap to the nearest leading threshold could send the wrong tag.
