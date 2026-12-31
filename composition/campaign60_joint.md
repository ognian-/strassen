# LX · An optimal 72-reading installation

[Forecast](sixty/joint.md) · [Scope](context/irreducibility_scope.md#1-jones-as-a-test-of-what-the-equations-retain) · [Instruments](context/irreducibility.md) · [Exact check](sixty/joint.py) · [Certificates](../artifacts/campaign60/joint.json)

**The minimum is 72.** One Jones role per support and two complementary dimension readings suffice for a fixed integral reconstruction after any one announced erasure. In the example, recovering the lost reading uses 71 signed terms with no division. Reconstructing the population is a separate problem. A change of roles that leaves the form of the repair intact can change the best possible integral decoder by hundreds of times.

## The contract

There are 70 unknown counts $x_S$ at the four-subsets of eight labelled sites. The total is unknown. A legal Jones reading on four distinct labels in roles $a,b,c,d$ acts by the row

$$
R_{abcd}(S)=[ab\subset S]+[acd\subset S]-[S=abcd].
$$

Here juxtaposition in brackets means the set of displayed labels. The last two roles are interchangeable. The two generators count the failure of the [real four-switch Jones chart](context/irreducibility.md#1-one-actual-jones-chart-with-four-independent-switches), subtracting their overlap. A second legal instrument takes the dimension of the [octonion commutant](context/irreducibility.md) with the four inactivity flags on $J$ supplied by membership in $S$,

$$
O_J(S)=1+\binom{|S\cap J|}2+[S=J].
$$

These are linear readings of *counts*. Settings and labels are bought before data collection. One erased position, including either supplement, is announced to the decoder. Require an integer matrix that works for all counts, equivalently a left inverse on the full integer lattice since individual states are realizable. A reading here costs one installed scalar slot of its own type. Report type counts, decoder size and intervention date independently.

**Lower bound.** Seventy-one rows would have to remain independent mod two after every deletion. The sole binary dependence would have to use all 71. Each row has odd sum, 19 or 161, making that impossible. Also at least two of each type are necessary, by the missing constant direction modulo 19 or 7 if all the survivors have just one type. With additive nonnegative type prices and the octonion reading at least as expensive as the Jones reading, the construction therefore minimizes the total price as well.

## A signed trade

Take the 70 signed Jones roles below in lexicographic support order. The sign is used in the repair, never in the installation. Add $p=O_{0123}$ and $q=O_{4567}$.

```text
-3201 -4012 -1205 -6201 +1027 -4013 -3105 +0136 -3701 +1504
-0614 -4701 -6105 +1705 -7016 +2304 -5203 +0623 +0327 -2045
+0426 +0247 -5602 -5702 +0627 +0435 -0634 -3407 +0356 +0735
-3706 +4605 -4507 -4607 -6507 +1234 +1325 +1623 -7213 +2514
-6214 -7412 +6215 +5712 -7126 -5413 +1346 +3147 -6315 -5713
+1736 -6415 -7145 +7416 -5167 +4523 -4236 +7324 +6523 +2735
-6723 +2645 -7524 +2467 +5726 -4635 +3745 +4367 +3657 +6457
```

Write $B$ for the unsigned Jones rows and $s$ for their signs. The two finite certificate identities are

$$
s^\top B=p-q,\qquad
\det B=-39729390089,\quad
\gcd\big(\det B,\{(p\operatorname{adj} B)_i\}_{i=1}^{70}\big)=1.
$$

The first is 70 elementary counts. For a state meeting 0123 in $k$ sites the desired signed count is $3(k-2)+[k=4]-[k=0]$. The second checks all top minors of $B$ with $p$ appended, because replacing a row gives precisely the corresponding adjugate entry. Their gcd is the lattice index. Thus the 71 generate the unit lattice. The first equation expresses **each** reading using the other 71 with coefficients of magnitude one. Deleting any one preserves the same lattice. This proof accepts any verified trade of that form. The search used to find the trade contributes no assumption.

### How to construct candidates

On the bridge from incidence to arithmetic there is a useful intermediate quantity. Let $A$ take labelled triples to sums on containing four-sets, and $E$ pairs to sums on containing triples. A pair contributes twice to $AE$. Prescribe one sign $s_S$ per support, one triple $T_S=acd$ and one pair $P_S=ab$. Write $u_T,v_P$ for the signed loads on these labels. With one role per support the signed equation becomes

$$
     2(p-q+s^\top)^\top=A(2u+Ev).
$$

All vectors in this display are columns after the indicated transpose. First choose opposite signs on complementary supports. Solve the triple equation over the rationals, choose a pair load with the required parity and compute the remaining triple load. A legal assignment can then be attempted by **two ordinary matchings**.


Here the positive counts are $(14,14,20,20,18,18,18,18)$. As a check on why this matters, the unique rational lift of $e_S-e_{S^c}$ to triples has value $(-3,1,-1,3)/12$ by intersection size $0,1,2,3$ with $S$. This follows by adding over the four triples of each address. Uniqueness follows because $A$ is the upward operator on level three of the Boolean lattice, with $A^\top A=2I+EE^\top$. Each numerator is the intersection size modulo three. Add 0123 once to the positive list for the complementary dimension difference, whose remaining linear part $3(k-2)$ has lift $|T\cap0123|-3/2$. Integrality of twice the lift requires that all triple sums of these eight augmented counts vanish modulo three. Consequently all counts are equal modulo three, and their sum 144 forces zero. Conversely the 36 odd numerators sum to an even integer and this congruence suffices for the doubled lift to be integral. This is a useful exact pruning rule before either matching.

* On the left place the positive supports, on the right the negative supports. Put $|u_T|$ dummy vertices for label $T$ on the side opposite the sign of its load. Match opposite real supports whenever they share an allowed triple. A dummy matches only a real support allowing its label. Each real pair cancels on its shared label. The dummies impose exactly the prescribed excess. Conversely any assignment produces a matching by pairing the cancelling occurrences.
* Fixing the chosen triple fixes $b=S\setminus T$. Apply the same construction to $v$ with the three permitted pairs $ab$, $a\in T$. The remaining two roles follow automatically. A failure at this stage can depend on the *first matching*, even for identical signed loads. One can adjust the second matching along directed cycles of pair changes that have zero signed net load.

The converse implication holds at each fixed stage. These steps yield candidates. Saturation is still an independent test and the installed signs do not require solving either matching at readout.


### What symmetry can survive?

Within the specific class of installations with exactly one role on each support and two distinct dimension readings, any site symmetry group is trivial or generated by a single transposition. Indeed any involution moving two or more pairs fixes the support consisting of two of those pairs, but a role there requires two individually fixed labels. Any element of order three fixes a support made of one 3-cycle and a fixed point, again impossible. At order five or seven no four-set can be fixed and the two supplementary addresses cannot be permuted. By Cauchy's theorem only a 2-group remains. A permutation of order four or eight powers to a forbidden multiple transposition. Two different transpositions would also have forbidden product. In particular full site symmetry at the level of roles cannot explain this recovery.

## The earlier basis and the effect of timing

In this section $B$ denotes the determinant-19 pilot installation in [the checker](context/irreducibility_check.py). Its row lattice is exactly the index-19 lattice of rows with sum divisible by 19, by containment and determinant. For a first dimension reading $p$ set $y=19pB^{-1}$. Its entries sum to 161. Consequently $(-y,19)$ is a primitive relation, and appending $p$ gives the full lattice. For another dimension $q$ set $d_q=(q-p)B^{-1}$ and for a new Jones role $r$ set $f_r=rB^{-1}$. These vectors are integral by the row-sum criterion.

After erasing old row $j$, the quotient by the surviving rows is cyclic of order

$$
 \gcd\big(y_j,\{d_{q,j}\},\{f_{r,j}\}\big).
$$

Zero denotes an infinite quotient. Indeed the missing row generates, and the displayed numbers give all relations on its class by eliminating the extra rows against the first relation. Bézout coefficients also give an actual repair. If a supplement fails, the original 70 and one remaining dimension suffice. The independent check pivots the **reversed** installation, reconstructs the complete table of maximal minors using its two-dimensional relation space and compares each deletion against this formula. It includes a direct determinant check at the worst deletion. The checks cover the best pair and a largest defect on each of two prior installations.


| Experiment | Minimum unresolved on pilot | Earlier variant with 4305 and 4315 |
|---|---:|---:|
| Repeat a single dimension | 68 | 68 |
| Two distinct dimensions, 2,415 choices | 8 | 16 |
| Three distinct dimensions, 54,740 choices | 1 | 2 |
| Four distinct dimensions, explicit witness | 0 | 0 |
| Public total alone | 70 | 70 |
| Public total and one dimension | 19 | 13 |
| Public total and two dimensions | 4 | 2 |

The total is a free unerasable reading of all ones in the last three rows. Use it as anchor instead of $p$, and replace $q-p$ by $q-8\mathbf1$, since $161-8\cdot70$ is divisible by 19. If all dimension readings are lost, the total still supplies the constant direction. The table counts only erasures of original addresses. A public total changes the problem, so the 72 lower bound need not apply to the number of paid instruments.

* The unique best pair on the pilot is 0145 and 1257. The eight lost addresses and their exact quotient orders are 0216 (2), 0217 (20), 0157 (5), 4203 (6), 4507 (3), 6047 (2), 5412 (2), 7623 (7). However **1,919** of the pairs suffice over the rationals. A fourth reading 0125 works with 0123, 0145, 1257. On the earlier variant use 0123, 0134, 2367, 0124.
* A single change retaining determinant magnitude 19 admits 854 nontrivial exchanges, 18 on the same support. To replace $j$ by $r$ require $|f_{r,j}|=1$. Divide column $j$ of $Y$ (all the $y$ rows) by that pivot and subtract the new column times $f_{r,i}$ from the other columns. Among all exchange-pair choices seven unresolved positions is best. A simultaneous even entry already certifies a defect, pruning the exact gcd calculations. The optimum changes 4203 to 4312 with the same two dimensions.

* A different exchange, 5012 to 0134, works with three dimensions 0123, 1345, 2467. Keeping all 70 unchanged and installing one extra Jones address and two dimensions gives exactly 17 successful choices, including 2607 with 0123 and 0467. Therefore the smallest robust extension of that particular pilot by *either* kind of instrument has size 73. Two additions would both have to be dimensions.
* Change the date. If an original erasure is declared before the two additional settings, all 70 are repairable. Only four addresses admit a one-setting integral repair by a dimension reading. One dimension can even be irrevocably selected **before** the erasure, with the other selected afterwards, in 69 of 70 choices. If the first dimension itself fails, select any other one. Allowing one late purchase therefore beats every fixed pair.

This remains distinct from the [fixed installation of 70 dimension readings](context/irreducibility_proofs.md#3-what-the-70-fixed-dimension-readings-cost), requiring 20 degree-two supplements to decode and 21 to tolerate a loss. Its primary obstruction is a 20-dimensional deficiency at seven. The Jones instruments used here must be purchased as different settings.

## When the instrument itself is hidden

**The original installation.** At a designated address $j$ the installer may have substituted the dimension reading on that support. Write $b_j$ for the Jones row, $p_j$ for the alternative. On every state $p_j-b_j\ge1$. Suppose the readings for a population $x$ with the substitution coincide with the original readings for $x'$. Write $v=19B^{-1}e_j$ and $\lambda=(p_j-b_j)x/19$. Then $x'=x+\lambda v$. With $x$ nonnegative and nonzero, $\lambda>0$. Nonnegativity of $x'$ requires $x\ge\lambda(-v)_+$. But the least $(p_j-b_j)(-v)_+$ over the 70 choices is **38**, contradicting $19\lambda=(p_j-b_j)x$. Thus the type is detectable on every nonempty population without knowing its size.


This conclusion needs the positivity law. Over the signed lattice, take $x=19e_S$ to realize an ambiguity. On declaring the total, the difference of the totals is $\lambda\sum v_i$, which vanishes for 5012 and no other address on this pilot. Detection of type still differs from invertibility. The 5012 substitution is singular and even the total has zero value on its kernel. A sufficiently large positive baseline realizes a population collision within that type.

**The balanced design.** Now take the signed trade again. Hide the order of the two dimensions. Write $D=\det B$ and $y=p\operatorname{adj}B$. With Jones position $j$ missing, the sum of the two dimensions in place of that position has determinant $2y_j-s_jD$. The absolute values for the first design range from 373,715,377 to 392,294,971,755. Thus even with a loss the unordered readings recover the population rationally, hence uniquely on the integral population. If a dimension is missing use $B$ directly. A common integer-linear decoder would need equal coefficients on the two dimensions, by subtracting its two required identities. It would have to invert the displayed square matrix over the integers, which is impossible. After the order is disclosed the signed repair works. In this example the order is one sufficient and necessary bit for a two-way choice of **preassigned linear decoders**, although the population itself is already determined.

## How large must the decoder be?

For $B,p$ take the primitive relation $v=(p\operatorname{adj}B,-D)$, choose $h$ with $vh=1$, and start with $L=(B^{-1},0)$. The section $L(I-hv)$ is integral. Indeed the 71 readings identify the integer population with the full kernel lattice of $v$ by saturation, and the projector maps to that lattice. Append a zero column for $q$ and likewise a zero on the relation. At deletion $j$ subtract the signed trade times the coefficient at $j$, with the appropriate sign, from every decoder row and from $v$. The corrected relation is primitive by direct gcd. It spans all remaining relations. The checker verifies each matrix product, with the missing column zero.


Afterwards each decoder row can only change by an integer multiple of the remaining primitive relation $w$. For either the maximum norm or the absolute sum of a starting row $r$, no improvement is possible at $|k|\|w\|>2\|r\|$ by the reverse triangle inequality. The search exhausts that interval separately for each norm. Maximize over output rows, then over deletions. The row sum is the exact worst amplification of bounded additive reading noise in the maximum norm for a linear decoder. The two columns below need not be attained by the same decoder.

| Signed installation | Jones determinant | Least possible worst peak | Least possible worst row sum |
|---|---:|---:|---:|
| Displayed above | −39,729,390,089 | 164,333,054,412 | 6,973,837,092,009 |
| [Second trade](sixty/joint.py) (ADVANCED) | 3,215,636 | 35,104,068 | 1,428,111,655 |

The second uses a different signed assignment followed by cycles on pair loads. Both differ from the original pilot in 65 of 70 roles. The candidate search used approximate volume changes to choose exchanges. Only the exact certificates determine the prices. They improve the height over 4,600-fold but miss the prospective target of 76,321, which the unprotected one-substitution pilot attains. No optimum across role choices is asserted. For comparison the two rational inverses $B^{-1}$ preceded by signed repair have respective worst peaks $529752798379/39729390089$ and $2624058676/3215636$. Lowering the integral height can worsen the rational bound.

The [primitive middle layer](campaign60_middle.md) gives a reverse experiment. On that layer the gain is a single signed scalar per address. Hiding a gain plus losing one more address costs nineteen coordinates from scratch, yet keeping the previous pentagon forces twenty-one. The full population here has a different ambient rank and very different relations even on exactly the same supports.

Reproduce with `python -B -m composition.sixty.joint --out /tmp/joint.json` and `python -B -m composition.sixty.middle --out /tmp/middle.json` from the repository root. The [tests](../test_composition60_joint.py) reconstruct the two signed response tables and check the middle-layer inverses. These are exact finite checks and mathematical arguments, without proof-assistant certification.
