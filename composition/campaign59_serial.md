# Can several unpaid labels hide inside one term on word 538?

[Projection and forecast](fiftynine/chords.md) · [Second cut](fiftynine/crossing538.md) · [Stopped LVIII search](campaign58_choices.md#sequential-payments-and-actual-double-openings-on-538) · [The physical identities](campaign59_loops.md#which-part-of-the-ledger-is-physical) · [All alphabets with one unsettled label](campaign59_anypair.md)

## Two different simultaneous obligations

Use all 310 old and 320 one-exterior-term labels from LVIII. Keep exact inventory, outstanding physical loans, prefix date and all sixteen original calls. Count every auxiliary opening including the initial compulsory one. Signed balance on every label is mandatory on completion. A term outside the 129 old ones is active if either its signed count as a result or its signed count as an input is nonzero. Allow only one active exterior term at any date. An exterior label may be used if the active term is its own exterior term or there is none.

In this trial **many signed labels can remain unpaid**. Even the current active term may change while this happens. The [three-action example](campaign59_loops.md) settles aggregate balances but leaves two individual obligations. Conversely the [one-label experiment](campaign59_anypair.md) admits a first split involving two new operands. Neither experiment subsumes the other.

The [complete graph through 128 actions](fiftynine/_serial.cpp) closes the earlier half-million-vertex interruption. Recover the active term directly from the actual physical state by $R_x=D_x$ and $A_x=B_k(x)+D_x-L_x$. For the one possible exterior contact with the fixed tape, 2164243, calculate $B_k$ by running the fixed increments backwards from the terminal count zero. Every other exterior term has nominal count zero. The [guards](fiftynine/_signed538.hpp) enumerate legal joins and repayments and apply compulsory fixed calls greedily. A physical state first reached after $l$ auxiliary actions with more than $128-l$ debts cannot be on a path of the requested length. Reaching it again later cannot help that test. Signed obligations are restored in the later search.

The [reconstructed table](../artifacts/campaign59/serial.json) gives 1,572,241 vertices and 7,512,179 arcs. At 1,376,280 vertices the fixed clock reads eight. Even though a physical terminal is reachable in 48 auxiliary actions, there is no guarantee of payment on the correct labels. The unweighted length and missing-opposite tests leave 227,313 arcs. Applying the LVIII price for a single unsettled label produces a shortest price of $-278$, useless here.

## When can the signs actually be paid?

Use the [replacement integer prices](fiftynine/_serialfee.json). The choice of prices is heuristic. The necessary inequalities are exact. Assign arc weight $64-z_i$ to joining on $i$ and $64+z_i$ to splitting. A balanced word of at most $m$ joins has price at most $K=128m$. Test both ordinary length and this price. Since individual weights can be negative, require the [shortest distance verifier](fiftyseven/_bank.hpp) to check every surviving arc inequality on both sides. The minimum charge at the unweighted cut for $m=64$ is 7,173. This alone rules out 56. The stronger two-list check fails to find a compatible pair at 59 even after projecting the signed balances.

Write $D(u)$ for shortest arrival from the start and $F(v)$ for shortest departure to the terminus. For every arc $u\to v$ of weight $w$ test whether some occurrence of its opposite label can be part of a walk through the arc. Use shortest additional cost to have seen the opposite on arrival at $u$ or still see it on departure from $v$. At least one of those excesses must be at most $K-D(u)-w-F(v)$. To compute the prefix distances seed all opposite arcs at their heads with the excess from a shortest arrival. Continue with weights $D(u)+w-D(v)\ge0$. Use the reversed construction on departures. An arc failing both tests can be removed permanently. Repeat until stable. This [time test](fiftynine/_datedcut.cpp) removes 395 of the 61,905 arcs surviving the price and label filters at 64. After the other filters act again, 61,245 remain on 14,766 vertices.

A second timing test works on the **residual signed balance** after choosing one shortest finishing route $P_u$ per vertex. Let $p_u$ be its signed vector. Take $p_{\rm end}=0$. A prefix with actual vector $z$ at $u$ still needs to cancel $\delta=z+p_u$ relative to this route. Traversing arc $e:u\to v$ changes $\delta$ by
\[
           h(e)={\rm sign}(e)\,e_{|e|}+p_v-p_u
\]
where $|e|$ denotes the operand label. This change costs a nonnegative surcharge $w+F(v)-F(u)$. In each positive coordinate of $\delta$ the prefix now requires a negative change somewhere in the future. Negative coordinates require positive changes. Each odd coordinate also needs some odd change. For each of these tests seed the qualifying arcs and compute backward minimum surcharge to reach one. If even one requirement exceeds the remaining slack, the continuation fails. These individual conditions are only necessary. A successful search would need all signs on one path.

The [complete ledger](../artifacts/campaign59/tariff538.json) checks both directions at 60. On the same cut, the forward search retains 263,908 records and the reverse one 101,486. At 62 the reverse search retains 2,802,930 records after 14,254,241 visits. The sign filter rejects 7,827,423 visits. Parity rejects another 22,576. The [code](fiftynine/_chords.cpp) compares full signed vectors when reusing an earlier entry. At the same vertex and balance a shorter length has proportionally cheaper price, so it dominates a longer length even with signed arc weights. Reversal uses exactly the same signed increments on reversed arcs. Vector addition commutes and we test the original physical path by its reversed edges.

## A cut that moves with the remaining price

[Second prediction](fiftynine/crossing538.md) · [Search](fiftynine/_crossing538.cpp) · [Reconstruction](fiftynine/crossing538.py)

Define $f(x)=K-D(x)-F(x)$ and allocate $t(x)=\lfloor\theta f(x)\rfloor$ with $0\le\theta\le1$. The forward side keeps only arrivals of price $A$ with $A-D(x)\le t(x)$. The reverse side coming from the terminus stops and tests an intersection at the first vertex where its suffix price $B$ has $K-B-D(x)\le t(x)$. This can be at the terminus itself. On a valid walk the complementary arrival there satisfies the forward bound, because $A+B\le K$.

Here is why the entire needed prefix was searched. On an arc the forward excess increases by $a=D(x)+w-D(y)\ge0$. The corresponding backward excess increment is $b=F(y)+w-F(x)\ge0$. Then $f(y)-f(x)=a-b$. Since $t(y)-t(x)\le a$, the forward excess minus its allowance never decreases. Every earlier prefix on an eligible path remains eligible. If no intersection test occurs before reaching the start in reverse, the reverse side tests the complete path itself. Shorter duplicates of a suffix may change which vertex first requires an intersection. The same argument applies to the improved path, whose arrival and suffix are still compatible.

Both sides apply the individual correction tests. They also require the actual signed vector's absolute coordinate sum to fit in the unspent number of actions. On intersection compare the **entire actual vectors** for cancellation and require at most $2m$ combined actions. At this cut the suffix reference vectors in the two searches need not agree. Comparing only the two deviations would give the wrong test.

## The last cheaper length

The [cut records](../artifacts/campaign59/crossing538.json) use two different fractions. The first is a control at a price already decided by the full searches. The second keeps fewer forward prefixes on the hard instance.

| Maximum joins | Forward share | Forward visits | Forward records | Reverse visits | Reverse records | Boundary tests | Compatible pairs |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 60 | 43% | 381,328 | 73,738 | 147,054 | 30,942 | 37,710 | 0 |
| 64 | 35% | 56,719,559 | 11,122,062 | 34,935,054 | 6,887,919 | 7,850,780 | 0 |

Neither side reached its cap or found a complete walk directly. In the last column a necessary preliminary test was already empty. No prefix at the same vertex had both the required length bound and the opposite additive signature modulo $2^{64}$. Collisions would only require additional exact comparisons. The [small-graph control](../test_composition59_serial.py) forces both successful and unsuccessful joins at different fractions and in both traversal directions. It includes a cheaper unbalanced path. At 64 a separate 43% pilot gave 20,413,130 and 5,356,396 records with 8,273,226 boundary tests and again no match.

Consequently **65 joins are necessary and sufficient** under the single active term rule. The original [balanced walk](campaign59_loops.md) supplies the upper bound. Changing how many outstanding labels can coexist on that term did not reduce the price. A cheaper walk in this alphabet would have to violate the term rule, either by simultaneous aggregate balances or by using a different exterior term before the first settles. The unrestricted [33–65 interval](campaign59_freecut.md) survives.
