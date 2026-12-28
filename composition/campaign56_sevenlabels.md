# LVI · Releasing seven pairs on walk 19

[Question](campaign56_plan.md) · [Earlier six releases](campaign55_sixpairs.md) · [Fixed 184 and peak two](campaign56_twoslots.md)

### Additional check beyond the planned filters

The quotient calculation and reconstruction now give 322 presentations, including the 184 controls. Before pricing the other 138, my prediction is no further improvement of the shared minimum 34. Compare all unshared, disjoint and unrestricted scores under the same transpose as in LIV. Also apply the two-register obstruction to the additional rows where its size assumptions hold. A price bound for the original 184 is independent of this extension.

## One more release changes the two-slot threshold

The prediction about the unrestricted shared score held. Nevertheless a seventh release reduces the proven executed cost at two slots from **45 to 44**. On the enlarged family the product break-even against the retained sixteen is therefore $6+\min(h,3)$ for nonnegative price $h$ per peak slot. The threshold stabilizes one unit earlier. All counts concern the original 132 catalogued lists and binary factors.

| Exact distance | Presentations | Best direct | Best disjoint | Best shared | Shared winners |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 48 | 52 | 34 | 34 | 2 |
| 6 | 136 | 45 | 34 | 34 | 3 |
| 7 | 138 | 44 | 34 | 34 | 3 |

The first three score columns are before transposing the output. Add seven to get executed XOR counts. Every score of 34 implies at least 41 executed XORs, which three slots already attain on the earlier lists.

[Label search](fiftysix/_sevenlabels.cpp) · [Joint reconstruction](fiftysix/sevenlabels.py) · [All lists](../artifacts/campaign56/sevenlabels.json) · [Prices and executable order](fiftysix/sevenprice.py) · [New bills](../artifacts/campaign56/sevenprice.json) · [Independent cell checks](../test_composition56_sevenlabels.py) · [Schedule check](../test_composition56_sevenprice.py)

## Excluding dependent columns

Take six retained columns $yz^\top$ with span $B$ and let $\rho$ be the rank of the seven omitted first factors. As in [LIV](campaign54_release.md#the-sharp-release-bound), a solution span $W$ satisfies
$$
15\ge\dim W\ge6+\rho+4 .
$$
For each of the 132 lists try all choices and keep $\rho\le5$. The target slices modulo $B$ have rank $\rho+1$. Identify duplicate subspaces by reduced echelon form.

| $\rho$ | Subspaces | Subspaces allowing nine labels | Nine-label multisets |
| ---: | ---: | ---: | ---: |
| 4 | 68 | 68 | 23,475 |
| 5 | 2,094 | 1,609 | 71,347 |

If $\dim W<15$, then $\rho=4$ and exactly eight new independent columns modulo $B$ suffice. Use the actual products to extend the six to a basis of $W$. Write the selected independent slices on the eight columns. A zero coefficient label on one column would drop the necessary dimension below 14. For each of the 31 readings, its weight must be at least the minimum rank of a representative of its target coset, testing all 64 representatives.

Only twelve eight-label multisets on five subspaces survive. The simultaneous test below rejects every one before the first column assignment. This proves independence for every solution. In particular simply insisting on nine nonzero labels from the start would have required justification.

## A finite reconstruction without enumerating every basis decomposition

For nine columns use the 31 or 63 lower bounds on the same readings. Insert an independent row of the reading code at each stage as [in LV](campaign55_sixpairs.md#eight-labels-at-once). All previously imposed rows and their sums are known, so a new row has a simultaneous distance constraint from each of them. Try all 512 binary patterns in eight machine words, discarding those breaking a distance constraint or the descending order within a tie of earlier bits. On the last row require coverage of every position. Undo the chosen slice basis and sort the labels. The [small independent check](../test_composition56_sevenlabels.py) also uses the older row recursion on the five eight-label survivors and on the first nine-column case, which gives 1,604 candidate multisets.

After assigning quotient columns, subtract their contributions from **every** reading. Repeated remaining subsets must have identical cosets. A nonempty subset summing to zero contradicts independence. Check the remaining weight against the new minimum rank, skipping large weights where this pruning is unnecessary.

For a tight reading of weight $q$, let a minimizing representative be $UV^\top$ with both matrices of column rank $q$. Every minimal decomposition uses only products $Ua(Vb)^\top$ with $b^\top a=1$. Indeed the column and row spans must coincide, and subtracting one such product leaves middle factor $I-ab^\top$ of rank $q-1$ precisely under this condition. Conversely such a rank drop supplies a completion. There are only $(2^q-1)2^{q-1}$ choices per representative, compared with a whole ordered invertible matrix. Reduce these products modulo $B$ and intersect their possible values on each constrained position. Choose a smallest nonempty set and branch on each member, leaving repeated labels as separate addresses. Every uncompleted survivor has a tight reading of weight at most five, checked as a stopping assertion. Omitting further intersections when a small candidate set is already available affects work only. Every final equality is still tested.

From **94,822** nine-label multisets the joint constraints leave **275** on 69 subspaces. They yield 903 ordered quotient tuples. Lift each entry through all rank-one representatives. Solve the six remaining coefficients on each of the nine original slices in every rank-one basis of $B$. The catalogue extends these bases as in the earlier classification. Recheck the tensor, nonzero factors and the actual nearest distance against all 132 lists. There are 2,434 distinct lists summed over the surviving subspace and label choices, with repeats across choices. Deduplicating gives exactly 322. The original distance-seven witness and all 184 earlier lists reappear. The archive stores each sorted list after its distance as $x+512y+512^2z$.

## How a more expensive circuit wins at the smaller peak

Number only the distance-seven rows in this sorted archive starting at zero. Row 41 alone attains direct score 44, with shared score 37. Rows 26, 35, 54 have shared score 34. Row **51**, with scores $(52,35,35)$, attains the best two-slot count. The [interval lower bound](campaign56_twoslots.md#a-lower-bound-allowing-arbitrary-recomputation) at the first helper threshold of three proves that only rows 26 and 51 can reach 44. Whether 26 ties the optimum is left open.

Execute products in the order
$$
 7,9,13,0,4,5,3,2,6,11,14,10,12,1,8.
$$
After product 3 retain 36, make 18 in the other register and **form 54 before using 18** in product 2. Overwrite 36 with 54, then overwrite 18 with product 2. This gets both the intermediate product and an input to product 6. Reversing the last two instructions would need either a third register or recomputation.

The tail starts from product 14 with 26 retained. Add 128 to get 154, keep it while forming 219 for product 10, and use it in product 12. Keep that product while adding 8 to 154 to get 146 for product 1. Its mask 249 has remainder 48 after removing 201. Update that remainder immediately, then send the sum of products 12 and 1 to mask 9. Keep this sum while generating product 8. Add it and send the resulting triple to 192. Thus 27 input sums, two internal sums and 23 updates less eight first writes cost 44. The checker simulates all pairs of nine-bit inputs.

This gives a reverse test for projection-based rejection. The quotient filters correctly preserve even the high direct-cost winner. Returning the schedule to the unrestricted score shows why retaining only best shared lists could lose that witness. The register order is information not captured by the three scalar addition counts.
