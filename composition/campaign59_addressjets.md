# LIX · Paying twice and naming a retained position

[Forecast](fiftynine/addressjets.md) · [Calculation](fiftynine/addressjets.py) · [Records](../artifacts/campaign59/addressjets.json) · [Checks](../test_composition59_addressjets.py)

## Two dates in the same catalogue

Keep the [26 delivered walks and activation charges](campaign58_calibrations.md), signal yes or no, and charges $0,1,11,12$. Let $x,y$ be the two market regrets after subtracting their respective optima. Select a provisional market $x$ and its actual completion $i$. There are two announced opportunities to switch, after $d$ and $e$ purchased positions. A switch may change at most one purchased position, including its whole label, depth and membership mask, at price $\tau\ge0$. Every unbought suffix remains free on a switch. Keeping the same market keeps the current tree. Charge the final regret plus the cumulative edit fees. The fixed date pairs are $(1,3),(2,4),(3,4)$. No delivered trace here has five purchasable positions. A five-edit walk can still purchase only four positions.

Write $D,E$ for the two reflexive graphs of at most one change, with weights $D_{ij},E_{ij}$ the Hamming counts on those prefixes. Select $j$ at an early switch, $k$ at a late-only switch and $h$ on reversion after $j$. For any such four trees the bill is
\[
  \max\{x_i,\ y_j+D_{ij}\tau,\ y_k+E_{ik}\tau,\ x_h+(D_{ij}+E_{jh})\tau\}.
\]
Minimize among legal choices. This is exhaustive because $i$ and $j$ are common before the later opportunity. The [ledger](../artifacts/campaign59/addressjets.json) retains the nondominated triples of intercepts and example trees. A missing slope is denoted by $-1$ and omitted from that maximum. At nonnegative fee a larger intercept at an equal or greater slope dominates. The resulting prices hold at all real breakpoints.

| Cases per date pair | At $(1,3)$ | At either late-four pair |
|---:|---|---|
|246|0|0|
|42|$\min(1,2\tau)$|1|
|64|$\min(17,2\tau)$|$\min(17,2\tau)$|
|32|$\min(18,2\tau)$|$\min(18,2\tau)$|
|16|$\min(18,2\tau)$|$\min(18,1+2\tau)$|
|16|$\min(18,2\tau)$|$\min(18,\max(1+\tau,2\tau))$|

Each column covers 26 walks, four activation charges, two signals and two provisional directions. At a positive fee below half the cap, the unshifted cases with paid reversion are strictly dearer than either single switch alone. The last two lines differ only by **which side starts**. At walk index 3 with charge zero and signal no, one direction can use trees $(2,1,1,2)$ at $(2,4)$, the reverse uses $(1,2,2,1)$, with tree indices starting at zero.

For the last five-edit walk the conflict at no always has cap one and the one at yes occurs only for free activation. The first date pair then costs $\min(1,2\tau)$, the other two cost one. The hostile root experiment still distinguishes no at 23 from yes at 22,12,11 under the three positive activation charges. At the late date let the other party prescribe the single **exact** purchased address to change on either kind of switch. All 1,248 two-date instances now have a refusal even with free edits. Each tested late prefix includes invariant internal positions, whereas a single root can be replaced. This motivates returning the intervention to a menu with variable internal roles.

## The same intervention after two physical withdrawals

Start at each longest [two-withdrawal prefix](campaign58_calibrations.md#two-withdrawals-before-the-budget). Announce a primary bit on each installed address. Up to two addresses are permanently withdrawn. Every survivor must stay in the eventual menu. A context names the budget and may additionally name one surviving address whose primary bit **must be flipped** from its original declaration. The remaining surviving bits may also change, each for one. The same installation must serve the ordinary context with no demanded flip. The later output erasure remains part of the receiver contract. We compare free predesignation with the requirement to minimize worst ordinary changes first.

| Prefix family | Length | Count | Ordinary | Hostile address | Hostile after optimizing ordinary first |
|---|---:|---:|---:|---:|---:|
|Direct|4|74|1|4|impossible|
|Single supplier|3|20|0|3|impossible|
|Single supplier|3|14|1|2|3|
|Single supplier|3|8|1|3|3|
|Single supplier|3|18|1|3|impossible|
|Single supplier|3|8|1|impossible|impossible|
|Best in both|2|16|0|2|impossible|
|Best in both|2|2|1|impossible|impossible|

In particular no longest prefix can undertake a **lone** flip at any named survivor in every context. For 74 direct lists the only way to insure against designation loss is to accept a context changing all four. Earlier zero-cost ordinary service is sometimes the reason for an unavoidable future refusal.

For each prefix enumerate withdrawals, filtering the archived physical bills down to those with exactly the specified intersection with the prefix. Each surviving bill carries its complete primary mask, already required to have the integer one-erasure receiver. For each installation compare the projection of each such mask to the surviving declared bits. The ordinary cost is the least weight of an XOR, and the hostile cost uses the same minimum restricted to XORs containing the designated address. Maximize over contexts before minimizing over installations. Empty sets cost infinity, stored as 99. The ledger records every prefix in the 39-address indexing, the map back to physical names, both attaining declarations, and counts of contexts missing a lone flip. The underlying [37-leaf repair](campaign58_calibrations.md#redesign-after-the-second-loss) uses a different alphabet and still requires 3,377 even on a known pair. There is no deduction of a new price for that task.

## Two marked assignments and a disjoint backup

Use the [actual 512-word banks](campaign58_calibrations.md#retaining-physical-labels-across-two-marked-prescriptions), seven ordinary labels and one mandatory divided label in both presentations. Retention for assignment $\pi$ is the sum of corresponding entries in their intersection matrix. Purchase whole labels, so the integer inverses and the divided certificate move with them. Reversing the calculation transposes the matrix and inverts the permutation, preserving these costs.

* The same optimum keeps 390. Losing two distinct ordinary correspondences of that optimum before reassignment guarantees **272**. The worst pairs are $(0,2)$ and $(1,3)$. For the former the interchange $0\leftrightarrow2$ attains 272.
* Forbidding **all seven** ordinary correspondences leaves at most **36** retained words. A disjoint backup for the best first assignment is therefore expensive.
* Design both ordinary assignments together and maximize the smaller retained count subject to disagreeing at every ordinary position. The optimum rises to **204**. Among those solutions the better count reaches 218. One choice has rows $(0,3,1,2,4,5,6)$ and $(4,1,2,3,5,6,0)$.

Sort all $7!$ assignments by retention. For any prescribed pair of losses or the original full ban, take the first permissible row. For joint design, fix the better row and take the first compatible later row. Stop if that score cannot reach the best smaller score already witnessed. This checks every possible improvement. For a separate physical bank of fresh labels with **no** common names at all, retention is zero by definition. Losing the divided role is infeasible under the preserved-role contract. Neither jointly choosing two assignments nor disclosing a second address permits redividing the actual words.

The common distinction is whether the later party chooses a **price**, a **position**, or a whole **incompatible assignment**. In the first problem optional recourse has a finite price, while a forced position can have an empty catalogue. In the third a first choice costing 172 more relabelled words buys a guaranteed improvement of 168 on its disjoint backup. The next comparison is an intermediate contract in which only a subset of positions may be named and the backup may be selected after learning that subset.
