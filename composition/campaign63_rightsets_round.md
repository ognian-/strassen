# Returning the table with three changes

[Forecast](campaign63_rightsets_predictions.md) · [Physical checks](sixtythree/rightsets_round.py) · [Costs and write masks](../artifacts/campaign63/rightsets_round.json) · [Original triangles, panels and closure](campaign62_rightsets_rank.md)

## The 28 writable phase entries

Keep the 247-host bank, core, contexts and loss process of LXII. Twelve dedicated slots take one phase A, twelve take one phase B and two dual slots support both. A replacement of a dual occupant by one of the opposite type pays two phase writes. From an arbitrary valid incoming table, service exchanges one missing name for one previously present name at a time. Require exact restoration of the incoming table on return to the initial service.

**The least universal peak is three changed sources and four phase writes.** The policy can operate online using the starting table and current transition. For comparison a fixed assignment for each service needs four changed sources, and the unconstrained bank with both phases on every slot uses two. These count physical names. The incoming-table and final-loss bit prices remain distinct.

Use the initial dedicated entries as permanent homes. There are two spare names per type. An absent home holds a spare of its type until changed. Order the dual slots A then B whenever both types are present, permuting their initial labels once if needed. This is only a convention for identifying the slots. At same-type exchange, seat any newly present home occupant in its own position, moving the displaced spare to the vacancy. At cross-type exchange, one dual slot changes type. Fill a vacated outgoing home with the released spare, and move any spare displaced by a returning home into the new dual spot. When a dual occupant itself leaves, the remaining dual occupant can move to the correct side. There are at most three changed positions, only one of which changes type. Equivalently the [enumeration](sixtythree/rightsets_round.py) starts from every state obeying the invariant. For each of 1,304 arrangements it checks every exchange against all successor arrangements and finds these bounds.

At return the previous service differs in just one loss. At most one dedicated home was absent. Restoring that position and both dual slots suffices. The dual order ensures at most one type change. The verification checks all incoming tables up to renaming by type and initial home, including all choices of the two initial spare losses. It does not require advance knowledge of the rest of the walk.

For sharpness take initial loss $\{a,b\}$ of two A names. Let $v$ be a dedicated B occupant and $w$ a dedicated A occupant. Move through losses $\{b,v\},\{b,w\},\{a,b\}$. With a two-source cap, first a B dual occupant must replace $v$ and $a$ take its dual position. Then $a$ must replace $w$ and $v$ occupy that same dual position. Closing now requires restoring $w$ and undoing the interchange of two B occupants. Three positions are necessary. Under a cap of three phase writes, the first two transitions still require the same choices since the type change already consumes two writes. The final three changes would however fit, so this triangle alone proves only the source bound.

For a four-write obstruction, choose another dedicated B occupant $t\ne v$ of the initial table. Take
$$
       \{a,b\},\ \{b,v\},\ \{b,w\},\ \{b,t\},\ \{a,b\}.
$$
Every step changes type, so a three-write cap allows at most two changed sources every time. The first step installs one dual B at the original position of $v$. That occupant is never removed. Under the cap, when a dedicated occupant leaves, only its own slot and one dual slot can change. When a dual occupant leaves, one dual slot must still change type, and at most one more slot could change. Here $v,w,t$ depart from three different dedicated positions in succession. At the final departure $a$ occupies the former position of $w$, again dedicated. The displaced B is therefore still at the original $v$ position on return. This proves sharpness with prescribed incoming table, even with full advance disclosure. If no incoming table is given and a separate one can be chosen for each isolated loop, these particular lower witnesses need not apply.

### Even a freely chosen initial assignment

There is a single loop defeating **every** initial table under either smaller cap. Start again at $\{a,b\}$ with two A names missing. Choose five distinct B names $v_1,\ldots,v_5$ and four distinct other A names $w_1,\ldots,w_4$. Keep $b$ missing and change the other lost name in the order
$$
          a,v_1,w_1,v_2,w_2,v_3,w_3,v_4,w_4,v_5,a .
$$
Each step changes type, so a peak of two sources or three phase writes permits at most two changed sources. At least one dual slot changes type. Thus at most one dedicated slot changes. Such a slot can change only if its occupant leaves. Indeed with a single changed dual slot its old occupant has the outgoing type and the new one the incoming type. With two changed dual slots no dedicated slot can change. If a departing name occupied a dual slot and just one dual slot changed, it is that slot, leaving no replacement of the departing type for a changed dedicated slot.

At least three of the $v_j$ are initially dedicated. Each remains there until its own removal. The B name replacing it in that position comes from a dual slot and must depart at a strictly later step, or the initial position cannot be restored. Each such future departure therefore uses an **initially dual** name, since an initially dedicated name has not left its own position before its first departure. Distinct initially dedicated departures require distinct such future names. The same replacement cannot leave two different positions at its unique departure. There are only two initially dual B names. The contradiction gives both sharp peaks even with full offline choice of the initial assignment.

## Two delayed writes on the actual script

Use the original row 26, both 16 and 28 starts, two registers and the 16-operation final block in either order. The rest of the script and the block operations remain unchanged. Redesign every output push within that block. One push means a single output bit from an actual computed linear form. Allow at most two pushes later than creation but before the block closes. Compare immediate pushes, end-of-date pushes while still resident, and additionally allowing the instant before overwrite. Continue charging every push, eight free initializations in the whole script, and inspect immediately after each operation.

| Requested pattern of wrong dates | Immediate | Resident | Before overwrite |
|---|---:|---:|---:|
| Some wrong interval |44|44|44|
| Always clean |45|45|45|
| Two or more separated runs |46|46|46|

The result holds for the stated scripts. For each of eight output bits list all subsets of the eight product or sum births that XOR to its prescribed column on the five active products. For every choice try the actual push dates. Record total pushes, number of delayed pushes and mask of dates with an unwanted coefficient. Combine by addition on the first two coordinates and union on the last. Costs above the known witness plus six extra charges can be dropped because charges are nonnegative. At price 44 the only possible erroneous intervals are the original eight dates or those after removing the first one or two according to the permission. This recovers the [earlier panel bounds](campaign62_rightsets_rank.md#an-inspector-needs-four-five-or-six-dates) on these schedules.

With exactly two delayed pushes and the final permission, a price-46 witness is wrong at local dates 9,10 and 14. For output 8 write product 12 at date 2, product 14 just before its overwrite at 9, the sum on products 13,14,3 at 11 and product 10 at 14. For output 128 write product 10 at 14 and the final sum at 15. Delay the product 3 contribution to bit 16 from 10 to 11. The other outputs and all tokens are in the archive. Thus even a clean inspection between two detected errors can miss a later violation. The two extra charges are essential for a split on this block. The price-44 interval remains usable when returning to the panel tests on [matrix exchanges](campaign63_rightsets.md).
