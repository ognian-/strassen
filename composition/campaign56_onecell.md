# LVI · Reordering requests can change the number of old writes

[Chronological commitments](campaign55_debt.md) · [Reserved writes and permutations of fixed batches](campaign56_latedebt.md) · [Physical reassignment](fiftysix/onecell.py) · [All 48 schedules](../artifacts/campaign56/onecell.json) · [Dual replay](../test_composition56_onecell.py)

## Two ways of reversing a release

The earlier scheduling test took batches whose write costs were already known. Given new processing dates, what happens if the **requests themselves** arrive in that order? A previous appointment can occupy an address needed by a new arrival. The minimum reassignment charge must be computed again.

Take the original positive chart at depth twelve. Use the role ordering one before zero and the two policies sorting by earliest or latest visit. Under chronological installation the only positive old charge is four at cell 53 in the latest policy. Vary that one cell. At every other cell hold its original final appointment list fixed and issue each requested subset as its batch arrives. The earlier lists in those cells were consistent with the final lists because no earlier place was ever changed on either policy. The original legal edges, distinct labels, multiplicities and layers stay in force.

A request still names its original eligibility deadline from $58,87,116,145$ ordinary ticks. We process the four requests in any of the 24 orders **after measuring the visit tape**. Exchanging the order of these installation requests does not change any physical visit time. At each step minimize the number of previously assigned slots changed given earlier commitments. Retain the old deterministic tie rule. Charge reservations across one installation boundary, with capacities zero, one and two as in [the batch test](campaign56_latedebt.md#reserving-two-writes).

## Eligibility and the replacement certificate

Take every chart index $x\equiv53\bmod81$ below $3^{12}$ and run the physical trajectory from $6x+3$. Record first visits to one and five, capped at 146. The second test replays the whole trajectory through 145. Delete indices ineligible on both roles at the last deadline. The [original plan](../artifacts/campaign53/releases.json) determines the two demands at each date. Each index can occupy a single slot. In this cell all indices have the same low digits that determine the layers and partner cells, so assigning the requisite role and date suffices at the edge end. Within each group, keep unchanged indices in their original slots and give incoming ones the vacancies. This attains the number of displaced **indices** as a slot cost.

At each date try to fill both new groups from free indices, preserving the old role priority and sorting convention. If either is short, discard this trial and apply the [grouped augmentation](fiftyfour/visits.py) using **all eight dated groups**, since an earlier request in installation order may have a later eligibility date. It adds one request at a time along a path to the free group, batching identical moves. The dual at the end proves minimum replacement cost independently of the path.

Indeed let $g_x$ be the old group of $x$ and $k_x$ its new assignment. Write $c_x(j)=1$ when $g_x$ was occupied and differs from $j$, zero otherwise. The archived nine potentials satisfy, for every eligible $j$ including free,
$$
 p_j-p_{k_x}\le c_x(j)-c_x(k_x).
$$
For any other feasible assignment $j_x$ sum these inequalities with $j=j_x$. The left side vanishes because group sizes, including the free count, are fixed. The proposed total is therefore minimal. Where no earlier index moves, nonnegativity alone certifies optimality. The independent test checks the dual against every physical index on both worst schedules.

A reserved place has its replacement selected at the present installation and written before the next request. Hence the next reassignment step sees the same list regardless of reservations. The minimum peak for these fixed appointments is the least $t$ for which the due debt, plus new writes and minus $t$, can be clipped below at zero without exceeding the reserve or leaving a positive final debt. Old debt must itself fit at every step. This criterion exactly replays the archive's explicit schedules.
## Every nonchronological order changes the answer

Write the original requests as 1 through 4 in increasing order of deadline. The four pairs of counts are $(175,98),(408,557),(105,1123),(70,972)$ in role-zero, role-one order. In each row the latest and earliest policies still give role one first. The fee lists are in **installation order**, before reservations. The peak columns grant two deferred places.

| Order | Earliest fees | Peak | Latest fees | Peak |
|---|---|---:|---|---:|
|1234|0,0,0,0|0|0,0,4,0|2|
|1243|0,0,0,1042|1,042|0,0,0,24|24|
|1324|0,0,950,0|948|0,0,16,0|14|
|1342|0,0,0,1865|1,865|0,0,0,16|16|
|2134|0,273,0,0|271|0,10,4,0|8|
|4321|0,0,965,616|963|0,0,0,117|117|

For **each** policy the chronological order uniquely minimizes the peak across all 24 permutations. Even its nearest competitor in peak, 2134, costs 271 or eight. Simply permuting the old fees yields the wrong peak on all 23 changed orders for each policy. The relative preference also reverses. Earliest wins on the original schedule, while latest wins on every changed schedule.

### Which earlier choices cause the two extremes?

Number the role groups from zero, so that request $d$ uses $2(d-1)$ and $2(d-1)+1$. Group eight denotes a free index. The archive identifies each changed physical index on the first worst schedule for each policy.

* At 1342 under earliest choice **all 965** new places are individually short. The last request takes 557 from group 5 for group 3. It takes 288 from 5, 105 from 4 and 15 from 6 for group 2. That leaves holes requiring another 845 changes from 7 to 5 and 55 from 6 to 4, for **1,865** in total. The dual vector is $(0,0,0,0,-1,-1,-2,-2,-2)$.
* At 4321 under latest choice the final individual shortages are **both zero**. Filling the first role exposes a shortage of 39 in the second. The optimum moves 39 from 2 to 1, 29 from 3 to 2, 20 from 5 to 3, 9 from 4 to 3 and 20 from 6 to 5. There are **117** changes. The potential is $(0,0,-1,-2,-3,-3,-4,-3,-4)$.

One can read both prices directly from the dual. Write $n_j$ for the final sizes, including free. The lower bound is
$$
 \sum_j p_j(n_j-n_j^{\rm old})+
 \sum_x\min_{j\text{ eligible for }x}\left(c_x(j)+p_{g_x}-p_j\right).
$$
A minimizing assignment attains each individual minimum by the displayed inequalities. In the first example the net group term is $2\cdot965$. The 15 direct changes from 6 to 2 and 50 newly used free indices filling group 4 reduce it by 65. In the second the group term is $4\cdot273$. Newly used free indices fill 175, 59, 10, 9 and 20 places of groups 0,1,2,4,6 respectively. The resulting reduction is $4(175+59)+3\cdot10+9=975$. All other corrections vanish.

A controller carrying only the number of eligible free indices separately for each new role would report no obstruction on the final 4321 request. The actual residual paths price the simultaneous demand. Conversely in a release system where the old assignments may all be selected anew in advance, taking the original final assignments at cell 53 too gives zero changes in any order. The large prices depend on actual earlier commitments. No global optimum over forward-looking policies is asserted.

Run the latedebt panel first, then `python -B -m composition.campaign56 onecell` and `python -B -m unittest test_composition56_onecell`.
