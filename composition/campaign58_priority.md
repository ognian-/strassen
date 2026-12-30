# What the first bit must know about the Pappus lines

[First forecast](fiftyeight/lead.md) · [Priority forecast](fiftyeight/priority.md) · [Computation](fiftyeight/priority.py) · [Encoders, deadlines and sorting](../artifacts/campaign58/priority.json) · [Checks](../test_composition58_priority.py)

Keep the [installed real products](campaign57_contextdate.md) and their three radii $A=adg,B=beh,C=cfi$. Write $R$ for the exempt sites, and $x,y,z$ for their counts on the radii. Two early answers suffice through three purchases. If the sender can inspect just the counts when choosing that answer, the fourth purchase needs four histories. With full site identities it needs just three. What exactly did the counts forget?

## A two-case exception is necessary and sufficient

Allow an extra binary predicate supported on the nine exceptional lines only. The minimum size of its support to attain the fully labelled progressive profile $2,3,4,7$ at dates three through six is **two**. The first message still costs one bit.

Buy $B$ if any of the following hold, and $A$ otherwise.

* $x=1$ and $y=z=0$.
* $x\ge2$ and both $y,z\le1$.
* $R=abc$ or $R=ceg$.

Then allow the sender all labels. Use the [seven nested paths](../artifacts/campaign58/priority.json). The direct check tries every case and verifies there is a path under the chosen parent leaving an optimal omission. The two special cases are two lines through $c$. The third line through $c$ is excluded. Thus a test of incidence with that point alone would give a different rule.

