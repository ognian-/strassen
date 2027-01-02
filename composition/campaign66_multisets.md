# The lower menu price at 300 rises to 309

[Prediction](campaign66_multisets_forecast.md) · [Block formulation](campaign65_angles.md) · [Earlier certificate](campaign65_subsets.md) · [New checker](sixtysix/multisets.py) · [Proof trees](../artifacts/campaign66/multisets.json)

At 300 independent named stations in the original single-interval regime, the unrestricted menu needs **309 or 310 entries**. In fact at most 287 colors can survive at excess eight. The next sharp test rules out an installation of 309 consisting entirely of colors with three four-blocks.

Use the earlier reduction. The $n+q$ labels in each color are partitioned by a failed name, with singleton padding and splitting if necessary so there are exactly $n$ blocks. Their excesses $|B|-1$ add to $q$. An attack takes at most one block per color. If $b$ choices cover at least $q+b$ labels, complete with one color per still uncovered label. Thus even a disjoint choice of **subblocks** of total excess $q$ is forbidden. We need the following stronger interpretation.

*Several disjoint parts of the same block can be used together.* Charge them to the color only once, taking the entire original block. The number of colors used can only go down. This fails for two different blocks of the same color. The argument keeps that distinction throughout.

## Charge each dimension at its first appearance

At size $j$ use $d_j=2q+4-2j$ rows of a Vandermonde matrix on the labels, starting at exponent zero. Use sizes from $\lfloor(q+2)/2\rfloor$ **down** to two. Once a color has been chosen it cannot supply another representative. A representative is a $j$-subset of an actual block, and we remember its color and that particular block.

At the start of size $j$ put into $H_j$ the span of the wedges of **all** $j$-subsets of earlier representatives in the current $d_j$ rows. Greedily add a $j$-subset of a block of any unused color whenever its wedge is independent modulo what is already present. Write $V_j$ for the final span. This bills precisely $\dim V_j-\dim H_j$ new colors.

If a color survives, keep its largest nonsingleton and replace the rest in decreasing size order. The second largest has size at most $\lfloor(q+2)/2\rfloor$. At any replacement of size $j$ the total still in play is at most $d_j$. Indeed at least two blocks have size $j$ or more and all other blocks cost at least one unit of excess each. So there are at most $2+q-2(j-1)$ nonsingletons. The current disjoint family has nonzero exterior product on these rows. Expand the affected wedge in $V_j$. A term stays nonzero, so replaces this part by a $j$-set inside an actual earlier or current representative without losing disjointness. Rows only increase at later replacements. In the end group the disjoint pieces by representative as above. The original color supplied only its retained block. This is a forbidden attack. Consequently **every color was billed**. Keeping the rest of each physical partition was essential to this step.

Let $F_j$ be the sets of possible first positions of nonzero vectors of $V_j$, ordered by sums of binary place values as in LXV. They number $\dim V_j$. Write $\partial$ for the one-level lower shadow. Then
$$
 \partial F_{j+1}\subseteq F(H_j)\subseteq F_j.
$$
Indeed, express a vector at level $j+1$ through the selected subwedges, lift using the same coefficients on the additional rows of level $j$ and contract by an element of its first position. All newly introduced row positions were later, and removing the same element preserves the order among surviving terms. The contraction belongs to $H_j$. Thus the number of colors is at most
$$
 \sum_j (|F_j|-|\partial F_{j+1}|),
$$
the number of **inclusion-maximal sets** of the whole family. Disjoint sets of total excess $q$ remain impossible. Lift their leading vectors to $2q$ rows and multiply. The leading disjoint union cannot cancel since every other disjoint product has higher weight. Expanding in the original representatives and grouping by block again gives the attack.

