# A nine-step certificate excludes 307 at 300 channels

[Forecast](campaign65_forecasts.md) · [General theorem and notation](campaign65_angles.md) · [Verifier](sixtyfive/subsets.py) · [Tree](../artifacts/campaign65/subsets.json) · [Explore all 24 branches](sixtyfive/subsets.html)

At 300 independent named angular requests the unrestricted menu now costs **308–310 entries**. This uses the same physical station regime as the [earlier 306–310 interval](campaign64_angles.md). The lower bound has two ingredients. First the *same* basis can serve several disjoint purchases at once. Second, what can be bought at one size restricts the choices at smaller sizes, even after deleting the colors used.

## One representative per color

Suppose 307 entries suffice. Use the [block formulation](campaign65_angles.md), splitting to 300 nonempty blocks per color. Each color has excess seven. Attacking with disjoint subsets of blocks from distinct colors of combined excess seven already suffices. Indeed one can spend the remaining colors one per uncovered label.

Give every label a Vandermonde column in 14 dimensions. Any $d\le14$ distinct columns stay independent on the first $d$ rows. At sizes $j=2,3,4$ in that order, select a maximal independent list of wedges of $j$ columns from a block, using distinct colors which have not yet been used at **any** size. At size $j$ use only the first $18-2j$ rows. Record the span $V_j$ in this exterior power. Every $j$-subset of any block of any still unused color is in this span. Selection of subblocks is essential.

If a color survives, keep its largest nonsingleton and replace the rest in decreasing size order. Their sizes are at most four, since two blocks of size five already exceed the excess. When replacing size $j$ the total number of labels in play is at most $18-2j$. Indeed two blocks have size at least $j$, the others cost at least one unit of excess each, hence there are at most $2+7-2(j-1)$ blocks. The current exterior product in that dimension is nonzero. Expand **all** the size-$j$ replacements in their selected basis simultaneously. Some term stays nonzero. Two uses of one basis member would give zero because it is decomposable, even in even degree. Thus the chosen colors are distinct. Disjointness persists at the next larger ambient dimension. This gives the forbidden attack. Consequently
\[
                        300=\dim V_2+\dim V_3+\dim V_4 .
\]

## Move from subspaces to ordinary sets

In each degree index the coordinate wedges by subsets of the initial segment of the alphabet `abcdefghijklmn` of length 14, 12 or 10 respectively. Order them by increasing sums of weights $1,2,4,\ldots$. Take all possible **first** nonzero positions of vectors in $V_j$. By echelon reduction the family $F_j$ has size $\dim V_j$.

* The families are closed under taking subsets down to pairs. For each later selected decomposable wedge, contracting with a coordinate covector produces a sum of wedges of its subblocks. At the earlier selection those colors were still unused. More precisely lift a linear combination to the earlier ambient dimension using the original columns, then contract. Terms involving an extra coordinate come later in the ordering, by the binary weights. Contracting along any element of the first position therefore gives that position minus the element as the new first term.
* Disjoint members of total excess seven are impossible. Lift the corresponding vectors to 14 dimensions by the original basis representatives. Their product has the disjoint union as a nonzero leading term, since weights add on disjoint sets. Expand in the representatives. A nonzero product uses distinct colors and disjoint labels, the forbidden attack.

Simultaneously shift every family towards earlier letters. For letters $a<b$ replace $b$ by $a$ if $a$ is absent and the new set is absent, using membership before the step. This preserves closure under taking subsets. For a changed set its subsets containing the new letter are either changed themselves or were already present. For an unchanged set containing $b$ without $a$, its shifted mate was present so none of its subsets are lost. For sets containing both letters the same follows by taking subsets of that set. A disjoint attack after shifting uses at most one newly shifted set. Move it back, and if a second chosen set uses $b$ move that one to $a$ (its mate was present). This gives an earlier attack. The shifts terminate by decreasing the sum of letter positions.

## Nine branching decisions

There are $91+220+210=521$ possible positions. If a set $t$ is absent, so is any set whose last $|t|$ letters are componentwise at least those of $t$, by shadows and shifting. At the root test

`ck   aej   bgi   dfh`.

These disjoint sets cost $1+2+2+2=7$, so at least one is absent. Branch on each possible absence, deleting all forced absences. Stop below 300 positions. Visit children in the order written, using these remaining tests in preorder.

~~~text
bej cgi adfh
fi jk bdh aceg
cj adfh begi
fj ik beh acdg
acj bdi efgh
acj bei dfgh
gk adj bei cfh
gk afj bei cdh
~~~

The [checker](sixtyfive/subsets.py) verifies disjointness, cost and membership at each internal node and counts every terminal family. The largest has 298 sets. All are too small. The same proof excludes $n+7$ for every $n\ge299$ in this regime. Adding an arbitrary entry to a successful installation cannot spoil it, so 306 is also impossible.

**Reverse test.** At excess eight this particular relaxation alone cannot reject 300. On the first nine letters take all sets of sizes two through five. They fit the new dimension caps and have no disjoint attack of excess eight, since any such attack would use at least two blocks and ten letters. Even trimming the largest sets in reverse order to reach 300 preserves the obstruction. The corresponding ten-letter example works at excess nine. It remains to impose the other blocks of each selected color on these extremal families. A surviving shifted family is only a necessary condition, and does not prescribe a physical installation.
