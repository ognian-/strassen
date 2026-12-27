# Protection throughout a dispatch migration

[Forecast](fiftyfive/disclosure_plan.md) · [LIV installations and state cost](campaign54_dispatch.md) · [Calculation](fiftyfive/livechanges.py) · [All prices and routes](../artifacts/campaign55/livechanges.json)

**The switch at 1,014 requires 1,016 states during migration. The two-arm choice at 1,015 needs 1,017.** At the smallest transition cap between the two 1,014 winners, the diagnostic system must cover 30 addresses at once, or 40 if it must use the same list throughout. The number of actually disclosed repairs is at most one.

These are two different experiments. First retain the installed splits, as in LIV. Then allow a split to be moved after all its incoming redirects have been cleared. The latter is a changed operating rule. Without permission to release an incompatible installed split, the corresponding migration is impossible.

## Intermediate states and protection

A state is a legal four-split table $K$ with installed second-piece redirects $Y$. Use the [verified signed savings formula](campaign54_dispatch.md#a-state-formula-on-every-legal-setting) for $N(Y)$. It is monotone nonincreasing in $Y$ on compatible tables, including the three inclusion-exclusion corrections. An edit toggles one live redirect. At every complete table, including the endpoints, test any one live toggle error. A diagnosed address can be restored before use. Unprotected errors have to remain under the cap $b$.

The table must itself satisfy $N(Y)\le b$. Its **necessary and sufficient** list is
$$
                 D_b(Y)=\{e\in Y:N(Y\setminus\{e\})>b\}.
$$
Erroneously turning on a zero costs no states. For compatible $Y\subseteq Z$,
$$
                        D_b(Z)\subseteq D_b(Y).
$$
Indeed clearing a newly added bit leaves all of $Y$, and clearing an old one leaves at least its previous remainder. Thus the price of a route is either the maximum size along it for an adjustable list, or the size of the union for a fixed list. Also price the list on the sealed prefix of incoming rows 0 through 245, covering later addresses at zero charge in this comparison. All errors are checked. The rule tests safety at each table. It does not model an undiagnosed earlier corruption being retained through further edits.

With per-address fee $a$ multiply the relevant count by $a$. If an adversary can spend one fault anywhere along the route, the worst number of necessary restorations is one exactly when the full union is nonempty. The corresponding charge is $\rho$ once. Protection for the whole union does not require paying $\rho$ for each entry. With full disclosure of the erroneous address there is no need to purchase a list, but a harmful toggle still needs a correction. The two prices are separate.

## Installed splits

Between any two clean admissible settings with the same splits, turn on new ones before clearing obsolete ones. This shortest route reaches $Y\cup Z$ in the middle. By monotonicity its worst state count and maximum diagnostic demand equal the larger endpoint costs. Its fixed list is exactly the union of the two endpoint lists. These statements also hold for nonnegative weights on the addresses.

For all 24 [historical presets](campaign54_dispatch.md#migrating-an-installed-machine), complete the missing arms as in LIV and freeze the target splits at $(4,243),(4,319),(16,w),(64,245)$ with $w=199$ or $319$ according to the source. Price the path to the best count on these splits, 1,011 or 1,010 respectively. Every surviving term has positive gain here. Thus all its missing bits are compulsory to attain that count, and their union suffices. Turning them on gives a shortest extension and prices diagnostic coverage exactly by the **initial** list. The initial setting includes the provisioned missing arms. Existing incompatible arms are never moved.

For example, presets 0 and 5 both take ten changes. They start at 1,018 and 1,019 and require 30 and 29 full addresses at those caps, or 8 and 16 charged prefix addresses. Their first caps with no diagnostics are 1,025 and 1,026. Preset 16 begins with a bare 199 and requires 19 changes. At its starting cap 1,024 it needs 20 full addresses and seven in the prefix. Thus equal clean work after a one-state adjustment need not lead to equal diagnostic work.

## Releasing a split

Use the all-second representative of each of these four settings. Both arm-4 splits stay at 243 and 319 in the endpoints. Temporary splits may be chosen anywhere legal.

| Setting | Arm 16 | Arm 64 | Static role |
| --- | ---: | ---: | --- |
| 0 | 319 | 245 | Historical optimum and return at 1,016 |
| 1 | 343 | 245 | One winner at 1,014 |
| 2 | 319 | 346 | Other winner at 1,014 |
| 3 | 343 | 346 | Winner at 1,015 |

After clearing all incoming choices to one split, move it in one step to a different position on the same arm. The new choices start at zero. Retain all other bits. Protect both tables. In particular there is no simultaneous free rewrite of a live arm.

| State cap | 0 to 1 or 2 | 1 to 2 | 0 to 3 | 1 or 2 to 3 |
| ---: | ---: | ---: | ---: | ---: |
| 1,015 or less | impossible | impossible | impossible | impossible |
| 1,016 | 30 / 30 | 30 / 40 | impossible | impossible |
| 1,017 | 26 / 26 | 26 / 34 | 29 / 37 | 29 / 29 |
| 1,018 | 24 / 24 | 23 / 28 | 24 / 29 | 23 / 23 |
| 1,019 | 18 / 18 | 18 / 24 | 23 / 29 | 23 / 23 |
| 1,020–1,021 | 18 / 18 | 17 / 22 | 18 / 23 | 17 / 17 |
| 1,022–1,023 | 12 / 12 | 12 / 12 | 12 / 12 | 12 / 12 |
| 1,024 | 0 / 0 | 0 / 0 | 12 / 12 | 12 / 12 |
| 1,025 or more | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

Entries are the two minima for full addresses, adjustable then fixed. With only the prefix charged a genuine detour can pay. At 1,021 the direct 2-to-3 replacement needs six charged addresses. First move arm 4's split 243 to 386. Move arm 16's split 319 to 343. Restore 243. Across these three moves and 88 single redirect edits the peak is 1,020 and **no charged prefix address** needs protection at 1,021. Later diagnostics remain available. A zero prefix bill has no implication of full immunity.

## Why this covers arbitrary detours

At the transition replacing a split, let $U$ consist of the three positions held fixed. No bit on the fourth position can be on. Filling every redirect into $U$ gives a lower bound for both the state count and the required address set on that transition. The two endpoint tables of the replacement have the same counts and lists at this filling. Conversely two such triples can follow one another exactly when compatible in some legal four-position table. Between replacements fill their common intermediate table completely, then clear the departing redirects. Every intermediate is a superset of one of the two prescribed fillings. It costs no more than those endpoints.

Thus take vertices to be three-position subsets with exactly one quota short by one, at full settings on those three positions. Join distinct vertices when their union is legal of size four. Start and end via triples contained in the specified endpoint tables. This handles replacement of any of the four positions, including repeated replacements in one arm. It gives exact state and coverage costs even when detouring through unfamiliar split combinations.

Enumerate all such triples. Exactly 4,139 meet 1,025, the last nontrivial cap. No triple meets 1,015 and only two meet 1,016. On a given cap discard inadmissible vertices. The cheapest possible charges over all choices of first and last vertices give a lower bound. If a direct route through those vertices fails to attain it, propagate the maximum charge or the union of necessary addresses through the graph. Retain inclusion-minimal unions at each vertex. Their dominance survives every continuation. Stop at the initial lower bound or exhaustion below a known attaining price. A lower bound reached by a longer path need not have shortest possible editing length.

The archive gives both lower and attained costs, search counts, triples and a replay for each cap, horizon and pair. Reconstruct the table between consecutive distinct triples by taking their union. In every change clear the old redirects in address order, move the split and set the new redirects in address order. The panel checks 731 distinct intermediate settings by the state formula. It independently rebuilds 57 stations including both sides of the used split changes by physical transition refinement. [Tests](../test_composition55_livechanges.py) reprice every archived transition directly by removing named addresses.

The same order of additions and removals used for fixed splits would fail on a [compiler repair](campaign55_editsquare.md) because two simultaneous absences need not be allowed. In reverse a compiler-style shortest-path test can now ask whether attaining the best diagnostic price requires more edits than the shortest split route. A future change permitting a spare active split must rederive the state formula under the altered quotas before applying this graph.
