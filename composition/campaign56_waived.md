# Which truthful deadlines can be waived?

[Forecast](fiftysix/waiver_predictions.md) · [Large interrogations](campaign56_bookbounds.md) · [Fixed smaller tariffs](campaign56_paidlength.md) · [Enumerator](fiftysix/_waived.cpp) · [Tree replay](fiftysix/waived.py) · [Results](../artifacts/campaign56/waived.json)

The large deadline searches repeatedly ask whether all decisions except one or two can meet the same date. A waiver here grants **unlimited interrogation depth** on the indicated forced actions. Keep the truthful deadline on every other forced action. Keep every client as a possible explanation of every transcript within one lie, whether its own deadline is enforced or waived. As before, normalize choices to the retained service list using containment of the sets of clients that can use them. A forced client has one remaining action after this operation.

## One recursion for all exceptions

At a node write $X$ for all possible clients and $U$ for the honest subset. For a prescribed remaining deadline let $W(X,U)$ be the set of all waiver masks of size at most two admitting a continuation. A mask wins immediately if $X$ has a common decision or if all forced clients of $U$ are waived. In the latter case the unconstrained remainder can be completed by asking each coordinate three times. Otherwise take a union over questions of the intersection of the sets returned by both children. On a reply matching set $Y$, the child state is
\[
             ((X\cap Y)\cup U,\ U\cap Y).
\]
Questions constant on $X$ can be skipped. This gives both directions by induction. A successful mask is fixed throughout the tree. Permitting different waivers in sibling subtrees would remove the intersection condition.

**The last question.** Let $i$ be any action forced by a truthful client. If $U$ contains a client incompatible with $i$, no last question can satisfy that forcing client. Its truthful answer always retains that rival, possibly by a lie. If there are multiple forced actions in $U$, this applies to each. In either case all forced actions in $U$ must be waived. Otherwise every forced client in $U$ requires $i$ and every remaining incompatible client in $X$ has already spent the lie. A final question now suffices precisely if it is constant on all those forcing clients and has the opposite value on all incompatible clients. This is a pair of intersections of equality masks. If $X$ already accepts $i$, use no question.

With $t$ questions left there are at most $2^{t-1}$ last-question parents, extending stops with fictitious replies if needed. If more than $2^{t-1}+2$ different forced actions are still possible honestly, even two waivers cannot suffice.

Processing all exemptions as one set lets the computation reuse subproblems even when the protected labels selected by different books differ. The solver memoizes by exact client sets and remaining depth. Evicting a slot can require recomputation. For a successful test the archive includes the first winning waiver mask's tree in preorder, with yes followed by no, $-1$ discarding every surviving deadline, and $-2-i$ assigning action $i$. [Independent checks](../test_composition56_waived.py) compare the final-question rule with explicit decisions on both smaller games.

## From a waiver to a bill

In any scheme with one protected payload length the 14 decisions need at least seven bits and the six decisions at least six. A truthful forced deadline of 8 on the first instance or 9 on the second would save a bit. Only one protected length can occur with two exposed header bits. With three exposed bits two protected lengths exhaust the header, so the two-length test below applies when both are used.

Suppose two length choices suffice for a bill of at most 15 before any header fees. At least one length is at most three by the depth-12 lower bound. That length can protect at most two actions. A **single** shorter protection leaves at least thirteen long protections on the first game and five on the second, needing respective widths seven and six. This gives honest deadlines eight or nine after waiving a single label. The same test applies with no waiver if the short length is reserved for spent clients.

If two shorter protections are used, their length must be three. The two payload balls exhaust all eight words. Even clients who have spent the error cannot use this length to signal another action. Therefore every forced client of a longer action faces a deadline on **all** transcripts. The long widths are at least seven and five respectively. Prune a tree as soon as the surviving clients share a decision. A truthful forced client still has an honest deadline one earlier than the all-path deadline. At its final separating question it can lie, remaining possible together with every client that was possible at the parent and agrees with the lie. Indeed at least one such rival must prevent stopping, since otherwise the truthful child would have retained the obstruction. The lying path therefore needs one more question. Thus a pair of exceptions must pass the truthful test at seven or nine respectively.

## A separate test with the installed prefix

For six actions the deepest truthful clients in the LV tree need depth 12 on actions 0, 1 and 3. Protect a pair of these actions at length four and the rest at length five, and transmit four after a certified lie. The honest deadlines are twelve for the selected pair and eleven otherwise. Every interrogation can run to twelve after a certified lie. At length four, the two protected words leave six positions outside their one-error balls, enough for the four other raw transmissions. Three exposed header bits can protect both lengths.

