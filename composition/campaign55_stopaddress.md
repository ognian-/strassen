# Campaign LV · A paid stopping address under one error

[Private interrogation model](campaign54_swaps.md#when-only-a-final-word-reaches-the-receiver) · [Checker](fiftyfive/stopaddress.py) · [Books and received-word checks](../artifacts/campaign55/stopaddress.json)

A reply consists of a reliable $b$-bit address specifying a length in a public menu of at most $2^b$ distinct lengths, followed by that many ordinary bits. The empty payload is permitted. An address bit costs $\lambda\ge0$ units. The receiver gets only the length and payload and hears the cap later. One adaptive equality reply or one payload bit may be damaged in the entire run. No signal tells the sender whether a lie has occurred. The asymmetric last row retains the named measurement from LIV. The model prices a reliable length field. Protecting the length field in the same noisy channel is a further problem.

## Two ways of charging for the worst case

Entries below omit $b\lambda$. Add it to the column indexed by $b$ and take the minimum.

| Shape | Sum of separate worst depths at $b=0,1,2,3$ | Worst total on a path at $b=0,1,2,3$ |
|---|---|---|
| 4,2,2 | 19, 19, 18, 18 | 19, 18, 17, 16 |
| 3,3,2 | 18, 17, 16, 16 | 18, 17, 16, 15 |
| 4,4 | 11, 10, 9, 9 | 11, 10, 8, 8 |
| 4,4 with deletion | 16, 15, 14, 14 | 16, 14, 13, 13 |

**Separate reservations.** The first column is optimal over arbitrary adaptive interrogations. The old noisy depth is necessary because transmission may be faithful after a lie. On each forced decision there must be a protected word when every interrogation reply is truthful. Distinct forced decisions need disjoint radius-one balls within each length. These lower bounds add for separate reservations. Conversely use the archived optimal interrogations and a protected word per decision. Fixed width becomes optimal at $\lambda\ge1/2$ in the first row and $\lambda\ge1$ in the others.

**Shared time budget.** The second column is exact for recoding the archived interrogation trees with their specified leaf decisions. It permits a variable word after the particular received transcript. Fixed width becomes optimal at $\lambda\ge1$ in the first two rows, $3/2$ in the third and 2 in the fourth. In the last case one address bit is optimal for $1\le\lambda\le2$. A transcript impossible on every truthful input certifies that the error is spent. The sender can then use a shorter word with no remaining corruption obligation. This is classification of a received history, with no external lie indicator. The table does not optimize the total-path objective over replacements of the interrogation tree.

## Certificate

For lengths zero through seven the binary distance-three capacities are $1,1,1,2,2,4,8,16$. The [lexicographic constructions](fiftyfive/stopaddress.py) attain these. Sphere volume proves the upper bounds except at lengths four, five and six. Append parity at four and five. Three words of length five at distance four would need 12 total pairwise differences against at most ten. Five words of length six would need 40 against 36. At length six before extension, nine radius-one balls would cover 63 of 64 words. In each coordinate the total ones in those balls would be $5j+9$ for some integer $j$, incompatible with 31 or 32.

For each decision $i$ let $T_i$ be the longest truthful path to it. Every decision is forced for at least one physical input. For each decision there is also a lie-only terminal at the maximum noisy depth $D$, verified on all four trees. With proposed total budget $C$, reserve one protected word of length at most $C-T_i$. This is necessary from the longest truthful path and sufficient for all truthful paths returning that decision. For fixed numbers of protected words in each length, assign the shortest words to the longest truthful paths. This can only improve feasibility by an exchange. The number needing a second word is independent of that assignment.

When the protected word has length above $C-D$, a second word of length at most $C-D$ is necessary on the deepest lie-only path. It must lie outside all the reserved balls since the decision's own ball lies at a different length. With $k$ centers at length $l$ the available count is $2^l-k(l+1)$. Distinct decisions need distinct words. This count suffices since each shorter word is used only after a certified lie. Thus enumerating protection counts and menus gives a lower bound. The replay shows attainment including every terminal shared by noisy and honest histories. For the separate reservations substitute $D$ for every $T_i$.

It suffices to allow lengths up to the old fixed width $w$. For an improvement, $C-D<w$. All protected words of length at least $w$ can be placed at $w$ because its capacity covers all decisions. This cannot disturb any shorter reserve. Since $w\le7$, three address bits exhaust the possibilities. The checker follows all 280 inputs and 3,166 possible interrogation paths on $(3,3,2)$, and the corresponding paths of each control. It then intersects the joint optimal decisions over **every** input feeding each received length and word, trying all applicable one-bit corruptions. Each decoded decision survives the full intersection.
