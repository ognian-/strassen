# The two-place intersection metric, including all slopes

[Source and fixed chains](places.md) · [Binary tables](incidence.md) · [Optimal integer presentations](place_budget.md) · [The ambient formula](place_fan.md)

The table construction extends to **all** real polytopes involving the two place lists. Its metric contains two real sizes and a separate space of slope changes for each ordered pair of rays. Smooth and discrete readings can be compared explicitly. The derivation uses [the negative evaluations and top test](places.md), with
\[
           B(D,E)=I(DEZ)/C .
\]
Our completion below is for a specified Hilbert norm on this subspace. Comparison with the analytic completion used for the zero classes of the standard L-function needs its own argument.

## 1. Every bend is a labelled measurement

Index the rays of the first list by $i\in A\cup\{\infty\}$, with $r_i=-e_i$ for finite $i$ and $r_\infty=\mathbf 1$. Use $s_j$ for the analogous rays on the second list. Write $a_i$ for the function that is $x$ on $xr_i$, $x\ge0$, and zero on every other first ray. The negative coordinate parts realize the finite ones. Any positive coordinate part realizes $a_\infty$. Use $b_j$ on the other list. Their common numerical classes are $H$ and $K$ respectively. For any $\lambda>0$ define
\[
                  E_{ij}(\lambda)=[\min(a_i,\lambda b_j)] .
\]
Real scales are realized by taking real multiples of the corresponding **exponents**. All equalities of functions on the fan are used via numerical testing. Rescaling of one slot follows from homogeneity of segments and the identity $\min(a,b)=a+b-\max(a,b)$ on actual evaluations, by the real order principle for each polytope. There is no assumption of real-linearity on the universal additive dual.

By the proof of [the binary pairing](incidence.md#2-the-pairing), products with $H$ or $K$ vanish and distinct pairs are orthogonal. For $0<\lambda\le\mu$ the two nonnegative remainders
\[
 (a_i-\min(a_i,\mu b_j)),\qquad(\lambda b_j-\min(a_i,\lambda b_j))
\]
cannot both be positive. Subtract their common minimum to apply disjointness on the full dual as before. Thus
\[
        B(E_{ij}(\lambda),E_{kl}(\mu))
          =-{\bf1}_{(i,j)=(k,l)}\min(\lambda,\mu).             \tag{1}
\]
The common-minimum step also handles $i=\infty$ or $j=\infty$, since the representative for the positive ray is immaterial on the fan. Numerically $H E_{ij}(\lambda)=0$ holds by using the ray opposite an active representative, and likewise for $K$.

## 2. A complete formula

For a polytope $P$ use its support function $h_P$ in the indicated real coordinates. Set
\[
 \begin{split}
 U_P&=\sum_i h_P(r_i,0),\qquad V_P=\sum_j h_P(0,s_j),\\
 g^P_{ij}(t)&=t\,h_P(r_i,0)+h_P(0,s_j)-h_P(tr_i,s_j), \qquad t\ge0,\\
 F^P_{ij}(t)&=(g^P_{ij})'_+(t).
 \end{split}
\]
The nonnegative concave function $g$ starts at zero and is eventually constant. Indeed its last supporting line is provided by some vertex maximizing the first coordinate in the specified ray direction. Thus $F$ is a nonnegative nonincreasing step function with bounded support. If $w_\lambda$ denotes the drop at $\lambda$, then $g(t)=\sum_\lambda w_\lambda\min(t,\lambda)$. By homogeneity this describes the whole corresponding quadrant of the fan. Hence
\[
 [h_P]\equiv U_PH+V_PK-\sum_{ij,\lambda} w^P_{ij,\lambda}E_{ij}(\lambda).
\]
Using (1), or integrating products of interval indicators, gives
\[
 \boxed{
 B(P,Q)=U_P V_Q+V_P U_Q-
        \sum_{ij}\int_0^\infty F^P_{ij}(t)F^Q_{ij}(t)\,dt.}             \tag{2}
\]
The derivation includes translations, which cancel because each list of rays sums to zero. A useful check is $\sum_{ij}\|F^P_{ij}\|_2^2\le2U_PV_P$ by positivity of the self-intersection. For the hull $P_E$ in [the union test](incidence.md), the sizes are $a,b$ and the profiles are just the indicators of $[0,1)$ at absent finite pairs.

**Sufficiency and necessity.** On differences of such support functions the data $(U,V,F)$ are complete for numerical equality. Sufficiency follows from the expansion. Conversely test against $K,H$ and then against every $E_{ij}(\lambda)$ with $Z$ as before. The last probes recover the primitives $\int_0^\lambda F_{ij}$ and hence all the step functions up to equality almost everywhere. These tests are differences of ordinary polytope tests. Even joint tests against outside exponents cannot recover any more of this particular numerical class. On the fan itself the part lost consists exactly of restrictions of linear functions. Indeed zero profiles make the function linear separately on every quadrant, and zero sums of the axis values are precisely the two compatibility relations for a single global linear function. Differences of bodies away from the fan can of course be larger.

## 3. Metric, completion and the lift from a finite grid

Within a fixed pair of sizes, the negative intersection square of a difference is the squared $L^2$ distance between the labelled profiles. On the larger primitive hyperplane perpendicular to $H+K$ the form is
\[
                         -2U^2-\sum_{ij}\|F_{ij}\|_2^2.
\]
Every finite tuple of signed bounded-support step functions can occur for a **difference** of supports. Use the generators in §1 and take Minkowski sums on each side. Multiples of $H,K$ adjust the sizes independently. Completing this linear space in the norm with square $U^2+V^2+\sum\|F\|_2^2$ gives two real coordinates and $(a+1)(b+1)$ copies of $L^2(0,\infty)$. The pairing has one positive direction, with null cone $2UV=\sum\|F\|_2^2$. On the unit positive sheet, the distance between two points is the inverse hyperbolic cosine of their pairing in the usual hyperboloid metric. This is the infinite-dimensional counterpart of the [Pascal disk](box.md).

For breakpoints $0<\lambda_1<\cdots<\lambda_s$ the Gram matrix of the negative pairing on one pair has entries $\min(\lambda_i,\lambda_j)$. Successive integral differences of the generators diagonalize it with entries $\lambda_i-\lambda_{i-1}$, $\lambda_0=0$. Thus integer breakpoints give the exact lattice index $\prod_i(\lambda_i-\lambda_{i-1})$. Prime by prime, sort the valuations of the increments to get the Smith factors. For equally spaced unit knots this is unimodular in every size. In particular (1) is the integrated step-function kernel, with a precise arithmetic cost for keeping only selected breakpoints.

For arbitrary nonnegative real weights $m_{ij}$ on the **finite** pairs, one common choice of sizes realizing $F_{ij}=m_{ij}{\bf1}_{[0,1)}$ for every cell is to choose $u_i\ge\max_j m_{ij}$ and $v_j\ge\max_i m_{ij}$. Take the negatives of vectors $(x,y)$ with $0\le x_i\le u_i$, $0\le y_j\le v_j$ and
\[
                   x_i+y_j\le u_i+v_j-m_{ij}.
\]
Each pair can be optimized with all other coordinates zero. The rectangular corner is clipped by an isosceles triangle and the resulting defect is exactly $m_{ij}\min(t,1)$. Positive diagonal rays have no additional defect, as the opposite block can be set to zero. Thus $U=\sum u_i,\ V=\sum v_j$ and the negative square of a difference at common sizes is the ordinary squared Euclidean distance of the weights. The [cost of choosing smaller sizes](place_budget.md) can depend sharply on whether lattice vertices are required.
