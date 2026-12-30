# Buying back the missing history

[Prediction](fiftyeight/reverse.md) · [Reverse calculation](fiftyeight/reverse.py) · [Actual controllers](../artifacts/campaign58/reverse.json) · [Two triangles](fiftyeight/paired.md) · [Checks](../test_composition58_reverse.py)

The [physical repair](campaign58_repairs.md) and [geometric triangle](campaign58_first.md) differ in the details of access to the past. Both allow an exact converse to the refinement question, for arbitrarily many independent copies with a fully informed joint sender. **What is the smallest early alphabet if we insist on the smallest final alphabet?**

## A test using tight covers

At a given date a history covers the requests that it can still serve optimally. A private set of requests has at most one member covered by each history. Suppose that a cover and private set have equal size $m$. Let the sender disclose messages for $n$ copies jointly, but keep the operations and optimality tests per copy. The minimum joint size is exactly $m^n$ by the product of the two certificates.

A stronger consequence is useful. Take **any** joint optimal cover. It assigns exactly one history to each tuple of private requests. Fix all except one coordinate of such a tuple, leaving that coordinate free to vary over **all** requests. Only the $m$ histories on this slice can serve any of them, because every history already serves a private tuple. In the varying coordinate these $m$ histories must therefore give a single-copy minimum cover. In particular every projection of every joint history appears in some optimal individual cover. The coordinates need not have chosen their covers independently.

This works forward and backward in time.

* With an early optimum prescribed, restrict the final words to those whose prefixes occur in some early minimum cover. Find a new private **final** set under that restriction.
* With a final optimum prescribed, discard each leaf that belongs to no minimum final cover. At an earlier date recompute the coverage of each parent using only its surviving descendants. Find a private **early** set.

Whenever the new packing is met by a controller compatible with the original optimum, the constrained number also raises to the $n$th power. This proof assumes independent legal requests in all coordinates and a local optimality requirement. A shared inventory, a fungible total budget or a single erasure on just one board can invalidate the product argument.

## Reverse result on the sixteen-site walk

A five-action padded word covering cases $M$ can occur in an optimum size-$m$ cover exactly if the cases outside $M$ can be covered in $m-1$ further words. Use the same physical suffix test and the saved endpoint numbering as in [the forward calculation](campaign58_repairs.md).

| End | Optimal terminal count | Eligible terminal words | Private losses after pruning, evaluated at swap two | Minimum parents |
|---|---:|---:|---|---:|
| 1 | 8 | 64 | 11, 3 | 2 |
| 3 | 7 | 47 | 1, 9, 28 | 3 |

At end 3 the two-action words $(4,5),(6,10),(11,12)$ with three, one and three terminal children respectively attain the bound. A sender using only these three can also preserve the minimum terminal alphabet. With just two parents one must use a different installation. The joint private-set argument proves the two sharp extremes at **every** $n$.

| Constraint on the end-3 experiment | Earliest alphabet through two actions | Terminal alphabet |
|---|---:|---:|
| Minimize early, then late | $2^n$ | $8^n$ |
| Minimize late, then early | $3^n$ | $7^n$ |

This is a cost for a message that determines physical actions. Giving the controller more freedom to encode the other boards' requests does not change either extremum.

## A sharper geometric argument

Apply the reverse idea to the six labels with long lines $abc,ade,bdf$. Each terminal omission triple can cover at most one of the three spoke obligations $cd,be,af$. Thus the minimum terminal number is $3^n$. In any optimum every omitted triple in every coordinate must include a spoke, by assigning the $3^n$ spoke tuples. Such a triple can contain at most one side of $cef$. Using the all-side tuples shows every omission must contain one of those as well. Hence each omission is a spoke together with a chosen neighbouring vertex of its endpoint in $cef$.

Two such omissions sharing at least two points either have the same spoke or contain the same side. Indeed if their spoke endpoints are different, their third points must supply the two shared endpoints. This is stronger than eligibility of individual parents. Suppose two optimal terminal histories shared their two-purchase prefix on every copy. In each coordinate their purchased triples meet in at least two points. Their omitted triples do too, by complementation on six points. Choose the shared spoke or side separately in each coordinate. Both terminal histories now serve the **same** tuple in a mixed family having three possible requests per coordinate, each coordinate using either spokes throughout or sides throughout. Every history serves at most one such tuple and all $3^n$ tuples must be served. This is impossible. Thus, for the triangular geometry, $3^n$ final histories force **$3^n$ parents**, attained by products.

The proof is useful even if no single private set after pruning proves the early bound. The private family itself can depend on the pair of histories one wants to separate.

## A saving from joint refinement

In the forward direction the triangular answer **fails to multiply**. The [full calculation](fiftyeight/paired.py) and [purchased histories](../artifacts/campaign58/paired.json) give these simultaneous prices at dates two and three.

