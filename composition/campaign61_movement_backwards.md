# Last contacts of a return route and the time of a failed seller

[Movement](campaign61_movement.md) · [Prediction log](sixtyone/movement.md) · [Computation](sixtyone/movement_backwards.py) · [Both rosters and all 136 seller sets](../artifacts/campaign61/movement_backwards.json) · [Tests](../test_composition61_movement_backwards.py)

**Peak 96 remains sharp through 127 edits** on the 59 to 78 exchange on both rosters, with or without the public condition. The [six-edit upper witness](campaign56_latepacking.md) stands. Any improvement to 95 will need multiple new singleton installations. **No shortest path at 95 needs a singleton at date 80 itself.** We still do not know that a path exists at any length at 95.

On the [sixteen sellers](campaign60_movement_return.md#an-early-bit-about-a-failed-seller), a single possible change destroys the old test of seller 8. The optimum price can still be communicated by a single bit. Even for a fixed pair of names, changing the renewal rule can change the optimal bit from disjunction to conjunction.

## Last departure determines who has to arrive

Keep the [original masks and deadline law](campaign56_transfercuts.md), the [first-arrival charges](campaign56_firstvacancy.md), the [packing of 83](campaign56_latepacking.md) and [the six cuts](campaign60_movement_return.md). At 95 every date first serves a mandatory owner, and no outside owner occurs. Dates 81 and 82 serve isolated owners. The suffix in this argument means 79 and 80.

First eliminate a potential distraction. During a maximal stretch with a singleton $q$ at 80, all other nonisolated owners must be covered earlier and $q$ must be absent earlier. Immediately before installing that singleton the previous mask at 80 had to contain $q$, since the edit changes just this date. Keep the previous mask there until the next nonsingleton write. Its physical name cannot be occupied anywhere else since that would supply $q$ there. Every first-service set stays identical, preserving deadlines and the public test. Both endpoints use nonsingletons. Thus any such stretch permits shortening. This is a conditional route simplification, without an existence claim at this price.

Immediately before 208 first becomes late, write $X=\{22,208\}$ for its crossing. It introduces 22 with another 22 later. Both possible doubles $O=\{22,155,166\}$ and $J=\{22,162,190\}$ meet the packing twice. $X$ misses it. Every other mask meets it at most once. At least one double is present and must be in the suffix. This is the **packed instant** below. Use the actual mandatory masks to close $O∪J$ under co-occurrence after deleting the indicated crossing. At $B$ include isolated 84, and at $H$ include isolated 184. For the last row delete both masks together.

| Crossing removed | Mask | Size on each roster | Unique possible new owner outside the cut |
|---|---|---|---|
| $A$ | 45,166 | 114 and 114 | 45 |
| $D$ | 45,147 | 117 and 117 | 147 |
| $F$ | 78,147 | 118 and 118 | 78 |
| $B$ | 78,84,211 | 121 and 121 | 211 |
| $G$ | 0,211 | 122 and 122 | 0 |
| $H$ | 0,157,184 | 130 and 127 | 157 |
| Exit | 32,157,170 or 157,191 | 131 and 128 | possibly more than one |

The sides are strictly nested and the terminal suffix avoids them. Consider the last state in which a suffix mask touches the indicated side. Exactly one suffix mask still does, and that mask must introduce an owner **outside** the side. Otherwise all of its newly served owners would be lost at the next edit, with no later mask covering any of them. Thus the last touch is a crossing, and the column of new owners is forced. Last states are nondecreasing by nesting, and equality is impossible since the crossing mask would have to be the same. In particular the six crossings in reverse transfer order are compulsory, even if a different mask had already made an excursion into the other component.

The exit gives a new payment on every route. Both alternatives miss the packing. With one double only $X$ can miss it, and with two doubles the late positions are full with $X,O,J$. An exit therefore needs a suffix insertion after the packed instant. Its predecessors on the original chain through 157 were used before the packed instant. The first replacement set $C$ misses $32,157,170$. When 191 is selected it is itself on the earlier chain towards 214 and its replacement was already needed. A supply of 170 on an *early* date in the displacement count cannot be the new late exit.

## A mask can be charged three times

Let $b$ be the number of doubles, $m$ the number of missing original residents of 79 and 80 at the packed instant and $x$ indicate whether $X$ is at 78. Set $u=1$ only for $(b,m,x)=(1,2,1)$. At most $u$ suffix slots are then free of the double, $X$ and surviving residents. Keep $5-u$ [post-crossing insertions](campaign60_movement_return.md) for $D,F,B,G,H$. Reserve $A$ to avoid double counting 166.

First suppose $b=1$. The packing is tight. All its owners occur exactly once. The only possible suppliers of 211, 157 and 172 meeting the packing are $B$, $H$ and original 54, respectively. All three are compulsory somewhere. The unique supplier of packed 147 is $D$, $F$ or its singleton.

* **Intermediate installations.** Whenever any of the four suppliers is early, charge its installation. All four originals 75, 32, 54, 53 had to leave earlier because of the actual first late times of 211, 0, 45 and 147. Each must leave again if now present early. The last contacts force the very same physical $B,H,D$ on the suffix and require 45 new at $A$, excluding an earlier 54. An early $F$ or singleton 147 is fresh and outside the first-replacement list. Thus these are neither chain payments on late dates nor final restorations. Use only dates strictly below 78 here.
* **Exclusive replacements.** For $B,H$, moving an early original to the suffix requires fresh singletons of 84,184 respectively, since one edit cannot move a name between two dates. Even if already on the suffix, by its last contact the singleton must be supplied elsewhere to remove that mask. The singleton cannot be inserted on the departing suffix slot since the enlarged cut then still has a contact. For original 54 the two private owners are 106 and 172, both having only singleton alternatives. It must leave its earlier location by the last $A$. If already on the suffix when packed it has to leave that location by the last $D$, which permits no other contact with 45. Thus four new singletons are necessary. Their original first replacements were paid before packing, but none persists there.
* **Restoration.** The original 61 is forced by 144. Packed 185 cannot then occur on 60, so pay a restoration of 60 [separate from the original chain](campaign59_servicecost.md#a-repeated-owner-outside-every-shortened-path).

For the first item, $u+(1-x)$ bounds the number of suppliers on 78 through 80. The bound is zero when one original resident remains and one when neither remains. This avoids counting any original chain edge still on 78. All four charged suppliers are distinct and the payment for 147 cannot cover a private replacement.

With $b=2$ there is exactly one slack unit. In addition to $X$ one other mask can miss the packing, or one packed owner can occur twice. The suffix is full with the doubles, $X$ at 78. Start with the same nine payments above. An extra mask missing the packing can dispense with at most one of $B,H,54,61$ by supplying one of 211,157,172,144. The largest possible discount is **three**, for losing 54 and both of its private replacements. Supplying an additional singleton 172 alone also costs at most this discount. A duplicate packed owner could instead save one private replacement, permit 60 to stay, or affect one of the doubles' replacement charges below. The affected packed owners of these tests are disjoint. Give one discount of three across all these tests.

## Ledger without the previous pre-crossing surcharges

Start from the smaller [ordered charges](campaign56_firstvacancy.md) of 108 for terminal 170 and 112 for 214. Keep the following charges.

* If $m=2$, add two for displacing both terminal residents, namely the additional singleton and restoration. For 170 add the [additional displaced coverage](campaign59_servicecost.md#a-second-interruption-on-the-other-side), $2m$ with one double or two with both. This involves early coverage, intermediate residence of an original with 87 or 112 and the distinct displaced support through 132 or 140. None of the four intermediate suppliers above contains a terminal owner.
* Pay $b-1$ for the second late double $J$, and $2b$ for replacing the private owners of the installed doubles after the crossing. With a duplicate one replacement may be saved, already discounted. This uses just the displacement and private replacement parts of the [earlier count](campaign58_movement.md#where-another-late-backup-is-compulsory). The possible additional pre-crossing payments at 147 and 78 are **not added**.
* Add $x$ on the other side of the crossing. Keep both $\{114,208\}$ and $\{62,114,208\}$. The [earlier argument](campaign59_servicecost.md#a-second-interruption-on-the-other-side) also requires the next physical supplier $\{69,114\}$. No charge above involves 208 or its backup.
* Add the $5-u$ return insertions, the exit, one restoration, $4-u-(1-x)$ intermediate installations and the four private replacements. Subtract $3(b-1)$ for packing slack.

| $b,m,x$ | Terminal 170 | Terminal 214 |
|---|---:|---:|
| 1,1,1 | 128 | 130 |
| 1,2,1 | 130 | 130 |
| 1,2,0 | 130 | 130 |
| 2,2,1 | 130 | 132 |

All eight shortened chains per roster enter the check. Longer alternatives raise the corresponding row by one. The new cuts require an order but do not yet construct its jointly legal installation. At the 128 endpoint test whether the same occupancy of 147 can also allow both 45 and 78 to be newly served on the return.

## A bit about the initial failure set

Use the [actual sixteen charges](campaign60_movement_return.md#an-early-bit-about-a-failed-seller) $D$. Announce a bit about the initial failure set $S$, then commit to one checkpoint $k$. At interruption $i=0,\ldots,14$ choose any surviving $j≥i$ with the current set disclosed. For $i<d$ this is $S$ and from $d$ on it can be $T$. Both sets have size at most two and omit at least one of 14 and 15. A flip changes one membership, a substitution moves one failed name, and a reset permits arbitrary replacement. Each rule permits holding the old set. A possible change at an unknown time uses $d=0$ in this adversarial game. The sender knows $S$ only, with the change law and earliest change time common knowledge.

For each $S,k$ maximize over interruption and all permitted renewals the least legal bill

$$
 D_i-c+\max(D_{15}-D_j,\ [j>i+1]\,(D_{j-1}-c)),\qquad
 c=D_{k\text{ if }k≤i\text{ else }0}.
$$

With all of $S$ disclosed minimize separately over $k$ at each $S$. With one bit choose two checkpoints and for each $S$ take the cheaper. For a test of one named seller minimize separately over each of its two status classes. No information always costs 84 without a protected name.

| Change | Earliest $d$ | Full initial set | One arbitrary bit | One seller status |
|---|---|---:|---:|---:|
| None | all | 77 | 77 | 77 |
| One flip | 0–6 | 82 | 82 | 84 |
| One flip | 7 | 80 | 80 | 80 |
| One flip | 8–15 | 77 | 77 | 77 |
| One substitution | 0–6 | 84 | 84 | 84 |
| One substitution | 7–13 | 82 | 82 | 84 |
| One substitution | 14–15 | 77 | 77 | 77 |
| Reset | 0–13 | 84 | 84 | 84 |
| Reset | 14–15 | 77 | 77 | 77 |

At the gap 82, two and only two pairs of named inputs allow a sufficient Boolean question. On **8 and 9** ask whether **either** failed for the early flip. Use checkpoint 3 for yes, 7 for no. For the substitution instead ask whether **both** failed. Use 3 for yes at dates 7–9, 2 at dates 10–13 and 7 for no. On **13 and 14** the single test whether either failed works for both laws, with 7 for yes and 5 for no. To verify uniqueness of the two input pairs, intersect the acceptable checkpoint sets on each of four status cells and test whether a common pair of checkpoints hits all four intersections. This does not claim uniqueness of the Boolean function on every pair. At the intermediate flip price of 80, ask about 8 with checkpoints 7 and 4 for no and yes. At 77 the old checkpoints 8 and 4 work.

The archive also protects 14 or 15 at each time, including a change of protection. With a possible immediate flip, protection 14 throughout costs 74 with no bit. Protecting 14 then 15 costs 82 with one bit, or 83 if switching the protection costs one. The reverse costs 74, or 75 with that fee. These protection figures are conditional on the named installation. They do not presume the checkpoint decision can be revised after learning $T$.

The connection back to the masks is operational. A choice tied to the current supplier can expire before its next compulsory use. On the route, enumerate who must be newly covered at a last contact before deciding whether a previously paid singleton survives. Here a bit tied to a single middle seller is insufficient before the seventh branch under one flip, even though a joint observation retains full value. Try charging the loss of one of those two measured names **after** committing to its Boolean function. Return the resulting indispensable pair to the two private names of original 54.
