# Three erasures on the signed Jones population

[Prediction](sixtyone/triples.md) · [One loss](campaign60_joint.md) · [Two losses](campaign60_upgrade.md) · [Enumeration](sixtyone/triples.cpp) · [Integer checks](sixtyone/triples.py) · [Evidence](../artifacts/campaign61/triples.json)

Use the 70 unknown counts, unknown total, two kinds of physical readings and integer-linear decoder of LX. A lost address is known. Every triple must be repairable, including losses of any new settings. Keep the 72 signed readings of FIRST or ADVANCED individually. Separate the price of retaining them from the price of keeping 71 or starting over.

**The signed 72 cannot get through three losses at 79, on either installation.** With at least four readings of each type imposed, the exact price of passing the binary test is 80. The integral interval for ADVANCED is **80–81**. For FIRST it is **80–82**. The unrestricted fresh interval is **78–81**. Retiring one original Jones setting from ADVANCED gives **79–83** if one must keep every other original and can use repeated purchases. The lower bound there applies to any first retirement. We also obtain a six-setting last menu in the other Jones experiment, and an eight-setting reissue menu on the galleries.

## Why the physical rows matter

For $n$ readings the relation matrix has $n-70$ rows. The decoder after a loss exists exactly when the relations project onto the whole lattice on the missing columns, assuming an integer decoder before the loss. Indeed one can adjust the coefficient of every missing entry by a relation. Conversely the missing rows are integer combinations of the surviving ones. On three columns this asks for gcd one of their three-row minors.

Modulo two the columns must be distinct, nonzero and contain no three summing to zero. A set of this kind and its translate by one of its members are disjoint, giving $n\le2^{n-71}$. Hence **78** is a general lower bound. At least four settings of each type are needed since losing all remaining settings of one type would leave the row sums divisible by 19 or by 7. These tests apply even when starting over.