**Lower bound.** Zero exceptions fail by the [count obstruction](campaign57_contextdate.md#the-price-of-fixing-the-meaning-of-that-bit). Suppose exactly one line is diverted. The other eight go to a common three-purchase prefix. That prefix must be a whole radius, say $A$. Three purchases across two radii meet at least two different lines twice. Three on three radii either meet three lines twice or form a whole exceptional line. In the latter case the deficient line is only one, but the second prefix would have to avoid each of the three radii to cover their internal pairs. Indeed the two prefixes must use disjoint radii, since a pair meeting them both could be the entire exempt set. Write the second prefix as $D$.

Each six-purchase history below $A$ leaves a free triple in $B\cup C$. The eight lines give eight required cross pairs between $B,C$. All three internal pairs on each radius go together because the exception is available only on a line.

1. If all internal pairs of $B,C$ go to $A$, its omitted triples must cover fourteen edges of the complete six-point graph. Four vertices have degree five, two have degree four. Each appearance in a triple covers at most two incident edges, requiring $4\cdot3+2\cdot2=16$ appearances, hence at least six triples. There is only one history left for $D$. It must omit all of $A$ to cover its three internal pairs and cannot also leave a pair on the diverted line.
2. Otherwise $D$ must avoid an entire other radius in addition to $A$, so take $D=B$. It has to cover the internal pairs on both $A$ and $C$ and a cross pair from the diverted line. Two triples would have to be precisely $A,C$, so it needs at least three. This leaves at most four triples under $A$ to cover eight cross pairs and all three internal pairs on $B$. Each must cover two cross pairs without repetition. At least three triples use two $B$ points. If all four do, some $C$ point occurs only once, and in fact **two** do, leaving two cross degrees at most two instead of just one. If exactly three do, they use each internal $B$ pair once, giving two cross neighbors at every $B$ point. The last triple gives two more to one point, impossible without repetition.

The lower argument uses dates three, four and six. It remains valid without a fifth-date limit. This is a minimum within the stated vocabulary. Charging the predicate as a second transmitted bit or allowing exceptions outside the nine lines changes the question.

## Priority information costs more than feasibility

Fix an ordinary helper vertex with its accepted six-set leading and the rejected three labels in their given order. All $6!$ orderings of the six give the same [vertex](context/driver/pappus.md). For each $i$ take $R=\{i\}$. Delayed price is eight until $i$ is bought, then nine. Thus the price observations recover the entire internal order. This also proves a general statement for loopless dual matroids with simple singleton flats. In a simple dual the singleton exemption gives exactly one saving until it is bought.

* A fixed pair-comparison list with the basis given must contain all fifteen comparisons. Swap any omitted adjacent pair. The other answers stay fixed. A universal list installed before learning the basis needs all 36 pairs, since every pair extends to a basis here.
* Adaptive comparisons cost exactly ten. Nine have fewer than 720 leaves. Pair the six labels and sort their three winners using at most six comparisons including the initial pairs. Name the sorted winners $a<b<c$ just for this algorithm. Put the loser against $a$ before it. Insert the loser against $c$ before $c$ in at most two comparisons. At most three elements now precede $b$, so insert its loser with two more. The distribution of path lengths eight, nine and ten is $16,256,448$.
* For priority alone, any building set retaining all price observations must contain every pair. Place that pair first. Exchanging them changes no last element of any larger subset. Overlap closure then forces the complete building set, the permutohedron. For feasibility the two corresponding singleton faces must meet because those purchases are compatible. Putting the pair in the building set forbids their meeting. Thus no building set on the original labels performs both tasks with exact singleton compatibility. One may keep the original conflict complex and annotate it with the fifteen binary order decisions on its six incomparable leaves. The valid assignments are exactly the transitive tournaments. This separates the decision about order from the feasibility test.

If exactly **two** sites are vulnerable, all prefixes through four preserve the price seven. At date six the basis is already known. Hence only the response at five needs the name of the last purchase within the basis. Group the six possible last purchases by their vector of 36 prices. Distinct groups require every comparison across their boundary, by taking the two labels as the final adjacent pair. These comparisons suffice, since a candidate beaten by any member of a different group cannot be last and two different groups cannot both survive. The forecast of a full fifteen comparisons fails.

| Group sizes | Bases | Installed comparisons |
|---|---:|---:|
| 1, 1, 1, 3 | 18 | 12 |
| 1, 1, 4 | 54 | 9 |
| 6 | 3 | 0 |

One higher-arity observation naming the last label in a known basis suffices for every nonconstant case. In basis $abcdeg$, swapping $a,e$ after $bcdg$ changes the date-five price for $S=ai$ from seven to eight.

**Return through a pentagon.** Compress the already ordered block $bcdg$ to $X$ and the later block $fhi$ to $Y$. Evaluate a binary merge by retaining the later label of its two inputs. At each tree inspect the winners at all internal nodes with their marked intervals. On the two orders above, $X$ ends at $g$ and $Y$ ends at $i$. The root is always $i$.

| Tree in pentagon order | Does the marked record separate the two prices? |
|---|---|
| $(((Xa)e)Y)$ | Yes, the winner of $Xae$ |
| $((X(ae))Y)$ | Yes, the winner of $ae$ |
| $(X((ae)Y))$ | Yes, the winner of $ae$ |
| $(X(a(eY)))$ | No, both internal winners below the root are $i$ |
| $((Xa)(eY))$ | No, the internal winners below the root are $a,i$ |

These are five bracketings of the same four inputs under two strict priority assignments. On the long path from the first tree to the fourth the distinction lasts until the last rotation. On the short path it disappears immediately. Retaining the dated comparison of $a,e$ removes this path dependence. The [binary merger study](campaign58_choices.md) tests the other direction with actual slot compatibility and physical charges.

## Repetition, error and the date of the first payment

Allow as many further distinct phases on the circle as necessary, with no parallel projected pair. At the vulnerable sites allow $L$ erased products and $E$ corrupted products altogether, with erasure locations reported. Put $r=L+2E\ge1$. Use linear readout after erasure and unique target recovery for corrupted readings over the ambient linear observation space. In this model, exact recovery requires that two data vectors with different target values differ at more than $r$ vulnerable readings whenever their unprotected readings agree. Erasing up to $L$ differences and splitting the rest between two explanations proves necessity. The triangle inequality proves sufficiency. Thus test arbitrary removal of $r$ products. A nonlinear decoder promised only physically realizable input pairs has a smaller domain. The necessity proof here does not extend to that promise.

**At any prefix of distinct purchases the extra price over LVII is exactly $(r-1)|S|$.** Each vulnerable site needs at least $r$ helpers in addition to the installed pair. Otherwise all but one projection there can be deleted. At least one helper is needed on each other site used to supply a nuisance direction. Write $H$ for all helper sites. A triple spans the pure nuisance direction, whereas any surviving pair gives both projections but no pure nuisance. Losing all $r$ products on one vulnerable site with exactly $r$ helpers requires $H$ without that site still to span. Splitting the losses leaves every such site with a triple. For an upper bound take the ordinary protected solution and add $r-1$ helpers at each vulnerable site.

Conversely, for each vulnerable coloop of the restriction to $H$ a further helper beyond the $r$ is compulsory. Trade that extra for an outside site restoring the rank after its deletion. Such a site exists because the whole bank has no coloops. Doing this for all offending sites never hurts an earlier repair and costs at most the number of extras. The resulting set serves the original LVII request and still contains the original committed sites. This proves the matching lower bound. The [check](../artifacts/campaign58/priority.json) enumerates all exempt sets and spanning supersets with this surcharge. The all-exempt case needs six distinct purchases for a zero-regret **common** prefix. The displayed shift concerns prescribed distinct prefixes. A message-dependent policy permitting early repeats has a different action space.

For the specified first bit on a binary channel with $l$ erasures and $e$ false replies, $1+l+2e$ uses before the first purchase are necessary and sufficient without feedback. Repetition attains the distance bound. Both possible first purchases lie in disjoint radii, so a common received word cannot safely commit one purchase for both branches. This prices delivery of the fixed bit. Optimizing an adaptive noisy decision tree with different legal purchases remains open.
