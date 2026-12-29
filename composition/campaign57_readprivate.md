# Why even moving banks fail at five writes on the first alphabet

[Question](fiftyseven/readprivate.md) · [Graph rigidity](campaign57_readloop.md) · [First census](campaign57_fourbanks.md) · [Window checker](fiftyseven/readprivate.py) · [All surviving partitions](../artifacts/campaign57/readprivate.json) · [Independent test of the final seven letters](../test_composition57_readloop.py)

The [fixed-bank obstruction](campaign57_fourbanks.md#seven-units-contradict-eight) by itself leaves open a sender whose banks change with the receiver. On the first concealed alphabet, with 20 coordinates and one erasure, **four reads are necessary with up to five writes**. Two writes already attain four. In this exclusion the sender may place a column anywhere and readers can mix the whole transmission. The conclusion follows from the actual overlaps of 16-lists with shorter lists. A bound on the number of writes is needed in this proof.

## From incidence to persistence

Suppose three reads suffice. On each maximum list the [equality argument](campaign57_readloop.md#why-sparse-writing-forces-a-physical-partition) over $\mathbb F_3$ followed by its integer lift forces four disjoint groups of five physical rows with four symbols each. Within these groups use the **other** characteristic. The binary support of every member of a saturated group is the even side of a cut in its balanced five-vertex decoder tree. Indeed its parity has to distinguish the two ends of the requested edge and agree across each other edge. Of the two choices just one has even size. Two shapes occur.

* A path gives two columns of weight four and two **disjoint** pairs.
* A tree with three leaves gives three columns of weight four and one pair.

Any three of the four have connected union covering all five coordinates. The checker verifies these statements directly on the 120 allowed sets. The four-one star split was already excluded by the unit determinant requirement.

If two saturated lists exchange at most three letters, at least three old groups keep three or more of their old columns. Each surviving triple fixes its old five positions on the next list. The last group must then have the five remaining positions. Therefore the partition is constant throughout the 16-windows with starts $7,9,10,\ldots,16$. This covers $7,\ldots,31$.

There is a useful stronger transfer rule. Suppose a new full list uses at least three letters of a previously established bank, even if those three were never together on the earlier full lists. Their binary supports are even and nonzero inside its five coordinates. If all three were pairs, two would overlap and be in one new bank, contrary to the disjoint-pair property. So at least one has size four. It intersects both the other supports and thus puts the three letters in the same new bank. In a saturated bank their union has size five, fixing exactly the old positions. Consequently, three old banks with at least three letters each pin the entire partition.

## The exact narrowing

Restrict all 703 lists to the indicated suffix of the public alphabet by setting other input coefficients to zero. On a bank of five rows, more than four is impossible by rank after erasure. A four-letter restriction in a shorter list still has to satisfy the saturated test, since its columns write only within the bank. Use the same binary rank and balanced decoder-tree constraints as in the [census](campaign57_fourbanks.md#a-complete-first-letter-census). Enumerate the four letters in $9,\ldots,24$, repeat the required memberships $9,\ldots,15$ sixteen later, then separately try every earlier letter being retained. Join admissible pairs by complementary union. The counts before requiring that the banks fit a common partition are given for comparison.

| Retained letters | Capacity-feasible banks | Passing the binary test | Four-bank partitions |
| --- | ---: | ---: | ---: |
| 9–31 | 1,030 | 626 | 591 |
| 8–31 | 1,405 | 778 | 72 |
| 7–31 | 1,153 | 526 | 34 |
| 6–31 | 1,506 | 646 | 4 |
| 5–31 | 2,078 | 847 | 1 |

The first three lines are justified by the window argument. **Before** using the last two, apply the stronger rule to the actual receiver
\[
             F=\{4,5,6,12,13,14,15,21,22,23,24,25,26,27,28,29\}.
\]
Of the 34 surviving partitions on $7,\ldots,31$, fourteen meet $F$ with sorted counts $2,3,4,4$, and twenty with $3,3,3,4$. Thus at least three banks pin their positions in every case. This forces the same partition on $F$, and legitimizes adjoining 6 and 5 in the table.

The sole survivor on $5,\ldots,31$ is
\[
\begin{split}
 &\{9,11,18,21,25,27\},\quad\{8,10,12,19,23,26,28\},\\
 &\{5,7,13,16,17,24,29\},\quad\{6,14,15,20,22,30,31\}.
\end{split}
\]
It meets $F$ in $3,4,4,4$ letters in this order. Hence 4 must be in the first bank.

## The last triple

On the forced bank $\{4,9,11,18,21,25,27\}$ the maximal four-letter projections in the original menus are
\[
\begin{array}{llll}
 4,11,18,21 &4,11,21,27 &4,21,25,27 &9,11,18,21\\
 9,18,21,25 &11,18,21,25 &11,21,25,27 &18,21,25,27 .
\end{array}
\]
They impose eight balanced-tree conditions. Four normalized records remain. In each, the images on $4,9,11$ are dependent over $\mathbb F_2$. The actual list $4,\ldots,11$ contains precisely that triple in this bank. The [independent test](../test_composition57_readloop.py) regenerates all four-column catalogues by integer determinants and checks this last implication without any symmetry reduction. Thus the loss of information occurs on an actual receiver and already obstructs these letters, without needing 0 through 3.

The write cap entered when lifting the private-coordinate obstruction. At six or more writes the [overlapping integer construction](campaign57_readloop.md#an-integral-loop-over-the-integers-at-every-read-budget) cautions against assuming a disjoint partition. It remains open whether such overlap helps on all the actual lists.
