# LX · Six marked roots change the price of a Julia observation

[Prediction sequence](sixty/periods.md) · [Triality cycles](campaign60_frames.md) · [Moving readouts](sixty/moving.py) · [Integer calculation](sixty/receiver.py) · [Observation tables](../artifacts/campaign60/moving.json) · [All panels](../artifacts/campaign60/receiver.json)

Change the reference on the same pair of marked octonion triples. **Learning the change can be cheaper than learning either answer.** On the 243 torsion states, either disconnected count needs six four-site tables and an integer-linear formula needs a denominator of nine. Their difference needs four tables with a denominator of three. An observer which can move the zero of every mark independently gives a second separation. Even all 243 settings of the difference together miss 96 directions visible in either experiment.

These are deliberately coupled experiments. The input is a population of integral cycles on the 97-cycle graph. We ask about counts in this population. The path, the assignment of marks and the multiplication convention are specified externally.

## What moves

Write $h\in H=\{h\in\mathbb F_3^6:\sum h_i=0\}$ for the six signed fixed-root readings on the cyclic torsion. All 243 words occur. Use sites $0,\ldots,4$ in that order, passing bit $[h_i\ne0]$ to the [five-vector frame of LVI](lvi_pilot/triples.py). Try a second installation with the same physical rotation in the 1,3 plane as in [LVI](campaign56_octonions.md#a-rigid-rotation-removes-the-factor-two), with cosine $20/29$ and sine $21/29$. Keep the multiplication table in place. The Gram matrix of **all five** vectors is constant. For triples on sites 012 and 234 the three-form $\varphi$, associator and scalar $\alpha$ satisfy
$$
 \alpha=\tfrac14\|[a,b,c]\|^2=24-\varphi(a,b,c)^2 .
$$
A sign reversal of the form cannot be inferred from this scalar. Transport by the octonion automorphisms in the experiment preserves the signed form and carries the entire associator.

Use the actual displacements $v_j$ around each of the LV paths `AAABBABB` and `AABAABBB`. The two fixed upward cuts per four-unit cell give four visits of each type in either order record. Every complex cyclic autocorrelation agrees, including the imaginary part. The orders of the visits differ. Transporting the frame gives respectively the identity and the sign changes of coordinates $2,3,4,5$. In the genuine octonionic quadratic experiment of [LVI](campaign56_transport.md), the squared norms of the marked left continuation are $89/8$ and $57/8$. Reassociation gives $89/8$ twice. A change of local gauge with the marks changed accordingly preserves the experiment. Transporting the reference of the seam measurement along with the orbit erases the difference.

For the complex decision, move the marks together and use the period of 66 steps given by two laps and alternating triple readings,
$$
 z\longmapsto z^2+\alpha_{j\bmod2}/80-v_j/32768.
$$
Both holonomies square to the identity. The displacement bound is $1/1024$ including the return. For the unrotated experiment, the values in the two phases are in $\{8,24\},\{15,23\}$ respectively. Only the high pair escapes. With a low phase use the alternating trapping discs of radii $11/25,1/2$. For both high phases compare with the real orbit and the rational upper bound on the error. Both starts escape within fourteen steps. For the tilted table the same error argument or phase-specific discs certify all 32 patterns. We regenerate both sets of certificates, using [the complex critical-point argument](campaign56_octonions.md) for the return polynomial. This gives disconnected indicators $D,E$ on $H$. The **same** decisions apply to the two different holonomies, so the critical-orbit answer cannot recover that missing motion. The octonionic continuation above is a separate dynamical test.

### A disclosed difference and a missing origin

All pairwise differences of the six fluxes leave the common translation $h\mapsto h+\mathbf1$ unresolved. The orbit of $001020$ has unrotated answers $1,1,0$. Of the 81 orbits, only five have constant unrotated verdict, all one. In each of the other 76 a single yes/no query for the exceptional shift suffices after seeing the differences. With a fixed query independent of the differences one binary label on the shift fails. Every exceptional position occurs. A single absolute coordinate restores the missing trit. The tilted experiment has eleven constant orbits. Both experiments are insensitive to simultaneous negation, so the lost sign cannot be recovered. An instrument that reflects a **mixture** need not identify the same information as the reflection quotient on individual words.


### Five free marks and a dependent sixth

Before exposing the sixth mark, restrict the first five trits to $0,1$, keeping the true balancing trit at site 5 out of view. There are sixteen even and sixteen odd histories. Forgetting any one free mark identifies their marginals, by flipping the missing bit. The even-minus-odd differences of counts are $2$ for $D$ and $-1$ for $E$. Thus each reading and their difference genuinely needs arity five among these five free marks. This is a parity contrast on two levels of each factor. The calculation below admits all three levels and the dependent sixth address. Its arity four uses that extra physical address. The [test](../test_composition60_periods.py) checks every proper four-coordinate marginal and both contrasts.

## Prices over the rationals

A reading means **the entire four-coordinate marginal** with labels. Losses delete complete readings and are announced before decoding. We permit each distinct table once. The figures in parentheses count optimal installations.

| Population query | No loss | One loss | Two losses | Active Fourier modes |
|---|---:|---:|---:|---:|
| Entire law, $D$ count, or $E$ count | 6 (15) | 10 (6) | 15 (1) | 243 |
| Count difference $D-E$ | 4 (3) | 9 (6) | 14 (4) | 147 |

Index a table by its omitted edge $ij$. Characters are six colours from $\{0,1,2\}$ modulo adding a common colour. An edge sees precisely the words with $w_i=w_j$, since this is the condition for a representative zero on both. Thus the marginals suffice precisely when every **active** word is monochromatic on at least one purchased edge. With $e$ losses demand $e+1$ such edges. This criterion applies even to nonlinear postprocessing on all nonnegative integer populations. A missed character gives different counts on some two of its three level sets with identical bought marginals. Conversely one may reconstruct by summing Fourier contributions.

The two totals are 131 and 101. A zero coefficient would require three equal masses, impossible modulo three. In fact for **any** integer statistic of total prime to three on this group, any family of subgroup marginals sufficient for its sum also recovers the whole law. The least arities of the characters occur with counts $(1,12,60,140,30)$ from zero through four. For the word $011220$ all three level sets of 81 records agree on every three-coordinate marginal, yet $D$ gives $45,43,43$ and $E$ gives $33,34,34$. Keeping the sixth dependent coordinate genuinely changes the arity compared with five free marks.

* For full support, the omission graph must resist three-colouring. Delete vertices of degree below three. A surviving graph has at least four vertices and six edges, with equality only on $K_4$. This proves the no-loss price.
* Each of fifteen perfect matchings can be the three monochromatic edges. Each edge occurs in three matchings. Thus $5(e+1)$ edges are necessary. $K_5$ and $K_6$ attain the bounds at one and two losses. At ten edges the five excluded edges meet every perfect matching exactly once. They pairwise intersect and must form a star.
* On the contrast the arity counts drop to $(1,12,46,76,12)$. For every subset of the fifteen tables the checker accumulates the frequencies seen at least once, twice and three times. The three cheapest panels consist of $12,13,23$ together with one of $01,05,15$, with numbering from zero. The $05$ choice gives two disconnected components. Connectivity of a sensor graph alone is a poor criterion here.

### Reverse test with every origin

If arbitrary independent trits on the first five sites may be added **before** marking, the 243 responses are translated copies of the statistic. Their rational rank is precisely its Fourier support size. Either rotated or original responses recover every population. The changes alone lose 96 directions. Fix $h_1+h_3$ to $0,1,2$ respectively. The three populations give $43,44,44$ for $D$, and $33,34,34$ for $E$. They have **identical changes at every origin**. The checker compares all 243 shifts on these same populations.

Over $\mathbb F_3$ the translated rows have ranks $243,243,126$ in order. The first two results also follow from the truncated polynomial presentation of the group algebra, with variables $x_i-1$ of cube zero. The constant in this presentation is the total, so both individual channels are units. These shifted experiments require a choice of origin separately at each marked site. A single common shift permits only three settings.


## Integer recovery on any complete omission graph

The price here is the smallest positive multiplier making the requested count an integer linear combination of cells. Equivalently it is the denominator of a simultaneous linear formula. An exact evaluation on genuine populations can always divide the resulting integer. Including the total for free makes no change since any table sums to it.

Consider $m\ge4$ sites whose sum is fixed. Identify a fibre by translation with the sum-zero group. In its group ring $R$ the translates of $1+x+x^2$, with $x$ the step $e_i-e_j$, are exactly the cells of the marginal omitting $ij$. They generate an ideal $I$. For the complete graph,
$$
 R/I \ \cong_{\mathrm{add}}\ \mathbb Z/9\ \oplus\ (\mathbb Z/3)^{m-1}.
$$

Indeed $m>3$ forces a repeated colour. Rationally all modes are seen and multiplication by $|H_m|=3^{m-1}$ suffices integrally. To see the bound, assign each frequency to a covering edge, assigning negatives together. Fourier inversion multiplied by $|H_m|$ gives integer coefficients because conjugate cube roots sum to an integer. For each assigned edge they are constant along the missing direction. This reasoning also bounds the denominator of any rationally visible integer row for a partial panel.

Thus two is invertible in this full quotient. Take $x_i$ along the differences from the last site and $y_i=2x_i+1$. The last-site lines give $y_i^2=-3$. The other lines have $1+x_i x_j^{-1}+x_i^{-1}x_j=0$, so $y_i y_j=3$ for $i\ne j$. Multiplication by $y_i$ gives $3y_i=-3y_j$. With at least three indices this gives $3y_i=0$ and hence $9=0$. Conversely the displayed additive group supports exactly this ring with unit and the indicated products. Every triple of generators multiplies to zero, proving associativity. The elements $(-1+y_i)/2$ obey every required relation and generate. This proves sharpness.

For six sites a cheapest full panel $K_4$ leaves nine separate fibres of 27. Each has Smith factors $1^{[23]},3^{[3]},9$. At all fifteen tables the quotient has just five factors three and one nine. The point mass and both single counts still have order nine. For the counts, reduction of the constant coordinate modulo three gives the total. The [calculation](sixty/moving.py) in the full quotient gives constant coordinates $2,8$ modulo nine and no linear components. It checks all 1,215 line sums. The same denominator holds at every optimal robust installation after any allowed erasures, since a $K_4$ survives and adding all remaining edges cannot improve the lower bound.

For $D-E$ the full obstruction has order three. The panel $01,12,13,23$ already attains this. On each of the nine fibres its 36 rows have integral Smith data $1^{[21]},3^{[2]},0^{[4]}$. Fourier visibility excludes the free part of the obstruction. The panel thus recovers the contrast with a smaller denominator even as it omits 36 rational directions of the population.

## A failure that affects only precision

The [complete enumeration](sixty/receiver.py) divides the 32,768 panels into 22,973 insufficient for the contrast, 9,467 sufficient with denominator three and 328 requiring nine. Of the 96 inclusion-minimal sufficient panels, thirteen require nine, each having six readings. This effect survives the requirement to tolerate one loss. Of the six cheapest robust panels, five keep the denominator three throughout. Compare these two installations.

| Omitted pairs bought | Worst denominator after one deletion |
|---|---:|
| $01,02,03,05,12,13,15,23,25$ | 3 |
| $01,04,05,12,13,14,15,23,45$ | 9 |

The second contains all three cheapest no-loss panels. Rational redundancy at the initial date does not settle the receiver's later precision. All four cheapest two-loss panels keep denominator three.

### How to check every integer price

First generate the minimal sufficient panels by exact colour tests. For each take an omission spanning forest, extended to a tree by unpurchased edges. Tree transfers give coordinates on $H$. For each purchased forest edge quotient by $1+x+x^2$, replacing the three basis words by $(1,0),(0,1),(-1,-1)$. Unpurchased tree directions stay free. In the tensor product of these quotients the remaining generators are the chord line sums multiplied by each remaining basis word. Push the requested row into the same basis.

Use unit pivots modulo $3^5$. After no unit remains, divide the remaining matrix and modulus by three. Divide the remaining target too if possible. Otherwise one factor of three is compulsory on the target, so count it and keep the target when dividing. Repeat to modulus one. This solves membership modulo 243. For a rationally visible target, any residual after such a solution is 243 times a rationally visible integral row. The Fourier bound above puts this residual in the integral lattice, proving exactness.

A superset of a panel attaining three has the same price by the full lower bound. Apart from the 96 minimal panels this leaves 464 exact computations. Finally take the worst price among all children with one fewer table, repeating for the second loss. The archived masks number the 15 omitted pairs lexicographically with $01$ the least significant bit.

Rerun `python -B -m composition.sixty.moving --out /tmp/moving.json` and `python -B -m composition.sixty.receiver --out /tmp/receiver.json`. These results concern the stated translated law and complete labelled tables. An unresolved return test is to force the origin changes to come from **physical path operations**, charge their travel and determine the first lost Fourier modes. The separate holonomy result already shows that the complex verdict alone cannot certify which such path was taken.
