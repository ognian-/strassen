# Campaign LVI · A public action that can never be taken back

[Supply and distance census](../artifacts/campaign56/fivecarry.json) · [Certificate](fiftysix/fivecarry.py) · [Physical checks](../test_composition56_fivecarry.py) · [Two-date comparison](campaign56_carrypair.md) · [Four-step comparison](campaign56_fourcarry.md)

**All 6,639 two-date targets that displace the alternate date-71 request are impossible under public protection, at every length and price.** All are attainable under the original endpoint-only rule. For example, on the original roster the [swap of dates 12 and 71](campaign56_transfercuts.md) has a protected ten-edit path of peak 96. On the alternate roster the corresponding legal swap has no protected route at all.

## A physically unique private request

The alternate date 71 carries $\{73,119,189\}$ on an address $A$. All three are exclusive to this address in the initial calendar. No other request in the entire supply covers more than one of the three. Thus any legal two-change target displacing $A$ has to move it to the other changed date. The [census](fiftysix/fivecarry.py) tries every other date and every possible replacement at 71 including the other original. It checks all required owners, deadlines and the public action. Count unused names with their physical multiplicities. Every such target serves 73 privately.

Every other supply address for 73 is a singleton. Private service therefore requires $A$ to be in the calendar. A transfer of $A$ must first remove it, since two simultaneous copies are forbidden. That forces public service of 73 immediately, which cannot subsequently revert to private. This argument uses no bound on the number of helpers, peak price or detour length. For example, install the singletons 119 at 60 and 189 at 65, put 73 at 71, move $A$ to 60 and restore 65. The sequence of public flags is false, true, true, false, false. On the alternate roster the first momentary loss of $A$ is decisive.

## The exact protected comparison at minimum distance five

Of the 7,578 original and 7,670 alternate distance-five targets, 90 alternate targets have this irreversible obstruction. **Every other shortest peak through five survives the obligation.** The proof below needs only the physical supply and the changed dates in the earlier [distance archive](campaign54_owners.md). In particular it avoids assuming that some longer protected witness must exist.

Here are the incidence checks used in the proof. Only dates 60 and 65 have no exclusive initial demands. No distance-five endpoint pair lies within $\{60,65,t\}$ for either single tail date $t\in\{81,82\}$. The pair of tail dates need not be excluded. Among pairs involving 11, 12 or 71, the only possibilities at this distance are 11 paired with 60 or 65, and on the alternate plan, 71 paired with 60 or 65. The latter are precisely the 90 excluded cases.

At most three dates can be touched. The case of two is [already settled](campaign56_carrypair.md). With three, one is a helper restored at the end of its use. Consecutive changes of a single date are excluded on a shortest path.

* If the helper cannot be changed until two other writes have occurred, its first removal is at step three or later. Between then and restoration there is at most one other write. The states bracketing the excursion therefore differ on at most one date and can be joined directly, contradicting minimality. This excludes 11 as a helper on both plans and 71 as a helper on the alternate plan. Each has three exclusive owners and no other mask covering two of them.
* If the first change of a helper needs even one earlier write, the displaced original cannot be installed anywhere else on this path. Its earliest installation elsewhere would be step three and it must be freed by step four for restoration at five. This forces consecutive writes to that other date. This observation applies to 12 and 71 on the original roster.

### Four reserve pairs suffice for three changing dates

A temporary request on a five-edit path lives between its installation and its replacement. During this interval the two other changing dates can have at most three distinct **written settings** in all, since installation and replacement already consume two edits. Any reserve date among 72, 74, 76 and 78 displaced in that interval has its exclusive higher owner covered by one of those settings. Each setting meets at most one reserve pair. All the temporary requests we replace below are disjoint from all four pairs.

For each replacement choose a pair untouched by the other written settings in that interval. Process intervals by installation time, using the new request on an already processed interval. A later replacement will avoid any overlapping choice. This also covers a reserve date displaced temporarily, since its lost high owner remains mandatory. Use a vacant singleton of the higher owner, distinct from the preceding and following name at the same slot. The original reserve date keeps its other new owner and the replacement earns a new owner. These are the same [physical pairs and name checks](campaign56_carrypair.md) as in the two-date proof.

### Original roster

Neither 12 nor 71 changes permanently at this distance. At least one of their original requests stays fixed. If the other is a helper its original never moves to a different date. Public service at the unchanged date 12 would require moving both 149 and 164 earlier. Each earlier displaced demand can be met in full only by its own initial address. The two replacement masks meet neither demand, and a single third slot cannot carry both displaced originals. If original 12 is absent, its two exclusive owners require separate addresses. Making 73 public at 71 would additionally need two earlier addresses for 119 and 189. No allowed substitute for the first pair meets the second pair.

This leaves singleton requests for 73. Replace every temporary one preceding 71 by a reserve singleton. Coverage of 73 itself always returns at or before 71. A permanent singleton before date 12 remains public once active. Could a later permanent singleton become public only during an absence at 12? The three touched addresses would then be that singleton and two separate suppliers of 149 and 164. The latter masks meet no exclusive demand outside 12. Both permanent changes would have to be at 60 and 65, an excluded pair. The transformed service is thus monotone, with no price or deadline increase.

### Alternate roster with 11 unchanged

After removing the impossible targets, 71 never changes. Use the same reserve substitutions for temporary singletons of 73 before 71. The remaining possible lapse needs both 119 and 189 advanced before 71. Replace the temporary contributors to any such joint advance by reserve singletons as well. If the advance involved only permanent contributions it would already persist. The only other mandatory owners in those requests, 177 or 124, are retained on 11. The possible outsiders 40 and 43 can disappear. Every covered owner whose earliest occurrence moves later retains service.

There is one tail issue to check when an outsider moves later. In any joint advance the two early suppliers can cover only $\{119,189,40,43,177,124\}$. If the third touched date were 81 or 82, its current request would have to retain 130 or 187 respectively, even when changed. No such request together with that six-owner set suffices for the exclusive demand of any early date other than 60 and 65, as checked against the entire supply. The three touched dates would then be 60, 65 and just one of 81 and 82, impossible for this distance. Hence no relevant temporary triple can defer an outsider onto a changed tail position. The unaltered singleton tail requests automatically meet both deadlines.

### Alternate roster with 11 changed

The displaced date-11 request carries $\{70,124,177\}$. It must move to the other permanent date, since otherwise the three exclusive owners cannot all be covered. The move order is forced. The two other changing dates first cover two separate members, 11 takes a request covering the third, the destination receives original 11 and the helper is restored. The helper cannot be restored before placing original 11 because that would leave one member uncovered.

For a public lapse the requests advancing 119 and 189 must be exactly $\{40,119,177\}$ and $\{43,124,189\}$. No singleton of 73 participates in this three-way cover. At least one of the two triples is temporary. Replace that temporary by the singleton of its required member, 177 or 124. Owner 119 or 189 is still served at 71. Removing the outsider saves one covered owner, offsetting even the loss of a nonempty date. The other triple and the possible supplier of 70 do not contain this outsider. The first occurrence of 177 or 124 is unchanged, and no deadline is affected. The [test](../test_composition56_fivecarry.py) replays an actual reversal and its repair.

This settles the protected shortest comparison through five and exposes an obstruction at even unlimited length. A shortest comparison does not locate all the cheaper longer routes on the remaining endpoints. The separate [charged path bound](campaign56_transfercuts.md) shows that the next improvement can require investigating markedly greater distances.
