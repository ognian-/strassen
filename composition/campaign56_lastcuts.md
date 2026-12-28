# Fourteen edits are necessary in the worst case

[Forecast](fiftysix/strips_plan.md) · [Global upper bound](campaign56_crosscuts.md) · [Lower bound](fiftysix/lastcuts.py) · [Sizes](../artifacts/campaign56/lastcuts.json) · [Literal fourteen-step script](../test_composition56_lastcuts.py)

At reserve three on program 7, capacity 12, draw 0, the sharp range of minimum repair costs over the opposite-group starts is **four to fourteen edits**. The first example entering the (0,1) preparation set on step ten stays at distance fourteen under unrestricted serial editing. Paying excess early on that example cannot help.

Use the schedule pair under `groups[0].last` in the [four-step archive](../artifacts/campaign56/crosscuts.json). On each side let $B_i$ consist of the entire ball of radius $i$ from this one schedule. The metric allows an interval substitution at a time, keeping that side within three of its own optimum. Grow these balls with the [LIV interval automaton](fiftyfour/_excess.py). Separately take $T_i$ to be their intersection with the optimum language. Apply the intersection **after** growth so paths can pay any legal intermediate excess.

For each $i+j<14$ look for any pair in the product of the two $T$ sets such that every right mask is contained in the corresponding left mask. These are all the tests needed. Every feasible path projects to a path on each side and their lengths sum to its length. Conversely any such pair admits the concatenation of the two scripts because the intermediate budgets are separate and only destinations need nesting. The search memoizes pairs of suffix nodes, proceeding only on symbols with the containment relation. Every one of the 105 products is empty after imposing that relation. The largest two balls have 1,163,384,696 and 145,530,947 schedules, of which 196,278 and 4,986 are optimal respectively.

A direct witness uses nine substitutions on capacity 12, then five on capacity 13. Only the last four cause any change of bill. The global upper bound uses a preparation rule. This lower bound does not require that rule. The complete histogram outside the four-step starts is open.
