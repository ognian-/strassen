# Two lies still have a common worst ending

[Forecast](campaign65_choicesforecast.md) · [One-lie theorem](campaign64_choiceslast.md) · [Raw words](sixtyfive/choicesends.py), [initial trials](../artifacts/campaign65/choicesends.json) · [Projections](sixtyfive/choicesraw.py), [negative trees](../artifacts/campaign65/choicesraw.json) · [Deadlines](sixtyfive/choicesboth.py) and [full tables](../artifacts/campaign65/choicesboth.json)

**Counts suffice for every number of advance messages**, including with compulsory neighboring changes or an arbitrary menu of admitted words. As in LXIV this is for a maximum bill over the menu. Take two substitutions across the entire service, including exposed postings. Keep the public suspect $j$, the hidden additional outsider on the second date, all later outsiders supplied on arrival, immediate decisions and fresh raw words. All list entries are bought on every date. A certified refresh has the same service effect as five identical exposed copies, with the original fee charged.

For a **named** outsider sort the numbers of postings at the two suspects as $c\le d$, truncating at five for service. All other ORs are known. Put
\[
 H=6+2(3-c)_++2[\,c=d=0\text{ and outsider is the mate of }j\,].
\]
Write $R$ for the individual two-error minimax charge. The following three facts suffice. In particular we need not identify the individual $R$ of every mate.

1. The minimum honest-path maximum with two errors still allowed is exactly $H$. There is a policy taking at most $H+3e$ on any path with $e$ errors.
2. On any named date $R\ge H+2$.
3. For either name **opposite** $j$, $R=H+2$.

## Tight honest tests and the terminal lower bound

In the 336 actual raw words the low nibble $p$ has weight two. Group the remaining eight cells into four pairs. Exactly three cells are positive. Take each pair's OR. The two positive possibilities are $p=9$ with the first half's ORs not both positive, and $p=6$ with that condition on the second half. Normalize the cheaper position to the first half, complementing $p$ if necessary.

Choose $p=9$, with two defects on the cheaper position's mate and one on the opposite half. The answer changes under either placement exchange $(0,1)$ or $(2,3)$. It also changes under either of the two matched exchanges of a mate cell with the corresponding cheaper cell. These four alternatives involve disjoint query sets. Old stale readings can be held fixed on each side. Each placement pair requires at least three reads along the honest path. The other exchanges can mimic the cheaper posting by spending $c$ substitutions if $c\le2$, so each requires at least $3-c$ additional reads then.

For two completely uncovered neighbors require **eight** further reads. Fix $p=9$ and a known opposite half with its first OR positive and second zero. Retain all sixteen possible six-cell words in the other three pairs. On an honest positive path the six placement reads are still necessary. The independent small recursion in the archive shows that no seven-cell-question policy can certify all these honest positives against all alternatives with two lies, even given $p=9$. Keep the honest positive subset and all words consistent with at most two, one and zero lies. A question intersects the honest set with its observed side and updates each bounded-error set to the union of its agreeing members with the next smaller set. Stop when no honest positive remains or no opposite answer remains. Seven fails and eight works. This tests the full physical placement of the third defect. Giving away a particular one-hot location can weaken even a single-OR bound.

To see $R\ge H+2$, in any correct policy stop as soon as the answer is known. Take a longest honest path. Just before its last query a contrary answer must still be possible. Follow that alternative's truthful future replies. The original honest word can imitate the first two of them. Thus at least three further reads are necessary from that prefix. This argument also applies to an optimum final policy. The [law clock](campaign65_pivottime.md) makes a useful reverse test. There the persistent error permits many wrong values on one input, so it matters whether two visits are on different ports.

## How to meet the deadlines

Read one placement endpoint first. This commits to the half that could still give a positive answer. With $u$ substitutions already forced by the reported postings ask until $3-u$ replies agree. If $l$ contrary replies occurred this cost $3-u+l$ and consumed at least $l$ raw errors. The other endpoint is now one bit $z$ testing equality. A known half requires at most the ordinary placement bill. In the following finite recursions keep the largest *remaining* error allowance of each word and impose a deadline for each allowance separately.

* **Opposite suspects.** For a single weak OR with $c'$ postings, $a$ of them ones, let $u=\min(a,c'-a)$. Take both cells $v=0,1,2,3$ and both $z$. If its mate is positive the target is $z[v=0]$. The postings cost the candidate $k=a$ for $v=0$ and $c'-a$ otherwise. Retain $2-k-l\ge0$ further errors. Test the deadlines $H'+2,H'+2,H'$ for respectively zero, one and two errors remaining, subtracting $3-u+l$ from all, with $H'=6+2(3-c')_+$. The finite tree exists in every case. Before knowing the half use the **larger** of the two individual forced-error counts to shorten the first placement test. This can only leave more slack than charged in the selected half's tree. A known zero mate removes the weak OR test entirely.
* **Mate suspects.** If the opposite half has two positive ORs or neither, the product of the selected ORs is forced by the three defects. Otherwise the four selected cells contain one or two defects. Keep all ten such $v$. Let $k$ count the posting disagreements on their two ORs, $u$ its minimum over these candidates. After the first endpoint use $z[\,\text{the two ORs are not both positive}\,]$ and $2-k-l$ remaining errors as above. Test the deadlines $H+6,H+3,H$ less the endpoint cost. The archive checks every feasible discrepancy count.

The verifier uses the same bounded-error update as above, now requiring both branches to finish at a common answer whenever a live deadline is reached. The smaller first experiments kept *both* placement outcomes available too long. For instance asking for a single exposed positive OR with two copies after resolving both placement bits can block a deadline that succeeds by withholding the second bit.

## Why a nonterminal overrun never changes the preferred order

Write $G_b$ for the minimum worst cost of any **nonempty named suffix** with $b$ errors available. Then $G_2-G_1\ge3$ and $G_2-G_0\ge6$. For the lower bound add the honest $H$ charges and two on the last date. Compare the [one-error upper table](campaign64_choiceslast.md#why-the-whole-table-can-be-used-as-an-upper-policy), adding its honest charges and final surcharge. Each honest charge has fallen by at least two, the last surcharge is at most two, and in its only two-unit case both mate names have one posting, where $H$ fell by four. With no errors take two placement reads plus at most two per unposted suspect in the selected half. Each $H$ falls by at least four.

Now serve the preceding date by the $H+3e$ policy. Charge only errors **certified** by its transcript, namely the minimum possible spent count. The deadlines apply to that candidate too. The suffix absorbs any overrun by the preceding inequalities. Conversely the adversary can take an honest path costing at least $H$ and retain both errors. Thus the exact named bill is
\[
                    \sum_i n_i H_i+(R_l-H_l)
\]
where $l$ is the final name. Only the mate can have surcharge above two. If the menu permits any order with these counts ending at the mate, choose that order as common worst representative. Otherwise all orders tie at budget two. The one-lie theorem picks the same representative and the zero-error bill has no order dependence.

The two initial dates, including their undisclosed outsider, can now be optimized with this vector of three suffix costs. At each reception the maximum possible remaining allowance is sufficient by freshness. Monotonicity carries the common representative through both optimizations. Add the fixed posting charge $(h+2)p\sum_i z_i$ for $h$ named dates, refresh price $p$ and list $z$. Giving every equal-count word the original advance message of this representative cannot hurt. Thus the forecast of conflicting maximizing suffixes fails even though the mate allows harder local deadlines. The actual surcharge for each mate installation, and whether a fixed two-error bill can select a unique worst ending, are separate questions.
