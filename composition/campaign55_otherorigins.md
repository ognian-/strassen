# Campaign LV · All 35 safe origins must stay

[Original trials](campaign54_folds.md) · [Prediction](fiftyfive/instruments.md) · [Lower bounds and construction](fiftyfive/otherorigins.py) · [Lists and transition tables](../artifacts/campaign55/otherorigins.json) · [Independent replay](../test_composition55_otherorigins.py)

With all 35 individually dispensable origins mandatory, **two other omissions suffice and are necessary** to drop from 249 to 248 states. There are exactly **269** such pairs. No transition table can serve two different pairs, even if its answer decoder as well as its initializer may be changed. Thus serving all cheapest pairs by a table library costs exactly 269 different transition tables in the unshared format.

Every retained nine-bit input gets a single initializer. Insert bits 2 and 256 in either order, then any sequence of the nine positive bit insertions, including repetitions. At every visit a state must supply a common answer simultaneously in all 25 contexts. The checker reruns the [single-omission test and two-redirection trial](campaign54_folds.md#actual-redirections) including 93 rejected candidates, all six old merged tables, 204 two-entry repairs and six omissions requiring no edit. Full service on all 512 origins is still impossible below 249.

## The local and cross-fibre obstructions

Write $z=x\lor258$. In each fibre order the four names as $0,1,2,3$ for $z-258,z-256,z-2,z$. These indices are local. Distinct fibres require different initial hosts by the [completed separation test](campaign54_folds.md#which-absent-input-saves-a-state). Indeed any common legal continuation that completes both phases without introducing extra bits, followed by a separating suffix, forbids a shared state. This applies also to completed hosts and to a partial arrival compared with an initial or completed one. The exception is two partial arrivals waiting for **opposite** letters.

For a lower bound include a full obligation for each retained name and for name 3, since a completed arrival exists. Require answers now and after either letter for these names. An omitted name 1 or 2 still arrives when name 0 is retained. Include this partial obligation with its immediate answer and only its opposite letter. If 0 is omitted its remaining partial arrivals are already covered by retained full labels or completion. For each of the at most fifteen nonempty subsets intersect the allowed answers at each applicable test. By removing a feasible group from the demand set recursively we obtain a lower bound on local host count. Every legal table induces such groups, even if it supplies stronger answers.

All 477 allowed single omissions preserve the bound. Inside one fibre the full comparison gives

| Original hosts | Pairs retaining that lower bound | Pairs saving one |
| ---: | ---: | ---: |
| 1 | 390 | 0 |
| 2 | 140 | 28 |
| 3 | 36 | 0 |
| 4 | 53 | 16 |

In the two-host cases remove the side containing 0, either $\{0,1\}$ or $\{0,2\}$ according to the answer pattern. In the sixteen four-host cases remove $\{1,2\}$. Their partial arrivals have a common immediate answer, with different required next letters.

Across distinct fibres, use one actual host per full demand and one per required partial demand as above. The only possible double counting of a host in this lower bound comes from the two complementary partial-only demands sharing it. Thus **each** affected fibre must save a full initial host by the omission and still deliver its pending arrival. This selects exactly name 1 on one of the 35 mandatory-root fibres and name 2 on another. Of $35\cdot34$ ordered choices exactly 225 have common immediate answers in every context. A partial arrival of an already retained origin cannot create further savings, because the lower bound counts only the stronger initial demand then. This exhausts the possibilities.

## Building the tables

Use one state per group. The one-group fibres take all four names. The two-group fibres use the unique allowed pairing, dropping the omitted pair if present. Three-group fibres use $\{0\},\{1\},\{2,3\}$ or the version exchanging 1 and 2, isolating the omitted partial name when required. Four-group fibres use singleton groups. In the 241 cases with two omitted partial names replace their two singleton hosts by one extra host with no initializer.

For a prescribed bit send each ordinary group to the group containing its image. If the image is a missing partial name use the extra host. There, each prescribed bit has exactly one caller and leads to its correct completed group. All other insertions from a completed group follow the bitwise union of the completed name. Unused entries can loop. The checker verifies the table on both orders and closes the state and value graph to exhaustion for all 269 pairs. The 28 dropped sides reach 248 starting hosts, 128 completed pairs and 510 total distinct state and name arrivals. The other cases reach 247 starts, 128 completed pairs and 512 arrivals. The archive gives every omission and examples of both initial-host counts.

## Why changing initializers cannot reuse a table

With a fixed decoder this follows at once by union of the successful initializers, which would service either 511 or 512 origins. The stronger result for independently refitted decoders uses only the transitions.

In every optimal pair trial the number of initial hosts is forced. The dropped-side case requires 248. For a shared pending host across fibres the two local initial deficits leave 247 and the shared host cannot also carry an initial or completed obligation. The same holds for the sixteen within-fibre partial pairs, since neither pending name there can share with 0 or 3. Thus there are 247 initial hosts and one extra. In each trial every initial fibre attains its exact reduced initial lower bound.

From origin zero the prescribed letters reach a completed state whose descendants represent **all** 128 completed names, requiring at least 128 distinct descendants including that state. It is the only completed name with this property. Any other completed name can reach at most 64 different completed names by positive insertions. In a one- or two-host fibre there is only one possible initial host of a completed arrival, because the other side in the latter case is immediately incompatible with 3. In a four-host fibre only the singleton 3 qualifies. In a three-host fibre at most two qualify, and there are twelve such fibres. Even granting the possible extra state gives at most $64+12+1=77$ descendants. Fibre 258 itself has one initial host and no extra host. The extra pending host cannot serve completion at this fibre.

Now suppose the same transition table works under two interpretations. The completed state of 258 in one could in principle be initial-only in the other. To avoid any assumption about this, use the map on **all states** obtained by applying 2 then 256. Its image consists only of completed states under either interpretation. From an extra pending host the first letter completes one of the two arrivals, after which the other letter leaves the completed value unchanged. The image includes the completed state of 258 under both interpretations, and that state is uniquely recognizable by its descendant count. Applying arbitrary common insertions to this same root identifies a canonical completed representative of each fibre.

Outside the twelve three-host fibres there is only one possible completed representative per fibre. It is the canonical one. If another completed host carries different labels under the two interpretations, both labels must therefore lie among those twelve. For every one of their 66 pairs a common suffix sends the two values to **different** fibres outside the twelve, as the independent test checks by enumerating unions. This is impossible because the final physical state would have to be two distinct canonical representatives.

Consequently applying 2 then 256 and in reverse order labels each physical state by an invariant ordered pair of fibres. For every initial host both labels coincide. In the across-fibre case exactly one host has two different labels, identifying the two omitted partial names and their orientations. Otherwise all pairs agree, and counting states at each label identifies the unique fibre with one fewer state than its original bound. Within that fibre there is just one possible pair of omissions. This proves nonreuse even if answer tables are fitted anew.

The ordered test has a concrete reverse use. Opposite pending letters permit sharing precisely because the next letter identifies the active obligation. The two ordered composites then recover the choice the initializer omitted. Permitting an extra transition change or allowing both next letters at a pending host would test which direction of this argument breaks first.
