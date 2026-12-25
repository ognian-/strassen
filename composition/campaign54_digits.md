# Campaign LIV assessment · Which digit should the sender protect?

[Scope](campaign54_plan.md) · [LII prices](campaign52_decisions.md#eleven-slots) · [LIII public information](campaign53_information.md#digits-the-table-and-the-circuit) · [Census](liv_pilot/supplement.cpp) · [Decoder and prior checks](liv_pilot/codes.py) · [Certificates](../artifacts/campaign54_pilot/codes.json) · [Adaptive lower bound](campaign54_bridge.md#for-a-whole-family-of-priors-even-the-decision-needs-five-readings)

**Include this under both `digits` and `harmonics`.** The 24 December handoff `digits-geometry.md` gives a sharp code on one schedule. The scope check extends the lower bound to the entire eleven-slot family. More importantly for the next campaign, two distributions agreeing on every pair of source bits can require different optimal encoders. A class from the [Hodge proposal](campaign54_hodge.md) gives the perturbation, and a positional derivative detects it.

## Which optimum changed?

Use the twenty six-bit strings of weight three, named by masks with coordinate 0 at the low end. A schedule is an ordered string of eleven coordinate names. Its first bit is the high bit of the integer $W$. Two positions disappear, including any leading zeroes at those positions. Retain the nine positions of a receipt even when its integer has a shorter expansion. The uniform mean counts all $20\binom{11}2=1,100$ histories.

In the proposed model the sender sees the original message and sends one reliable word from a single deterministic binary prefix code. There is no feedback, no public indication of the receipt, no free stop and no joint encoding across transmissions. The receiver knows the schedule and filters the candidate messages by the word. The graph joins messages with any common receipt. Feasibility is precisely a proper colouring by words. Multiple occurrences of a receipt still matter for prices.

| Protocol | Uniform mean at the indicated point | Worst | Information available |
| --- | ---: | ---: | --- |
| LII addressed query or stop | $11+1884/1100$ | 14 | Receiver sends an address, sender replies to a query |
| LIII one public bit, least worst under that cap | 12 | 12 | Both parties already know a suitable function of the damaged receipt |
| LIII one public bit, least mean | $11+784/1100$ | 13 | Same public model, different code |
| Protected sender, simultaneous minima | **12.5** | **13** | Only the sender's original message is needed before transmission |

These are communication figures. The saving relative to LII is 234 bits across 1,100 uniform histories. A shared receipt bit is valuable when already available. LIII also priced its installation and its transmission. A function of the damaged word alone cannot distinguish two origins of that same word.

## Global finite certificate

On `01122303324` group $W\bmod9$ as follows.

| Residue | Prefix word | Messages |
| --- | --- | ---: |
| 1, 3, 5, 6, 7, 8 | `0` | 10 |
| 0, 2 | `10` | 6 |
| 4 | `11` | 4 |

There are 168 singleton and 50 double receipts, representing 24 distinct confusable pairs. The supplementary bill is 1,650. Messages 13, 14 and 44 conflict via `011111110`, `001111110` and `011101110` in lexicographic pair order. They force three colours. A direct search finds exactly one independent ten-set on this schedule.

**The lower bound holds for every schedule.** Enumerate restricted growth strings, introducing a fresh name only at its first occurrence. Coordinate permutations preserve weight, uniform probabilities, $W$ after relabelling and the whole channel. This gives $\sum_{r=1}^6 {11\brace r}=601,492$ cases, including omitted names. Nothing is discarded for producing a long candidate list. Precompute whether any two of the 2,048 possible words have a common nine-position subsequence. Include the diagonal for distinct messages with identical words.

* Every graph contains a triangle. Thus at least three prefix words are needed and at most one can have length one.
* No independent eleven-set exists. The census chooses successively larger indices, dropping their neighbours. At every independent ten-set it tests whether a larger candidate remains. Any eleven-set would be caught at its ten smallest indices.
* Thus at most ten messages can cost one, all others cost at least two, and the mean supplement is at least $30/20$. Equality requires a ten-set and a bipartite graph on its complement. Conversely such a partition gives the three codewords above with an appropriate assignment.

There are **94 independent ten-sets on 82 schedules**. Exactly 56 pairs of schedule and ten-set pass the bipartite test, on 56 distinct schedules. Each winner uses five physical names and its ten-set is closed under bitwise complement. Each was rechecked with literal deletions in Python. Eight winners have maximum receipt list two. **The other 48 have list three** and would have been lost by restricting the new problem to LII's 112 retained schedules. The archive gives every schedule and short class.

A [second implementation](liv_pilot/independent.cpp) partitions sets of positions, tests longest common subsequence length at least nine and computes the independence number by branching on a maximum-degree vertex. It reproduces the triangle bound and the same 56 winners. Of **23,995** three-colourable schedules, 58 have independence number ten. The exceptions `01120332042` and `01203320442` have a unique ten-set each, yet their largest usable short class with two long colours has size eight. Both need exactly 32 supplementary bits summed over twenty messages. Indeed four or more words require at least two words of length at least three if one has length one, increasing the 30-bit lower bound by at least two. The two separate feasibility checks, enough colours and a large independent set, miss the simultaneous obligation.

For a code computed only from $W\bmod m$, the short set must be a union of residue fibres. Contract equal residues in the remaining graph and require bipartiteness, rejecting loops. On those 56 winners, **$m=9$ is the smallest positive modulus attaining the uniform optimum**. It succeeds uniquely on `01122303324` up to coordinate names. This statement concerns a single ordinary residue of the scheduled word. An arbitrary ternary feature and a different positional encoding have different constraints.

On that schedule the graphs of residues modulo 7, 9 and 15 require respectively 5, 3 and 3 colours. All three raw measurements distinguish every edge. Reversing the word leaves two conflicts each for the width-three sum and alternating sum. Width three uses four padded blocks here. The exact code above can instead be evaluated from the six source bits by an adaptive tree of worst depth four and total 69 reads across the twenty inputs. For length alone the corresponding pair is four and 58. These minimize depth and then reads at that depth for the **fixed functions**, with the weight promise. The recurrence tests both branches of every bit splitting the remaining inputs with the depth cap decreased by one.

## Pairwise counts can hide a change of optimal code

Index the messages by three-subsets of $\{0,\ldots,5\}$. In the squarefree ring take the coefficients $z_S$ of
\[
                 (h_0-h_3)(h_1-h_2)(h_4-h_5).
\]
This is a noncrossing primitive product, up to orientation. It is $+1$ on masks 19, 28, 37, 42 and $-1$ on 21, 26, 35, 44. Every sum over supersets of a fixed pair is zero. Fixing two labels leaves an unchosen pair whose two contributions cancel, or makes all terms impossible. The same holds for singletons and the empty set.

Use probabilities $(1+\sigma t z_S)/20$ with $\sigma=\pm1$ and $0\le t<1$. Every one- and two-bit marginal is unchanged. For the fixed pilot schedule let $M$ be the greatest unnormalized weight of a potential one-bit class, in units of $1/20$. Every prefix bill is at least $2-M/20$ additional bits. Each envelope below is attained by a short class with a bipartite remainder.

| Available sender information | $M$ for either known sign | Certificate |
| --- | --- | --- |
| Full message | $\max(10,9+4t)$ | Unique ten-set has zero sum against $z$. A smaller set has at most nine elements and imbalance at most four. The archive gives both attaining nines. |
| $W\bmod9$ | $10$ | All 74 independent unions of residue fibres have size at most ten and size plus absolute imbalance at most ten. |
| $W\bmod15$ | $9+3t$ | The corresponding bounds over 210 unions are nine and twelve. Short residues are $\{0,1,2,4,14\}$ for $+$ and $\{3,5,6,7,8\}$ for $-$. |

The two endpoint bounds for each residue family imply the full affine bound by interpolation. The enumerator uses all 9,604 independent sets including the empty set. The unrestricted optimum changes at $t=1/4$. **The two residue measurements trade places at $t=1/3$.** They agree in colour count throughout.

At $t=1/2$, the best fully informed supplement costs $29/20$ bits for each sign. One fixed code serving both signs has mean at least $30/20$ for one of them because their mixture is uniform. The original modulo-nine code achieves $30/20$ for both. The exact minimax regret is therefore $1/20$ bit. A single shared bit choosing between two preinstalled codes for a whole block breaks even at twenty transmissions and pays strictly after that, assuming the sign is available to the party sending the bit. Estimating the sign from samples is a further problem.

### Why the first visible moment has order five

For this schedule the six positional weights in $W(S)=\sum_{j\in S}a_j$ are $(1040,768,194,44,1,0)$. On any signed matching product oriented as $\prod(h_i-h_j)$,
\[
   \sum_S z_S(1+X)^{W(S)}
       =\prod_{(i,j)}\big((1+X)^{a_i}-(1+X)^{a_j}\big).
\]
The coefficient of $X^k$ is the signed binomial moment $\sum z_S\binom{W(S)}k$. Over the integers the first nonzero degree is the number of pairs when the two weights on each pair differ. Over a field of prime order $\ell$ it is
\[
                        \sum_{(i,j)}\ell^{v_\ell(a_i-a_j)} .
\]
Indeed each difference starts in that degree for its pair by the Frobenius identity after removing the smaller power. Equal weights on a pair annihilate the entire polynomial.

Here the integer third coefficient is $996\cdot574\cdot1=571704$. Modulo three the three orders are $3,1,1$. The first visible coefficient is **order five**, with value two. The reading $\binom W5\bmod3$ depends only on $W\bmod9$ since $(1+X)^9=1+X^9$ in characteristic three. Every ordinary power of $W$ modulo three misses the change because it reduces to a polynomial of degree at most two on the three residues. The congruence concerns the integer frequency tables $2\pm z$ at $t=1/2$. This gives a direct distinction between detecting the population change, identifying a message, and paying for a decision. A mod-nine summary can distinguish these weighted populations even though the optimal prefix price under that summary is flat.

## Assessment of the two supplied pages

The two images of PINGYOU LTD's *The Prime Encoding of Decimal Arithmetic in Three Dimensions* were available. Their [identities](liv_pilot/README.md) and the missing full proof are relevant to attribution. For $x=b^k$, consider $F(t)=At^2+Bt+C$. The integer rows at $0,1,-1$ have determinant $-2$, a unit two-minor and Smith factors $1,1,2$. Their only image constraint is parity agreement of the last two readings. Replacing the third by $F^{[1]}(1)=2A+B$ gives determinant $-1$ and an integral inverse.

For residues of $F(x)$ modulo $x,x-1,x+1$, the interval $[x,x^3)$ is one complete period for even $x$ and two for odd $x$. In the latter case the outer readings must agree in parity and one selector bit distinguishes the two lifts. Including leading-zero blocks for even $x$ duplicates exactly $x$ triples. Every odd multiplier of the width preserves the three componentwise projections. Appending a suffix of length $L$ acts by multiplication by $b^L$ and addition of its value in each ring. Internal deletion needs a separate update proof.

The displayed survivor fraction $s=186624000/999999000$ gives $-\log_2 s\simeq2.421792$ bits of log density lift if the indicated target population all survives. With target probability $p$, binary mutual information is $h_2(p)-s h_2(p/s)$ and is at most one bit. The two displayed exponent updates and the fixed $5/4$ reproduce the stated finite iterate $5/2\mapsto45/2$ in three steps. Leave the claimed limiting constant, comparison across all smaller bases and global uniqueness of the iterated correspondence at source status. None is needed for the code bounds.

## What to add to LIV

1. **Change the legal geometry.** Revisit the [XXII](campaign22_digits.md), [XXV](campaign25_digits.md) and [XXVI](campaign26_digits.md) editable panels. Keep insertion, internal deletion, source identity, reversals, leading zeroes and partial phase. Compare residue updates with a suffix state, a reread and the minimal continuation quotient. Give the shortest failed update. Test whether deleting a coordinate also changes which Hasse order is visible.
2. **Measure and optimize together.** Include widths 1, 2, 3, 4, 5 and 9, paired readings and the unrestricted controls. Vary priors on physical names separately from the three deletion laws. A sender-only expected bill is invariant to changes of deletion probabilities at fixed full support and message prior. Loss of support and feedback give separate tests. For nonuniform priors retain permutations or prove which symmetries remain. Optimize expected and worst prefix cost together, including codes with more colours.
3. **Return the operational price.** Compare a streaming sum, a direct Boolean circuit and adaptive source reads with the existing public selector. Retain the raw-read fault, loss of a public bit and corruption of a protected bit as different experiments. Charge setup, accumulation, table, phase, addresses, responses, stop, decoder, training and lifetime. Keep bits, arithmetic operations and clocks separate until a conversion tariff is fixed.
4. **Try to disprove the transfer.** Use the moment formula to predict visibility on a new labelled matching. Test whether any cheap visible measurement attains the decision optimum. In reverse, take a change of optimal code and identify the first incidence, Walsh and binomial orders that detected it. A frequency statistic distinguishing the priors while leaving a strictly suboptimal code is already a useful negative control.
