# Campaign LVI · An exact protection theorem for the two-date graph

[Structural checks and constructive rewrite](fiftysix/carrypair.py) · [Physical examples](../artifacts/campaign56/carrypair.json) · [Independent tests](../test_composition56_carrypair.py) · [What changes when other dates can be borrowed](campaign56_gateproof.md)

**For both plans, protecting a public action for 73 after its first appearance leaves the entire price versus distance frontier unchanged on every two-date graph.** This includes arbitrary temporary requests at those two dates. If there is no route in the two-date graph, both frontiers are empty. With other dates available the protection can add exactly four substitutions at a fixed price.

Use the [83-date model](campaign55_peakdates.md), including upfront constraints on coverage, distinct physical addresses and deadlines at dates 81 and 82. The objective at a length allowance is the smallest maximum private bill including all intermediate states. Protecting 73 amounts to requiring an initially private Boolean signal to be nondecreasing. Remove consecutive changes to the same date by keeping the last, deleting a return completely. Only alternating paths remain. Their endpoints are unchanged and the peak cannot increase.

## Original plan

Write $O$ for the original address on date 12 carrying $\{73,149,164\}$, and $A$ for the one at 71 carrying $\{73,119,189\}$. Both addresses are unique at their respective masks. All other addresses containing 73 are singletons.

If a copy of $O$ provides the first service of 73, then 149 and 164 would both have to be served earlier to make 73 public. A moved $O$ leaves at most one other changed slot, and only $O$ carries both. With $O$ unchanged at 12, offering either owner earlier requires replacing a date strictly before 12. Each such date has a nonempty exclusive demand covered in full only by its original address. No mask carrying 73, 149 or 164 even meets that demand. Two replacement requests advancing 149 and 164 would leave the exclusive demands unserved.

A first service by $A$ would need earlier service of both 119 and 189. When $A$ moves the same one-slot argument applies. With $A$ unchanged, $O$ must have been removed to make $A$ first, yet supporting both 119 and 189 elsewhere consumes the two changed dates and cannot cover 149 and 164.

That leaves a singleton giving the first service of 73. If $O$ is displaced, the singleton must itself be at 12 and the other changed slot must carry $O$ to retain both 149 and 164. Otherwise a singleton on the other slot would leave only date 12 for these two owners, forcing $O$ to remain there. With $O$ in place a singleton giving public service has to be on a date before 12. Its displaced original must be on the other changed date, where it is forced by the displaced exclusive demand.

In both cases the other date is forced to hold one particular original physical name. The singleton must have been installed last, and the next step cannot change the other date. This is a leaf on the alternating path. Hence any public service on the reduced path occurs only at the end.

## Alternate plan

Here 73 is absent from $O$. Its original service is on $A$. The latter cannot be displaced even temporarily on a path involving just two dates. At the first removal of $A$ the two changing slots could supply at most two of its three exclusive owners. The only other requests meeting those owners are

$$
\{73\},\quad\{119\},\quad\{189\},\quad
\{40,119,177\},\quad\{43,124,189\}.
$$

Now a public status can expire, for example when 60 receives a private singleton for 119, 65 receives one for 189, then 60 switches to a singleton for 157. We will replace temporary requests to prevent that expiry at no extra price.

1. Mark every temporary singleton of 73 installed before 71. If both changing dates precede 71, also mark temporary requests meeting 119 or 189. At each date its last write is permanent. With the marked contributions removed, public status can only start with a permanent earlier 73 singleton or with permanent earlier coverage of both 119 and 189. Both conditions persist.
2. There are four reserve pairs on dates 72, 74, 76 and 78. They are $\{77,101\},\{78,116\},\{79,107\},\{80,146\}$. Each serves both owners for the first time and every available request meets at most one pair. Use the singleton of the higher owner of a reserve pair in place of each marked request.
3. Choose these pairs in installation order. Exclude the other changing date if it is a reserve date. During the lifetime of a marked request the other changing date has at most two settings, since the edits alternate. Exclude a pair touched by either, using the chosen replacement if already processed. A later marked request will in turn avoid the current pair. At most three pairs are excluded. Each reserve singleton has at least three unused names, so it can also avoid the preceding and following name at its own date. This gives genuine single substitutions.

Every replacement earns a new owner at its date. The reserve date keeps a new owner in the other member of the pair. Removed coverage of 73, 119 and 189 returns to date 71 or another earlier request. Owners 40 and 43 are outside the mandatory roster. The two other possible contributions, 177 and 124, are retained on date 11, whose exclusive demand is $\{70,124,177\}$. No other request covers two of the three. If one changing date carries a marked triple, the other cannot displace the date-11 request because together the two replacements would then cover at most two of the three. Thus total coverage cannot increase and no mandatory owner is lost. No previously nonempty date becomes empty. The late deadlines cannot be hurt, since omitted triple contributions involve only changed dates before 71 and reserve movements concern dates below 81. Dropping a singleton of 73 restores coverage no later than 71. This proves the claimed price bound even with both kinds of expiry in one path.

## Consequences when every date may be borrowed

A two-change endpoint cannot borrow an outside date and restore it in fewer than four steps. Therefore for every minimum distance at most three the [LV peak price](../artifacts/campaign55/longdates.json) is also the exact protected price. This covers **28,177,284** physical endpoints. For a distance-two target the three-step protected test is also exact. When the best known price equals the terminal price there can be no further improvement.

| Consequence | Original | Alternate |
|---|---:|---:|
| Shortest peak carried over through three edits | 14,085,320 | 14,091,964 |
| Of those, reached the endpoint floor at the shortest length | 13,603,229 | 13,603,700 |
| Additional complete frontiers, peak 96 at two and 95 at three | 45,701 | 46,481 |

Thus at least 27,299,111 complete frontiers are certified under either obligation even before using any impossibility certificate at the floor. The rest can involve detours outside the pair. The [13 concrete exceptions](campaign56_gateproof.md) comparing six with ten are all outside the pair at both improving lengths.

A second application concerns the [loss of a checkpoint](campaign56_batchtriples.md). A count of alternatives suffices here only together with a bound on how many other settings one alternative must survive. Two consecutive settings and a displaced date leave at least one of four reserve pairs. A longer interval of exposure requires its own test.