The test freezes the first eleven, ten, nine or eight questions of the installed tree in turn. At the cut retain the actual $(X,U)$, and solve anew on each branch that still has an honest client. Stop whenever a common action fits the remaining allowance. Try each nonconstant question, removing equal or complementary partitions on $X$. At depth twelve a terminal with $U\ne\varnothing$ needs one of the two short actions. Any failed cut node is a witness against that entire fixed prefix and that pair. An accepted tree is returned to the full interrogation, header and payload replay.

## Outcomes

Within the declared limit of at most two waived actions, these are **all** the winners. Indices start at zero in the [original action lists](fiftyfive/stopaddress.py).

| Decisions | Remaining truthful deadline | Successful waivers |
|---|---:|---|
| 14 | 7 | none |
| 14 | 8 | any two of $0,5,8$ |
| 6 | 8 | precisely $\{0,1\}$ |
| 6 | 9 | precisely the sets containing 0 |
| 4 plus the additional option | 3 | precisely $\{0,2\}$ |
| 4 plus the additional option | 4 | every set |
| 9 named | 5 | none |

Thus **the fourteen-decision price with two lengths is exactly 16**. For 15 the short length would have to protect two actions by the deadline at eight. Their two balls then force the other actions to meet seven, where even a pair of exceptions fails. This applies also at three exposed header bits with two protected lengths. With just one protected length, deadline eight fails without exceptions, giving the same lower bound. The trees in [the larger books](campaign56_bookbounds.md) attain both prices. Even with four exposed header bits, a bill of 13 would force one protected length at most four, since eight without exceptions fails. At most two actions fit that short length. The other length must be at least seven, forcing the remaining clients to meet six, already excluded at seven.

On six decisions, 14 with two lengths would put the short length at most two and hence waive at most one action. Five other protections would need six bits each and thus deadline eight, impossible. With a single protected length the deadline-nine failure without waivers gives at least 16.

**The six-decision fixed-prefix repair succeeds.** With eleven earlier questions fixed the residual problems at nodes 692, 783 and 228 respectively reject short pairs $(0,1),(0,3),(1,3)$. Fixing ten questions leaves the first two pairs obstructed at 691 and 782. The pair $(1,3)$ now succeeds with 123 recorded continuations. The reliable one-bit tariff and the exposed three-bit tariff both drop from 17 to 16 as achievable prices. These prefix conclusions refer to the three listed pairs. The [tests](../test_composition56_waived.py) recover the failed nodes by tracing their ancestors, compute every client's number of lies and independently solve the residual game. They also send every honest client and every single-lie date through the positive examples for the waiver tests.

### Where that leaves the fee thresholds

The following are exact prices or inclusive bounds on the optimum over **all** private interrogations. The last column collects every larger width too, with its lower bound supplied by the deepest unresolved question.

| Decisions | Header | $b=0$ | $b=1$ | $b=2$ | $b=3$ | $b=4$ | $b\ge5$ |
|---|---|---:|---:|---:|---:|---:|---:|
| 14 | reliable | 19 | 16 | 13–15 | 13–14 | 13–14 | 13–14 |
| 14 | exposed | 19 | 19 | 16 | 16 | 14–15 | 13–14 |
| 6 | reliable | 18 | 15–16 | 13–16 | 13–15 | 13–15 | 13–15 |
| 6 | exposed | 18 | 18 | 16–17 | 15–16 | 13–16 | 13–15 |

For fourteen decisions, fixed length becomes optimal at exactly $\lambda=3$ reliable or $3/2$ exposed. Compare every lower bound plus $\lambda b$ there. The respective one-bit and two-bit winners beat fixed length at every lower fee. For six decisions the corresponding transitions lie in $[2,3]$ and $[2/3,5/4]$. The best **constructed** six-decision envelopes change widths $3\to1\to0$ at $1/2,2$ reliably and $5\to3\to0$ at $1/2,2/3$ under exposure.

A pair can pass a deadline test individually yet be impossible to use in a priced book. At fourteen actions each of the three admissible pairs passes the first deadline-eight test. Covering both short addresses converts this into the failed deadline-seven test. This is a reverse check on the [sparse revision calendar](campaign56_ticking.md). There a token can be spent after the difficult branch is known. Here allocating two protected short replies in advance removes the residual freedom to do so. To move beyond these bounds retain the action selected on each paid lie branch along with its last usable length.

### Calculation limits

A fixed-size cache led to an expensive compilation and was replaced by runtime allocation. A preliminary tree extraction tried the opposite child first and could enter subtrees omitted from the original recursion. The final implementation visits the same first child and keeps the full memo table above the last three levels. Its single completed CLI calculation used the thermally limited host. Independent checks are included. A second full run was omitted under the thermal restriction.
