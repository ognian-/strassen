# Campaign LVI · A graph bridge that cannot carry the last first service

[Static packing and all physical masks](fiftysix/latepacking.py) · [Results and a six-edit witness](../artifacts/campaign56/latepacking.json) · [Checks](../test_composition56_latepacking.py)

**The [105-edit lower bound](campaign56_transfercuts.md) for swapping dates 59 and 80 strengthens to impossibility at price 95.** The attainable eight edits at 96 are therefore the whole frontier. This holds under both public rules, on both plans. There is a second example still open after these reductions. Swapping 59 and 78 takes six edits at 96 and would need at least 101 for 95 using the same contact bound. [Charging first replacements](campaign56_firstvacancy.md) raises this to 108.

## The new obstruction

Keep the same graph of requests that introduce no outside owner. For an owner subset $X$ let $f_X$ be its last first service, the maximum over its members of the date where each is first served. A union of connected components has constant $f_X$ along paths at price 95. Here the subset cuts right across a graph edge.

Take the original plan, remove the edge between 22 and 208, and let $X$ be the resulting 44-owner component of 22. Use the same explicit set on the alternate plan, allowing pieces disconnected there. On both rosters the **only** affordable request meeting both $X$ and its complement has precisely the mask $\{22,208\}$.

There is an 83-element set $I$ of mandatory owners, disjoint from that pair, for which every affordable mask missing 22 contains at most one element of $I$. The full list in [the checker](fiftysix/latepacking.py) allows a direct verification by intersection. One way to find the list is to delete requests containing 22, then seek an independent set away from 22 and 208. Isolated vertices can be kept and a degree-one vertex can replace its neighbor. Split connected components and branch on inclusion of a remaining high-degree vertex. Only the achieved cardinality and intersections are used in the proof.

It follows that 22 can never be served **solely** by the crossing request. The remaining 82 dates would have to serve all 83 members of $I$ and could cover at most 82.

Now suppose an edit increases $f_X$ from $t$. An owner previously served by $t$ must lose its last early occurrence. So this edit changes a slot no later than $t$. That owner already occurs at a later slot. Since every slot serves a new owner at price 95, before the edit every later slot meeting $X$ had to introduce a member of its complement. Only the crossing mask can do this. It can occur just once, since a second identical mask serves nobody new. Thus the owner moved later is 22, now served solely by the crossing mask. This contradicts the packing. Reverse the edit to exclude a decrease. The argument applies even to physical paths that change the request many times at other positions. It is independent of the public obligation.

The same argument works for an arbitrary owner roster with one new owner per date required. If a subset has only one crossing mask, that mask has a single member $x$ on the subset side, and a packing as large as the calendar avoids the mask after deleting requests containing $x$, the last first service on that side is invariant. The proof requires a single member on this side and a new owner at every date.

## Census at date 80

The initial value of $f_X$ is 80. The two later singleton dates stay out of $X$ by the ordinary component test. In particular swapping 59 and 80 moves that value. The same test applies to a whole family. Consider two replacements with 80 the later changed date, and suppose its final request no longer meets $X$. Both 112 and 214 are exclusive to the original 80. The only other changed date must carry both, forcing the original 80 itself. Try the displaced earlier original and each available fresh mask at 80, requiring full coverage, price 95 and both deadlines. An attempted crossing request at 80 cannot have a new 22 since at least one of slots 2 and 36 remains in place. If it has a new 208 it would displace original 19 and lose 114. The executable checks this exclusion too.

| Floor exclusions at the later date 80, per plan | Already excluded by ordinary components | Additional exclusions by the packing |
|---|---:|---:|
| One old address moved | 29 | 171 |
| Swap | 11 | 48 |

This adds 219 physical impossibilities per plan. No fee above 95 is excluded by this argument. Together with [ordinary components](campaign56_transfercuts.md) we have 76,609 and 78,138 exclusions at 95 without imposing any public obligation.

## A remaining finite lower bound

On either plan put the singleton 146 at 60, the singleton 174 at 78 and the singleton 133 at 59. Install original 59 at 78 and original 78 at 59, then restore 60. The peak is 96 throughout the six-step optimum. All deadlines and the public promise hold. The union charge along an owner path gives a potential first improvement no earlier than step 101. In this example date 80 keeps its original request, so the new invariant supplies no contradiction.

The distinction also matters for [addressed search](campaign56_carrypair.md). Knowing which states share an owner shows where a transfer might occur. Pricing all required dates gives the long lower bound. Conversely the calendar capacity supplies an independent-set certificate against the transfer itself. This is a useful reverse test whenever a projected service graph appears connected.
