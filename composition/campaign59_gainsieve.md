# Carrying a winning reading through a change of denominator

[Forecast](fiftynine/gainsieve.md) · [Calculation](fiftynine/gainsieve.py) · [Bounds and program directories](../artifacts/campaign59/gainsieve.json) · [Tests](../test_composition59_gainsieve.py)

## The protected 23 and erasable 35 service on the entire gain quadrant

Take $a,b\ge1$ on 23 and 35. Keep the 15 and 26 ban, no derivative, the 18 mandatory magnitudes, all 104 original banks, fallback on the old reading, two losses other than 23, and five other free purchase choices. Write $D,C_3,P$ for the first, third and fourth mandatory values. Put $X=|R_{23}|$, $Y=|R_{35}|$ before amplification, and
\[
 M=\max X/P,\qquad P_a=\min(C_3,\max(P,aX)),\qquad N(a)=\max Y/P_a.
\]
Use the entire original square for the maxima. The [fourth-order construction](campaign56_foxhold.md#first-event-and-equality-chords) computes $N$ by a finite list of vertices and actual intersections on edges, retaining its three exceptions with no finite onset on the other sign profiles of 15.

**For target $q=.02501$ the complete acceptance region is the intersection of three tests.**

1. Apply the [LVIII clipped lower boundary](campaign58_calibrations.md#the-first-joint-gain-region-and-a-new-exact-contact) with its exact constants. Require $q/a\le f$, and if $q/a>x$ require $q/b\le y+(s-y)(q/a-x)/(r-x)$.
2. Require $qaM\le1$.
3. Require $qbN(a)\le1$.

The *same* plan $0,4,12,18,23,31,35$ attains every accepted point. At equality the price promise is closed. This extends the low-gain result past both first possible denominator changes, including their overlap.

For sufficiency clip both gains to the old first visibility caps. This preserves test 1. The cap for 23 already puts $q/a$ below $x$, and the cap for 35 more than meets the strongest old demand $b\ge1.020030\ldots$ on the sloping segment. At clipped gain the price is certified. Returning to the actual gains only increases the attained fifth absolute reading, so the promise still holds wherever $D$ remains on top. If 23 is on top then the four largest mandatory readings remain and the fifth is at least $P$. If 35 is on top then 23 is in service and the fifth is at least $P_a$. These bounds apply to every baseline and withdrawal, including denominator ties.

For necessity retain both [universal upper tests](campaign56_foxhold.md#a-corrected-two-branch-law). At a maximizer for $M$ use a bank omitting 1 and lose 35 plus 1 if purchased, filling out two eligible losses. At a maximizer for $N(a)$ retain 35 and again lose 1 if purchased. All remaining ordinary additions are below $P$. This forces tests 2 and 3. A failure of test 1 in the old rectangle is the previous necessity witness. Outside the rectangle a failure requires $q/a>f$, since the clipped-segment demand is already met if only 35 has passed its cap. On the old fewer-than-two-eligible cell take a point with $X/D<q/a$ and weak old bank. Erase 35 and the possible one other strong purchase. The same failure persists for every larger $b$. This argument preserves the original clipped-segment witness and distinguishes a live gain from an erased one.

## The exact next contact at fixed $a=1.001$

Write $Q$ for the [LVIII exact price](../artifacts/campaign58/calibrations_fox.json) at $b=1.1$, approximately $0.02502326076592458$. Write $M_{35}=\max Y/P$. For **every** $b\ge1.1$ the optimum over all installations is
\[
                  \min\{Q,1/(bM_{35})\}.
\]
The first possible change of denominator is at about **17.19167**. The first loss of the optimized price occurs only beyond **119.015576818073…**, at the fourth-order maximizer indexed 27 on the [old 23 mesh](fiftysix/foxhold.py). The denominator alone is therefore a poor indication of the next price change.

Indeed $a$ is below the previously proved first contact $8.435011\ldots$ on the fourth-order maximizers of 35. Hence $N(a)=M_{35}$. At unchanged top $D$, the old optimizing plan attains $Q$ or better by monotonicity. A live 35 on top contributes the second bound, and 23 cannot take over anywhere at this gain. Conversely the old sharp contact erases 35 and 4 against bank zero. It still binds at $Q$ because that loss erases the entire increase. The other upper test above binds at the new maximizer. Every tie between these two adverse choices is real. To check the decimal location, the old controls store outward floors of the comparison gain $b_0$ and $1/(b_0 M_{35})$ to 18 places. Multiply the positive intervals, then divide by the exact $Q$. The archived enclosure uses both endpoints. In particular the ratio quoted at **twice** the old protection onset is a different quantity.

## A single program for several visibly lost reads

Keep the [two pole decisions](campaign58_calibrations.md#when-the-paid-pole-tree-is-dominated-on-clean-calls), all 38 registers, four reached reads, 12,376 lists and each clean tree's original protection demand. A lost read consumes its digit. A common program must operate on each invocation at that invocation's own shifted register positions. Unioning masks with different register counters would give a different problem.

First solve the following general optimization. For a block $B$ of required repairs, the residual input consists of triples $(X_i,Y_i,p_i)$ of two class masks and the prior register list. A two-bit leaf is legal exactly when the demanded outputs agree across their union. Otherwise choose a register $j$, pay seven bits and in each invocation split on the first *unread* digit of $j$, incrementing that individual counter. Delete empty invocations and recurse independently on the two answers. Use depth at most the least residual deadline. Keep the cheapest whole program and retain its word. This allows costly constant advances. Summing separate digit costs or joining different programs at a shared internal node would violate the whole-word tariff.

For $P$ branch positions partition the protected ones into $K$ nonempty blocks. Minimize
\[
   \lceil\log_2(P+1)\rceil+P\lceil\log_2(K+1)\rceil+
                       \sum_B\text{minimum bits for a common program on }B.
\]
Compare with the old $P$-bit mask and duplicated individually shortest words. Any actual dictionary partitions receipts by the chosen word, giving the lower bound. Conversely install all minimizing words and their pointers. A coincidence between blocks only helps and is captured by merging the blocks. Restricting the bill of each block to equal **every** member's private minimum gives exactly the alternative allowing all tied private optima. Every demand and counter is kept unchanged across these tests.

For the finite controls take the first representative of each distinct clean-size, protected-node-count, inline-repair-size, canonical-book-size and pointer-bill tuple in increasing full price, decreasing protected fraction and lexical clean order. Include all old price-versus-protected-fraction frontier witnesses in this order as well. Reconstruct the four leading digits by outward rounding of the old 160-bit summands before adding them. If the enclosing digits differ use the exact old intervals. Verify the clean service directly. Recompute the private minima after all nonroot failures. Only the root has three remaining dates and its individual charge follows by subtraction from the archived exact total. Every nonsingleton joint optimization therefore has at most two further reads and is evaluated afresh. Each retained block is indexed by preorder position from zero. The token `individual` invokes its old certified private minimum.


### Where the improvements occur

| Decision | Clean representatives | Better directory from tie choices | Better even with inline competitor | Strict further saving from a longer private program |
|---|---:|---:|---:|---:|
| A | 15 | 3 | 3 | 0 |
| C | 39 | 7 | 5 | 0 |

For example take the A tree
`10011111001111001001011100101101000010000000010010100100`.
The four protected positions are 0, 2, 4 and 5 with private prices 38, 11, 11 and 11. The canonical directory costs 92. Duplication costs 77. Instead retain the root's own program and use `10010110100` at all three other positions. This reads register 11 then reports one on zero, zero on one. With two programs, six pointers and a three-bit count, the charge is **64**. One program cannot cover the root and a later position since the root needs 38 bits but any two-read tree uses at most 29. This gives a direct optimality check and a 13-bit saving even against the previous format choice. For C the largest corresponding saving is nine.

There is a sharp localization of where a longer private choice can help. For **any** four-read clean tree with an unprotected root or root minimum above 29, only the two second-level failures could jointly admit such a saving. A block touching a third read has at most one further read. Its invocation is mixed, so an admissible common program there costs exactly 11, already privately minimal for every covered call. Fourth-read failures at mixed nodes cannot be repaired. The pricing of singletons cannot improve by lengthening a word. Thus a test of the two second-level invocations, including their different advanced sensors, suffices whenever the root satisfies that hypothesis. All 54 representatives do, and none gives a further price decrease. Cutting the directory into independent per-occurrence purchases would miss the strict improvements under tied choices.

This result tests the reverse implication from the gain problem. On the gain surface one **fixed purchase** remains optimal across a move of the critical measurement. In the directory problem fixing **individual minimizers** can increase the overall cost while the set of clean decisions and even the individually minimum prices stay fixed. For the next transfer retain a menu of admissible contacts before forcing identical restoration words, then compare the required number of public labels against the whole-block intersections in [the spare experiment](campaign59_cohort.md).

## Research omissions and constraints

### Policy restrictions

None affected the reading or program studies.

### Interrupted investigations

The first grouped replay was halted after an independent file-name collision. This study moved to `gainsieve` and used the original forecast, with a separate forecast for the return tariff. The historical comparison data remain unchanged.

### Mathematical obstacles

The full two-dimensional **target** region and one entire optimal-price ray are determined. Optimizing the value at every pair of gains, including after the protected gain passes its own visibility cap, remains open. The optimum over whole repair programs does not address sharing proper subtrees.

### Technical limitations

The pole controls include every earlier storage tuple and the old frontier witnesses, retaining one representative per selected record. The original clean-tree census merged histories using canonical repairs. That quotient need not preserve alternative-word incidence. No count of improved trees over all 16,100 and 349,489 clean policies follows.

### Scope deviations

The gain contact uses the stored exact upper-bound constructions and directed enclosures from the old full-cell proofs. The directory program reconstructs the root's individual price from the old total. Every nonsingleton joint block is solved anew.
