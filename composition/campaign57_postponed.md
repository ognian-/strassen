# A delayed observation and a lost line

[Specification](fiftyseven/radial.md) · [Earlier endpoint](campaign56_publicray.md) · [Implementation](fiftyseven/postponed.py) · [Physical starts and clocks](../artifacts/campaign57/postponed.json) · [Tests](../test_composition57_radial.py)

The protected centre is two. Keep all four even departures, public radii $(3,2)$ modulo four, and requests $A,B,C$ for $1,3,0$ at dates 2,3,4. The earlier reading $(1,1,0)$ occurs only at 32. After the split one can satisfy the joint request by **moving A or C** to the new endpoint. Moving B fails at every positive lap count.

## Independence of a single endpoint

The 16 persistent readings each admit all four new radius residues on either immediate branch and at the end of **any positive number of laps** of 01. This is independence for a single endpoint at a time. Indeed at the first split an even move gives the next member of the odd-date class, with the old date-one and date-three representatives retained. Its further factor $1/2$ gives two possible lifts from the fixed representatives and the earlier class may already restrict it. The exact [integer phase calculation](campaign55_ringhistory.md) checks that first move, the odd split and the first ordinary arrival after an odd move directly, giving all 64 cases each. At lap $k$ odd the square class is new. For $k$ even the endpoint scale relative to the starting radius is $3^{k/2}/2^{k+2}$. Translating the starting real radius by multiples of 16 preserves its entire old rational class. At the endpoint this adds multiples of $3^{k/2}2^{2-k}$, hence all four integral shifts modulo four are available. The other class remains independently dense in the same starting progression. Interior choices lift to large positive trajectories. Conversely any such extension restricts to the old data and 32 has already been lost.

For the sampled branches the exact scan includes every possible finite exception up to the bound of LV. We keep the least positive passing start per joint reading, verify the addresses and use the same starts on both clocks. Across the four old and two further laps the sharp guard ceilings and two examples are as follows. A listed start works on all three named questions with just the indicated change of date.

| Laps | Guard | Ordinary arrival tick | Move A | Move C |
|---:|---:|---:|---:|---:|
|1|32|7|1,887,904|549,088|
|2|54|10|367,392|1,651,232|
|3|82|13|367,648|38,944|
|4|120|16|1,888,288|4,214,816|
|5|171|19|10,436,640|2,277,408|
|6|238|22|34,275,360|37,814,304|

At each lap, projecting away the old value of the postponed coordinate leaves 32 readings. On moving A or C one of them satisfies the joint request, with two distinct old triples behind it. Moving B retains the impossible $AC$. A ceiling of 70 permits two laps and 94 permits three. The first even move costs 32, the first odd move 16. Attaching the excluded endpoint 1 with radius zero would keep the old exceptional trajectory $32,16,8,4,2,1,2,\ldots$ through every 01 lap, but cannot give it the odd departure from 2. That extension fails the original chart condition and still does not satisfy the postponed B.

## Two erasure tests on exactly the same history

Before any move the 17th line merges with other reports when A alone or C alone is erased. Erasing B leaves it distinct, since $AC$ is unique to 32. On those same five visited labels use coordinates given by the spiral at centre two and require $x^2y$ as an integral polynomial in the label modulo 625. The actual values are $27,0,-1,1,0$. The endpoint labels 32 and 2 coincide modulo five while their targets differ. Their difference 30 has valuation one, accounting for the single missing unit of image length (19 out of 20). Removing either date zero or date four leaves four distinct label residues and an interpolant. Every other single erasure fails. Among the hidden erasures **C alone** kills both distinctions.

The archive sends all the selected joint trajectories to this same polynomial test, using every visited point, including intermediate ordinary arrivals. At one lap only start 90,656 of the 64 chosen paths passes on the shortcut clock and none passes after inserting ordinary arrivals. Even one erasure restores 13 further shortcut histories. At two laps none of the 64 passes on either clock. These last counts concern the selected witnesses. They cannot exclude other starts in the same observed classes.
