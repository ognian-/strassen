# Mandatory divisors of two missing amplitudes

[Forecast](campaign65_product_forecast.md) · [Literal lifts](campaign61_scroll_support.md) · [Earlier bounds](campaign64_scroll_modes.md) · [Four-mode matrix](sixtyfive/scroll_modes.py) · [Repeated phases](sixtyfive/scroll_phases.py) · [Four-mode receipt](../artifacts/campaign65/scroll_modes.json) · [Phase receipt](../artifacts/campaign65/scroll_phases.json)

Take any 31 of the 33 **literal** full lifts for a single family and transpose. With arbitrary complex coefficients the degree is at least **378**, and exactly **396** if both omissions lie in a single projected triple. The previous bounds were 377 and 391. First we test the remaining blocks at those degrees before any monomial continuations. The resulting divisibility rule then closes the second interval at degree 395. The cost through all 33 lifts is 396.

## Use all modes to find a divisor, then read four

Retain the [two-amplitude Fourier reduction](campaign64_scroll_modes.md#two-amplitudes-in-an-arbitrary-block). Let $a=(19,7,13,10,28,22)$ and normalize a block in degree $n$ by its four free entries $b$, so
\[
 b_*=(0,b,(n-|b|)\bmod 33),\qquad
 x_t=(b_*+ta)\bmod33,\qquad m_t=(n-|x_t|)/33 .
\]
Here $x_t$ denotes the exponent vector, residues are least nonnegative, and $t=0,\ldots,32$. Use $Y=(y_0,\ldots,y_4,w)$ on the original smooth graph scroll $S$. The variables $W_i=y_i^2 y_{i+1}$ for $i$ cyclic modulo five are the first five coordinate powers upstairs, $W_5=w^3=-\sum_{i<5}W_i$, and $E_m$ is the space of degree-$m$ polynomials in the first five $W_i$ restricted to $S$. Set
\[
 p_{t,i}=\lfloor(2x_{t,i}+x_{t,i-1})/33\rfloor\quad(i<5),
 \qquad p_{t,5}=\lfloor x_{t,5}/11\rfloor .
\]
The fractional parts are constant over the block because $2a_i+a_{i-1}$ are multiples of 33 and $a_5$ is a multiple of eleven. Thus $D=3m_t+|p_t|$ is constant. In particular with $B$ the Laurent exponent matrix of $Y$ in the upstairs coordinates, $(p_t-p_s)B=x_t-x_s$, since $B$ is 33 times the inverse exponent matrix of the $W_i$. No choices of roots occur in these differences.

Write $\xi$ for the 33rd root of unity and $d\in[1,16]$ for the difference between the two missing positions up to sign. Strip off the common torus factor and the first missing phase. The required pair $U,V$ now satisfies
\[
                  F_t=U+\xi^{td}V\in Y^{p_t}E_{m_t} .                \tag{1}
\]
Indeed the common monomial used in dividing is the upstairs monomial of exponent $x_0-p_0 B$, including possible negative powers. Each distinct phase gives a degree-$D$ section on $S$. Two distinct phases recover $U,V$ as sections on $S$ since the original lift dominates $S$. At least one is nonzero for a nonzero equation of degree below 396, by the all-translate lower bound.

For each coordinate $j$, take the maximum of $p_{t,j}$ within each phase, then the **second largest** of these maxima. Call it $L_j$. At two distinct phases $F_t$ is divisible by $Y_j^{L_j}$. Solving the two linear equations gives divisibility of **both** $U$ and $V$ by the same power. The coordinate divisors have no pairwise common components. For the ten pairs of $y$ coordinates the program verifies proper length-three cuts by the [degree-two and degree-three reductions](sixtyone/traces.py) at 331, so properness lifts. For $w=0$ the three components are avoided by the [nonzero ruling coefficients](campaign64_scroll_modes.md#a-pole-in-the-order-three-comparison). Smoothness therefore gives
\[
                    U,V\in Y^L H_{D-|L|},\qquad H_k=H^0(S,\mathcal O(k)).
\]
For a single phase one may increase $L$ further to its coordinatewise maximum with that phase's own maxima. If only one direction survives because a phase has been killed, take **all** maxima over the remaining nonzero phases.

The transfer from [mixed omissions](campaign65_horizons_bank.md#an-individual-missing-coordinate-is-fatal) is to impose this individual coefficient information before deciding whether readings can be combined. If $p_t\le L$ the residual condition on $F'_t=F_t/Y^L$ is
\[
                    Y^{L-p_t} F'_t\in E_{m_t}.                     \tag{2}
\]
Modes outside the chosen tests can impose mandatory factors without appearing in a single matrix row.

## The last block at 377

The [backward test](campaign64_scroll_modes.md#a-converse-from-lawful-continuations-in-degree) leaves $b=(24,12,18,15)$, and $d=11$ is already excluded. For all other $d$, $D=32$ and $L=(2,2,2,2,2,2)$. The two unknowns in (2) are in $H_{20}$, dimension 651 each. Use the four modes $1,4,5,8$, all $m_t=8$, with multiplier exponents respectively
\[
 (1,0,0,0,1,2),\quad (1,1,0,0,0,2),\quad
 (0,0,1,2,1,0),\quad (1,1,1,0,1,0).
\]
On each of the first two modes alone (2) admits dimension at least $651-(925-495)=221$ in characteristic zero since $H_{24}$ has dimension 925 and $E_8$ has dimension 495. Independently assigned residuals would pass both. In fact each of the four individual tests admits this many residuals.

At the specialization described below the first two kernels have dimensions 285 each. Let $c_t=\xi^{td}$ and write $a,b,c=1,4,5$ here for the three mode indices. The three phases are distinct for all fifteen differences. Rescale $F'_a,F'_b$ to
\[
         R=\frac{c_b-c_c}{c_b-c_a}F'_a,\qquad
         S'=\frac{c_c-c_a}{c_b-c_a}F'_b .
\]
Then $F'_c=R+S'$, leaving 271 parameters at the third test. Finally
\[
            F'_8=\frac{c_b-c_8}{c_b-c_c}R+
                     \frac{c_8-c_a}{c_c-c_a}S' .
\]
The residual kernel has dimension **zero** for every difference. The experiment therefore reverses the mixed-omission transfer. Each of four readings permits many assignments. Requiring the actual shared multiplicities and phases forbids every nonzero assignment.

## Three phase classes at 391

When $d=11$, use the classes $t\bmod3$. Two zero classes imply both amplitudes zero. We first impose (2) in class two with its own compulsory factors. Once this gives zero, the other two classes are nonzero scalar multiples of one section unless both vanish. Use the coordinate maxima across these classes. The fifteen [remaining labels](campaign64_scroll_modes.md#reverse-the-last-comparison-to-raise-387-to-391) consist of three orbits under the five rotations with renormalization. The [independent test](../test_composition65_scroll.py) keeps all 126 monomial extensions of each label at 395 and checks that every extension avoids all prior exclusions. The count 15 then proves completeness.

| Representative | $D$ | Class two modes | Successive nullities | Remaining modes | Successive nullities |
|---|---:|---|---|---|---|
|$(0,29,27,27)$|33|17,20,23|371,56,0|0,3,6,7|498,212,23,0|
|$(12,24,15,32)$|32|5,8,17|371,56,0|31,0,1|381,98,0|
|$(24,20,18,21)$|32|5,8,11|386,59,0|31,0,1|381,101,0|

The first space in each case is $H_{21}$, the remaining space $H_{22}$. A zero entry is the terminal rank certificate for its own system. No inference about the dimension over $\mathbb C$ uses a positive intermediate nullity as a lower bound.

## How to verify the ranks

Use the [original graph chart and rank reduction](campaign63_scroll_modes.md#the-rank-obstruction) with $\xi=79,C=80$ in characteristic 331. The basis of $H_k$ on the affine chart has terms $z^i(t')^j$ with $0\le i\le k,\ 0\le j\le 2k-i$. In monomial multipliers $w$ may be replaced by its nonzero fixed multiple $t'/c$ because each constraint allows a separate unknown in $E_m$. Evaluate at 955 distinct chart points at 377 and 1,180 at 391. At these points the evaluation of each required $E_m$ has full column rank, 495 or 715. Eliminate it against the identity to obtain an annihilator. Multiply the evaluated candidate spaces by the specified monomials, apply this annihilator and retain the right kernel for the next constraint. At 391 the program updates evaluation columns by each successive kernel basis. It keeps all parameter columns, so no injectivity of the intermediate evaluation is assumed.

These computations certify full column rank of the characteristic-zero system by the original matrix with separate $E_m$ coefficients as auxiliary variables, via a nonzero specialized minor. Elimination and all dot products use exact small integers in binary64, with at most 1,180 products of reduced residues before the next reduction and the earlier 32-column elimination bounds. Rotations, other sign and transpose follow by the [same symmetries as LXIV](campaign64_scroll_modes.md#the-simultaneous-matrices).

## The exact answer within one triple

[Three-slot comparison](sixtyfive/scroll_three.py) · [Three-slot receipt](../artifacts/campaign65/scroll_three.json) · [Fourth slot](sixtyfive/scroll_rows.py) · [Ranks](../artifacts/campaign65/scroll_rows.json) · [All addresses](sixtyfive/scroll_cover.py) · [Coverage](../artifacts/campaign65/scroll_cover.json)

**If the omitted addresses differ by eleven, the minimum degree is 396.** Here is a transfer of the four-mode divisibility experiment to degree 395. Use an arbitrary block at that degree and any integral virtual representative $b$ of one of its modes with
\[
             \sum b_j=98,\qquad b\le32\mathbf{1}.
\]
It may have negative entries. Denote the six rows of the Laurent matrix by $B_i$, starting at zero. Thus $Y_i=x^{B_i}$ on the torus. Choose four indices $I$ including zero, and require
\[
                      b+B_0-B_i\le32\mathbf1\qquad (i\in I).       \tag{3}
\]
Each difference $B_0-B_i$ is congruent to $\delta_i a$ modulo 33 with
\[
                  (\delta_0,\dots,\delta_5)=(0,6,27,18,3,13).
\]
In each slot we can use **the whole of $E_9$** after dividing by its own virtual representative. Indeed its least nonnegative representative is obtained by adding a nonnegative vector of multiples of 33, which just contributes a polynomial multiplier in the $W$'s. The total degree in those coordinates becomes $(395-98)/33=9$.

Suppose first $I$ misses the last index. All four mode phases are equal when $d=11$. Thus either that phase class vanishes or there is a nonzero section $P\in E_9$ satisfying
\[
                     (Y_i/Y_0)P\in E_9\qquad (i\in I).            \tag{4}
\]
Indeed the common monomial $x^b$ has changed to $x^b Y_0/Y_i$, so division gives the indicated ratio. Equivalently $P=Y_0 H$ and $Y_i H\in E_9$ for every chosen index. Regularity of $H$ follows by two relatively prime coordinate divisors as above. If $I$ includes index five, the final mode lies in the next phase class. Use this test **only after the third class is forced zero**. Then the two surviving amplitudes are known nonzero multiples of one section, so the scalar at each slot can be absorbed in its own $E_9$ unknown and (4) still applies.

In either case (4) forces $P=0$. On 1,255 prescribed chart rows the [three-slot test](../artifacts/campaign65/scroll_three.json) eliminates $Y_0 E_9$ from $Y_i E_9$ at two other indices. For $(1,2),(1,3),(1,5),(2,5)$ the residual nullities at 331 are $46,47,37,39$. Thus these smaller tests do not certify exclusion. In the [four-slot program](sixtyfive/scroll_rows.py) discard points with $Y_0Y_1=0$ so that both linear and adjacent quadratic controls can share the same chart. Use the remaining full-rank $E_9$ with its annihilator $T$. First keep the columns $K$ spanning the kernel of $T(Y_1/Y_0)E_9$. For every additional index $i$ form $T(Y_i/Y_0)E_9 K$, with pointwise multiplication and modular inversion. At $i=2$ this leaves 46 degrees of freedom but **each** of $3,4,5$ reduces this to zero. At $i=3$ there are 47, with both $4,5$ giving zero. As before this gives a full minor on the original system with independent right-hand coefficients. The auxiliary run with adjacent quadratic multipliers starts with $y_0y_1,y_1y_2$ and has residual nullities 48, 29 or 48 after adding one of $y_2y_3,y_3y_4,y_4y_0$. Every tested fourth slot then gives zero too. Only the linear tests are needed.

For the coverage check take the cap $32-\max_{i\in I}(B_0-B_i)$ componentwise. For each of the 33 modes begin at its least residues, subtract 33 wherever necessary to fit the cap and require the remaining sum at least 98. This is equivalent to feasibility of (3) since one can lower the sum further in steps of 33. Allow the five rotations. On the first five slots rotation multiplies the frequency increments by a unit congruent to one modulo three. Thus the same phase rule applies.

| Indices | Cap | Rule at an eligible anchor in class $j$ | Unresolved at 395 |
|---|---|---|---:|
| LXIV comparisons | | |2585|
| 0123 | $(14,32,20,26,23,32)$ | Kill $j$ |270|
| 0124 | $(8,32,20,26,29,32)$ | Kill $j$ |270|
| 0125 | $(14,32,20,26,29,32)$ | Use after class $j-1$ is zero |5|
| 0134 | $(8,32,20,32,23,32)$ | Kill $j$ |5|
| 0135 | $(16,32,20,32,23,32)$ | Use after class $j-1$ is zero |0|

The [checker](sixtyfive/scroll_cover.py) starts from the two former cubic comparisons, rotates to the least tag in each orbit, and uses the [certified list of sixteen pairs](../artifacts/campaign64/scroll_triangle.json) plus the seven-mode comparison. It reproduces the previous unresolved counts in all degrees. There are 517 remaining orbits of size five and each already has one phase class forced zero. For instance the tag $(0,0,27,27)$ had survived. Its modes 9 and 14 have representatives $(6,30,18,18,15,11)$ and $(2,32,17,2,23,22)$ of sum 98, both inside the first cap and in different classes. This proves exclusion there even without using an earlier zero.

Thus no nonzero equation of degree 395 on the hypersurface contains these 31 literal lifts. Multiplication by a coordinate would preserve nonvanishing and containment in every lower degree, so all lower prices fail as well. The [degree-396 section](campaign61_scroll_support.md) already contains every lift. This proves equality. Dropping two positions on a single projected label buys no reduction whatsoever.

The same inference is invalid for a general difference. Even positions whose offsets are multiples of three need not share one amplitude. The remaining interval for omissions on **different** projected labels is $[378,396]$. An equation below 396 would reveal this condition without identifying either omission. A next test is to use all six coordinate multipliers with **two** residual degree-26 sections, keeping their actual phase slope at each index, and compare the smaller slope-free controls. The number of deletions required for degree 395 on the earlier plus list remains between two and nine.
