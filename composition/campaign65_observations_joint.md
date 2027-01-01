# Four compulsory children, but no compulsory triple

[Prediction](campaign65_observations_forecast.md) · [Earlier witness and rules](campaign64_observations_joint.md) · [Other geometries](campaign65_observations_cross.md)

Keep the three triangles, the nine requests per axis and all $64^3$ physical subsets. A first purchase fixes two sites per coordinate. A child adds a third in each coordinate. Use zero-based indices throughout, in [the restored list order](../artifacts/campaign59/nine.json), with the nine local requests in [line order](fiftyeight/paired.py). We get two distinct conclusions.

* A 49 installation can have **no minimal triple of incompatible shared demands at any owner**, even with the other eight purchases frozen. Its need for one extra purchase is already visible at a single demand.
* Fix the nine parents of the original displayed 49 installation, row 34. Exactly **four children are compulsory** at 49. If a single child is unavailable and that name is disclosed after choosing the nine parents but before selecting the children, the worst price is **50**. To install a fixed menu surviving any single loss without a replacement takes **93** children. For one already paid 49, retaining the other 48 and replacing the lost service can take **three** new children.

The last three costs refer to these nine first purchases. A lower price on another nine-parent installation is not excluded. Coverage permits dispatch after receiving the actual request. No purchase needs to be designated for that request in advance.

## Which obstructions belong to the purchase?

[Constrained searches](sixtyfive/observations_routes.py) · [Purchases and interruptions](../artifacts/campaign65/observations_routes.json) · [Independent subset counts](../artifacts/campaign65/observations_damage.json)

A **private minimum** pays for all requests reachable only at its parent. Given a 49 purchase with eight parents at these minima, freeze their actual children. At the ninth parent a shared request is residual if all eight frozen purchases miss it. Each residual request $r$ defines a subset $D_r$ of that parent's minimum covers which would also meet $r$. A minimal bad triple is three requests with all pairs having nonempty intersection but with empty joint intersection. A request outside the union of possible service is a singleton obstruction. It is not a minimal triple.

In each of the seventeen earlier successful budgets with private total 48, enumerate the minimum paths at the slack parent as in LXIV and form the sets $D_r$ for every shared request it can serve. Whenever a triple would be minimally bad, a purchase avoiding that obstruction must serve **at least one** of its requests at another parent. This gives a positive clause over all eligible children of those other parents. Sort distinct clauses by size and bit mask and retain just the first 256 as a necessary condition. We still require all 729 actual service obligations. This sampling may leave additional bad triples. Recheck every residual triple at every new positive solution.

Eight purchases satisfy the sampled constraints, seven budgets cannot meet them, and two hit the 4,600-conflict limit. Two of the eight have no residual minimal triple.

| LXIV trial | Restored row | Slack parent | Private minima | Residual requests | Minimal failures of sizes 1, 2, 3 |
|---|---:|---:|---:|---:|---|
| 125 | 140 | 5 | 2,120 | 40 | 1, 0, 0 |
| 128 | 144 | 1 | 270 | 33 | 1, 4, 0 |

