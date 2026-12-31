# The first horizon at which the two dispatch aims conflict

[Forecast](sixty/choices.md) · [Count paths and physical replays](sixty/choicesdispatch.py) · [All allocations and switches](../artifacts/campaign60/choicesdispatch.json) · [LIX case at 1,016](campaign59_gocstep.md#dispatch-at-every-overwrite-budget)

Keep the same transfer from corner 1 to corner 2. At cap **1,017** the earlier two scripts gave best immediate and persistent sums 1,178 and 1,495. The exact answers over *all physical lengths* are **1,124 and 1,462**. The first lookahead at which the minimum sum and peak cannot be attained together is **16**. At that horizon every minimum-sum route has peak at least 30. A longer route can keep the peak at 26. The latter remains possible at every finite horizon but becomes impossible for persistence.

## The physical release graph

The two common names $(4,243),(4,319)$ stay installed. In fact the only triples that can support a change of an arm contain these names, plus exactly one of the following. They are the ten vertices of a complete bipartite graph. Two vertices share a legal four-name installation allowing successive releases of different arms precisely when they are on opposite sides.

| Side | G | B | M |
|---|---|---|---|
| 16 | 319 | 343 | 148,199,440 |
| 64 | 245 | 346 | 124,142,389 |

To verify completeness, enumerate the names in the supports of gain terms, with every legal triple and pair. A name outside these supports adds nothing, and no pair meets the cap. A release must have the removed arm empty before moving it. Its other three names therefore appear in the table. The two endpoints contain such a triple. **Every date costs at least twelve**, since every visited installation contains one of these triples and saturation with every legal fourth arm costs at least twelve. Saturation is valid for this bound since a larger active address set can only coarsen the observed partition. If a bit is required even in the larger set it must already have been present and required in the smaller one.

Write a transfer as a sequence of maximal runs of arm changes of the same kind (bit edits may intervene). The initial arms are B on 16, G on 64, and the targets G on 16, B on 64. There must be at least two runs. First treat two, which permit the two 58-edit orders through either G,G or B,B.

## Exact sum on shortest routes

The common names save 15 at saturation. Losing one of their active addresses removes 8, 3 or 1 units with respective multiplicities 12, 6, 2. A changing name has core, single leaves and paired leaves. With anything short of its full core the arm gain is zero. For $u$ active singles and $v$ paired leaves the gain with its core present is
\[
                 1+u+v+[v=2].
\]
The core size, leaf capacities and neutral counts are $(6,2,2,5)$ for G, $(5,4,0,4)$ for B and $(6,1,2,6)$ for M. Each active core address loses the arm's entire gain, a single loses one and a paired leaf loses $1+[v=2]$. Leaf losses require the full core too. The program checks these formulas against actual support masks on every arm and the absence of further interactions. An address is critical if its loss exceeds slack, which is the sum of the two gains minus five.

On the first departure and last arrival, remove neutral addresses first, then singles, then paired leaves, then cores, reversing for arrival. This maximizes the changing gain at every count. The changing arm is never critical since the other gain is at least five. All other critical sets are nested, so the same order minimizes each date with every lookahead. Under a reset budget it also delays each first requirement as much as possible and charges no further gap on that piece. The respective immediate sums including the release date on their side are 268 on both ends for G,G and 321 on both for B,B.

For the middle keep the six counts on the two changing arms, with one edit per arc. There are 284 G,G and 69 B,B feasible vertices. Both full endpoints of the middle are counted, the first just after switch one and last just before switch two. Allocate resets between this piece and the initial gaps before the first release. The reset allowances in the middle concern addresses required at its end. The lower calculation at every date applies the following two rules.

* Pay all critical addresses, including the outgoing ones.
* For each class required at the final release, replace that class's critical charge by the greater of it and its active count minus the class's reset allowance. Use separate allowances for common losses three and one, incoming core, singles and paired leaves. For G the one-loss addresses are outside this second test.

This is a relaxation allowing the saved identities to change freely at every date. Count a reset toward the class and piece where its gap ends. For each allocation take minimum cumulative weight in topological order, with an extra layer inserting all neutral edits in one block. The cheapest visited weight can absorb every neutral edit in the relaxation. Minimize over allocations with the given budget. To prove attainment the archive retains **each ordered address and both switch names**. Computing the physical gap lengths and removing the longest ones realizes the lower bound in every case. The gap decomposition in the replay checks that there are no omitted gaps crossing the two pieces.

G,G strictly wins for every budget. Here are the prices by number of resets on shortest physical routes, starting at zero.
\[
\begin{aligned}
 &1462,1441,1421,1403,1386,1370,1354,1337,1320,1303,\\
 &1286,1269,1252,1236,1220,1211,1202,1194,1186,1178,\\
 &1170,1162,1154,1149,1144,1139,1134,1129,1124.
\end{aligned}
\]
For lookahead $h$ minimize this list plus $h$ times the index. This follows by charging a gap of length $g$ exactly $\min(g,h)$ in addition to immediate service. The new optimum at $h=16$ is **1,444**, with persistent value first reached at 21. The 1,016 control replays every earlier improvement from its physical word, with persistent peak 35 on the original control. The separate 79-edit prefix transfer at 1,021 still has zero load.

## Why no detour can lower the sum

With exactly two runs, [the omitted-toggle proof](campaign58_choices.md#detours-versus-an-overwrite) applies in either order. Project from the initial state to the first release retaining the last removals. Between the **last** release of the first run and the **first** release of the second, keep first additions and last removals. After the last release retain first additions. Sample each chosen release into the next phase just after the change. The new states contain the corresponding original active sets. A projected gap that needs a fresh reset to keep the protected counts no larger at sampled dates either contains an original reset or loses two distinct off-on edits. Charge those pairs separately for each address between its successive requirements, starting at its first activation if needed. No retained edit is used. Each omitted pair costs at least 24 by the saturation check, so the projected sum with reset fee $h$ improves strictly on any detour for $h<24$.

Longer switching patterns require a separate bound. In each transition between runs the retained arm switches sides. Between the last release of one run and the first of the next, charge **nine effective addresses off and nine on**. At a retained release B or M must be fully effective. G can omit at most one single. In the G relaxation choose nine effective addresses present at release and grant the other single active throughout the phase for free, even when it could not be on. Keep the last removals and first additions of the nine addresses. Use the same instantaneous six-count model to lower-bound this segment. Each endpoint counts once, just after the earlier switch or just before the later one. The bounds by outgoing and incoming retained arm are
\[
\begin{array}{c|rrr}
 &G&B&M\\\hline
G&420&446&456\\
B&446&462&480\\
M&456&480&496
\end{array}
\]
The first and last pieces include the changing arm's *entire* removal or addition as before. Extra switches within a run may be dropped since we only need a lower bound. Four or more runs thus cost at least $2\cdot268+3\cdot420=1796$. With three runs the first and last retained arms are on the same side, one G and the other B. Even allowing any middle arm costs at least $268+420+446+321=1455$. In addition the first retained arm has to lose all its neutral bits by the second run, and the final retained arm must gain all its neutral bits after that clearance. These are different names and nine further edits outside the charged first and last changing arms. They cost at least 108 more. This lower bound avoids assuming that two releases of the same arm cancel physically.

Consequently longer paths never tie or improve the sum up through 21. Beyond that point monotonicity and a persistent witness prove the same result. This proof concerns fixed lookahead, including infinity. It does not assert global optimality over arbitrary lengths at every *hard* reset budget.

## Peak load and the last useful wait

Every path has some release and therefore costs at least 26 in peak. Through lookahead 15 the G,G witness at middle allocation six gives the minimum sum and peak 26. At horizon 16 consider any shortest G,G path. Just before the last incoming core address appears, the outgoing G must have gain five or six. It has at least five required active incoming core addresses **in the future**, all already on, and no present critical address on the incoming arm. The first date at which the outgoing gain drops below five makes all the incoming core addresses critical.

* With outgoing gain five that date is at most 16 steps away. There is one remaining incoming core, at most four incoming leaves, ten neutrals and one outgoing loss. The 29 immediate addresses plus five alerts already exceed 30.
* With outgoing gain six the bound is 17. If any incoming leaf is already active this falls to 16, forcing at least $26+5=31$. Otherwise consider the very next date, after the last core arrives with no incoming leaf. Now the drop lies within 16 steps. Slack is two, so 18 common and six outgoing addresses are critical. All six incoming cores need protection. This gives **30**, attained on the minimum-sum witness.

At 17 and later the lower bound on shortest G,G paths becomes 31. B,B has five incoming core addresses, four leaves and eight neutrals. Just before completing that core, the first outgoing drop below five lies within $1+4+8+1=14$ edits. The lower bound there is $29+4=33$. Hence at 16 a sum minimizer cannot have peak 26, and the incompatibility persists at every larger finite horizon.

For the reverse test insert $2b$ literal toggles of neutral address 903 immediately before its scheduled removal at index 25 on the middle-six witness. Each toggle is legal. The first horizon with peak above 26 shifts from 16 to $16+2b$. Indeed the six core gaps and the eight other middle gaps all straddle the neutral block and grow by $2b$. Their alerts at $h=15+2b$ begin at exactly the corresponding old dates offset relative to the future requirement. The dates before the block have no more of these alerts than at 15. Inside the extra copies the instantaneous load is twelve and at most fourteen further addresses can be announced. Earlier departure alerts end before this block and their gaps were already shorter than 15. At $16+2b$ the same six core alerts reach the 24-load date. The archive checks $2b=0,2,4,10,40$. For instance 60 edits give peak 26 at 17 with sum 1,482, against minimum sum 1,454.

At true persistence no finite wait suffices. For each pair of consecutive opposite releases take the **last** completion of the incoming core before it is required on the second release. At least five of its members (four on B) are continuously on from just before this completion to that requirement. The other retained arm and the common names force at least 26 immediate addresses (29 on B) immediately before the completion, since the incoming gain is still zero. Saturating just those retained names certifies that lower bound. Only G followed by B could escape 31. A single such transition cannot realize the endpoints, and two successive transitions cannot both be G followed by B. The persistent G,G witness at middle allocation zero has peak 31, establishing sharpness.

The same interruption has opposite effects depending on which charge is capped. Waiting can keep future obligations off the peak at any finite lookahead. It also incurs compulsory intermediate costs, so the least-sum route rejects it. A useful next test is a shortest-length constraint at prescribed peak and horizon, where two paid toggles already separate a service answer from its sum-optimal implementation.

## Retained controls

The [replay](../artifacts/campaign60/choicesdispatch.json) takes each saved 1,016 frontier witness and recomputes its sum at the claimed reset count. It recovers 1,707 at zero through 1,316 at thirty, and peak 35 under persistence on the original witness. Independently the 79-edit $2\to3$ transfer at 1,021 has zero load at all 80 dates. Thus neither the persistence floor nor the minimum 12 per date applies blindly across transfers.
