# Dates, sources and repayment

[Study](campaign60_rightsets.md) · [Prediction before replay](sixty/rightsets.md) · [Analysis](sixty/rightsets_service.py) · [Evidence](../artifacts/campaign60/rightsets_service.json) · [Checks](../test_composition60_rightsets_service.py)

## Where can an unreliable cut be left in service?

Keep the [thirteen dates](campaign59_servicecost.md#independent-inversion-and-hardening-the-installed-cuts), binary advice of length five, cuts 17 and 18 absent, exactly nine of the other eleven hardened. Allow one bit error and independently one permanently inverted unhardened cut. A consultation tests the candidate at its own date. Earlier negative replies alone never distinguish two later dates. If $6\le i<j\le16$ are the installed but unhardened cuts, the exact worst number of consultations is

| Positions | Count | Questions |
|---|---:|---:|
| $i\ge9,\ j\ge13$ | 22 | 2 |
| All other $j\ge10$ | 27 | 3 |
| $j=8,9$ | 5 | 4 |
| $j=7$ | 1 | 5 |

At any receipt, list the dates whose radius-one advice balls contain it. Each candidate except the last must have a hardened cut. With any other arrangement the adversary can make its answers match a later date's answers until the decision closes. Conversely consult these earlier candidates in order. A bound of $q$ means list capacity $B=q+1$. The mean load is $78/32$, requiring $B\ge3$.

Four dates without hardened cuts require mutually disjoint balls. Add a parity bit, so the pair distances are at least four. All six columns together supply at most $6\cdot4$ differences between the six pairs. Thus all distances equal four and every column splits two against two. Each of the three possible splits must occur twice. Normalize $i$ to 0 by translation. Permuting coordinates and exchanging 17 and 18 if needed, the four centres in date order are $(0,7,25,30)$ or $(0,15,19,28)$. The two cases differ by which split was punctured.

**Two coupled constraints.** After $i$ every centre has weight at least three. Each contributes at least two to the six receipts of weight four or five. Hence $2(18-i)\le6B$. After $j$ every centre has distance at least three from both of the first two centres. In the first case these centres have high bits 11 and low triple of weight one or two. Each contributes four to the eight receipts with high bits 11. In the second case these centres have high bit 1 and low four bits of weight two. Each contributes four to the eight receipts with high bit 1 and low four bits of odd weight. Therefore $18-j\le2B$.

At $B=3$ this leaves $i\ge9$ and $j\ge12$. Equality $j=12$ would saturate all eight charged receipts. Each of the seven centres through $j$ must avoid even their radius-one neighbourhood. In the first case this forces high bits 00, placing four more hits per centre in the eight receipts with high bits 00. In the second case this forces high bit 0 and even low weight, placing four hits per centre in the eight receipts with high bit 0 and odd low weight. Both require $28>24$. Thus the second charge forces an extra date exactly at the optimum.

**Realization.** For cost two take protected centres in order
$(20,10,0,23,14,7,29,26,25)$ and insert 0 and 7 at $i,j$, followed by 25 and 30 on the missing dates. The list bound is invariant under the insertion positions. At most the first three protected entries meet the ball at 0 and at most the first six meet the one at 7. The [archive](../artifacts/campaign60/rightsets_service.json) gives all 32 loads and the distance-four alternative. For $q=3,4$ take $9-2q$ copies of the second ordinary centre before $j$, then $q$ copies of each missing centre. At $q=5$ take four and five copies of the two missing centres. In all cases insert the four unhardened centres at their assigned dates. Every ball has load at most $q+1$.

The replay checks 234 combinations of dates, advice damage or no damage and inverted cut or none on each of 110 installations. With the advice held fixed, hardening a formerly missing cut and removing any protected one fails in **all 1,980** trials. Each failed transfer saves the earlier and later date and a common receipt. Reassigning the advice before the transfer would pose a different question. The [shared transient bills](campaign59_servicecost.md#time-of-the-advice-error) on 11 and 18 remain $(122,389)$ and $(114,444)$ under peak 444.

## When two roots disappear

The [one-drop experiment](campaign59_servicecost.md#charging-a-pair-of-hosts-locally) admits a general answer with **arbitrary** writable destinations. Select a family of equally sized deletion sets among the 28 two-host root pairs. A deletion removes the two initializers on the root side together. Restrict the moving inventory to the union of the deletion sets. Write $r$ for the size of this union, $k$ for the number deleted in one service and $m=r-k$. In that union let $A,B$ be the minimum and maximum surviving counts of type $p=2$. With $249-k$ states, variable initialization and answers, the minimum number of writable transitions is exactly
\[
                      m+B-A.
\]
Here a transition is a physical source and letter. No restriction is put on the number of different destinations selectable at a paid entry.

The [tight lower bound](campaign55_otherorigins.md) still applies fibre by fibre. The maximal phase observation labels an initializer by its unique completed fibre. Distinct fibres require disjoint full hosts because after the phase, positive continuations distinguish the completed names. No partially required initializer is left in a deleted group. The required full-name groups on undeleted fibres have unchanged admissible subsets, a dropped pair leaves a single full host, and tightness exhausts all hosts. Both first letters can repeat, so the two phase arrows at an intact selected root $R$ respectively loop on its partial type and go to its completion partner $C$. Both phase arrows at $C$ loop.

Every such pair must contain a mutable source in this service. To recall the local obstruction, suppose neither row can change. In a service dropping this pair, the fixed phase arrow still puts both rows into one common fibre, now a different one. Every nonphase bit previously present loops at $C$. The new fibre must therefore contain them all. For a newly present bit, the fixed arrow at $C$ goes to a third host, now also serving completion. Only a three-host fibre permits two completion hosts. Its only allowed nonsingleton groups are 10 and 12 in the four-name bit coding. It needs a root with no phase loop, and none of these three hosts qualifies. This uses only the indicated rows in the two services.

**Charge one physical source per surviving pair** to $R$ if any entry there is writable and to $C$ otherwise. Suppose a source is charged as $C$. Its immutable partner has a permanent outgoing phase edge to it. In any other service in which that source is charged, both hosts must again form the same physical pair, with that partner the root and of the same type. Thus the source can never be charged as $R$ and has just one charged type. A source charged as $R$ at both types must have both phase entries writable since either fixed edge distinguishes a loop from departure. Consequently a physical source can pay for at most as many charged types as its number of writable entries. Across services at least $B$ distinct sources are charged for one type and at least $m-A$ for the other. The sum proves the lower bound. Sorting surviving roots by type realizes it. Each of $m$ appended rows needs its outward arrow, and precisely $B-A$ positions can change type, requiring both. All other letters on these rows loop. The other hosts and their destinations stay fixed.

With all $k$-subsets of $r$ labels and $a$ of the first type, $A=\max(0,a-k)$ and $B=\min(m,a)$. At $k=2,r=28,a=14$ we obtain 247 hosts and 28 writable transitions. For each of 378 services the [calculation](sixty/rightsets_service.py) verifies the two phase arrows on all 508 initializers and both possible composites. This is closed under arbitrarily many repetitions. It checks all positive transitions on the 128 completions, every host against all 25 contexts, and both disjoint positive routes on 120 labels. The 221 fixed rows never move into the appended rows.

A service message giving only the drop types can specify the changeover between the two kinds of phase arrows. **All 378 destination tables must nevertheless differ.** If the same table worked for distinct loss sets, a pair present in one and dropped in the other would have two immutable rows when restricting to those services. The same local contradiction applies. Thus a message choosing the physical table requires nine binary digits in a fixed field even with arbitrary service-dependent initializers and answers. The three possible type counts alone leave groups of size 91, 196 and 91. Charging the writable entries and charging the selector are separate operations.

## Repay after two validations

Keep the [first callback](campaign59_servicecost.md#a-price-at-the-first-event), fee one, opening five, first copy one. At the callback the account must preserve the first certificate. It takes one gross advance $x$, of which $g$ can be permanent. There is no second advance. Require **the first two physically available validations**, counting a paid failed check as a validation. Take the next certificate as soon as the physical rule permits, even if an intervening full scan is needed. A period of two silent resumes would be shorter on several tapes. Skipping an available test until a favorable time or never reaching maturity is disallowed. Earlier stops before renewal cost no callback. Once the second check settles, release $x-g$ and permit all subsequent stops with the normal automatic copy rule. Compare release just before and just after the next copy decision, always retaining the four-attempt lock if a live pair is bought. This specifies both the minimum service and what has to be left spendable at the stopping date.

The **posted** service secures the upper quote outside each lock. The **tape** service has the promise of the given schedule family and must cover the actual quotes as they are announced. The same face value must work for all 144 schedules of a stream. No external clock, edit address or debit before validation is disclosed. Here each triple is minimum gross advance, least permanent portion before copy, least permanent portion after copy. A positive permanent portion excludes a fully repayable loan of any size at that timing.

| Stream | Unit tariff | Changing, posted ceiling | Changing, tape |
|---|---:|---:|---:|
| Stride 1 | 2,0,0 | 9,0,0 | 7,0,0 |
| Stride 5 | 8,8,8 | 15,12,12 | 12,12,12 |
| Stride 43 | 8,8,8 | 15,12,12 | 12,12,12 |
| Equal bursts | 8,8,8 | 15,12,12 | 12,12,12 |
| First unequal | 8,8,8 | 15,12,12 | 12,12,12 |
| Second unequal | 8,8,8 | 15,12,13 | 12,12,12 |
| Reactive | 2,0,0 | 9,0,4 | 7,0,4 |

To verify the minima subtract the unpaid advance from the running balance. Just before the first writes this net is three. Each paid validation uses $2\min(w,2)$ attempts for $w$ events, plus the posted query $q$, returning its actual scan saving. The [stationary latch](fiftyeight/_rightsets_service.py) gives the same cost and decision at every possible single lost update. An edit and inverse still saturate. Between checks deduct the next copy fee when the first physical certificate is available. If $b_1,b_2$ are the two net amounts after copy, before validation, then the least $x$ is the maximum of $4+Q_j-b_j$ over schedules and the two checks. Use $Q_j=q_j$ or the posted ceiling. This also funds the intervening copy. Every first certificate actually gets an event.

Write $e$ for net immediately after the second check. For early release the least $g$ is the maximum shortfall $(-e)_+$. For late release deduct $p+4$ additionally whenever a certificate is present and $e+x\ge p+4$. This deduction is nondecreasing in $x$, so a larger advance cannot remove the obstruction. The subsequent automatic policy is solvent by induction. The archive checks every later copy and stop on all seven streams at both tariffs. Unit stride one returns 14,688 successes and excess $-29,664$ including the fee under genuine repayment.

**The first difference can be payment order alone.** On changing reactive tapes the first validation leaves five net. The next available copy costs six and the second check returns seven against two attempts and a quote of two, leaving $e=2$. Releasing first funds all debts. Buying first reserves $2+4$, leaving a permanent shortfall of four. Stride one has the same two earlier valuations without the same next certificate. On the second unequal stream, reducing face 15 to 12 under the tape promise suppresses a purchase at $e=-7$, reducing the required permanent credit by one. A scheduling law can change repayment even when every served validation has the same value.