Now retain the signed 72. Choose the [old two relations](campaign60_upgrade.md#physical-constructions) with the signed trade first. Append the relations giving each new setting from the old integer section with a minus unit pivot at its own position. They form an integral basis by eliminating these pivots. Every old column starts with one modulo two. The next bit has classes of sizes 34 and 38 in opposite orders on the two lists. A new column is just a coordinate vector on the remaining bits.

**Necessary and sufficient over two.** Within each old class the words of new bits must be distinct with minimum distance at least two. A collision loses a pair. Distance one loses that pair and the toggled new setting. Every other triple passes by the first bit and the independent new pivots. Six bits can fit at most 32 per class by pairing adjacent vertices. Seven have room abstractly. The question is whether seven *physical* cuts can realize the layout.

A repeated old setting may be represented by its single address, so it leaves at least one class with only six effective bits. Two identical new settings can be represented with identical cutting patterns. Holding their common bit fixed leaves five bits with capacity 16 per slice, again insufficient. Changing the representative of a supplementary relation by an old check only flips whole classes. Thus for seven supplements we need examine only the 68 unused dimension settings and 770 unused Jones settings. In particular at least two of the seven must be unused dimension settings.

Here is a short exhaustive search with independent pruning tests.

1. Order the 838 settings with the dimension rows first. Choose the two earliest dimension settings in the proposed list, then two more in increasing order. After fixing $j<7$ bits, no bucket within either class can have size exceeding $2^{6-j}$ by pairing vertices in the remaining cube.
2. At four bits a bucket of three needs a nonconstant fifth bit, a bucket of four needs a balanced split. Retain every remaining cut satisfying *all* these restrictions. Each of the final three must pass individually since they can be reordered. For a four-set compare three bits against the first. At least one of the first two comparisons must be positive and the three must have even parity. This tests exactly the balanced case. The checker uses packed sets of legal physical settings.
3. For each fifth cut, both other cuts must separate every pair still tied. Test all such pairs of cuts and verify the full distance condition. This search never treats a set of independently feasible cuts as a successful joint installation.

The two completed searches give the following census. A four-cut candidate here extends a passing three-cut prefix. A five-cut prefix is counted only if two legal continuations survive its individual pair tests. The last column requires the joint condition.

| Signed 72 | Three-cut prefixes | Four-cut candidates | Four-cut passes | Five-cut prefixes | Final pairs tested | Successes |
|---|---:|---:|---:|---:|---:|---:|
| FIRST | 1,030,303 | 406,416,533 | 34,739,811 | 11 | 13 | 0 |
| ADVANCED | 1,083,229 | 431,254,279 | 36,419,064 | 6 | 6 | 0 |

This rules out 79 for integral recovery. The unrestricted binary-only price remains between 79 and 80 if the row-sum restrictions are lifted. It uses **both** the row-sum restrictions on the kinds of purchases and the actual cuts at two. A generic packing of 38 words in a seven-cube does not respect the physical menu.

## Constructing a physical binary trade

For a triple $T=\{c,e,t\}$, choose $b\notin T$ and an auxiliary $f\notin\{c,e,b\}$. In the notation $J_{a b c d}=ab+acd-abcd$ of the Jones readings, the sum modulo two
\[
 O_{T\cup\{b\}}+J_{t b c e}+J_{c b e f}+J_{e b c f}
             =1+\sum_{\{i,j\}\subset T}ij+\prod_{i\in T}i
\]
is independent of $b,f$ and the singled-out member $t$. Here a letter on the right means its membership bit, and the sum runs over unordered pairs. Indeed the last two roles add to $b(c+e)$, cancelling the remaining pairs at $b$. This is an incidence identity on *all* Boolean settings. Two such groups with a common $T$ give a trade of eight. Thus every old word of new checks has even parity, since the total supplementary reading vanishes modulo two. It remains to separate old words within each class. The following choices do so, with zero-based positions throughout.

| Signed panel | Eight new settings in order |
|---|---|
| FIRST | O0267, 7026, 2016, 6012, O2567, 6527, 2517, 7512 |
| ADVANCED | O0136, 3016, 1026, 6012, O1346, 1436, 3467, 6437 |

### Where the integer decoder first disagrees

The two panels work for all 82,160 triples over the binary field. They have very different integer defects.

* On FIRST the pair 18, 51 already has index three. This accounts for 78 unsuccessful triples. Another four have index three. There are 120 physical settings that repair every one of the original failures if the new reading is intact. Adding O0125 leaves exactly the triple 18, 51, 80. The old pair proves that no choice of just one setting will work after a loss of that setting. Add O0167 too. All triples now pass. Any two settings from the 120 work, since even if both disappear there is only one further loss.
* On ADVANCED the six unsuccessful triples are $(0,13,60),(8,32,56),(12,43,64),(12,48,76),(13,41,50),(18,67,75)$. The second has index five, the rest index three. All pairs pass integrally. There are 101 legal readings which fix all six. Append O0135 for one explicit **81-reading solution**, including all losses of O0135 itself.

To find every repair, take the three check columns of a failed triple. Their index is prime $p$, so modulo $p$ there is exactly one dependence up to scalar. An appended row must be nonzero on that dependence. For every other prime an old minor already suffices. Intersect these obligations over the triples, testing all 910 physical settings. In the first design a new setting must also cover the pair when no other damage occurs among the old readings. This follows by covering every triple containing it. These counts distinguish *surviving damage* from *buying an answer assuming a particular later address remains available*.

**An explicit finite height guarantee.** Let $m$ be the peak absolute entry of the initial inverse with zeros appended, and $M$ that of the final checks. If only new positions disappear keep the old inverse. Otherwise pivot at a missing old column with the signed trade. Eliminate it in every inverse row and remaining check, leaving peak bounds $2m$ and $2M$. For the other two columns use any two of the remaining checks and their $2\times2$ adjugate. With $r$ checks before elimination there are $n=\binom{r-1}2$ such determinants, each at most $8M^2$ in magnitude. They have gcd one. Choose a Bézout vector and reduce its coefficients other than that of the largest determinant modulo its magnitude, adjusting the last coefficient to compensate. The sum of absolute coefficients is at most $16nM^2$. The adjugate correction per determinant has peak at most $16mM^2$. Summing gives the uniform bound
\[
                        2m+256nmM^4 .
\]
The archive records the actual inputs to this bound. This is a conservative existence certificate. It leaves coefficient minimization open.

**Retiring a setting.** A design that keeps exactly 71 of the old rows can always be extended by restoring the retired row. This transfers every impossibility for keeping 72 down by one in the total slot count. Conversely a retirement with an explicit bounded overhead is possible without reusing the removed address. For any one original Jones role use

The other readings need redesign even for a single retirement on these two final lists. For every one of the original 72 readings the final check matrix has four distinct columns, including that reading, summing to zero modulo two. The archive gives one four-set per address. Thus deleting the original and leaving the rest untouched already fails the binary test on the other three.
\[
 J_{a b c d}=J_{c b a d}+J_{a b c e}-J_{c b a e}
\]
with a fifth distinct letter $e$, by subtracting the two incidence formulas. Install these three readings in its place. If all three survive, reconstruct the retired value before applying the three-loss decoder. If at least one fails, count the old value as another erasure alongside at most two other failures. Thus the ADVANCED construction gives 83 after a specified Jones retirement, at most three times the old peak bound. These are bounds under removal of the physical setting, distinct from just declining to use an available old reading.

## Reverse the installation and save one last role

Keep the 70 dimension settings now. Install 21 Jones roles as in [the LX timing experiment](campaign60_broken_return.md). After the first failed address is known, choose one last role, which can itself fail. The final decoder always knows the actual lost addresses. The older 21 required seven possible final settings. The following 21 require **exactly six**.

`7524 6714 0236 5146 2504 7412 4201 6015 4067 6107 4137 3614 0745 5614 0746 2634 0723 1704 2167 0713 6417`

| Final role | First failed supplementary index served against all second losses | Number of initial dimension addresses served |
|---|---|---:|
| 4706 | 8, 9, 14, 17, 20 | 66 |
| 2307 | 0, 1, 7, 11 | 68 |
| 0634 | 3, 5, 19 | 68 |
| 2013 | 4, 12, 15 | 64 |
| 7126 | 6, 16, 18 | 66 |
| 7603 | 2, 10, 13 | 70 |

Thus 7603 alone works for every first loss on an original dimension address. Use indices within the displayed list starting at zero. The [archive](../artifacts/campaign61/triples_menu.json) gives all failure pairs under every named setting, including pairs excluded by the policy. The [verification](sixtyone/triples_menu.py) reuses the full primitive relation checks at 7, 23 and 31 and the integer minor test away from these primes. It also checks every single loss before the last purchase. Total installations used through both dates remain 92 and the worst fixed-width message still requires three bits. Disclosing a smaller menu has a physical effect even without a bit saving.

**Lower test.** On the dimension kernel modulo seven, project each legal role to twenty entries. The initial 21 projected records $r_i$ have one relation $\sum\lambda_i r_i=0$, with every $\lambda_i$ nonzero. Express a last role as $\sum v_i\lambda_i r_i$. The values $v_i$ are unique up to common translation. Loss of $i,j$ is repairable on this quotient exactly when $v_i\ne v_j$. Thus serving any second loss after loss $i$ requires $v_i$ singleton. Compute the singleton masks of all 840 settings. Sort distinct masks by decreasing size. To cover the remaining positions with $k$ further masks, branch over each next mask that contributes, skipping a suffix if its $k$ largest sizes together are too small. This exhausts unordered choices. It rules out five on the displayed stock. In general no more than six of 21 positions can be singleton in seven residues, so the universal lower bound is four. Four or five on a different stock remains open.

**Can one replacement of the earlier stock do this?** A possible swap at $i$ with word $q$ must have $q_i$ singleton to leave all 20-element sublists independent. Using the old normalized coordinates, the new values of another word $v$ are, up to translation and a common nonzero multiplier,
\[
           0\ \text{at }i,\qquad
           \frac{v_j-v_i}{q_j-q_i}\quad(j\ne i).
\]
Subtract the coordinate at $i$ in the two old expansions and use the new relation to verify this. Repeating another old role fails independence. This leaves 753 nontrivial legal swaps for the modular test. None admits six masks covering the new positions. The successful stock differs in six settings. Thus a change can save one final physical name, but a single swap cannot. The example was located by walking through stocks using the displayed update. The certificate is independent of that search.

## Successive replacement on the galleries

The test returns to a menu with a geometric restriction. Use the actual twelve physical products of the [two order-five and order-six experiments](campaign60_broken.md#when-to-name-the-spare) at zero displacement. Require exact ordinary and gallery outputs, with the original seven unscaled, the other five fixed, and allowed new settings on the four conics in the eleven-dimensional $S$. We price the supplementary **menu**, with failed original settings unavailable as replacements. Require 12 active purchases after each of two successive announced losses, followed by one further loss without another replacement. A replacement can fail. The type of each lost position may be announced before choosing a spare. Decoding sees the actual positions.

Eight new menu settings suffice and are necessary. On first loss of a conic type use its fourth product of LX. If the second loss has a different type, again use that type's fourth product. On repetition of a type use a fifth product of that type, even if the earlier replacement itself failed. Use the [same parametrizations](campaign60_broken_conics.md#the-four-conics) and the multiplier ten.

| Order | Four fourth points $(a,b)$ in type order | Four fifth points |
|---|---|---|
| 5 | $(3,6),(3,1),(3,8),(3,6)$ | $(3,2),(5,3),(2,4),(3,2)$ |
| 6 | $(3,6),(3,6),(3,6),(3,5)$ | $(5,4),(4,3),(3,5),(5,4)$ |

The [checker](sixtyone/triples_gallery.py) partitions all $12^3$ ordered failure histories per order into sixteen type pairs. For each it certifies the gain via an outward residual bound and a right inverse in the original eleven-space. The [tables](../artifacts/campaign61/triples_gallery.json) give the certified gain bounds for each schedule. The largest bounds are 42.648 at order five and 52.251 at order six, both on types 3 then 0. A candidate from a floating solve is used only after the integer correction test.

For necessity, if the three oldest products on one type are successively lost, two independent products of that type must survive since the other three spans together have dimension at most nine. Thus each type requires two separate spare settings. In fact after *any* loss, the lost type must be replenished, since a further loss can hit that type. Thus the four possible messages are needed again at the second date. In this experiment a bit identifying a numerical gain could never replace the name of the type.

**Iterating with addresses disclosed.** The exact minimum number of spare names allowing $h$ replacements followed by a final loss is $4\min(h,3)$ if addresses are disclosed and a failed spare setting can be reissued. For $h\ge3$ the adversary can first remove all three original products on one conic. At that date three distinct live points of that conic are needed before the next possible loss. For sufficiency choose a different, very close point on the same conic as each of the twelve original purchases. The original one-loss bounds are strict at gain 100. Invertibility of the eleven surviving rows within $S$ and these bounds persist on a neighborhood for each of the finitely many original or nearby choices and each final failure. On a failure, take the nearby point for that position or reissue it if the failed position is already a spare. This existence argument does not bound the necessary precision. It uses the actual address for the longer horizon. If original settings can also be reissued, the original twelve need no additional names.
