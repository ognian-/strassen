# Damage to a question and damage to its support

[Study](campaign61_rightsets.md) · [Prediction](sixtyone/rightsets.md) · [Path checks](sixtyone/rightsets_windows.py) · [Edge search](sixtyone/rightsets_cover.cpp) · [Outage policies](../artifacts/campaign61/rightsets_windows.json) · [Checks](../test_composition61_rightsets_programs.py) · [Signed return comparison](campaign61_rightsets_programs.md)

## A permanent fault whose duration cannot be detected

Retain the [144 physical windows](campaign60_rightsets_windows.md) on sixteen alternatives. Install by catalogue index. Two indices can use the same physical support on different branches. Each path uses a fresh support on every call. The first call is trusted and fully protected. A damaged support affects **all** its indices. Three balanced starts survive the clean deadline of four calls.

| Start | Removal declared, four calls | Removal declared, five calls, shared second | Hidden silence, five | Hidden silence, six, shared second | Hidden wrong bit, seven | Hidden wrong bit, eight, shared second |
|---:|---:|---:|---:|---:|:---|---:|
|51|9|8|9|8|Impossible|11|
|78|8|7|9|7|11|11|
|79|9|8|10|8|Impossible|11|

Numbers include the trusted start. A shared second test is chosen before disclosing the first answer. A declaration gives the unavailable support before the split decision. We avoid that support, including its aliases. A flagged invertible channel would supply another operation.

Concealing one permanent failure gives exactly the earlier transient answer. A path can contact its support only once. Conversely, for any single transient disagreement choose that support as the permanent one. The two histories see identical past replies, including the first answer. The adversary can do this in advance by simulating the deterministic policy on that alternative. The argument includes a clean run. The calculation replays every installed support as a permanent injury, at all sixteen alternatives on each of the ten archived trees, and compares every clean path with its original list. Thus the duration of damage cannot be identified under this rule.

Knowing the removal restores the clean depth **four** at every start. Every pair on one side must have two separators and each eight-element side needs two balanced indices. Otherwise deleting one support defeats the strategy. Use the [integer dual weights](sixty/rightsets_windows.py) on all candidates. Their bounds are respectively $180/26,40/6,68/10$ subsequent questions. The exhaustive seven-index lists have 1, 61 and 3 candidates. Only **0, 2 and 0** handle every known deletion. Additional stocks realizing the bounds in the first column are

* at 51 use 1,7,43,67,80,83,93,131
* at 78 use 4,7,32,60,61,127,132
* at 79 use 29,35,43,67,70,77,127,142.

The two balancing lists at each start are disjoint, excluding a shared second question even with every instrument. At depth five choose it **after** learning which support disappeared. Without balancing, the pair demands alone give $78/12,292/50,26/4$ subsequent questions. The second column meets these ceilings. The archive supplies a clean decision tree for every removed support and for no removal. At each internal node its children correspond to yes and no. The first index of a two-tree list is the yes branch at the trusted start. Deleting an uninstalled support is the same as no removal.

## The physical catalogue forbids the second protection stage at every width

Take the [calibrated pair mechanism](campaign61_rightsets_programs.md#retaining-pairs-before-the-route-is-known) back to this catalogue. Install a base list and one backup for each edge. Every base and backup uses a distinct physical support across the bank, also distinct from the trusted start. A backup must be a physical question equal to the XOR of its two base readings, allowing a known output complement. Every base question should be recoverable locally from the bank. For one silence require minimum degree one. To upgrade by disjoint majority to one wrong bit require minimum degree two. Keep the clean depth four on base questions. This is a more restrictive design than general decision trees. The degree bound in the diagram theorem used arbitrary single-coordinate changes, unavailable here.

All 144 questions are distinct up to complement. Exactly 413 unordered triples of indices with three distinct supports have parity constant. Of the 144 indices, 129 occur in a triple. There is a two-alternative obstruction independent of any stock-size search.

* Alternatives 1 and 9 agree on every trusted first call.
* Of the sixteen questions that separate them, eight lie in no triple. The remaining eight are 12,27,31,47,66,74,77,83. Each belongs to a **single** triple, among $(12,20,47),(27,31,90),(37,66,77),(37,74,83)$.
* A base question in only one triple can have at most one neighbour. Taking the other possible neighbour as well would use a base question as a backup for the first edge, violating disjoint installation.

No base bank of minimum degree two even separates 1 from 9. This rules out a nested local-majority design at **any width**, whether or not its graph is connected. The preceding five-cycle trial had found no separating bank. The missing information is now localized to an actual distinction. Outside this mechanism the eleven-index decision policy at 78 handles inversion, so this is not an information-theoretic impossibility for the catalogue.

## One silence and the price of an extra edge

| Start | With exactly $\lceil m/2\rceil$ backups | With arbitrary degree-one coverage |
|---:|:---|:---|
|51|Impossible|Impossible|
|78|$1+7+4=12$|$1+7+4=12$|
|79|$1+9+5=15$|$1+7+5=13$|

Here $m$ is the number of untrusted base questions. A larger star can be cheaper than a nearly perfect matching. At 79 take edges $(90,35),(77,37),(70,37),(119,37),(142,90)$ with backups $61,66,82,107,143$. This uses five backup questions on seven bases. Both schemes use the clean four-call policy unchanged until a silence. Then query the backup and its other endpoint, caching any answer already read. Continue the clean tree with the recovered bit. The only possible damage has been spent, so six calls suffice. This need not minimize the worst depth under a fault.

For the lower bound at 51, even giving *every* index occurring in any triple outside the first support leaves no three-call clean tree on the positive half. For the other two starts minimize the whole bill. Discard any edge whose deletion leaves degree at least one. Each remaining edge has a leaf, so every component is a star. With $r$ edges we have $\lceil m/2\rceil\le r\le m-1$. Inserting those edges in any order uses $2r-m$ attachments to already chosen vertices. Check every smaller bill, including $m=3$ and every allowed number of attachments. Beyond $m=9$ the lower bound on the total already exceeds 15.

Track the 56 within-half pair separations and two balance requirements. For an unmet requirement try every edge having a base that can serve it. If none are unmet yet the stock is incomplete, allow any remaining edge. Enforce fresh physical supports on every purchase except a reused base itself. This cannot lose a completion because an unmet requirement must be served by some future base. At the final width check a balanced split recursively on each half, with both children required. Splitting a set exactly in half prevents a second useful question on that path with the same index. The archived paths are replayed with every possible injury. The unrestricted edge-count mode includes nonminimal partial forests as well, which can only add candidates to the lower-bound search.

The operational return to calibrated diagrams is to charge the *joint* base and supplement stock before choosing a reassociation. The shortest diagram at 383 uses seventeen base readings and nine silence pairs. An eighteen-gate diagram uses one more base and the same number of pairs. Within the first class both one and two external pairs occur even at fixed interaction order. A diagram-selection criterion needs the support geometry as well as arity. Conversely a promising next question on windows is which wider local checks can overcome the explicit $1,9$ obstruction while keeping a four-call truthful path.
