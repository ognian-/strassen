# Shortest diagnostic migrations and the price of earlier warnings

[Preliminary forecast](fiftysix/decision_plan.md) · [LV prices](campaign55_livechanges.md) · [Verifier](fiftysix/shortmoves.py) · [Addresses and scripts](../artifacts/campaign56/shortmoves.json) · [Independent replay](../test_composition56_shortmoves.py)

The **91-edit route at 1,021 shortens to 79 and no further**. It needs no diagnostic on a charged address. At 1,024 a different 149-edit route needs exactly 123. Among the 228 feasible conditions, 25 of the earlier witnesses shorten. These benefits come from leaving some redirects of a temporary split unused.

For a separate persistent-error contract the smallest peak on a shortest migration from 1 to 2 at 1,016 is **35**, between the immediate adjustable price 30 and fixed price 40. A one-date warning alone still costs 30.

## Every minimum diagnostic price

Use the [LV four tables](campaign55_livechanges.md#releasing-a-split), with all second choices at endpoints. The three-digit notation $i\to j$ below uses those same corner numbers. Each edit alters a single redirect, or changes the address of an installed split on the same arm after clearing its incoming redirects. Every intermediate table must respect both the state cap and the earlier optimal diagnostic price, for either a fixed or a revisable list. Prefix pricing charges only incoming rows below 246 while protecting later addresses for free. With fixed splits the [24 presets](campaign55_livechanges.md#installed-splits) already have sharp one-way lengths by inclusion. Incompatible frozen splits still cannot migrate.

Except for the following **prefix** cases, every feasible minimum price is attainable in exactly 29 edits per changed arm. This includes all full-address cases. Each differing arm has fifteen incoming redirects on one split and thirteen on the other. The 28 toggles and a move are compulsory. Direct attainment replays the archived transition choices. At 1,016 all pairs involving 3 remain impossible.

| Cap | From and to | Revisable | Fixed |
|---:|:---:|---:|---:|
| 1,017 | 0 to 1 | 79 | 79 |
| 1,017 | 1 to 2 | 58 | 77 |
| 1,018 | 0 to 1 | 79 | 79 |
| 1,019 | 0 to 1 | 77 | 77 |
| 1,020 | 0 to 1 | 79 | 79 |
| 1,020 | 2 to 3 | 79 | 79 |
| 1,021 | 0 to 1 | 77 | 77 |
| 1,021 | 2 to 3 | 79 | 79 |
| 1,022–1,023 | 2 to 3 | 77 | 77 |
| 1,024 | 0 to 3 | 104 | 104 |
| 1,024 | 1 to 3 | 123 | 123 |
| 1,024 | 2 to 3 | 75 | 75 |

### Length lower bounds

Let $Y$ denote enabled redirects. The signed state formula gives $N(Y)$ and
$$
 D_b(Y)=\{e\in Y:N(Y\setminus e)>b\}.
$$
Intersect with the charged prefix as appropriate. On compatible admissible settings adding enabled redirects can only improve state count and shrink this set. At a replacement the split being moved has no active redirects. The other three positions form the relevant triple. To test a required replacement, fill positions under no separate charge, retaining exact subsets on paid temporary positions. This gives necessary conditions. It suffices to try unions of the temporary portions of positive monomials. Indeed dropping bits outside the union of **all active** positive supports loses no positive savings. After clearing any retained bit, those supports still satisfied are also preserved. Losing negative terms could only help. This proves the reduction even with the signed corrections.

* **0 to 1 and 2 to 3.** At the indispensable change on arm 16, the other three original positions filled completely already violate the diagnostic price. A missing common position $r$ costs at least $2+2|\mathrm{incoming}(r)|$ above the base length to remove and restore. With only one position replaced, its temporary occupant $t$ additionally costs twice the cardinality of its active subset at this transition. Enumerate each $r,t$ and take the minimum including the lower bound for two omitted common positions. For 2 to 3 at 1,021 a nine-bit subset on 386 works in place of 243, giving $29+2+30+18=79$. The archive retains the exact nine addresses. In these cases the lower bound from just this transition is attained even with the required endpoint constraints.
* **A constraint at either end.** After a first release of $r$, let $s$ be the first other original position released, with $t$ installed in place of $r$ at that instant. Consecutive changes to the first slot can be compressed to a single move. A return to $r$ before touching any other position can be deleted by keeping the original setting full, then making the required later changes. This only relaxes the state and diagnostic tests. Hence on a shortest route with at least two distinct releases one can take $t$ outside the starting table. Test both triples, filling unchanged originals, retaining the actual temporary subset, and taking a union of required lists when fixed. Apply the same argument backwards at the destination.
* **1 to 2 at 1,017 with 13 fixed prefix addresses.** The first two releases have to be 245 on arm 64 and 343 on arm 16. Only 389 on arm 64 can be present at the second, with at least nine active redirects. This forces $58+1+18=77$.
* **0 or 1 to 3 at 1,024 with zero prefix addresses.** Reading backwards, the first two releases force 243 on arm 4 to be removed first, with at least seven enabled temporary redirects. For 0 to 3 this costs $58+2+30+14=104$. For 1 to 3 the forward test forces removing 343 on arm 16 first, putting at least ten enabled redirects on its replacement. Different arms make the two charges disjoint. The total is $29+2+30+14+2+26+20=123$. A direct one-move route fails the first triple test in this last case.

For attainment the program takes the earlier split route and enumerates partial settings with exactly the lower-bound cost. Every selected pair of successive triples joins through their compatible union, adding before deleting. Both ascending and descending within-split address orders are replayed. Each complete prefix is independently checked by the signed formula. The archive maps integers in a script to entries of `addresses` and triples to arm, old split and new split. Each test row begins with prefix flag, cap, start, end, fixed flag, requested price, old and new lengths, number of trials, and ranges for cumulative diagnostics, edit charges, persistent peak and persistent total. It ends with the chosen length, state peak, diagnostic union, diagnostic peak, cumulative diagnostics, edit charge, persistent peak, persistent total, an early warning and script index. The edit charge for one toggle is one plus the zero-based incoming row. Select first by that total then by cumulative diagnostic charge among these trials. This second comparison uses the named routes and two orders only.

## A persistent loss

Use an absolute assignment on writing a redirect. An unplanned loss of a live one persists until corrected or overwritten. A spurious one cannot hurt state count and is reset at a release, which atomically clears the dormant row. The release interlock is assumed reliable. A machine requiring paid diagnosis of a spurious one before release would need a separate interlock bill.

With inspection available at every attempted use, the original $D_t=D_b(Y_t)$ still suffices. A previously harmless fault can be found on its first harmful date. To require earlier warnings, instead choose a list at each date that must detect a fault **when it occurs** if the fault will cause trouble later. After that intervention opportunity the fault can persist unseen. For a one-edit horizon the necessary list is $D_t\cup(Y_t\cap D_{t+1})$. On addition it is $D_t$, on removal it is $D_{t+1}$, and at a release the relevant sets agree. Thus the peak stays unchanged. For indefinite persistence the exact list satisfies
$$
 G_t=D_t\cup(Y_t\cap G_{t+1}),\qquad G_{\rm last}=D_{\rm last}.
$$
The lists coincide with the addresses active continuously through a future harmful date, including today. A deletion ends that continuous interval. This proves necessity and sufficiency, and preserves the fixed union. On 180 chosen rows a proper early warning occurs. For example from 1 to 2 at 1,016 on the selected 58 edits, address $(4,90,8)$ is safe initially but first harmful at edit three. The two order controls give persistent peaks 36 and 38.

### Sharp peak 35 on the 58-edit route

At 1,016 the first move must change 343 on arm 16 to 319. Let $B$ be the enabled triple at that move filled completely. Let $F$ be the 30 immediate diagnostics on the filled triple at the second move. Along any shortest path, track the subset $U$ already enabled on the new 319. The common arm-4 addresses and the new addresses in $U$ persist to the second move. Thus at this subset an unavoidable list is
$$
 D_b(B\cup U)\ \cup\ (F\cap(B\cup U)).
$$
The first term follows by filling the old arm-64 addresses still eligible. Clearing any of these earlier cannot improve the bound. The second follows from persistence to the prescribed second move. Keep all old arm-64 addresses until the new fifteen have been enabled. During additions immediate lists decrease, during deletions they increase to $F$, and after the second move they decrease again. This attains the displayed bound through the additions. Before the first move $F$ on the common arms is already contained in its 30 immediate diagnostics. After full addition the second release costs at most 30.

Group the fifteen incoming addresses by their incidence among **all** signed terms. Until a group's last bit is set no term using it is active. Postponing its other bits until immediately before that last one can only reduce the second term while leaving the first unchanged. Within a group place an address in $F$ last if possible. Optimize over subsets of the six groups by taking the larger of the completed and just-before-completion prices and the prior optimal peak, minimized over possible last groups. This gives 35. The archive includes the order and all fifteen list sizes. This optimum concerns shortest paths under the persistent warning contract, with a single fault and no guard reset before overwrite.

## Transfer back to the compiler

On [the actual six compiler slots](campaign56_orderfees.md), an available edit decreases the bill exactly when its mate in the same two-slot group is present. That property persists under all disjoint edits. Such a completion can be moved earlier across other groups without exceeding any earlier prefix ceiling. Completing pairs immediately gives $3!2^3=48$ orders, with sum of the six excesses $2+1+3+2+4+3=15$. Separating the first two pairs gives 18 on the other 96 reserve-four orders. The earlier order classes therefore all contain minimum-sum representatives. A requirement of equality at an intermediate read needs its own test. This is the same limitation seen on the dispatch detours, where tightening the diagnostic price from nine to six can increase the sharp length by two even as the state cap rises.