In trial 125 **only request 477 matters**. The private minimum with local child indices $10,14,27,42,46,51$ serves all 39 other residual requests simultaneously. No private minimum serves 477. At every tight parent, its actual minimum already covers even the whole residual set when the other eight purchases are frozen. Hence this is a genuine counterexample at every owner, including obstructions of higher arity. In trial 128 the impossible singleton is 470. A minimum can serve all but 470 and 677. Three individually feasible but jointly inconsistent requests, twenty-four such triples and the extra slot in the [original example](campaign64_observations_joint.md#why-one-more-slot-matters) do not predict the **arity** of the witness at a different optimum. Requiring particular named children would be a different test.

### Stalled and older purchases

[Additional constraints](sixtyfive/observations_budgets.py) · [Weights, approvals and exclusions](../artifacts/campaign65/observations_budgets.json)

Retain the prior sequential capacities, private pair and load exclusions, and all joint covering clauses. With CaDiCaL and a 7,800-conflict budget the eight LXIV unresolved trials all finish. Trial 108 on row 125 has a 49 witness at private total 48 with 34 residual minimal triples. The seven price-47 private vectors are impossible. The nine new positive cases including the eight from the steering experiment are replayed on every physical request using all coordinatewise completion options. They are additional receipts, with no assertion of inequivalence under symmetries.

Two older first surviving vectors from the [LXI budget archive](campaign61_observations_union.md#what-the-nine-essential-parents-cannot-buy-for-49) fail by prices alone. Give requests the archived integer weights. At each parent multiply the largest weight covered by any one child by the permitted number of children. On regular rows 186,188 the totals are $80<82$ and $104<106$, where the right side is the weight to cover. These checks use every child and need no solver. A linear price search on the first retained budget of each of the 17 regular lists below 47 and the first six exceptional assignments produced only those two certificates. No inference of feasibility follows on the others.

On the exceptional list of private price 39, take premium representatives zero through five. Require the nine premium requests at the named owners, before pricing each local minimum. For each representative the first surviving LXI budget is now excluded with the simultaneous path and capacity constraints (5,500 conflicts allowed). This excludes six **vectors**, not all choices at those premium assignments. The remaining older classes have not been exhausted. These negative results and the sampled exclusions rely on SAT solver answers. The independent proof replay below concerns the new lost-child lower bound.

## The exact date of the loss

[Physical checker](sixtyfive/observations_damage.py) · [Prices and every repair](../artifacts/campaign65/observations_damage.json) · [Four menu comparison](../artifacts/campaign65/observations_budgets.json) · [Exclusion and propagation](sixtyfive/observations_failure.py) · [Proof counts and witnesses](../artifacts/campaign65/observations_failure.json)

**Retain 48 already paid children.** Start on the first successful LXIV trial, number 22 of the budget archive. After removing a child only its uniquely served requests remain. Enumerate all remaining eligible physical children of the same nine parents. For four losses one replacement suffices, 39 need two, six need three. The lower tests are direct containment and all pairs of distinct residual service sets. The archive gives every replacement. There is also a universal three-child repair. On one coordinate keep the two parent sites and try each of the three alternate extensions of the lost option, leaving the other two coordinates unchanged. On a served line there are two disjoint available sites which must stay available. At most two alternative extensions consume them.

**Fix all nine parents before the unavailable name, choose all children afterwards.** Compare four 49 menus on row 34. Only eight names occur in all four. For each, the checker finds a menu for which two replacements suffice. Thus $48+2=50$ covers any one unavailable name. Three additional menus shrink their common intersection to exactly these four physical child triples, in site bit masks $1,2,4,8,16,32$ for $a,b,c,d,e,f$.
$$
 (14,22,26),\quad (14,41,22),\quad (22,14,14),\quad (41,14,28).
$$
All other absences can therefore be handled at 49. For each listed name in turn, forbid every purchase of it in a budget of 49. Every such budget consists of the nine private minima totalling 48 and one extra slot on one parent, allowing padding. For each of the nine possibilities the [full clauses](sixtyfour/observations_replay.py) are inconsistent under each of the four bans. With the first ban added as a permanent clause, the checker also requests a proof separately for each budget. In a second solver it propagates the negation of each next learned clause against the original formula and accepted clauses. It checks every conflict through the empty clause, ignoring deletions. The receipts give the learned counts and total lengths. This proves the lower bound against *arbitrary* replacement of all the planned late purchases. The exhaustive test on the first name certifies 50 even independently of the three other solver exclusions.

**Freeze the whole installation, then withdraw one child.** A double cover is necessary and sufficient. The archive supplies 93 distinct physical children of these parents. All 729 line triples have multiplicity at least two, as do all $64^3$ physical subset requests. A weighted obstruction together with a slice gives an elementary matching lower bound.

Use the 86 nonzero prices of the damage checker. All are on requests private to one parent. Every child covers weight at most eight, including those absent from the construction. The private sums are
$$
                   27,\ 42,\ 48,\ 48,\ 40,\ 48,\ 32,\ 48,\ 32.
$$
Double these and round up separately after division by eight. This gives only 92. At the first parent the 27 unit prices form exactly $\{0,3,4\}^3$. Each coordinate of a child serves at most two of these three labels. In each of the three slices perpendicular to the first axis the nine points need 18 incidences, at most four per child there. Thus at least five children meet each slice. At two slices per child this forces eight children at the first parent, one more than rounding alone. Summing gives **93**. This bound would even permit repeated purchases. The witness and prices were found with a numerical integer and linear optimizer and are checked with integers alone. Limited explorations via dual slack and fractional branching were inconclusive before the slice test.

This also gives the reverse test on the [Pappus comparison](campaign65_observations_cross.md). Pricing every local cover by its fractional contribution can miss an entire owner. The geometric placement of **the same** incidences over parallel slices restores it. The earlier 23-parent endpoint at 29 and the 50-child controller with an optional parent still pass. The saturated six-cycle, the three-client mask obstruction and both sender-clock comparisons are retained as controls, without optimizing them again.