Shift the families simultaneously towards earlier letters. Downward closure through level two and absence of an attack are preserved by the [LXV exchange](campaign65_subsets.md#move-from-subspaces-to-ordinary-sets). The price bound remains valid. For the shift $S$ replacing a later by an earlier letter, $\partial(SF)\subseteq S(\partial F)$. This follows by applying the same downward-closure argument to the two consecutive levels $F,\partial F$. Sizes are unchanged by shifts, so the number of maximal members can increase but cannot decrease. All row caps persist.

## A nine-branch certificate at eight

Partition the Boolean lattice on 16 letters into chains. Mark present letters 1, missing letters 0. Pair each 1 with the latest unmatched earlier 0 when possible. The unmatched positions have pattern $11\cdots100\cdots0$. Keeping all matched positions fixed and varying the number of those initial ones gives a chain, since no matched interval contains an unmatched position and the pairs are unchanged. The minimum has its $i$th present letter in position at least $2i$. This is exactly the condition that every prefix has at least as many zeros as ones. Each maximal member uses a different chain. Its minimum is present by downward closure, allowing every empty or singleton minimum for free in the upper bound.

Thus begin with the 710 possible chain minima of sizes zero through five, with caps $16,14,12,10$ at sizes two through five. At a node take the next line below. Its sets are disjoint of total excess eight, so one is absent. Branch on every possible absence in order. If $u$ is absent, discard every chain minimum whose final $|u|$ letters are componentwise at least those of $u$. This uses shifting and the shadow. Stop when fewer than 300 minima remain. The tests in preorder are

~~~text
abfi cgk dhj el
aek bhi cfj dm gl
acgj bdhi el fk
ack bn dei fm gl hj
ack bn dei fm gl hj
acegi bdfhj
acegi bdfhj
adl bfk cgi em hj
afgj bdk cehi
~~~

The largest terminal count is **287**. The tests themselves need not be chain minima. A test set already excluded on a branch would leave the corresponding child unchanged. Adding entries cannot spoil a successful menu, so this also excludes every smaller price at 300.

## A second block really rules out a false positive at nine

The two complete initial segments from LXV, sizes two through five on nine and ten letters respectively, now pay at most 126 and 252. Even their truncations in any order have maximal members forming an antichain, so the same bounds follow by the chain argument on those letters. But the complex of all sets up through size four on eleven letters could still pay for **330** colors. An attack of excess nine would need at least three blocks and twelve letters.

Here is a further restriction lost in that projection. Suppose every color has three blocks of size four. Pick a physical label $x$ in one of these blocks $A$ of color $i$. Use generic column vectors in dimension twelve over a characteristic-zero rational function field. Greedily choose independent four-wedges of blocks **avoiding $x$**, at most one per color. If any color remains unused, keep its block containing $x$ (any one block if it misses $x$). Both other blocks are spanned. Expand their joint product with the retained block. A nonzero term uses different representatives since their squares vanish. It gives the forbidden three-color attack. Let $V$ be the resulting space, of dimension the number of colors.

Project away the direction of $x$ and denote the rank by $r$. Then
$$
                r\le\binom{11}4-\tfrac12\binom84+1=296.
$$
To see this project further away the other three vectors of $A$, reaching dimension eight. Lose at most $\binom{11}4-\binom84$ dimensions. Discard the one representative of color $i$. The remaining four-wedges span a totally isotropic space for the nondegenerate complementary pairing in eight dimensions. Two distinct representatives with nonzero product here would complete the attack with $A$, and self-products vanish. Their rank is at most 35. This proves the inequality.

In the 12-letter first-position family of $V$, exactly $r$ sets avoid the final letter. Indeed the selected vectors use no $x$, so projecting away its generic direction has the same rank as projection to the first eleven coordinates. The latter rank is the number of leading pivots before the last coordinate enters. Genericity applies for every one of the finitely many possible selected lists.

This first-position family is already shifted. For completeness, if the leading set $S$ contains $b$ but omits $a<b$, vary the $a$th row of the generic input by adding a formal multiple of row $b$. Differentiate a leading vector written as a rational combination of the selected wedges. The derivative of the coefficients times the original wedges belongs to $V$. The other term replaces $b$ by $a$ wherever possible, with exterior signs. Its leading position is $S-b+a$, strictly earlier than $S$, since every changed term loses the same weight. The derivative of the entire vector has no term before $S$ since those coordinates were identically zero. Thus the earlier position is realized in $V$.

The pure-profile tree in the [receipt](../artifacts/campaign66/multisets.json) starts with all 495 four-sets, with the same absence rule. At every node bound the count by the smaller of remaining positions and 296 plus the number still using letter twelve. The 333 tests are disjoint partitions of the alphabet into three four-sets. Every terminal count is below 300. Thus no 309 installation can have this profile at every color, even on varying physical supports. The argument used the retained fourth-order block of a specific color as well as its coordinate shadows.

## A mixed restriction at nine

Take just the colors whose **second largest** block has size at most three. Apply the same proof at $q=9$ starting from triples. Its validity needs the actual partition in each color, since it is the size of the second block that determines which replacement must fit. There are 593 chain minima on eighteen letters with triples capped at sixteen. Branch on the disjoint sets $ahl,bij,cem,dfk,gn$. For each of the five missing-set branches one further test suffices, as recorded under `small`. The largest remaining count is 296. Consequently at least four colors at 309 must have **two blocks of size at least four**. This may overlap with the [independent payment for three or more blocks](campaign66_angles.md). We cannot simply add these requirements.

## Returning to the physical menu

Use 298 common singletons and split twelve labels into complementary sixes. Use 300 different unordered splits, chosen by taking the first 300 five-subsets of eleven labels and adjoining the remaining distinguished label. Any cover spends at least 298 channels on singletons. On different channels no two parts cover all twelve labels, since that would require identical unordered splits. Assign the 300 blocks per channel bijectively to the 300 station centers, where each setting fails exactly its own station. This implements 310. The checker inspects all cross choices. **309 with mixed profiles remains open.** In particular no reduction to triples of equal-sized blocks is assumed.

The return to [the paid cubic bank](campaign66_observations_joint.md#a-paid-third-square-survives-one-omission-at-price-30) distinguishes two kinds of reuse. Disjoint subrequests of one physical failure block can spend that color together. In the cubic bank two uses of one recovered coefficient can repeat the same signal, and it is a linear relation on whole signals which must be tested. The rank test on the eight-dimensional projected space above similarly needs simultaneous pairings with the same retained block. Counting all usable subrequests independently would miss both restrictions.