| Copies | Parents | Final histories | Status |
|---|---:|---:|---|
| 1 | 2 | 4 | sharp |
| 2 | 4 | 15 | sharp, predicted 16 |
| 2 | 5 | at most 14 | construction |
| 2 | 9 | 9 | sharp in both directions at this terminal size |

Require the nine lines $cd,be,af,ce,cf,ef,abc,ade,bdf$. Each purchased set serves a line precisely when at least two of its sites remain unbought. The six sites occur in the three spokes, and a triple containing a spoke is noncollinear. Thus any other flat can be handled by requiring an appropriate spoke, including inside a product. For an arbitrary request use the maximizing flat from the [inverse theorem](campaign57_flatmenus.md). Every purchased prefix of an acceptable leaf also works at its own date.

Give weight two to each spoke and one to each side. At date two a history leaves four points. They can contain at most two spokes. With two present only one side fits, and with one present at most three sides fit. Thus a parent serves at most five of the nine units. With two boards the product weight requires at least $\lceil81/25\rceil=4$ parents.

To check the minimum at four parents, form the 81 pairs of line obligations. Choose an uncovered pair with the fewest options and branch on **every** serving parent among $15^2$. Cache unordered sets of chosen parents. This gives 45 covers. Permuting the three spoke endpoints $c,e,f$ with their respective partners and interchanging boards gives two orbits of sizes 9 and 36. For each representative allow the purchased triples extending at least one parent in both coordinates together. Merge equal responses and drop subsets. Each surviving response can be assigned to any one compatible parent. Choosing it twice can never help. Impose a Boolean clause per obligation and a cardinality cap on the selected responses. Z3 reports feasibility at 15 and infeasibility at 14 for **both** orbits. This lower bound uses the finite solver, without a separate proof trace. The upper witness is checked by exhaustion on the original $64^2$ requests.

For five parents use $ad\to adc,adf$ and $be\to bea,bec$ on the first board. Conditional on $ad$ use $ab\to abe, ad\to adf, bc\to bcd$ on the second. Conditional on $be$ repeat the first board's menu. This gives $3+2$ parents and $2\cdot3+2\cdot4$ leaves. We do not know sharpness here. Repeating the four-parent result in pairs yields $2^n$ parents and $15^{n/2}$ leaves for even $n$. Neither number is proved minimal beyond two. The geometric obstruction survives in reverse even though it admits a joint saving going forward.

## The nine-site comparison

On the [Pappus installation](campaign57_contextdate.md#successive-optimal-alphabets-are-incompatible) take dates three and six. Each of the nine same-radius pairs and nine exceptional lines needs at least one free pair at date six. Every pair belongs to just one such flat. Hence a free triple serves at most three of 18, and **$6^n$** terminal messages are necessary by product counting. Individual optima attain this. For one board two parents fail by the earlier exhaustive test of the 57 admissible pairs. Three suffice by pairing the six terminal sets, since two six-subsets meet in at least three of nine sites. This gives $3^n$ parents. Counting only the nine same-radius pairs, at most six fit among the six free sites at date three, so at least $(3/2)^n$ parents are necessary. The sharper argument below reaches the upper bound.

**The exact reverse price is $3^n$.** At $6^n$ leaves the product counting bound is tight. Every terminal free triple serves three of the 18 line requests in each coordinate, and the resulting boxes partition the entire product. Fix an arbitrary request in every coordinate but one. The slice gives a six-triple partition in the remaining coordinate. In particular every projected triple belongs to such a partition.

Call a triple R if it is an entire radius, M if it meets two radii, and T if it meets three. An exceptional triple cannot occur since all three pairs give the same line. The three types R, M and T serve respectively three, one and zero same-radius pairs. The counts in the slice therefore satisfy $3r+m=9$ and $r+m+t=6$. The only possibilities are $(3,0,3)$ and $(2,3,1)$.

In the second possibility the three M triples would have to serve the three pairs on the remaining radius. They use six distinct exceptional lines, two through each site on this radius. Every site lies on three exceptional lines, so the three remaining lines must use each site once. But T uses two through its own site there. Thus M is impossible.

For a fixed parent classify the possible free triples into at most **two groups** in each coordinate, so that any two in a group share a request.

* With six free sites distributed $3,3,0$, group by the intact radius.
* With occupancy $3,2,1$, separate the intact radius from the transversal triples. All transversals share the singleton.
* With occupancy $2,2,2$, group the transversals by which of the two sites they use on the first radius.

Two transversal triples through a common site each serve two of its three exceptional lines, so they share at least one. Two leaves under the same joint parent with identical group words would therefore serve a common request tuple, contradicting the partition. Each parent has at most $2^n$ leaves. Together with the product construction this proves the claim. See the [independent partition check](../test_composition58_rates.py) and the [different answer at the same exponential rate](campaign58_rates.md).
