# Campaign LIV · When do interacting patches stop needing new terms?

[One and two edits](campaign54_rdic.md) · [Prospective questions](fiftyfour/prospective.md#an-actual-three-way-test-from-the-branch-calculation) · [Independent triple census](../artifacts/campaign54/thirdpatch.json) · [All orders](../artifacts/campaign54/patchclosure.json) · [Optimal counts](../artifacts/campaign54/patchglobal.json)

**In the three-credit RDIC graph, legality is completely pairwise and the exact bill on legal sets has degree three.** Width is unchanged for every legal simultaneous set. Every pair of a collection can be checked in isolation. If they all execute and each pays the sum of its singleton changes, the entire collection executes and pays the sum. This holds even if the collection contains every eligible address. Yet there are genuine positive and negative three-way price corrections when pair interactions are allowed.

These are finite results for the unchanged incoming list rule with the declared ordering and local optimiser. They cover every one of $2^{261}$ source marking patterns. The result limits a transfer from the [arbitrarily delayed branch obstruction](campaign54_branchtransmission.md). The branch question suggested a test on the physical graph. The graph supplies a case where low-order tests really do close.

## Savings

Use at most $j$ distinct patch addresses. A patch swaps one proper connected component of a two-colour subgraph of the precomputed solution. Every patched address must receive exactly its original list on simultaneous execution. Unpatched downstream addresses are solved again. As in the [two-edit comparison](campaign54_rdic.md#why-two-savings-cannot-just-be-added), the bill counts the four-channel overlaps at the resulting width. With no withdrawals only two curves occur.

| Source marks | Budgets 0, 1, 2, 3, 4 | All budgets above four | Fewest patches for best |
| --- | --- | ---: | ---: |
| Neither 10854 nor 11319 | 0, 2, 3, 3, 3 | 3 | 2 |
| At least one of 10854 and 11319 | 0, 2, 4, 5, 6 | 6 | 4 |

For the first line the third distinguished name, 11754, changes the number of minimizers. For either line the other nine source components can supply zero-cost ways to enlarge an optimal configuration. As the marks vary, the number of minimum-bill configurations ranges from **130,459,631,616 to 66,795,331,387,392**. With the further requirement of using the fewest patches only one or two remain. These counts distinguish physical flip choices at labelled addresses. In particular paying for a general rank among optimal configurations and keeping one canonical optimum solve different problems.

The [complete-graph replay](fiftyfour/patchglobal.py) for the singleton mark 10854 sends the four locally selected patches back to the full menu. Their zero-based numbers are 26, 30, 34 and 48. Rebuilding the full graph before and after the interventions gives width **45,013** twice and bills **42 and 36**. This checks an actual optimum, including addresses left out of the component calculation.

## First test all triples directly

For a set $S$ of choices at distinct addresses let $b(S)$ be the change in bill from the unchanged baseline, with $b(\varnothing)=0$. Write $\mu(S)=\sum_{T\subseteq S}(-1)^{|S|-|T|} b(T)$ when every subset executes. The first forecasts included a minimal triple refusal, a price change hidden by additive pairs, and a nonzero third difference. **Only the third prediction survived.**

Sum counts over the 350 local settings of the ten source components. For the triple calculation include an address itself among its descendants.

| Test | Labelled triples |
| --- | ---: |
| Three distinct addresses in one component | 6,122,525,219 |
| With some common descendant | 35,156,761 |
| At least one pair refused among those | 7,598,682 |
| All pairs legal in the common cones | 27,558,079 |
| Every pair also additive | 27,412,145 |
| Legal pairs, refused triple | 0 |
| Third difference $-2,-1,+1$ | 12, 40, 688 |
| Nonzero third difference among the additive pairs | 0 |

Without a common descendant each individual charge sees a proper subset, hence it cancels in the alternating sum. A first simultaneous failure at a patched node would need the node and both other influences in that same cone, by pair legality. Distinct components are independent. Of the 27,558,079 legal triples 740 have nonzero third difference. A labelled local triple survives every choice of marks outside its component. Multiplying each count by $2^{261-|G|}$ for the source set $G$ gives $4224\cdot 2^{253}$ pairs of a marking and an interacting triple.

The [triple scanner](fiftyfour/_thirdpatch.py) removes every packet already supplied by an immutable predecessor. It groups edits of one address by their resulting outgoing packets at all relevant destinations. Their direct costs can differ. These costs cancel exactly in differences of order at least two, and validity depends only on the list received before the direct patch. Thus the scanner can check 1,226,278 representative triples and multiply by the actual set sizes. At a changed node it compares the entire sorted input after taking the union of incoming sets. It never keeps only one changed predecessor or assumes that repeated packets disappear when one sender stops.

### Both signs on the full graph

[Reconstruction](fiftyfour/thirdfull.py) · [Fifteen full runs](../artifacts/campaign54/thirdfull.json)

With no marks the width is 44,931 and the bill is 35. Here are the actual bills in subset order. Both tests share the same empty visit.

| Patch IDs in order | Singletons | Pairs 12, 13, 23 | Triple | Third difference |
| --- | --- | --- | ---: | ---: |
| 75, 135, 176 | 38, 38, 38 | 40, 40, 40 | 42 | 1 |
| 21, 100, 274 | 39, 40, 40 | 45, 45, 44 | 49 | $-1$ |

For the first row the whole change is $2|S|+\mathbf1_{S\ne\varnothing}$. That one shared unit is paid at the pooled key $(196623,65546,131087,65546)$. In the second row the sole three-way contribution comes at $(69905,1,69904,69633)$ with local changes $0,2,2,2,5,5,3,6$ in subset order. A rule based only on equal union charges would miss the opposite sign.

## A separate calculation at every order

[Response diagrams](fiftyfour/_patchdiagram.py) · [Colouring](fiftyfour/_patchpaint.py) · [Cardinality calculation](fiftyfour/_patchprice.py) · [Driver](fiftyfour/patchclosure.py)

There is no need to test ever larger tuples separately. Here is a certificate method for a finite collection of simultaneous changes in an acyclic computation with known direct actions. The graph-specific part is the construction of the packets, contracts and costs.

1. Use the same [ten independent source sets](campaign54_rdic.md#why-350-local-tests-suffice). At each eligible address make one variable with zero for no patch, then one value per distinct outgoing packet vector. Save the number of concrete choices of each type, its least direct cost, its multiplicity at that price and a representative. Keep unchanged inputs from outside the forward cones.
2. Process addresses in the original order. Represent a function by an ordered tree with identical subtrees shared and constant splits removed. The root tests the last variable on which the function depends. For a pointwise operation take the latest root among the arguments, substitute each choice into all arguments that use that root, recurse and share again. On leaves use ordinary operations on actual packet sets, colourings or numbers. This computes the full function by induction. With a fixed variable order and value sets, equal functions have identical reduced representations. Indeed a surviving root is the largest essential variable and the same assertion applies to every restriction.
3. At a node take the union of current offers. Without a direct edit, evaluate the original colouring policy. The second implementation compiles symmetric forbidden pairs into bit masks. It visits vertices by saturation, degree and original order and colours in increasing order. It starts testing from two colours. Any extra attempts below the clique lower bound fail, leaving the same first feasible solution. Strict cost improvements follow the same order. With a direct edit, compare the actual incoming list against the frozen one and output a refusal flag on any difference. Extend this function even to hypothetical invalid inputs by emitting the packet that was ordered. This makes all later maps total. The first refusal is tested on correct inputs regardless of this convention. Consequently the conjunction of zero flags is precisely feasibility.
4. For **each** address compare its refusal flag on the entire product with the disjunction of its refusing two-choice tests. The diagrams coincide everywhere. This addresses a possible restoration of a failed pair by other simultaneous moves. It proves that the feasible domain is closed under taking subsets and completely determined by its pairs. All width changes have zero diagrams. These are outputs of the test. The algorithm also tests artificial inputs where each assertion about pairs can fail.
5. For each numeric cost node $F$ with choices $x_i$ use the exact expansion
$$
          F=F_0+\sum_{a\ne0}\mathbf1_{x_i=a}(F_a-F_0).
$$
   Recurse on shared children and add equal supports across all addresses **before** testing cancellation. The linear direct costs can be put back by individual labels. On the downward-closed legal domain, terms containing a forbidden pair vanish identically. All other coefficients are independent of how invalid outputs were extended, by the alternating formula. The remaining census has **5,946 nonzero second differences**, the 740 triples just found independently and no terms of higher order. Every surviving triple contains a nonzero pair term. This proves the claimed all-order tests. The prediction that some fourth difference survives was false.
6. Minimize the actual diagram costs subject to the actual flags, independently of the polynomial truncation. For each exact cardinality store the number of feasible assignments, least bill, number attaining it and a canonical labelled minimizer. When branching, multiply the first count by the full direct multiplicity and the optimal count by the least-price multiplicity. Add the least direct cost and charge one patch for any nonzero value. Among alternatives add the feasible counts and add the optimal counts only at equal minima. Multiply disconnected components by convolution over cardinalities. The recursion also accounts for variables whose downstream diagrams are constant. All minima at every local cardinality are replayed under the original scheduler. There are 161,178 labelled choices across settings, 62,994 packet classes, 1,989,401 diagram objects including leaves and 40,555 optimization states.

For each pattern the profile lists every cardinality starting at zero. A null means that no such assignment exists. The digest includes the canonical minimizers, regenerated in [the driver](fiftyfour/patchclosure.py). Combining groups for a fixed marking uses the same convolution. In the nine components outside the special set all minima over unrestricted sizes are zero, attained already by no patch. The eight patterns of that set therefore give the two displayed savings curves. Across independent components multiply the numbers of minima and, separately, multiply the counts at their first attaining sizes. For a total over all markings, first sum each component's counts over its local marks, multiply, then multiply by $2^{234}$ for irrelevant source names. The [global ledger](../artifacts/campaign54/patchglobal.json) gives all three totals, including the count of legal deployments.

The [independent tests](../test_composition54_patchclosure.py) use literal products of labelled choices, two artificial responses with opposite failures of pair tests, a second colouring check and direct arithmetic on the saved bills. The larger claim concerns the stated fixed offers, three credits and simultaneous contracts. Rechoosing patches after observing changed lists leads to different functions.
