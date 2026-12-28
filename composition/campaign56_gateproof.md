# Campaign LVI · When one brief public service saves four edits

[Proof checks](fiftysix/gateproof.py) · [Physical addresses and all intermediate states](../artifacts/campaign56/gateproof.json) · [Tests](../test_composition56_gateproof.py) · [Previous shortest prices](campaign55_peakdates.md)

**A temporary public action can be worth exactly four calendar edits.** This happens with both the initial and the final actions private on the original plan. Moving owner 73 off one address, as in the alternate plan, closes the shortcut even without enforcing the rule.

Keep the 83 dates numbered from zero, all 178 mandatory owners and the two tail deadlines. Each address has at most three owners. Every date gives the public action to the largest owner index first appearing there. One substitution replaces one request by an unoccupied physical address. All helpers must be restored. Minimize the maximum private bill along the path and its number of edits. When public service is protected, once owner 73 receives it, that owner must continue receiving it after every subsequent substitution.

Let $O$ denote the original date-12 address. Move it to date 65. At date 12 put any of thirteen unused addresses carrying just 149. For **each** of these destinations the complete Pareto frontier is as follows.

| Plan and obligation | Shortest path, edits and peak | Cheapest path, edits and peak |
|---|---:|---:|
| Original, only final service matters | 3, 96 | 6, 95 |
| Original, public service protected | 3, 96 | 10, 95 |
| Alternate, either rule | 3, 96 | 10, 95 |

The checks also replay the earlier improvements at 7 and 60 and the swap of 19 and 65 under the extra obligation. The larger detour here confirms the prediction in the [frozen study](fiftysix/assigned_plan.md).

## Three chronological witnesses

Write $i\gets A$ to install a fresh address for the displayed owner set. Write $i\gets *$ to restore the initial address there. At date 65 use the original $O$ itself where indicated. The executable checks address distinctness, coverage, both deadlines, payment and first service after every edit.

* Three edits suffice. Install $\{164\}$ at 65, $\{149\}$ at 12 and $O$ at 65. The first step leaves 65 without a new owner. Two edits cannot work because 12 would lose 164 if changed first, and $O$ is occupied.
* Six edits on the original plan suffice at 95. Use $60\gets\{62,114,208\}$, $19\gets\{0,164\}$, $12\gets\{149\}$, $65\gets O$, $19\gets *$, $60\gets *$. Owner 73 gets the public action only at the fourth step, then loses it.
* Ten edits work at 95 under either rule on either plan. Use $65\gets\{0,211\}$, $60\gets\{32,157,170\}$, $31\gets\{89\}$, $32\gets\{184\}$, $65\gets\{0,164\}$, $12\gets\{149\}$, $31\gets *$, $32\gets *$, $65\gets O$, $60\gets *$. The first temporary at 65 earns the action on 211. After changing 31 and 32 the next one earns it on 0. Restoring those dates leaves it earning the action on 164.

The original six- and ten-edit paths also disprove an apparently useful reduction of the search state. After their third and eighth edits respectively, both have bill 95, first service of 73 on date 71 and a private action for that owner. Apply the **same** legal next request $65\gets O$. Both bills stay 95, 73 first appears at 65 on both, but only one action is now public. Remembering the first appearances of the other owners in the request matters.

## Why five edits cannot reach the floor

The bill counts served owners minus dates serving at least one new owner. At 95 every date must serve someone new, and nobody outside the initial set can be served. On the original plan $O$ carries $\{73,149,164\}$, and on the alternate $\{149,164\}$. This address is unique at its mask. In either roster the other allowed masks meeting 149 or 164 are exactly
$\{149\},\{164\},\{0,164\}$.

Before removing $O$ from 12 for the first time, at least one of those other masks has to be present because no replacement can carry both 149 and 164. Under a five-edit allowance at most one outside date can change and return. Initially 0 appears at both 31 and 32, so its first appearance can never move beyond 32 in such a path. Thus each possible backup needs a date strictly before 32, since 149 and 164 still appear at 12. A helper at 31 cannot itself hold the backup. It would leave its exclusive 89 uncovered unless 65 or another helper had first taken care of 89. At 65, the only other allowed mask for 89 is the singleton, which has no new owner while the original 31 is still present. A second helper already puts the length at six.

For a helper at any earlier date other than 12, the archive lists its mandatory owners found nowhere else initially. There is at least one, outside $\{0,149,164\}$. Before its replacement by a backup these owners must be covered at 65. There are only five available writes, two on the helper, one on 12 and two on 65, including the final one. The first temporary at 65 would have to cover all those exclusive owners while the original prefix is still in place. Every allowed mask covering them is already fully served in that prefix, as verified for all thirty choices of helper. This would leave an empty public date. The contradiction proves the six-edit lower bound.

## Why the obligation forces ten

For this argument call an owner late if its first service is on or after 65. On both plans 149 and 164 start early. Owner 164 finishes late. Consider the first step making **either** late. It must change an earlier date. Immediately before, a later address already carries the departing owner. This later address must serve a new owner of its own.

Neither singleton can do that. On the alternate plan $O$ also cannot. On the original, the only possible new owner at $O$ would be 73, hence public. Public service there is forbidden since the required final action is private. This leaves only $\{0,164\}$ on a date $r\ge65$, with 0 new. Thus at this point neither original 31 nor original 32 is in its initial position.

Count distinct writes forced by this cut.

1. Two install the final requests at 12 and 65. Two more restore 31 and 32.
2. When original 31 is first removed, a replacement bearing 89 must have been installed no later than that step. Similarly the first removal of original 32 forces coverage of 157 and 184 by separate replacements. These three insertions are distinct. Their masks omit 0 and do not occur anywhere in the initial calendar.
3. One write installs $\{0,164\}$ at $r$. Immediately before **that** installation 164 is still early. Owner 0 must be covered, and cannot be present before $r$ or the new address would serve nobody new. So a different insertion must previously have put 0 at or beyond $r$, possibly on $r$ itself. Neither of these two insertions has been counted above.
4. At least one date outside $\{12,31,32,65\}$ changes and has to be restored. Otherwise $r=65$ and all three remaining changed positions lie before $r$. None could contain 0 in the critical state. They would have to serve 89, 157 and 184 on three separate addresses, leaving no place for early 149. Those owners occur on no unchanged outside date. The additional restoration is distinct from every insertion above.

This gives $4+3+2+1=10$. The same argument applies without public protection on the alternate plan. All lower bounds concern unrestricted path length, with arbitrary unused names and all 83 dates available.

The chronological obstruction suggests a reverse test for [checkpoint recovery](campaign56_batchtriples.md). Instead of inferring how many replacements will be needed from the number of forced branches, remove a later service option and price the earliest transfer that still supplies a new owner. Here the number of displaced target requests never changes, while that first transfer changes its price.
