# The price of a filtration with all Frobenius units fixed

[Free units](strong.md) · [Products fixed](unit_torus.md) · [Slope constraints](balanced.md) · [Lattice program](stable.py) · [Arithmetic](ramified.py)

The [original spectrum](crystal.md#3-use-exactly-the-old-interaction) specifies the units on the twenty coordinates. Optimizing over lattices with this constraint gives a different question from optimizing over the units themselves. There is a local certificate for the global minimum of the length, a way to list every minimizing class and a separate test for joint prices. A difference between single-coordinate optima can survive even when the best sum and worst cost are attained together.

## 1. Objectives and local optimality

Use [the strong equation](strong.md#2-a-useful-lattice-test)
\[
                     M=FM+p^{-1}F(M\cap K)
\]
on full lattices over a discrete valuation ring $\mathcal O$, with $\nu(\pi)=1$ and $\nu(\det F)=\dim K\cdot\nu(p)$. Fix a basis of eigenlines. Write $g_i$ for the least valuation in projection to line $i$ and $a_j$ for the least valuation of a scalar multiplying $e_j$ **inside** $M$. The cost of the $j$th coordinate projector is $c_j=a_j-g_j$. For $M^+$ the sum of the projected lines the length and depth are
\[
  \mathcal L(M)=\ell(M^+/M)=\nu(\det M)-\sum_i g_i,
  \qquad d(M)=\max_j c_j.
\]
The determinant means the determinant of any lattice basis. These functions are unchanged by common scaling.

The family of strong lattices is closed under sums and intersections by the equal-volume argument. On it $\mathcal L$ and every cross cost $a_j-g_i$ satisfy
\[
        f(M+N)+f(M\cap N)\le f(M)+f(N).
\]
The determinant term is modular. Projection to a sum gives the minimum exponent, and projection to an intersection gives at least the maximum. For the $a_j$ the intersection gives the maximum, and the sum gives at most the minimum.

Hence a strong $M$ minimizes any one of these costs exactly when no strong lattice between $M$ and $\pi^{-1}M$ improves it. Scale a competitor so $M\subseteq N\subseteq\pi^{-k}M$. For $k>0$ put
\[
        P=N\cap\pi^{-1}M,\qquad Q=\pi(N+\pi^{-1}M).
\]
Then $M\subseteq Q\subseteq\pi^{-(k-1)}M$ and $f(M)+f(N)\ge f(P)+f(Q)$. If $P$ cannot improve $M$, induction gives $f(N)\ge f(Q)\ge f(M)$.

Two further facts make enumeration feasible. First, all length minima are connected by steps between such neighbours, up to scale. For two minimizers $M,N$ both $P,Q$ minimize. Induct from $M$ to $Q$, then from $Q$ to $N$, using $Q=M+\pi N\subseteq N\subseteq\pi^{-1}Q$. Second, a normalized vector of projection exponents determines a minimizing class uniquely. Two different minima with the same exponents have a strictly larger sum lattice with the same projections, contradicting minimality. Neither property asserts that all lattices have distinct projection vectors.

## 2. A finite certificate on the residue space

Use a basis adapted to $M\cap K$ in its last $r$ entries and write $F=J\operatorname{diag}(1_{n-r},p1_r)$. Strong divisibility means $J$ is invertible over $\mathcal O$. Enlargements in the stated interval correspond to subspaces $W\subset M/\pi M$ by adjoining $\pi^{-1}$ times lifts. The exact conditions are
\[
  \bar F(W)\subseteq W,\qquad \overline{F/p}(W\cap\bar K)\subseteq W .
\]
Here $\bar K$ denotes the reduction of $M\cap K$. Only the divided operation on that subspace is used. Every vector of the intersection lifts in $M\cap K$ with ambiguity in $\pi(M\cap K)$ by saturation. The inclusions give strong divisibility by the same determinant argument. In the dual test the operator is $pF^{-t}$, the divided part is now in the **first** $n-r$ entries and the adapted matrix is $J^{-t}$. The normalized dual neighbour corresponds to $H=W^\perp$. Allowed subspaces on either side are closed under sum and intersection by lattice duality.

Write $\rho_i=\pi^{-g_i}\operatorname{pr}_i\bmod\pi$ for the normalized coordinate reading, and $\eta_j=\pi^{a_j}e_j\bmod\pi M$ for the primitive coordinate vector. On enlargement by $W$ we have
\[
 \Delta g_i=-[\rho_i\notin H],\qquad \Delta a_j=-[\eta_j\in W],
 \qquad\Delta\mathcal L=\dim H-\#\{i:\rho_i\in H\}.
\]
The last formula counts repeated readings separately. Let $H_i$ be the smallest allowed dual space containing $\rho_i$. Every allowed $H$ can be shrunk to the sum of the $H_i$ for its readings without losing any of those readings. Thus the length test is
\[
                  \dim\sum_{i\in I}H_i\ge |I|\qquad\text{for every }I .
\]
Keep just the maximum number of indices attaining each sum in a dynamic program. At an optimum every proper tight subspace is such a sum, since shrinking it otherwise would lower the length. Its orthogonal gives exactly a neighbour of equal length. Search all those neighbours, deduplicating by the normalized exponents of §1. The computation has a bound on the number of visited classes and fails loudly if reached.

The minimum test for a single cross cost $a_j-g_i$ is whether $\rho_i$ is nonzero on the least allowed primal subspace containing $\eta_j$. Indeed improvement requires $\eta_j\in W$ while $\rho_i$ annihilates $W$. Apply the test to all $i,j$. A perfect matching of tight entries, one for each column with distinct row indices, certifies that **the sum** of all projector prices is minimal, since permuting the $g_i$ in that sum does not change it. A tight diagonal entry attaining the largest observed price certifies minimum depth. Failure of that last test requires a different lower bound.

## 3. Simultaneous budgets

Assume a strong lattice exists. Put $b_{ij}=\inf_M(a_j-g_i)$, omitting a constraint if the infimum is $-\infty$. An integer vector $d$ is a simultaneous upper budget on the $c_j$ precisely if there are integers $x_i$ with
\[
                      x_j-x_i\ge b_{ij}-d_j.                        \tag{1}
\]
Necessity uses $x=g$. For sufficiency, for each $i,j$ choose a witness with $a_j-g_i\le x_j+d_j-x_i$ and scale it so $g_i=x_i$. This is possible even for an infinite negative infimum. Intersect over $i$ for each fixed $j$, then sum over $j$. The result lies inside the diagonal lattice with exponents $x$ and contains every $\pi^{x_j+d_j}e_j$.

For a common price the minimum is the ceiling of the maximum directed cycle mean of the finite $b_{ij}$. Summing (1) around cycles is necessary. Conversely the greatest weight of a walk ending at each vertex, with arbitrary starts and edge weights $b_{ij}-d_j$, is finite in the absence of a positive cycle and gives the potentials.

One can test (1) without enumerating all cross prices. For integer shifts $s$ let $C(s)$ be the least strong lattice containing the diagonal seed of exponents $s$. Repeatedly adjoining both images in the strong equation terminates since a homothetic strong over-lattice bounds the process. Then
\[
             g_i(C(s))=\min_j(s_j-b_{ij}).
\]
Containment of the seed gives the upper bound. For fixed $i$ choose a strong lattice for each $j$ with $g_i$ equal to the displayed minimum and $a_j\le s_j$. Their sum gives the lower bound. Now start at $s=0$ and simultaneously lower
\[
          s_i\longleftarrow \min(s_i,d_i+g_i(C(s))).
\]
After $k$ updates these are shortest costs with at most $k$ edges and arbitrary starts, using reversed edges $j\to i$ of cost $d_i-b_{ij}$. A change on the $n$th update proves infeasibility by removal of nonnegative cycles. If every entry becomes negative one can repeat the improvement by homogeneity, also proving infeasibility. A fixed point gives an explicit witness $C(s)$ since $a_i\le s_i\le d_i+g_i$. The implementation uses one closure of the zero seed and adjoins new generators as the bounds decrease.

## 4. Precision and controls

In the twenty-dimensional example $\pi^{16}=p$. With the five pivot rows of the integral basis for $K$ equal to the identity, the coordinates are $x_{\rm rest}-Z_{\rm rest}x_{\rm pivots}$ followed by $x_{\rm pivots}$. The starting seed is $\pi^h\mathcal O^{20}$ before removing the common shift. Only the last five columns initially need divided images. Every changed column is checked again. The triangular basis puts its last five columns in $K$.

All enlargements retain the seed and remain in $\mathcal O^{20}$. The program stops on insufficient scale. At precision $h+18$ division by $p$ loses sixteen powers, leaving errors in $\pi^2$ times the seed, which cannot change membership or the residue maps. Triangular division chooses a lift that clears the pivot at working precision. The residual differs by an actual lattice multiple. Each recorded row-normalized column consequently represents the intended column up to an element of $\pi$ times the normalized lattice. Nakayama's lemma preserves the lattice. For primitive vectors the working precision is raised to $2h+18$ on the displayed lifts. The seed contains each initial error and the reduction map is checked by the invertible adapted matrix. The length from the normalized Smith exponents must also equal the determinant difference. The [small controls](../../../test_composition57_gln_stable.py) include a deliberately insufficient scale, two successful scales, both closure directions and direct enumeration of all three-row matching tests.

## 5. What fixing the units changes

Use $L=4$, $t=\pm3$, simple units $1+pb$ with $b$ assigned by first appearance of the orbit in lexicographic order, exactly as in [the program](strong.py). The [six cases](../../../artifacts/campaign57_pilot/gln_stable.json) have the following prices. The initial length and the first two minima hold for **both signs**. The final two columns report the more detailed calculation for the positive sign.

| $p$ | Seed power $h$ | Initial length | Least length | Least depth | Least sum of projector prices at $t=3$ | Classes of least length at $t=3$ |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 200 | 1070 | 938 | 124 | 1698 | 13 |
| 3 | 170 | 797 | 645 | 111 | 1330 | 1 |
| 101 | 150 | 657 | 517 | 63 | 1096 | 1 |

The free-unit benchmarks here are length 90 and depth 12. Each positive-sign class in the table attains its row's three minima together. At 3 and 101 it also minimizes every individual projector price. At 2 the graph of the thirteen minimizing classes is a path. Twelve vertices minimize eight individual prices and one minimizes fourteen. No vertex minimizes all twenty. In particular a total price certificate does not guarantee simultaneous individual optimality.

The calculation uses the saved first closures, depth tests and one certified optimum per negative sign from `sdepth1.log` and the positive-sign class enumerations from `primal2.json`, `primal3.json` and `primal101.json`. [Reassembly](stable_receipt.py) checks the fresh price assignments on these records. The depth test in the log agrees with the matching calculation at every positive sign. For negative signs the archived comparison includes the budget iterations and one minimum-length representative. Full class graphs and least sums for those signs are unreported. The [archive tests](../../../test_composition57_gln_stable.py) check the Smith sums and maxima, tight assignments and graph structure. Reassembly and independent regeneration have different evidential force. The attempted extra computation of all negative-sign classes was stopped during thermal holds.

## 6. The exact cost of choosing the lattice before the question

There is more information in the thirteen classes than a list of optima. Fix $p=2,t=3$ throughout. For each coordinate $j$ let $u_j$ be its **least price among the thirteen**. Split the labels as
\[
 X=\{024,025,035,135,134,124\},\qquad
 Y=\{013,014,015,345,235,234\},\qquad
 Z=(X\cup Y)^c .
\]
In the displayed order $u_X=(44,38,28,38,44,22)$ and $u_Y=(112,\ldots,112)$. Let the experiment allow any strong lattice with the specified spectrum. The requested upper budgets are $u_j+d_j$ for arbitrary nonnegative integers $d_j$.

**A single lattice works if and only if**
\[
                   \min_{i\in X}d_i+\min_{j\in Y}d_j\ \ge\ 12 .
\]
Necessity uses the first class. For each of the 36 pairs $i\in X,j\in Y$, both cross prices $a_i-g_j$ and $a_j-g_i$ there attain their global minima by the [primal test](#2-a-finite-certificate-on-the-residue-space). Their sum equals $c_i+c_j$. Hence on every strong lattice $c_i+c_j\ge u_i+u_j+12$. Conversely the [recorded classes](../../../artifacts/campaign57_pilot/gln_stable.json) indexed by $k=0,\ldots,12$ have excess $12-k$ on $X$, $k$ on $Y$ and zero on $Z$. Any $k$ in the intersection of $[0,12]$ with $[12-\min_X d_i,\min_Y d_j]$ works. The [test](../../../test_composition57_gln_stable.py) verifies the two directed certificates for each pair and the full path of price vectors. These 36 inequalities are irredundant on the stated domain. Set just the two allowances of a chosen pair to zero and every other allowance to twelve.

Thus, relative to choosing a length-minimizing class after hearing a one-coordinate question, **the exact uniform excess for committing to one lattice is six**, even if that lattice may have arbitrary length. Two available choices suffice for zero excess on a single disclosed question. The two endpoints serve complementary collections of labels. A simultaneous request for one label from each collection reinstates the six-unit obstruction.

The baseline matters. For the fourteen labels in $X\cup Z$ the individual optima are absolute. For each $j\in Y$ the first class fails the diagonal test, so the true individual optimum is at most 111 by integrality. Against these unrestricted optima the 36 inequalities force at least seven units of uniform excess. They also force a total excess of at least 78 by summing along any perfect matching. The exact unrestricted regret remains open.

This gives a [Geometry of Context](../../context/README.md) example with a precise action, time of disclosure and comparison class. A count of successful individual price tests would miss the difference between making a choice and keeping two alternatives live.
