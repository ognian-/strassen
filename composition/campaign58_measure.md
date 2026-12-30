# Making the decision before identifying the geometry

[Forecast](fiftyeight/lead.md) · [Second prediction](fiftyeight/first.md) · [Search](fiftyeight/measure.py) · [Trees and lists](../artifacts/campaign58/measure.json) · [Hidden geometry](fiftyeight/blind.py) · [Common policies](../artifacts/campaign58/blind.json) · [Tests](../test_composition58_first.py)

In the [six-point configurations](campaign58_first.md) a question names the exempt sites $C$ and costs one. The reply is the saving in purchases when the installer knows $C$ from the beginning. All questions and actions use the same labels.

**The pair prices suffice to plan all three progressive alphabets. Exact identification can still fail, and the final purchase price can still be wrong.**

In a simple rank-three dual, zero or one exemption always saves its cardinality. A two-point exemption saves two exactly on an ordinary line. A unique longer line is the union of pairs saving just one. Through five points the graph of ordinary pairs identifies the entire line system. At six there are 352 labelled systems and 337 distinct ordinary graphs. The multiplicities in the [enumeration](../artifacts/campaign58/measure.json) are 322 singletons and fifteen pairs. Every ambiguous graph is a perfect matching.

Name its edges $ab,cd,ef$. A transversal takes one from each edge. On the first geometry the four even transversals, with an even number of second choices, are lines. The other geometry has exactly the four odd ones. In a transversal that is a line one can omit two free points. In the other geometry no pair there is a whole line, so only one point may be omitted. Exemption order three is both necessary and sufficient on this class. After the pair survey a single transversal question resolves any remaining ambiguity.

## A decision that can wait

On the paired geometries the installer can buy according to this common tree. First choose $a$ or $c$, extend to $ab$ or $cd$, then to $abf,abc$ or $cde$ under the containing parent. At the end the available omission sets are $cde,def,abf$ respectively. Each matching edge is retained somewhere. For a transversal containing $e$, leave its $c$ or $d$ together with $e$ in the first set. For one containing $f$, leave its $a$ or $b$ together with $f$ in the third. Only upon stopping need one ask which geometry is in force to decide whether to omit both or just one. Singleton and empty exemptions and the full plane are also covered. Three leaves are necessary because no unbought triple covers two matching edges. The earlier optima are both two.

With geometry never disclosed, insist on the best **common** completion for each exemption. A single additional helper is necessary and sufficient in the worst case, by the eight transversals. Every other request admits a common fully informed optimum. The [branch check](../artifacts/campaign58/blind.json) gives another tree with the same $2,2,3$ sizes for this rule.

## Seven adaptive questions or ten installed ones

Omit the initial pair survey. Promise one of the thirty quadrilaterals, with the matching hidden too.

* Only fifteen pair queries and twenty triples can distinguish anything. Every proper set of at least four sites contains a matching edge. Mark the event “saving two” on a pair and “saving one” on a triple. Either event marks six of thirty cases. For the triple, the six are the bijections between the triple and its complement giving the matching, each with its unique non-line choice. An initial count of four confused the number of long lines with the number of matchings. The coverage assertion caught the error before the search.
* **Adaptive optimum.** Three negative answers leave at least twelve cases. Three further binary answers distinguish at most eight. Seven suffice by the saved tree. An internal node names the query followed by its negative and positive children. The leaves index the two geometries in each successive entry of the ambiguity list starting from zero.
* **Fixed upper bound.** Install $abd,abe,acd,ace$ and $ab,ac,bd,be,cd,ce$. All thirty answer words are different. The uniform six-point control can join the inventory without changing either optimum.
* **Fixed lower bound.** For $h$ queries distinct answer rows require at least $2N-2-h$ marked entries in all, since at most one row is empty and at most $h$ have weight one. Thus $6h\ge58-h$, giving nine. To exclude nine we tested every triple subfamily up to relabelling that splits all fifteen matching ambiguities. A triple splits just six, hence at least three triples are needed. Partition the thirty cases by their answers to that subfamily. Try the remaining pairs in increasing order, splitting every unresolved block on each answer. A block larger than $2^r$ cannot be separated by $r$ remaining pairs. A constant test never helps. The saved counts specify the relabelling orbits at every split of the budget. The weight test and this exhaustive search prove ten. For any proposed cheaper list, `indistinguishable` in the [implementation](fiftyeight/measure.py) takes the integer exemption masks and returns two actual geometries with the same responses.

The geometry that determines the menus here is the ordinary-pair graph. The geometry that determines the ultimate optimum includes an additional parity. Larger configurations may need higher observations even to choose an early history. In the other direction the [physical walk](campaign58_walk.md) asks when information that distinguishes the final production law can still be deferred along a single ordered route.
