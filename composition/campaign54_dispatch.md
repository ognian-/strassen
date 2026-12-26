# One dispatch error, a repair and a common target

[Assignment](campaign54_plan.md) · [LIII definitions](campaign53_calendars.md#dispatch-has-a-cube-of-optima) · [All state counts](../artifacts/campaign54/armlimits.json) · [Individual edit sets](../artifacts/campaign54/armchoices.json) · [Menus](../artifacts/campaign54/armmenus.json) · [Common installation prices](../artifacts/campaign54/armquotes.json)

**At 1,014 states a different installation first beats the historical optimum cube on the number of addresses needing protection.** The cube comes back at 1,016. With no protection it is the entire minimax family. A different question concerns migration from an installed arm to a common target. There the old ten-source optimum cube admits one disclosed correction for a simple price at every fee. The one-state adjustment for split 199 survives for the common historical prices, but already fails for the addresses whose errors raise them.

We distinguish a live redirect, an unused stored address and a choice of split. The fault is at most one redirect toggle. A fault does not change the split or mutate both pieces' outgoing decisions independently. The planner knows the fault when choosing the optional correction, before selecting a setting from a prearranged public list. A correction toggles that address back. We charge the correction separately. Below we also price a list of addresses declared before the fault. Installing an arm must keep its earlier splits. The two charge horizons are incoming rows 0 through 245 and all rows.

## A state formula on every legal setting

The three old arms partition the same 512 names into nonempty groups. A doubleton on arm $t$ differs by bit $t$, with $t=4,16,64$. Hence two groups on different arms intersect in at most one name. Keep the two splits on arm 4 and one each on 16 and 64 free to range over all $51,49,49$ available doubletons. Let $Y$ be the set of incoming addresses choosing the second piece. All unselected addresses are zero. Within one arm different nodes have different outputs. Equality across arms requires a common singleton report $x$ and indistinguishable future transitions on all nine letters.

For a proposed equality at $x$, take the two original rows containing $x$. A doubleton must be split. For each letter, intersect the two old successor groups. If empty the equality fails. Otherwise the unique name $y$ forces each doubleton destination to split and dictates its input bit. Continue from $y$. This is exact even when the path returns to the start, because the two split pieces inherit the same outgoing assignments. A consistent closure is itself a bisimulation and each of its requirements is necessary. A conflicting literal or excess split count is impossible.

Of 1,536 possible equalities, 760 survive. A useful property of **these actual rows** is that every forced bit in a surviving closure equals one and every forced split has at least one of those incoming requirements. The [calculation](fiftyfour/_dispatch.py) checks both assertions. Thus each surviving test is a positive conjunction $[S\subseteq Y]$. In particular adding a second-piece choice on a selected split can only reduce or preserve the state count.

A name appearing identically on three arms contributes two savings. Counting successful pairs gives three there, so subtract the simultaneous triple. The [simplified formula](../artifacts/campaign54/armterms.json) for the number of states is
$$
 N(Y)=1037-\sum_{S\in\mathcal P}[S\subseteq Y]
                   +\sum_{S\in\mathcal T}[S\subseteq Y].
$$
There are 1,391 physical nodes and 354 constant savings, 141 positive saving terms on individual splits and 23 on pairs. All three corrections belong to the same three splits $(4,205),(16,201),(64,150)$. Switch on all their inputs, with an additional split at $(4,319)$ whose inputs stay off. Separately they save zero. In pairs they save $3,3,4$. Together they save **seven**. This is a physical inclusion–exclusion example. The signed corrections are needed despite monotonicity of the underlying decision. We compared every cross-arm equality with physical partition refinement on 138 controls, including these eight corners with the additional split off and on and both ends of the old cube under all sixty single flips.

## How many addresses must be protected?

Declare a set of addresses whose error can be diagnosed and restored before use. At most one will need a repair. Outside this list the installation itself must stay within the state cap. For fixed split positions it suffices to consider the all-second setting. Indeed if it fails after clearing bit $e$, any feasible initial assignment must have $e$ set and also fails after losing it. Thus **every** such address must be protected. Restoring exactly these addresses attains the bound. This proves the reduction even if another assignment starts with more unused capacity on individual arms.

At the historical minimum each of the $2^{20}$ settings has the same response. Of sixty toggles, twenty keep the bill at 1,010. Six take it to 1,011, four to 1,012, six to 1,013, twelve to 1,016 and twelve to 1,018.

| State cap | Historical cube, addresses | Global minimum | Split choices attaining the minimum |
| ---: | ---: | ---: | ---: |
| 1,010 | 40 | 40 | 1 |
| 1,011 | 34 | 34 | 1 |
| 1,012 | 30 | 30 | 1 |
| 1,013 | 24 | 24 | 1 |
| 1,014 | 24 | 23 | 2 |
| 1,015 | 24 | 22 | 1 |
| 1,016 | 12 | 12 | 1 |
| 1,017 | 12 | 12 | 25 |
| 1,018 | 0 | 0 | 1 |

At 1,014 switch arm 64 to split 346 or arm 16 to 343. At 1,015 switch both. These gains concern deployment before the splits are frozen. An installed incompatible split cannot make that change.

[Count the settings](fiftyfour/_armdamage.py) by joining splits which occur in a common term. There are six nonsingleton components, each with at most four vertices. Enumerate local split subsets respecting the quotas. For each selected subset begin with every available monomial alive. If a bit is off, kill all terms containing it. For $r$ bits with identical incidences the choices are one all-on assignment or $2^r-1$ ways to kill those terms. Count assignments by the set of terms still alive. The damage from clearing a bit is the signed sum of surviving gains containing that bit. A bit in a surviving term is necessarily on. Increasing an off bit cannot hurt. Compose components by adding split counts and savings and taking the maximum damage. In a separate calculation merge the sorted damage lists of the all-second settings to obtain the protection table.

The resulting [archive](../artifacts/campaign54/armlimits.json) covers all 3,061,275 split choices and 20,729,964,401,191,718,182,400 legal input settings. The smallest worst state count under one unprotected fault is 1,018, attained by exactly the $2^{20}$ old optima. Every displayed best split choice and all its live faults are replayed. A total of 177 distinct physical checks suffice because the same settings win at several prices.

## Migrating an installed machine

Use the sixteen historical sources in [their original order](../artifacts/campaign53/installs.json), the six variants with 199 installed and no redirects set on that arm, and two earlier comparison cases (arm 4 alone and a repeated bare-199 case). This gives 24 labeled cases, including the duplicate for comparison. We evaluated every one of their 1,050 live one-bit toggles. A candidate extension pays the Hamming distance on the **installed arms**, including newly used addresses on those arms. A new arm is free. The earlier presets and the error count only where sealed.

Here is why one can keep every minimal edit set. For either missing arm 16 or 64 use all-second on 319 or 245 respectively. Each supplies six savings independently. For each choice of the extra split on arm 4 the [domination check](fiftyfour/_armbook.py) bounds the sum of *all* positive terms touching the missing arm by six. With both missing their joint positive sum is at most twelve. This covers the 2,450, 4,900 and 120,050 choices in the three comparisons, independent of the installed bits. No charge or installed choice need change.

In these reduced completions all terms are positive. Existing ones can be retained. At each possible extra split, from every monomial subtract the already set bits. Enumerate the unions of the remaining obligations. A minimal edit set must be such a union, since any other added bit could be removed without losing a gain. Compute the state count at each union. A mask enters its inclusion antichain at its own state count and exits as soon as any proper subset fits. For the prefix, project each union to paid rows, take the best cost per projection and repeat the same test. This also follows by projecting the full antichains and removing supersets.

The [catalog](../artifacts/campaign54/armchoices.json) uses the following references. A source row gives the installation and a list of triples consisting of the fault index (minus one for clean), prefix ladder and full ladder. Read the ladder at the absolute state cap minus 1,010. Its family lists indices into the mask table, whose entries are indices into the address list. An empty family means infeasible. A family containing the empty mask has price zero. The ladders go through 1,037, after which even the empty redirect set reaches the cap. The total is 19,034 distinct masks in 1,479 families. The largest family has 264 incomparable alternatives.

To implement a full edit, toggle the disclosed input on the old installation, add the marked decisions, and fill absent arms as above. The new arm-4 split is identified by any input it uses, or can be 243 when none occurs. For a prefix edit, take a full witness with that projection. The [forward check](../artifacts/campaign54/armcheck.json) matches every one of the 36,115 prefix occurrences with a full extension. It replays every distinct arm (1,215, 94 and 31 cases) from all 512 names through the original letter sequence. It recomputes simultaneous bisimulation on **76,350** distinct completions covering 215,260 full mask occurrences. The [independent fixed point](fiftyfour/_armrestore.py) starts at physical singleton agreement, removing pairs that fail a single letter until stable. It uses no signed monomial prices. The [original SAT enumeration](../artifacts/campaign54/armcontrol.json) independently reproduces the antichains at eight nontrivial changes.

For any family of attainable target words let $D$ be its sets of charged mismatches before a fault, and let $d=\min |D|$. A paid bit toggle at $e$ changes the minimum as follows.

* It drops by one exactly when $e$ occurs in a closest word's mismatch set.
* It rises by one exactly when $e$ occurs in **no** mismatch set of size at most $d+1$.
* Otherwise it stays fixed.

This follows by taking the minimum of $|D|+1-2[e\in D]$. The second test needs even nonminimal mismatch sets. For example an optional input can be changed without disturbing any requirement. Using the old antichain alone to predict its new price would be wrong. The implementation uses the new preset and builds the exact family again.

A source can therefore have the same adjusted minimum price as another while needing protection at different addresses. With the original redirects, the two full three-arm cases 8 and 9 have equal clean prices after adding one state for 199. The numbers of harmful live faults at adjusted caps 1,010 through 1,014 are $30,30,25,21,30$ versus $29,29,25,21,29$. Even a **single** fault, at $(4,90,8)$ on case 8, raises the price at 1,011, leaves it at nine at 1,012 and 1,013, then raises eight to nine at 1,014. With the bare 199 in case 16 a fault at $(16,96,7)$ instead lowers nineteen to eighteen at 1,011. It stops helping at 1,013 and helps again at 1,014.

[Harmful and helpful addresses](../artifacts/campaign54/armfaults.json) are given for every limit. A list of monitored addresses preserving every viable source's clean upper price must include the union of harmful addresses and that union suffices. For example at absolute 1,010, ten historical sources are possible and the common list has 18 prefix or 40 full addresses. At 1,010 adjusted, all sixteen are possible and need 27 or 49. Charging an infeasible installation a finite repair would conceal this difference.

### A one in unused storage

As a separate migration control, change any currently dormant stored zero on an installed arm to one. No transition to an absent output is run. The state of this storage is compared only on migration. Among 22,562 such faults there are genuine savings. In source 0 the numbers that save one full edit at caps 1,010 through 1,018 are $10,9,18,46,58,94,94,5,0$. In particular the 60 seals needed for the LIII value at 1,017 do not all give profitable one-bit changes.

The [dormant archive](../artifacts/campaign54/dormant.json) retains the per-split unions with their state counts, even the alternatives dominated on the original installation. For a fault at address $e$, in each admissible branch remove $e$ from each edit set when its destination is split (the bit may stay set), otherwise add $e$ to clear it. Restrict to the chosen budget and charge horizon, then keep the inclusion minima. This gives every antichain in compressed form. All recorded price shifts are relative to the clean viable limit. Impossible points stay impossible. [Decoder](fiftyfour/_armbook.py).

## One disclosed repair before selecting the common target

A menu consists of actual completion tables. It is installed before learning the source and fault. We allow at most one restoration of the erroneous live bit, announced before selecting a table. Declining restoration is allowed. A restored bit costs $\rho$ and each subsequent charged edit costs one. Faults outside the sealed prefix can be left alone for the prefix bill. It suffices to take $0\le\rho\le1$, since at a higher price one can always leave the bit for the ordinary edit. Regret means excess above the best **individual** bill at the same state cap and under the same repair rule.

### The ten viable installations at 1,010

For a fixed setting, forced and optional mismatches separate. Every one of these sources has a paid live mandatory bit initially correct for every target. Its loss increases every price by $\rho$ after the best restoration, and restoring any actual fault gives that upper bound. Thus the worst absolute minimum is $11+\rho$ with one setting, $10+\rho$ with two or more, on both horizons.

Here are the exact worst regrets. The final zero threshold $M$ is 38 on the prefix and 70 in full.

| Settings | Prefix | Full |
| ---: | ---: | ---: |
| 1 | $4+\rho$ | $6+\rho$ |
| 2 or 3 | $1+\rho$ | $1+\rho$ |
| 4 through $M-1$ | $\rho$ | $\rho$ |
| $M$ or more | 0 | 0 |

Only the optional bits affect regret. On the full three-arm sources the four initial visible words have, together with all admissible single changes, exactly $M$ different values. Every shorter source with an optional error is a projection of such a word. At price one the problem is ordinary Hamming covering. The [witnesses](../artifacts/campaign54/armmenus.json) include four words at pairwise distance at least three, and two words at distance nine on the prefix or thirteen in full. These force at least four centers for radius one and at least two until radius five or seven respectively. The old centers reach each bound, with new words as centers at radius zero. The [menu checks](fiftyfour/armmenus.py) build and replay 112 actual target settings.

At any intermediate fee the optimal radius equals the smaller of the corrupted radius at fee one and the clean radius plus $\rho$. For a lower bound take the integer clean optimum $r$. The absence of a fault forces at least $r$. A bound strictly below $r+\rho$ can use a restored word only at clean distance at most $r-1$. Its corrupted distance is then at most $r$ anyway. All other corrupted words must already be within $r$. This would force the fee-one radius down to $r$. The two corresponding policies give the upper bound. This argument uses the one-bit distance, so it also states where a multiple-error extension would need a new proof.

### A common target as the state limit moves

The complete sources force one common split choice within each compatible group. A split 199 and a split 319 on arm 16 cannot share a target at **any** cap under the specified split count. Use one setting for each required group when both are present. Sources without arm 16 can use the 319 setting. Each partial source is a projection of a full one with the same individual bill, checked on every shared possible error. Consequently even an extra choice of the other setting for these partial sources would leave the full-source lower bound in force.

Let $d_i(X)$ be the nominal distance from installation $i$ to a proposed setting $X$, $m_i$ the individual minimum and $\Delta_i(e)$ its change after a paid fault. For that fault and a fixed $X$, the bill is
$$
 d_i(X)+\min\{\rho,\,1-2[e\text{ is a mismatch}]\}.
$$
The individual bill is $m_i+\min(\rho,\Delta_i(e))$. Thus adverse regret can arise at a matching address. It increases by $\rho+1$ if the toggle there **improves** the individual price, by $\rho$ if it leaves it unchanged, and by zero otherwise. A mismatch cannot raise regret. This proves an exact continuum price rule without interpolation between samples.

Here is the size reduction for the [common-target optimization](fiftyfour/_armquote.py).

1. Set the mandatory common ones on 319 of arm 4 and 245 of arm 64. Use the common preset at 319 of arm 16 when applicable. It already contains all its required inputs. Copy every other universally fixed optional bit. Agreeing with a common required one never decreases the saving. Even on the changed bit the new worst regret is no larger, since forgoing a common one costs a full unit on the clean source and its loss cannot give an individual improvement. Optional fixed zeros do not enter any credit.
2. The two arm-64 variants differ in one optional bit. Their worse distance contributes exactly one at optimum. Another, fixed optional bit there can incur a harmless-to-the-individual fault for **every** source of the full product. Thus add exactly $\rho$ to the worst absolute price and to the worst regret computed with free optional restoration. In the latter calculation already include the extra unit for a matching beneficial fault.
3. The two arm-4 variants differ on $D=16$ or 20 paid bits. Choosing $k$ of those second-piece inputs gives distances $k,D-k$. Ten inputs determine the variable credit. For each $k$ take the largest possible saving by testing their 1,024 subsets and filling the remaining choices with free inputs. All beneficial faults here belong to the bare arm-16 installation, so this reduction preserves the penalty test too.
4. On 199 enumerate all 512 subsets of its nine useful inputs. Choosing $n$ gives cost $9-n$ to the old preset and $n$ to the bare preset. Check each matching beneficial bit from the individual price tables. Evaluate both conventions separately, then require a common target under both. The [results](../artifacts/campaign54/armquotes.json) include absolute and adjusted caps, and a direct recomputation on each installation and live fault at fees $0,1/2,1$ for every winning setting.

For the original 319 group the full absolute optimum stays $11+\rho$ throughout. Worst regret on full rows starts at $6+\rho$, rises to $7+\rho$ at 1,011, to $8+\rho$ at 1,016, to $9+\rho$ at 1,017 and to $11+\rho$ at 1,018. The historical 199 group gives the same table one state later. Part of the reason is that the **individual** planner can change the second split on arm 4, while a common setting must retain 243 for the installations already using it.

With bare 199 the full absolute optimum starts at $20+\rho$ at 1,011. It reaches $11+\rho$ at 1,016. Even with free optional restoration, at 1,012 the best full regret rises from six without a fault to seven with a fault. A useful flip can improve the private target and leave the common target a full edit behind. Choosing one 199 target to work under **both** presets yields a different full optimum again. By 1,019 its absolute price and regret both equal $16+\rho$. These results distinguish protecting an unmodified machine, pricing its migration and diagnosing one legal repair.
