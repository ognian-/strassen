# Campaign LIV · When a smaller book needs a larger centre message

[Contract](campaign54_centreprice.md) · [Finite proof](fiftyfour/tuplehint.py) · [Witnesses](fiftyfour/_hintcert.json) · [All 42 comparisons](../artifacts/campaign54/tuplehint.json) · [Geometric extension](fiftyfour/pathpeel.py) · [All lengths](../artifacts/campaign54/pathpeel.json)

**A smaller list can be harder to index at its own best public price.** Across an unrestricted jump, the full finite book of 6,544 words needs three advance messages. With the same zero correction and a two-byte width, 3,405 words survive. Now **four** advance messages are necessary. Both results match the exact public forward alphabet for every radius word. If the forward alphabet may be rounded up to a power of two, both books need three. In fixed bits the advance cost of three and four messages is the same.

For a separate reader, reveal the previous centre only through a single advance message. As in the [pilot](campaign54_shells.md), it must depend on the centre alone. Supply the entire word of local radii to both sites. The sender knows the complete new labels. The receiver knows the previous label and needs the complete new labels. Compare two legal grammars.

* **Jump.** The previous label can be any of the 32. The new word has one to three nondecreasing labels from the forward table. The first jump can go in either direction.
* **Ordered.** Count the previous label inside a nondecreasing tuple of at most three positions. Include it in the numerical legality check. The sender has one or two new labels.

Use the global public benchmark $q=\max_i|F_i|$ for each legal set, suffix length and radius transcript, where $F_i$ contains exactly the suffixes consistent with receiver $i$. For a binary width use $q'=2^{\lceil\log_2 q\rceil}$ instead. Empty transcripts impose no condition. The codes below are noiseless and require the precise record, including any repeated label. A known exact correction makes the named records distinct output blocks. A partial correction disclosure keeps a tuple if at least one permitted correction would fit, even if the remaining disclosure could later identify a different optimal code. The receiver never tests against the hidden source.

## Complete finite results

Each price is the minimum number of advance messages using one partition through all allowed lengths and radii for the indicated row. The columns in each pair are the exact and rounded benchmarks. Sign means only that sign was disclosed. An undisclosed correction or a negative sign permits all positive table entries at any width, since some negative correction can reach zero. With the last row the *same* advance partition must handle every public regime. The forward rules can still use the regime.

| Legal set | Entries | Jump exact | Jump rounded | Ordered exact | Ordered rounded |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 · All, including 32 bits and correction 0 | 6,544 | 3 | 3 | 2 | 2 |
| 1 · 8 bits, zero or $-1$ | 174 | 3 | 3 | 1 | 1 |
| 2 · 8 bits, positive sign or $+1$ | 173 | 3 | 3 | 1 | 1 |
| 3 · 8 bits, $-256$ | 111 | 2 | 2 | 1 | 1 |
| 4 · 8 bits, $+256$ | 0 | vacuous | vacuous | vacuous | vacuous |
| 5 · 16 bits, zero, positive sign or $\pm1$ | 3,405 | 4 | 3 | 2 | 1 |
| 6 · 16 bits, $-256$ | 3,237 | 3 | 2 | 2 | 1 |
| 7 · 16 bits, $+256$ | 3,401 | 4 | 3 | 2 | 1 |
| 8 · 32 bits, $-256$ | 6,370 | 4 | 3 | 2 | 2 |
| All regimes together | — | 4 | 3 | 2 | 2 |

The [results](../artifacts/campaign54/tuplehint.json) specify all 27 original width and disclosure combinations and the actual classes of each partition. Grouping by equal eligible sets saves computation. It introduces no price assumption. There are 1,117 jump contexts and 203 ordered contexts after grouping, with 749,280 and 23,255 individual legal lookups respectively. Both benchmarks have been replayed for every one.

### Why the one-label rule stops working

In set 0 the minimum advance alphabet for **one** label after a jump is two under either benchmark. For two labels it is already three under either benchmark. For one ordered extension the respective answers are two and one. They become two and two for two ordered extensions.

