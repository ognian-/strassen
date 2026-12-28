# Recovering the third forest edge

[Prediction](fiftysix/continuations.md) · [Measurement contract](campaign55_calibration.md) · [Integer elimination](fiftysix/_threeloss.cpp) · [Disclosure and arithmetic](fiftysix/threeedges.py) · [Census](../artifacts/campaign56/threeedges.json) · [Checks](../test_composition56_threeedges.py)

With up to **three forest edges**, the optimal numbers of additional reliable pair readings stay **three adaptive and five fixed**, whether the base is trusted or missing. All 72 fixed minima survive. This overturns the forecast. The proof combines a general expansion in positive contributions from returning walks, a complementary-minor test on four connected axes, and a finite decision certificate. The older upper bound by counting one candidate per damaged singleton cannot simply be assumed with a missing base.

Take $C$ positive definite on six labeled axes, with off-diagonal support of $C^{-1}$ a forest of at most three edges, in the old sign convention. Work in the nonnegative covariance gauge. Write $D=I+C$ and $H=D^{-1}$. A reading on $S$ is $L_S=L\det D_S$, $L>0$. Of the six singleton reports at most one is wrong and of the fifteen four-set reports at most one is wrong. The slots are unknown. Additional pair replies are reliable raw numbers. We seek the whole matrix and base, hence also the normalization. The price counts only additional readings. Error correction and choices use exact numbers and uncharged computation. These are formal instruments with the forest promise.

## A change in the obstruction

For a four-vertex example take a path in order $0,1,3,2$. On this path put $J_{ij}=2^{-\operatorname{dist}(i,j)}/4$, with two additional isolated diagonal entries $1/4$. Set $H=I-J$, $C=H^{-1}-I$. Then $C^{-1}=J^{-1}-I$ has just the three path edges. Positive definiteness follows from the path covariance construction (successive correlation $1/2$) and the row sums of $J$ being below one.

