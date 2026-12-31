# Releasing all seventeen names on four real walks

[Forecast](fiftynine/spiralwalk.md) · [Calculation](fiftynine/spiralwalk.py) · [Records](../artifacts/campaign59/spiralwalk.json) · [Tests](../test_composition59_spiralwalk.py) · [Context protocol](context/README.md)

## Two different opening calls must both be paid

Keep the [original controller and graph](campaign58_movement.md#actual-directed-work-on-all-four-leaves) on all 116,820 tuples. Write $F$ for the sum of the four frontier widths at the special opening calls, after gates $24,31,37,41$ in that order. The old lower bound paid the root frontier plus $\max(6,F)$. We can charge **$6+F$** at every tuple, even if the second call is served from memory.

Indeed, [the opening](fiftyfour/_smooth.hpp) forces the four widths whether or not its lookahead succeeds. It then asks for a six-step continuation after a different first gate, either 19 or 39. Along any successful path from this query each memoized key has removed that gate. None of the four special width payments removed either gate. Thus six additional distinct nonterminal keys must have succeeded, each paying at least the successful arc even if another query discovered it first. Their remaining mask size less depth equals 41, so they cannot coincide with the successful or failed keys charged on later ordinary advances, all having smaller differences. The root is charged separately. Since the root has fifteen live inputs, even after 24 the live count is at most sixteen. All the remaining [initially ready fixed gates](fiftythree/_forests.py) therefore still qualify there, giving $F\ge6$.

This adds 700,920 to the [old sum of floors](campaign58_movement.md), giving **90,929,340** and at least 542 per tuple, before any use of the pilots. The archive retains the weaker two-arc increment initially budgeted using only the first four successful steps of the second query and $F\ge4$. The additional four per tuple follow from the complete disjointness argument above.

## What a successful tie can change

Use the first physical tuple on each leaf of the old $41,16,34$ decision tree. Keep the four old permutation labels $12,14,15,3$ on those leaves. On each pilot release all 17 labels on gates 50 through 66. Choose one total order before opening. Every successor choice and lookahead uses that same order, including calls that ultimately fail.

At each advance enumerate legal arcs at live cap seventeen. Sort successors by live count then negative count of live values with exactly one remaining use. A successor with no continuation at the prescribed depth cannot win under any naming. Keep the first viable score group. A viable fixed gate precedes all movable gates at equal score. Otherwise, when choosing gate $j$ add $j<q$ for every other viable gate $q$ of that score group. Restrict to partial orders that still have a linear extension. These tests are valid even with memoization, since the predicate being memoized is existence of a continuation. A successful termination at 48 gates proves the whole resulting path.

Count orders by deleting a currently minimal element. On $s$ involved names multiply by $17!/s!$ for unconstrained placements of the other names. For each pilot the path volumes sum to $17!$. Each path includes the actual comparison constraints, a representative permutation, the entire physical path, and both pre- and post-repair service costs. The representative is replayed with charged lookahead searches in its own order. Only the chosen path, service and repair charges are constant on the cell. The raw lookahead work can vary among representatives.

Use the [original positional repair](fiftyfour/_shift.hpp), keeping the first 18 instructions and allowing displacement four on the suffix. Count every legal arc at a visited state under the 2,048 budget. The earliest unexecuted deadline is forced. Lexicographically minimize the combined and two component costs, stopping at the same live-count floor. At each pilot also sum the legal widths minus one on all advances **after** the first movable choice and minimize across its possible paths. Each such excess improves the old post-choice floor independently of search order. These are frontiers paid by advance itself, disjoint from the lookahead arc charges.


### Four complete partitions

The surprisingly rigid result is that every path on **each entire pilot** gives the same pair of service costs, both before and after repair. But path orders and their prices still matter.

| Tuple | First movable position | Earliest ambiguous position | Different complete paths | Raw service | Repaired service | Extra compulsory arcs |
|---:|---:|---:|---:|---|---|---:|
|781245|7|14|18|81,47|81,47|114|
|1653|9|9|234|79,43|75,39|138|
|618|9|9|388|77,41|75,39|132|
|123|9|9|718|77,41|75,39|132|

Positions begin at zero. The first true ambiguity on 781245 is between gates 52 and 53. On the other three the first choice is 60 against 62. The four minima add 516 to the all-tuple bound, now **90,929,856**. They also show that all $17!$ names per tuple can be ignored for the service question *on this sample*. Doing so for a work question loses a real saving.

### A correct exception can still cost more to deploy

On each pilot offer the old order plus the chosen representative for each of its paths. To fix the representative, take the increasing first available minimal name repeatedly in the comparison order. Assign the sorted active labels to the resulting order and leave all other labels unchanged. Allow an independent repair bit on each of the four pilots. Keep every other tuple unchanged on the original controller. Maintain both capacity totals and charge 1,000 per unit, setup 48 per distinct new order, and all traversed work. Give each old leaf one extra binary test that recognizes its particular pilot. This is a declared new question costing one on **every** tuple of its leaf. The comparison does not imply free recognition by the old gate questions.

The product contains 19,981,125,040 scripts. After each pilot retain both service changes and the already installed orders that can be needed again. Among prefixes in the same state keep the minimum price. All continuations see identical setup discounts in that state. When an order cannot be reused again, compare the undiscounted winner for each service change against all applicable discounts. The only possible change to its ranking is the 48 already paid. Five distinct final service pairs remain.

With the two original service totals enforced or optimized freely the winner changes only tuple 1653. It replaces the label vector on 50 through 66 by
\[
           (65,51,52,53,61,55,56,57,58,60,50,62,54,63,64,59,66).
\]
Its raw work falls from 1,017 to 1,012 and repair work from 973 to 911. Paying 48 against 67 saved leaves **19 saved** before the new question. After 116,820 extra tests the bill is **14,554,127,529**, above the old 14,554,010,728. Capacity totals remain 9,189,173 and 5,135,904. The original controller therefore wins this deployment test. A known pilot channel costing fewer than 19 over the whole population would reverse that conclusion for the very same orders.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

In the [nine-step menu comparison](campaign59_spirallimits.md#where-the-mode-is-worth-telling-early), a fixed order is a price-bearing decision even when it supplies exactly the same eventual answers. Here an entire class of partial orders preserves service, but a different literal order can pay its own setup. Conversely the four walks show why the menu study must keep actual per-menu ordinals and pre-disclosure questions. A claimed saving of 19 cannot cover even twenty paid exception calls. Next try the new order on the whole second leaf *without* the pilot question, retaining the exact original deadline and checking every service and repair price.

## Research omissions and constraints

### Policy restrictions

None here.

### Interrupted investigations

The initial Cartesian expansion was stopped as its storage grew. Merging prefixes with identical service changes and remaining setup discounts completed the same representative comparison. Full and discounted transition replays gave identical archives. A redundant third traversal received a termination signal before writing output. No partial product is used as a lower bound.

### Mathematical obstacles

The 1,458 paths settle both service readings under every legal renaming on four pilot tuples. The lowest traversal price **inside** a comparison cell may need another representative. A further split on the first successful internal lookahead arc can resolve this without changing the path.

### Technical limitations

The 116,820-tuple result is a lower bound plus the complete prior controller with four repriced exceptions. The pilot partitions do not certify service invariance on the entire four leaves.

### Scope deviations

The full 17-name choice was expanded symbolically on the first physical tuple of each leaf. Joint pricing uses one legal representative per resulting path plus the four old local orders. Carry the whole-leaf exception trial and the internal-lookahead split forward with both service totals.