Take $(2,2)$ as the jump transcript. The public price is 62 names, or 64 rounded. In the part answering one, the [earlier one-bit disclosures](campaign54_shells.md#one-centre-bit-three-different-optima) leave these clique sizes.

| Previous rule | Pairwise conflicting complete suffixes |
| --- | ---: |
| Least adaptive reads | 77 |
| One Boolean multiplication | 82 |
| Other optimum on four fixed digits | 82 |
| Affine for rounded widths | 80 |

The [independent checks](../test_composition54_angular.py) test every pair of actual suffixes in each displayed clique. These examples rule out four specific rules. To exclude **every** binary advance rule for up to two labels, in the rounded comparison we obtain 47 exclusions on triples of centres and 26 further exclusions. The complete search branches on assigning each centre an advance symbol, identifies permutations of the symbols by first use and stops a branch on a monochromatic exclusion. It visits 37,435 partial assignments and finds no solution. In the ordered comparison the radius transcript $(2,3)$ already has a clique of 65 suffixes against a rounded budget of 64 when centres $1,2,3,4,6$ share one part. This can only arise if the actual eligible suffixes realize the conflicts.

### The proof certificates

For each suffix $x$ record its **support** $D_x=\{i:x\in F_i\}$ on receiver centres. Restrict to a proposed part $H$. Copies with the same nonempty support $D_x\cap H$ have identical conflicts, including conflicts with each other. Compress them to a weight $v_D$. In particular two suffixes with the same first label can still have different supports when the public numerical width includes a private previous label. Compressing first by that label alone would lose the distinction.

[The verifier](fiftyfour/_hintcode.py) constructs an actual assignment of $v_D$ different names to each support $D$. Intersecting supports must get disjoint name sets. Single-centre supports can be left to the end and take unused names at their centre. The positive search uses a fixed list of priority orders with reproducible tie rules. The last successful trial index over these cases is 63, counting from zero. The verifier expands every assignment back to actual words and builds the inverse lookup at every legal receiver. A failed priority order supplies no negative conclusion.

For the converse every excluded set $H$ forbids the same centres from sharing a symbol in a larger part. Restricting a successful code to those centres would give them the same global budget. There are three forms of exclusion.

1. For a triple of receivers, all suffixes supported at two or more of them conflict pairwise. Test whether their count exceeds the budget. The verifier recomputes these exclusions and archives a representative, count and digest.
2. On any named set of receivers take a clique of pairwise intersecting supports. Its total weight must fit. The verifier regenerates the clique and its load from the named transcript.
3. Put nonnegative integer prices $d_D$ on some supports. A **single name** can serve only a disjoint family, once per support. Verify that every such family has total price at most $c$. If $\sum_D d_Dv_D>cq$, the alphabet is impossible. It suffices to check maximal disjoint families. These small integer tests certify infeasibility independently of the numerical search used to find prices.

A useful instance of test 3 occurs on centres $4,10,11,12,16,17,23$ in legal set 5 for transcript $(2,2)$. The public budget is still 62 here. Among 13 priced supports give two of them price two and the remaining eleven price one. No disjoint family of three survives. Every price-two support meets all the others. The demand is **125**, while 62 forward names can carry at most **124**. The first weighted witness for set 5 in the archive gives the actual centre masks, multiplicities and prices. Each mask uses bit $i-1$ for centre $i$. The full lower proof for that set has 296 triple exclusions, 22 other clique tests and six weighted tests. A proper code with four advance parts supplies the matching positive half.

The [certificate file](fiftyfour/_hintcert.json) gives one verified upper partition per question and the extra exclusion inputs. An entry specifies ordered movement, use of binary rounding, set number or all sets, maximum remaining length or all lengths, the character at each centre in index order and a list of extra constraints. A constraint gives the legal-set and suffix-length key followed by the radii, its centre mask, and optionally the per-name bound with the prices in increasing order of non-singleton support mask. The proof does not depend on reproducing the order in which a solver proposed partitions.

## Extending the geometry to any length

Keep one jump followed by an arbitrarily long nondecreasing path on the same board. In the ordered variant all steps are nondecreasing. These longer paths have **no numerical values**. The transcript still contains the entire distance word. Now the exact minimum advance alphabets through length $n$ are as follows.

| New labels $n$ | Jump exact | Jump rounded | Ordered exact | Ordered rounded |
| --- | ---: | ---: | ---: | ---: |
| 1 | 2 | 2 | 2 | 1 |
| 2 to 3 | 3 | 3 | 2 | 2 |
| 4 to 5 | 4 | 3 | 2 | 2 |
| 6 and longer | 4 | 4 | 2 | 2 |

A solution for all lengths through $n$ solves the single length $n$. The reverse also holds by padding the end with forced zero steps. After the first step, any other zero can be erased and restored from its public position. If the first radius itself is zero, the sender knows the previous label from the first new label and can use the appropriate public list directly.

For a positive tail $w$ let $v_j(w)$ count paths reading it from $j$. For any positive first radius the suffixes now have exactly the common multiplicities $v_j$ in the [universal problem](campaign54_centreprice.md), constrained by $v(rw)=T_rv(w)$. The value $q$ is the maximum sum of those weights over a geometric receiver row. Counting only the [largest lists](campaign54_pathfront.md) would discard possible changes of the denominator. The [full recurrence](fiftyfour/_pathpeel.py) retains every nonzero vector, merging only **equal** vectors at equal lengths. The 32 layers from zero to 31 positive tail steps contain 2,391,396 vectors in total. The largest sum is 6,334. Every matrix multiplication has entries bounded by the previous sum and every subset sum fits signed 16-bit arithmetic. A further positive tail step is impossible.

For a fixed part and radius form the ordinary destination conflict graph with loops. Delete zero-weight destinations. Repeatedly remove a destination whose weight plus the weights of its remaining neighbours is at most $q$. On reversing any successful removal order, all the previously assigned colours that could be forbidden there leave enough free ones for its weight. This argument needs no clique assumption. Since loads only decrease, any eligible removal is safe. [The integer kernel](fiftyfour/pathpeel.cpp) and [independent comparison](../test_composition54_angular.py) check this rule. Across five radii and six parts there are **71,741,880** residual tests. Every residual empties with the following fixed partitions, including the first unrestricted jump with these long suffix weights.

* Across jumps use $\{1,4,10,16,20,24,26\}$, $\{2,3,7,15,21,22,30\}$, $\{5,6,14,17,23,25,27,28,29\}$ and $\{8,9,11,12,13,18,19,31,32\}$.
* In the ordered case use $\{1,2,5,9,10,11,12,14,15,17,18,20,26,29,31\}$ and its complement.

For the **first** thresholds, use the actual untruncated candidates of set 0 above. At length four in the jump problem, 442 triple exclusions together with three larger clique witnesses exclude every three-symbol partition at exact price. At length six, 476 triple exclusions suffice for the rounded price. In each comparison the [checker](fiftyfour/pathpeel.py) constructs a uniform three-symbol assignment for every shorter transcript. These are geometric upper and lower bounds on advance information. They do not imply a shortening of a complete file. In particular supplying the entire transcript and then its supplement has a different cost from supplying only the supplement.