Interchange 1 and 2. At common base one the two instruments differ at singletons 1 and 2 and at the four-sets omitting $01$ and $02$. Thus a common damaged transcript is possible. Among the internal pairs they differ exactly at $13,23$. They also differ at each pairing of 1 or 2 with either outsider. The archive checks every principal value. This supplies a new ambiguity with the same pattern of compulsory tests as the small [one-edge example](campaign54_forestrepair.md#why-the-answer-is-five-or-three).

That one-edge family still requires three adaptive readings. Five survivors of a single damaged transcript and binary replies on that family exclude two. A fixed graph needs
$$
          |(N(i)\cup N(j))\setminus\{i,j\}|\ge 2 \qquad(i\ne j).
$$
A missing second neighbor would allow the common center to hide the change. The graph count through five tests gives only the 72 five-cycles with one isolated axis. These lower bounds use a correct base throughout.

## A positive expansion at every component size

Changing signs along the forest makes its inverse a positive definite matrix with nonpositive off-diagonals. Then $H=I-(I+C^{-1})^{-1}$ has strictly negative off-diagonals within a connected block. This follows by scaling the inner matrix to unit diagonal and summing the nonnegative powers in its inverse. The same argument applies to conditional covariances of $D$ inside a connected block, which are inverses of principal submatrices of $H$. In particular for distinct sites of one component
$$
                 D_{ij} > D_{ik} D_{kj}/D_{kk}.
$$

Scale $H$ to $I-K$ with zero-diagonal $K\ge0$. Its spectral radius is below one by positivity and the maximal Rayleigh quotient on absolute values. In $-\log\det(I-K_U)=\sum_{j\ge1}\operatorname{tr}(K_U^j)/j$ group walks by their **exact set** $T$ of visited sites. Their weight $w_T$ is strictly positive on every subset of at least two vertices of a connected component, zero otherwise. Jacobi's identity gives $\det D_S=\det H_{\bar S}/\det H$. The walk term of support $T$ occurs once whenever $S$ meets $T$. It occurs $|S\cap T|$ times on summing singleton logs. Hence
$$
 \log L_S=\sum_{i\in S}\log L_i-(|S|-1)\log L
       -\sum_T w_T (|T\cap S|-1)_+ .
$$
This derives the earlier positive loss coordinates from a single formula. The generator of the loss is the overlap count after the first incidence. Reversing the calculation with arbitrary positive weights enlarges the class. The next steps remove several of the resulting spurious ambiguities.

## Removing the ambiguities on a common connected block

First keep $L$ fixed. Use $d_i=D_{ii}$ and $V_A=\det D_A$. Within one connected triple the determinant varies strictly down when one covariance increases with everything else fixed, by strict positivity of the conditional covariance. It also decreases when one diagonal increases with all three pair determinants and the other diagonals fixed. The latter is the [two-edge calculation](campaign54_forestrepair.md#how-to-certify-the-only-ambiguities). The derivative for varying $d_i$ is
$$
 -(d_k-zx/y)(d_l-zy/x),\qquad x=D_{ik},\quad y=D_{il},\quad z=D_{kl}.
$$
With $z$ fixed the ratio $x/y$ is monotone and both factors stay positive between admissible endpoints.

For the comparison allowing $V_{kl}$ to change, hold $V_{ik}=P,V_{il}=Q$, the two other diagonals and the triple determinant $F$ fixed. Put $t=d_i$. Then $tz-xy=R=\sqrt{PQ-tF}>0$ along the interpolation, $x^2=t d_k-P$, $y^2=t d_l-Q$. The first factor above is positive iff $P^2y^2-R^2x^2>0$. Dividing this last expression by $t$ gives an increasing affine function, positive at the first endpoint. The other factor works the same way. The derivative in $z$ is $-2R$. Thus $z$ decreases with $t$ and the remaining pair value $V_{kl}$ moves in the **same direction** as $d_i$.

On the other hand, if all pair determinants and $F$ are fixed with $d_k$ fixed, two changed diagonals $d_i,d_j$ must move in **opposite** directions. Put $x=D_{ik}$, $y=D_{jk}$, $P=V_{ik}$, $Q=V_{jk}$ and $R=d_kD_{ij}-xy=\sqrt{PQ-d_kF}$. The pair value $V_{ij}$ fixes
$$
                 Qx^2+Py^2-2Rxy.
$$
This positive definite quadratic has strictly positive partial derivatives at both endpoints by conditional positivity. Convexity at the smaller endpoint excludes a joint increase.

Now take a common four-vertex block $T$ and two isolated axes with unchanged singleton values. The internal pair, triple and full values occur respectively one, two and one times after dividing out outsider factors. There are at most two four-set mismatches.

* If a triple value differs, it uses both mismatches. All pairs then agree. With one or two changed diagonals, one of the unchanged triples contains exactly one changed diagonal, impossible. With no changed diagonal the matrices already coincide.
* With all triples common and the full value differing, at most one pair can differ. For one diagonal, one of its three triples still has all pairs unchanged. For two changed diagonals $i,j$, both triples $ikl,jkl$ must have a changed pair, necessarily $kl$. The same-direction rule applied twice contradicts the opposite-direction rule on $ijk$. With no changed diagonals any single covariance change would change a triple.
* With triples and full value common, complementary minors fix the diagonals of $H_T$ and all but at most two of its negative off-diagonals. Every inverse triple containing exactly one changed edge has a different determinant. This follows directly by expanding a triple with negative edges. The corresponding complementary singleton in $D$ must differ. A single changed edge therefore forces two changed diagonals $i,j$, but the only changed pair of $D$ would be $ij$, leaving $ikl$ impossible. Two disjoint changes force four altered diagonals. The remaining possibility consists of edges $ki,kj$. Their other endpoints $i,j$ are exactly the changed diagonals in $D$. They move in opposite directions because the inverse triple on $ijk$ must stay unchanged. The two omitted four-set positions must be $ki,kj$. The only changed pairs within $T$ are $il,jl$. Pairing either $i$ or $j$ with either outsider also distinguishes the models.

These statements are necessary conditions. The path example above realizes the last case. On a common triple with one changed diagonal and possibly a disjoint edge, the triple value has three copies. Each internal pair has two copies without the outside edge and one with that edge. Even if both clean copies for one pair disagree, an untouched row of three copies for another pair fixes the outside multiplier. All three pair values and the triple thus agree, excluding one changed diagonal. With three isolated outsiders use three copies of each pair directly.

## A crossing query with different bases

Suppose both candidates have the same four-block $T$. Consider a reliable pair crossing from an outsider to an internal site whose raw singleton agrees. Equality of this pair forces that outsider's $d$ to agree. Each of the four internal triples occurs once with each outsider. Some triple has both copies equal across models, forcing the second outsider's $d$ to agree too. If the bases differ, both outside raw singleton values now differ. Hence **all internal raw singletons agree**.

In a triple with fixed raw singleton and pair values, let $u_{ij}=L_{ij}/(L_iL_j)$ and $\rho_{ij}=\sqrt{1-Lu_{ij}}$. For distinct $i,j,k$ put $r=\rho_{ij}$, $x=\rho_{ik}$, $y=\rho_{jk}$. The conditional numerator $r-xy$ stays positive between two admissible bases, since $r^2-x^2y^2$ divided by $L$ is affine. The two cyclic inequalities hold as well. Then
$$
 2L^2\frac{d}{dL}\frac{r-xy}{L}
    =x/y+y/x-r-1/r<0
$$
by $r<\min(x/y,y/x)$. The raw triple divided by the product of its raw singletons is $u_{ik}u_{jk}-((r-xy)/L)^2$. It strictly increases with the base.

This excludes any unaffected triple with all three raw pairs common. Avoiding such a triangle needs two disjoint internal pair changes, using the entire error allowance. The raw full value and all raw triples then agree. By Jacobi, $H_T$ has equal diagonals and two disjoint changed edges. Its triple determinants cannot agree, in conflict with equality of all four internal raw singletons divided by the raw full value. This proves that a single crossing at an unchanged internal singleton always distinguishes the two bases in this case.

## Exhausting the remaining cases

Take components first. Up to three edges give 171 labeled partitions, including the empty support. To compare two possibilities $X,Y$, use differences of the log equations above. Each subset $T$ belonging to both partitions gives a free column $(|T\cap S|-1)_+$, oriented as the second weight minus the first. Subsets exclusive to one side have that side's sign and a strictly positive unknown. The raw singleton columns are membership and the base column is $1-|S|$. A comparison with equal base and no singleton change requires some weight difference. Otherwise all pairs agree, determining the matrix with the gauge fixed.

Omit the two damaged four-set locations, allowing repetition, then require equality on every remaining row. Index a location by its omitted pair. Use these six modes up to simultaneous permutation of free axes, reversal of models and a change of which axis is numbered first. The table counts representatives after fixing the indicated axes pointwise and taking orbits of ordered partitions and unordered location pairs.

| Mode | Base difference | Allowed raw singleton log differences | Tested | Linear survivors |
|---|---|---|---:|---:|
| 0 | zero | none | 7,209 | 9 |
| 1 | zero | positive at 0 | 37,139 | 38 |
| 2 | zero | positive at 0,1 | 168,107 | 70 |
| 3 | zero | positive at 0, negative at 1 | 168,107 | 76 |
| 4 | positive | unrestricted at 0,1 | 168,107 | 1,033 |
| 5 | positive | unrestricted at 0 | 37,139 | 106 |

Differences are first minus second. The last two modes allow zeros, so that one can assign a damaged location even to an undamaged model. Use mode 4 for two distinct designated singleton locations and mode 5 for a common location. Even if all original readings are correct for a candidate, consistently designate one spare location of each size for it.

The solver pivots using integer row operations, dropping common divisors. Each positive unknown, including those still free, must now be a strictly positive linear form in the remaining coordinates. A nonpositive row with zero coefficients at all unrestricted coordinates is impossible. Eliminate a coordinate by requiring each strict lower bound to be below each strict upper bound. These cross-products suffice since the lists are finite and an empty side imposes no obstruction. The all-free homogeneous case needs a nonzero null vector. Two independent counts check the number of cycles used as additional queries. The archive gives each unfiltered survivor in modes 0 and 1, where entries after the mode give the common nontrivial blocks as masks and the two omitted pairs. They all have a common four-block, or a common triple containing the changed singleton and possibly a disjoint edge. The connected-block arguments exclude every one.

For modes 2 through 5 rerun the equations with additional equality rows for each of the 72 five-cycles. Also try every combination of up to three pair queries, pruning supersets on failure. Apply the two geometric tests above. In particular with one common four-block and both changed singletons internal at fixed base, require mode 3 with the two omissions $ki,kj$ and forbid each distinguished pair found in that test. At different bases exclude every query crossing out from a site whose singleton is held fixed in the mode. **No five-cycle can have all its answers agree.** Together with the one-edge lower bound this proves the fixed result.

## Choosing the three questions

It is enough to see the faulty transcript **once**, then choose the three pairs together. Here is a certificate avoiding the need to identify the true error locations or the base in that first step.

* Give a model a key consisting of partition, designated singleton slot and designated four-set slot. There are $171\cdot6\cdot15=15{,}390$ keys. For each pair of keys, including identical keys, retain a mask of the possible common subpanels up to size three. Take the union from every surviving comparison, permuting all six axes back and assigning damaged slots to either side in every compatible order. This can only enlarge the collection of indistinguishable pairs. There are 1,344,660 ordered incidences, counting an incidence whenever the empty panel survives.
* For one actual transcript, all its candidate keys are mutually adjacent under the empty panel. A loop admits the possibility of distinct models at the same key. Keep loops when testing a panel. Omitting them merely from the enumeration of *distinct* clique members is harmless. By relabeling, the least key may be assumed the first member of its orbit. Indeed if any key could be moved earlier than the current minimum, apply that simultaneous relabeling first and minimize again. Enumerate maximal cliques among each such anchor and its larger neighbors. The usual pivot recursion is exhaustive because an extension missing the pivot must use at least one of its nonneighbors to be maximal.
* For each clique take the union of the masks of all its pairs including loops. The first subpanel absent from the union works for the whole clique. Of 10,580 enumerated cliques, 2,443 admit a single pair, 3,786 first admit two, and 4,351 first admit three. These counts concern the certificate with anchors and possible repetitions under relabeling. Even the largest clique, size 94, needs no further adaptation. Some cliques may never occur in nature.

To implement the choice with ideal real operations one can ask whether each key is feasible, impose positive definiteness by minors, the specified support on the inverse and the raw readings at the nonignored slots by polynomial equations and inequalities. Quantifier elimination over the reals suffices. Embed the surviving keys in one of the checked cliques, read the selected pairs and solve the same system with these reliable equations added. Existence follows from the instrument promise and uniqueness from the mask test. The result uses the promised sign convention. If one also wants the unknown sign choices of an unsigned model, principal determinants alone are invariant to a diagonal sign switch.

This yields the same prices for trusted and damaged calibration despite an extra edge and new geometric exclusions. The incidence argument goes both ways. Positive returning walks constrain which faulty transcripts can coincide. A nominally possible overlap in the relaxed comparison then indicates exactly which common block needs a complementary-minor test. For a fourth edge the walk formula still applies, but blocks of size five and two simultaneous triples have no certificate here. Test whether a first crossing still identifies calibration on the five-block before enlarging the clique calculation.
