# Campaign LVI · Charging the first replacement of an exclusive owner

[All eight paths and both rosters](../artifacts/campaign56/firstvacancy.json) · [Certificate](fiftysix/firstvacancy.py) · [Checks](../test_composition56_firstvacancy.py) · [Six-edit upper witness](campaign56_latepacking.md)

**Swapping 59 and 78 on either roster costs peak 96 for every allowance from six through 107 edits.** A first improvement to 95, if possible, requires at least 108 edits. This strengthens the [lower bound of 101](campaign56_transfercuts.md) by considering when each exclusive owner receives a replacement. No upper witness at 95 is known. The lower bound allows public service to lapse freely and hence applies under either obligation.

## A paid path that keeps the order of the transfers

Use the graph of masks containing only mandatory owners. At peak 95 every date serves a new owner. Call a first service late if its date is 78 or later. Let $\tau(x)$ be the first **step of the edit path** at which $x$ is late, zero if initially late. Write $B=\{53,133,174\}$ for the original request at 59, finally at 78. At least one of its members finishes late. Begin with the member of $B$ of smallest $\tau$.

Until a vertex appears in an original request on or after 78, repeat the following construction. An owner $x$ first becomes late when a request before 78 changes. Immediately before this edit a request at or after 78 already contains $x$. It serves some new owner there, so has a member $y$ with $\tau(y)<\tau(x)$. Choose the member of this mask of **least** $\tau$, breaking ties by index. Join $x$ to this $y$. This choice is valid even when $y$ has since returned to early service.

The resulting chain $Q$ strictly decreases in $\tau$. Its masks are distinct because each determines its successor by the same minimum rule. Each must have been inserted on or after date 78. Otherwise $x$ already belongs to an initial late request, the stopping condition. None is the last write at 78. That write installs $B$, which cannot earn a public action at 78 before any of its members is late. Each edge thus charges one distinct late insertion.

Shorten $Q$ by deleting vertices between adjacent nonconsecutive vertices until it has no chord. This gives a subsequence $P=(x_0,\ldots,x_t)$. Its start is in $B$, its end in an original late request. No interior vertex belongs to either set. The [enumeration](fiftysix/firstvacancy.py) extends induced paths under exactly these rules and finds eight on each roster. A shortcut edge need not be the mask actually installed. The rest of the proof charges the original sections of $Q$ between consecutive vertices of $P$.

Let $E$ be the original dates strictly before 78, except 59, meeting $P$. They all change because each of those owners becomes late. Each must return to its original address. This gives $|E|$ restorations and there are two final writes at 59 and 78.

## Counting the extra coverage without paying twice

Take candidate owners exclusive initially to a single date in $E\cup\{59,78\}$. Each such date changes. When the original first leaves, another physical address must cover that owner. Its first installation is of a previously unused name, even if it is the write that displaces the original. Select a subset $C$ of these owners for which every initially unused affordable mask meets at most one member. Require any selected path vertex to be initially early, which holds in every displayed set. The first replacements then require at least $|C|$ distinct writes. They are separate from all final original addresses.

These writes could include late insertions of $Q$. For each section from $x_k$ to $x_{k+1}$, form the graph of initially unused masks meeting $C$. Discard any mask whose selected owner is $c=x_r$ with $r\ge k+1$. The reason for this omission is chronological.

If a selected owner's first replacement is a late insertion in this section, it precedes that owner's first move to late service whenever $c$ is on $P$. Indeed a first move to late service removes an earlier occurrence. Any late replacement must have been installed before that removal. At its installation at least one member of the mask was already late or became late in that step. By the minimum rule, the successor $y$ of its edge on $Q$ satisfies $\tau(y)<\tau(c)$. But along the section $\tau(y)\ge\tau(x_{k+1})$, ruling out $r\ge k+1$.

Require $x_k$ and $x_{k+1}$ to be disconnected in this reduced graph. Then at least one edge in the original section of $Q$ still needs payment beyond $|C|$. The $t$ sections are disjoint. The executable constructs $C$ greedily, trying the path owners in reverse order and then the other candidates by index. It checks every intersection and separation. Only the displayed sets are needed for a lower bound. For a control omit the chronological discard and rerun selection on the larger graphs.

## Three additional writes

Use the [44-owner set $X$ and its packing](campaign56_latepacking.md). All requests initially at 78 through 80 lie in $X$. Dates 81 and 82 serve isolated owners 130 and 187, and must continue to do so by the component invariant. Let $Y$ be all other mandatory owners outside $X$. Thus $B$ lies in $Y$.

Consider the first moment any member of $Y$ becomes late. Immediately before it, each late request must serve a new member outside $Y$. The only such request that can contain a member of $Y$ is the crossing mask $\{22,208\}$. It serves 22 first. There can only be one copy. By the packing another request also contains 22 and must occur later than the crossing. Thus date 79 or 80 has changed.

1. That date needs a restoration. An original late mask cannot be a joining mask of $Q$ by the stopping condition.
2. The displaced original at 79 has exclusive owner 87 and the one at 80 has exclusive owner 112. Whichever changed needs a replacement singleton. A singleton cannot join two distinct owners.
3. Immediately after the crossing, 208 has no earlier occurrence and the sole late request containing any member of $Y$ remains the crossing itself. Hence 114 still needs earlier coverage. Without 208 its only affordable choices are $\{114\}$ and $\{69,114\}$. Either requires an initially unused name on an earlier date. This is separate from all charged late insertions.

Exclude 87, 112, 69 and 114 from $C$ to ensure disjointness. The complete lower count is now $2+|E|+|C|+t+3$.

| Paths per roster | $t$ | Earlier dates | Owners ignoring order | Owners ordered | Union bound | Ignoring order | Ordered |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 34 | 33 | 35 | 36 | 102 | 107 | 108 |
| 2 | 36 | 34 | 35 | 37 | 106 | 110 | 112 |
| 2 | 35 | 32 | 34 | 37 | 101 | 106 | 109 |
| 2 | 37 | 33 | 34 | 38 | 105 | 109 | 113 |

The path class minimizing the original union price loses that position when first replacement times are charged. This suggests a reverse test for [checkpoint deletion](campaign56_batchtriples.md). Instead of pricing each eliminated option separately, mark which obligations could be paid by the same later operation and test their ordered compatibility. Here an actual path of fewer than 108 steps at price 95 would falsify the certificate. For the next case, equality requires every remaining charge to be used in the indicated order, leaving no room for an extra restoration.
