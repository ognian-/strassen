# Campaign LVI · Thirty-seven deliveries, forty-five leaves and a third erasure

[Prepaid optimum](campaign55_spare.md) · [Prediction](fiftysix/decision_protocol.md) · [Panel](fiftysix/sparebits.py) · [Ranks and menus](../artifacts/campaign56/sparebits.json) · [Tests](../test_composition56_sparebits.py)

At price 36,995 prepay the rows and all allowed purchases. The first loss is followed by a signal and at most one purchase. After the second loss the second signal must name eight surviving labels giving a basis in each of two spaces. **Four first symbols reduce the largest second alphabet from 37 to 16 in six worst-case bits.** Allowing different bases selected by the same signal never improves the answer. A third loss can defeat even complete information. On all physically recoverable triples one additional bit is sharp after a suitably installed optimal 37-leaf protocol.

## Exhausting the starts

Use [LV's dual and parity certificates](campaign55_spare.md#buying-the-menu-changes-the-global-installation) on the same 66 additions and both residual systems. The prepaid bound forces at least three hits on every normal in the union of installed and offered labels, since a two-hit normal would already cost at least 40,326. The static price for three hits exhausts the budget. Hence no return duplicate can be funded. Exactly eight eleven-label banks survive. Number each locally in increasing order. Write $H=\{5,7\}$, corresponding to global labels 5 and 9. The [archive](../artifacts/campaign56/sparebits.json) recalculates both determinants for **all** triples omitted from each bank. The survivors give a simultaneous basis precisely for the 80 triples meeting $H$ except $(5,7,9)$.

Fewer than nine installed labels cannot survive two erasures with one purchase. With two labels held out, deleting any one installed label must leave a simultaneous basis because the second loss could hit the purchase. Thus the held-out pair $D$ must meet $H$ without being a subset of $(5,7,9)$. It is one element of $H$ and one outside other than 9. Losing 9 first leaves every possible purchase vulnerable. Retaining the outer omission permits a third outer omission. Retaining the element of $H$ permits omitting the other and forming the exceptional triple. Thus the only launches are all eleven installed or one spare selected in advance. With a spare, using it everywhere is harmless. An old successful transcript on a branch where it was skipped still works for the added scenario of losing the spare, by reusing any answer on that branch.

## Price of a block of first losses

Let $n$ outside labels and $g$ members of $H$ be erasable, respectively 9 and 2 normally. In the immune control remove the spare from these counts. In a first-message block let $r$ be the number of outside first losses, $h$ the number from $H$. Every second loss distinct from the first is possible, including the actual spare when unprotected. The obligations are the unordered pairs incident to this block. A final message omits a valid triple covering its assigned pairs. Even if the two bases may differ, two distinct omitted triples intersect in at most two labels. So they can cover at most one pair, and every single pair already has a common extension. This proves equality of the two contracts.

Write $m=r(2n-r-1)/2$. The exact minimum second alphabet is

| Block | Letters |
| --- | ---: |
| $r\ge2$ or $r=1,h=0$ | $m+[h>0,\ g=2]$ |
| $r=1,h=1$ | $m+[g=2]$ |
| $r=1,h=2$ | $m+1+\lfloor(n-1)/2\rfloor$ |
| $r=0,h=1$ | $\lceil(n+[g=2])/2\rceil$ |
| $r=0,h=2$ | $n$ |

Each of the $m$ outside pairs and, when needed, the pair $H$ consumes its own letter. For $r\ge2$ index the outside vertices with block members first. Give each required outside pair the color of the sum of indices modulo $g$, choosing one member of $H$ by that color. Each outside vertex receives both colors when needed. For one center and no special first loss only that center needs both. Complete $H$ with any outside vertex other than 9.

For a star with one special first loss and both special labels erasable, give every edge its required special color except one at a leaf other than 9. Use the other color there and add $H$ with that leaf. With two special first losses, each of the $n-1$ leaves needs a second color. The compulsory $H$ triple helps at most one. Every further triple helps at most two. Match the remaining leaves in pairs in the missing color, repeating one partner if necessary. When no outside first loss is present, count at most two requested special incidences per triple. A compulsory $H$ triple covers only one such incidence when $h=1$. For $h=2$ take one $H$ triple at odd $n$, two at even $n$, then pair the remaining outside vertices for each color. These constructions avoid the exceptional triple.

## Joint optimization and address charges

Every deterministic first message partitions possible first losses. Enumerate unordered type profiles $(r,h)$ summing to the available first counts. For each profile take the maximum second alphabet $M$, sum of second alphabets $T$, and first size $K$. With $a_j$ the second alphabets and $w(a)=\lceil\log_2 a\rceil$, fixed fields cost $w(K)+w(M)$. Instantaneous messages with decoding at the purchase boundary cost $w(\sum_j 2^{w(a_j)})$ by Kraft, attainable by reserving the indicated second depths. The [tables](../artifacts/campaign56/sparebits.json) give the entire joint frontier, including all actual leaf bases via a zero-based index into lexicographic triples. The best $M$ with at most $K$ early letters is as follows.

| $K$ | 1 | 2 | 3 | 4 | 5–7 | 8 | 9 | 10 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ordinary | 37 | 27 | 21 | 16 | 15 | 9 | 9 | 8 |
| Immune outside spare | 29 | 23 | 18 | 14 | 13 | 8 | 8 | 7 |

An outside spare attains the ordinary line. The one-letter minimum of 37 terminal transcripts is global, since every outside pair and $H$ is still possible. At four letters and $M=16$ the construction uses 61 transcripts. At three letters $M=26,T=57$ costs seven fixed bits but six instantaneous bits. The [59-leaf seven-bit exclusion](campaign55_spare.md#selected-purchases) on the selected-price nine-row bank still holds. In that case $7,2$ blocks need second sizes $42,17$, so $64+32>64$. Timing and prepayment both matter.

**A purchased continuation tree.** Keep the [pole preorder code](campaign55_polechoice.md) of seven bits per internal addressed question. A leaf now uses a flag and the seven-bit rank among 80 valid triples. Require actual single-label questions of the form “Was this label lost?” after the one-letter prepaid start. Every pair is possible. In the branch of all negative answers with $r\ge4$ possible labels, a question leaves on its positive branch a star of $r-1$ possibilities. Further label tests on that star can isolate at most one at a time until two remain. Thus worst depth at least nine and at least $1+\sum_{r=4}^{11}(r-2)=45$ leaves are necessary. The [verified tree](fiftysix/sparebits.py) attains both by recursion on the possible lost pairs, splitting only on physical labels and stopping only at an actual common basis. It costs $44\cdot7+45\cdot8=668$ storage bits. An informed sender able to compute a selected triple first can instead address its 37 possible outputs by six bits. A full binary decision tree on the bits of that public enumeration costs $36\cdot7+37\cdot8=548$ under the same code. This comparison charges installation separately and grants the informed sender the public selection rule.

## A third loss after actual delivery

Keeping the very same delivered eight labels active fails if the third loss hits one of them. Even with complete readout, exactly 85 of the 165 possible unordered triples leave no simultaneous basis. Sixteen pairs survive **every** third loss. These are one member of $H$ paired with an outside vertex other than 9. This also explains the two-spare obstruction.

Now name the third loss publicly and ask to deliver the surviving basis whenever it exists. Retain the one-letter start and 37 second messages. In a 37-message optimum every outside pair and $H$ must have its own leaf. A mixed pair consisting of a special vertex and an outside vertex other than 9 therefore shares some leaf. If this is an outside-pair leaf, take the other special vertex for the third loss. Both histories permit recovery, but force different eight-label survivors. If it is the $H$ leaf, take a fresh outside vertex other than 9 instead. Thus at least two possible replies are necessary to the new question.

For attainment cycle the nine outer vertices. Give cycle edges color 5 and all other edges color 7. Assign each outside vertex's lost pair with 5 to its forward cycle edge and with 7 to its forward distance-two edge. Keep $H$ on its own leaf. Each leaf now carries at most two possible old pairs. One further bit picks the pair, hence the actual surviving eight whenever possible. [Replay](../artifacts/campaign56/sparebits.json) checks every new loss. A next test is to allow a paid extra row before the third loss and compare eliminating the 85 physical failures with eliminating the one remaining bit.
