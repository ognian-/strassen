# LV scope assessment · Periodic moving centres and a branched limit

## Question and test fixed before the schedule search

Use the [four-step switches](campaign54_flows.md#exactly-how-many-centre-choices-survive) on the square spiral. The public periodic list consists of the supplied ring indices $r=2,3,4$. At each date take either possible elevated vertex as the next centre, always comparing these vertices relative to their block origins. Require successive centres to be within one in the maximum norm, including at the seam. Use a quarter turn and ratio $2/3$ about each centre. These are stipulated dynamics for a geometric test. All labels and the periodic list are inputs.

Compare the cycle with every choice fixed to the support of all admissible histories. Look for an order effect preserving the directed ring pair counts. A stronger test holds fixed the cyclic power of the ring list too. Search closed nearest-neighbour lists with steps $+1,-1$ in increasing lengths through 24 on those three rings. Require primitive periods and identify rotations. Compare the number of admitted periodic words, the planar dimension and the dimension in the [guarded address metric](campaign54_dimension.md) when each choice becomes a block $011$ or $0111$. I expect at least a pair-count collision with different dimensions. Keep prescribed periodic choices, independent choices without the distance test and linear placements as controls.

## A cycle has dimension zero. Its allowed alternatives can fill a range of dimensions.

The principal deduction is an interval theorem. Even fixing the four directed step frequencies at $1/4$ each, the closure of the **planar Hausdorff dimensions of the supports** over primitive lists is
$$
 \boxed{\left[\frac{\log(1+\sqrt2)}{2\log(3/2)},\
      \frac{\log((1+\sqrt5)/2)}{\log(3/2)}\right]}
       \simeq [1.086867,1.186814].
$$
Even with full cyclic power, no fixed length of window counts determines even the ordering of dimensions, in either the plane or the binary address metric. An ordered product of two-by-two matrices suffices in both metrics. These statements concern the dynamics specified above, with the switch signs available as choices on each pass.

[Calculation](lv_pilot/periodic.py) · [Data](../artifacts/campaign55_pilot/periodic.json) · [Tests](../test_lv_periodic.py) · [LIV switches](liv_pilot/flows.py) · [RDIC sector in Theory 317](../../../poly_complex/poly_complex/theory317-psrdic-sector.md)

### From a list to a piecewise expanding map

For each supplied $r$, take the index offsets $0,1,d,e,e+1$ of the LIV block, with
$d=(2r-1)^2+2r$ and $e=(4r-3)^2+2r-2$. In the local square chart the point at $d$ is
$c_{r,s}=r+s+ir$ according as its parent is the origin ($s=-1$) or the first step ($s=+1$). The calculation replays all six cases. In sign order $-,+$, rows current and columns next, the distance test gives
$$
 E_j=U=\begin{pmatrix}1&0\\1&1\end{pmatrix}\quad
       (r_{j+1}=r_j+1),\qquad E_j=V=U^\top\quad (r_{j+1}=r_j-1).
$$
For instance an upward step has horizontal displacement $1+s_{j+1}-s_j$. The only forbidden move is from $-$ to $+$. Let $L$ be the ring period.

Use $a=2i/3$, $q=|a|$ and $F_{j,s}(w)=aw+(1-a)c_{r_j,s}$. Prescribe one legal repeating sign word (all minus works). A lap is a contraction with multiplier $a^L$. It has a unique fixed point and forward iteration tends to a cycle of at most $L$ points. Even the union over all periodic choices of all periods has dimension zero.

Now take the full support at each phase, in inverse-branch order $w_j=F_{j,s_j}(w_{j+1})$. Let $M_j$ be the unique periodic solution with each centre replaced by the midpoint $(1+i)r_j$. The phase chart is an invertible affine map of the open plane,
$$
 X_j=(w_j-M_j)/(1-a)=s_j+aX_{j+1}=\sum_{h\ge0}a^h s_{j+h}.
$$
The real tail after the first sign is at most $q^2/(1-q^2)=4/5$. Hence two addresses first disagreeing at date $h$ have distance in this chart between $(2/5)q^h$ and $6q^h$. This proves separation despite overlap of coarse bounding disks. On the two open half-planes read $s=\operatorname{sign}(\Re X)$, expand by $(X-s)/a$, advance phase and check the incidence $E_j$. Its bounded legal trajectories give exactly the support by iterating the formula. Thus the chart changes, directed incidences and contracting inverse branches have separate roles. The maps are holomorphic on the individual pieces. Global entire interpolation and a Julia set identification remain separate questions.

Every lap matrix has positive entries, since both moves occur and each permits staying put. A finite path can therefore be closed by extending to a phase boundary and adding one lap. Periodic histories are dense. Forward iteration from the remote past uses the reverse list and transposed edges in reverse order. Reversing a closed path preserves its number of positive signs, so both dimension formulas below apply in that convention too.

### A trace with two metric readings

Put $D(z)=\operatorname{diag}(1,z)$ and
$$
 P(z)=\prod_{j=0}^{L-1}D(z)E_j,\qquad
 T_m(z)=\operatorname{tr}P(z)^m,\qquad T=T_1.
$$
For $m\ge1$ this counts closed sign histories with a fixed starting phase, weighted by $z$ per plus. Determinant $z^L$ gives the recurrence $T_{m+2}=T T_{m+1}-z^L T_m$, $T_0=2$.

There is also a literal [tracial dimension](campaign11_rdic_fox.md#3-rdic-gives-the-local-mass-a-real-dimension). In $M_{2^{mL}}(L^\infty[0,1])$ use normalized matrix trace and Lebesgue integration. The diagonal projection on legal closed words, restricting a word with $h$ pluses to $[0,z^h]$, has trace $2^{-mL}T_m(z)$ for $0<z\le1$. This gives a finite real module dimension at each depth. Its **unnormalized exponential growth** determines the following two Hausdorff dimensions.

* In the plane the answer is $\log\lambda/(L\log(3/2))$ with $\lambda=(T(1)+\sqrt{T(1)^2-4})/2$.
* Encode $-$ by $011$ and $+$ by $0111$ in the [Collatz shortcut address](campaign55_radius.md). With distance $2^{-h}$ for $h$ initial common bits, the dimension is $-\log_2 z_*$, where $z_*\in(0,1)$ is the unique root there of
$$
             1-z^{3L}T(z)+z^{7L}=0.
$$

For the guard, read each block backwards from height 10 with $H_0(x)=2x$, $H_1(x)=(2x+1)/3$. The height lists are $(10,7,5,10)$ and $(10,7,5,11/3,22/3)$. Monotonicity and the lower bound one allow any concatenation and any truncation starting at terminal height one. Every finite prefix selects one residue class of positive starts modulo $2^h$ for length $h$. This proves inclusion in $K_{10}$ on addresses only. An infinite address need not represent a positive integer. The blocks share three bits, but on a disagreement the fourth bit is zero for the shorter choice followed by the next block and one for the longer. Thus distance is exactly $2^{-3}$ times the scale of the shared whole blocks.

For a proof of both dimensions, weight every edge by its source scale to power $d$. These scales are $q$ in the plane and $2^{-3},2^{-4}$ in the binary metric. Set the leading eigenvalue of the weighted lap to one. In the plane this means $q^{Ld}\lambda=1$. In binary it means that $z^{3L}P(z)$ with $z=2^{-d}$ has eigenvalue one. Its leading eigenvalue increases strictly from zero to $\lambda>1$, and the smaller one is below one by positivity and determinant $z^{7L}$. This proves the claimed root criterion.

Take a positive right eigenvector at that root. From a given starting sign, give each lap path its product weight times the ratio of terminal to initial eigenvector entries. These probabilities sum to one. With positive initial probabilities on both signs, telescoping gives mass comparable to scale to power $d$ on every prefix cylinder, since the partial last lap costs bounded factors. The exact prefix metrics are ultrametrics up to the fixed geometric distortion proved above. Stopping at the first scale below a radius bounds ball mass by a constant times radius to power $d$, and the cylinder covers have bounded total $d$-cost. This proves both bounds.

### Why the interval is sharp

Start at 3 and group the $L=2k$ steps by successive outer rings. Their two matrices at $z=1$ are
$$
 A=VU=\begin{pmatrix}2&1\\1&1\end{pmatrix},\qquad
 B=UV=\begin{pmatrix}1&1\\1&2\end{pmatrix}.
$$
Both have Euclidean operator norm $\varphi^2$, $\varphi=(1+\sqrt5)/2$. For the lower bound use $G(x,y)=\sqrt{xy}$ on the positive cone. The squared gain under $A$ is $2x/y+3+y/x\ge(1+\sqrt2)^2$, and $B$ exchanges the coordinates in this argument. Apply the inequalities to the positive eigenvector over the lap. This gives
$(1+\sqrt2)^k\le\lambda\le\varphi^{2k}$. Alternation attains the lower bound by the eigenvalues of $AB$, constant outer ring attains the upper.

Take outer words $2^u4^u(24)^v$, where powers denote repetitions, $u\ge2,v\ge1$. Each is primitive by the unique long run of twos. Each directed edge has frequency $1/4$. The product $A^uB^u(AB)^v$ divided by $\varphi^{4u}(1+\sqrt2)^{2v}$ tends as $u,v\to\infty$ to a product of strictly positive rank-one eigenprojections, by diagonalizing the three matrices. Its limiting spectral radius is positive. Taking logs per step therefore realizes in the limit every convex combination of the endpoint dimensions, with upper-end weight $u/(u+v)$.

### Why no bounded window suffices

For $m\ge1$ compare the primitive outer words
$$
 2^m4^m2^{m+2}4^{m+2},\qquad 2^{m+1}4^m2^{m+1}4^{m+2}.
$$
An outer window of at most $m+1$ letters crosses at most one boundary. Its counts depend only on total letters and numbers of runs. Restoring the intervening 3's gives identical ring histograms through width $2m+2$. Width $2m+3$ detects the short run between two fours.

For $z>0$ the two outer matrices are simultaneously similar to symmetric matrices
$$
 A_z=D^{1/2}VDUD^{1/2},\qquad B_z=D^{1/2}UDVD^{1/2}.
$$
Both have trace $1+z+z^2$ and determinant $z^2$. The upper off-diagonal entry of $A_zB_z-B_zA_z$ is $\sqrt z(1+z^3)$. Write their common eigenvalues $\alpha>\beta>0$ and $\sigma_j=(\alpha^j-\beta^j)/(\alpha-\beta)$. In an orthonormal eigenbasis of $A_z$, the off-diagonal of $B_z^j$ is $\sigma_j$ times that of $B_z$. The two diagonal contributions to the trace cancel on subtraction. The two crossed terms leave
$$
 T_{\rm first}-T_{\rm second}
 =(\alpha\beta)^m(\alpha-\beta)^2 (B_z)_{12,\mathrm{eigenbasis}}^2\,\sigma_m\sigma_{m+2}
 =z^{2m+1}(1+z^3)^2\sigma_m\sigma_{m+2}>0.
$$
Here squaring the skew commutator entry removes the choice of orientation. Thus the first support is strictly larger in dimension for both metrics, even at arbitrarily long matched windows.

### Search results and controls

The [replay](../artifacts/campaign55_pilot/periodic.json) lists length, primitive necklaces, pair classes and split classes, then classes and splits after adding ring power. Power means squared Fourier magnitudes of the raw cyclic ring list, tested exactly by all autocorrelations. The omitted 3 after each outer letter is forced. Rotation to the least outer word enumerates each primitive orbit once. Splits are by $T(1)$. Through length 24 the finer power-and-pair classes also separate into precisely the same groups by the full polynomial as by $T(1)$.

| First split preserving | Outer word | $T(1)$ | Plane | Binary |
|---|---|---:|---:|---:|
| Directed pairs | 22424 | 87 | 1.101396 | 0.185595 |
| Directed pairs | 22244 | 99 | 1.133271 | 0.191043 |
| Pairs and power | 222224242244 | 59011 | 1.128897 | 0.190282 |
| Pairs and power | 222242224244 | 59047 | 1.128960 | 0.190293 |

The pair split first occurs at $L=10$. At $L=24$ there are 335 primitive necklaces and 185 pair-and-power classes, six split. For every one of those six the higher trace polynomial exceeds the lower by $z^6$ times the polynomial with ascending coefficients $(1,1,2,3,4,5,4,5,4,3,2,1,1)$. This certifies the strict binary ordering without rounding. The displayed power pair agrees on windows through six and all cyclic autocorrelations, yet the window `2323232` occurs twice versus once. This gives a reverse test for harmonics. A directed local count detects an ambiguity in power that matters for dimension, while the legal-path trace predicts both metric responses without reconstructing the list.

Drop the distance test and all sign strings survive. The same separation proof gives planar dimension $\log2/\log(3/2)$ independently of the list. On the linear placement both parent choices give $d$, and successive scheduled rings differ there by more than one, so literal legality is empty. Carrying the square incidences over unchanged instead gives the same symbolic trace but a single point per phase. These controls isolate the need for both geometric visibility and an incidence rule.


### Stronger deduction from the search. Even full power and bounded windows together fail.

In the displayed length-24 pair, repeat each **outer** letter $m$ times before inserting the 3's. Each list remains primitive because every change of outer letter occurs at a multiple of $m$, so any outer period must be a multiple of $m$. The outer words agree on triple counts by the original width-six check. A window of up to $2m+1$ outer letters in the new list meets at most three original letters, and each alignment occurs equally often. Thus all ring windows through $4m+2$ agree. Cyclic power still agrees. Indeed the ring polynomial is $R(t^2)+3t\sum_j t^{2j}$ with $R$ the outer polynomial. At roots of unity of the list length, the second term vanishes except at $\pm1$, where the sum of outer letters is already common. Thus the original outer powers agree. Repetition takes $R(u)$ to $(1+\cdots+u^{m-1})R(u^m)$ and preserves this agreement.

Use $C=A_z^m$, $H=B_z^m$, with common determinant $d$, common trace $x$ and $y=\operatorname{tr}(CH)$. **For every one of the six representative pairs in the archive**, the higher minus lower trace on substitution of $C,H$ for the original outer letters equals
$$
          d^2 x^2 (y-2d)(x^2-2d-y)^2.
$$
Here is a short finite proof with a reproducible polynomial check. Divide both matrices by $\sqrt d$ to reduce to determinant one. In a cyclic trace replace equal consecutive letters $J^2$ by $xJ-I$, using normalized traces throughout. On remaining alternating even words use $t_0=2,t_1=y,t_{j+2}=yt_{j+1}-t_j$ indexed by half-length. Single letters have trace $x$. This gives degrees at most 12 in $x$ and 6 in $y$. The [test](../test_lv_periodic.py) evaluates the recurrence exactly on $\{0,\ldots,12\}\times\{0,\ldots,6\}$ and checks the displayed expression with $d=1$ throughout. Interpolation proves the identity. Scaling back multiplies the normalized answer by $d^6$.

The two positive definite matrices do not commute since the original commutator is nonzero and positive powers preserve the two distinct eigenspaces. Hence $CH$ has positive eigenvalues with product $d^2$ and cannot have a repeated eigenvalue, since it is similar to a symmetric matrix and $CH$ scalar would imply commutation. Thus $y>2d$. Also $x^2-2d-y=\operatorname{tr}((C-H)^2)/2>0$. This proves strict ordering at every $z>0$, hence for both dimensions at every enlargement. Full power can miss a dimension change even with an arbitrarily large fixed local supplement.

Run `python -B -m composition.lv_pilot.periodic` and `python -B -m unittest test_lv_periodic`. The tests count loops directly, recover signs, check guard prefixes against actual positive starts, bracket the binary roots and replay both window identities. Forty binary subdivisions suffice for the archived base cases. The enlargement test uses 80 because 40 left overlapping brackets. The next question is quantitative. How quickly must the largest dimension discrepancy decay with matched window length when power also agrees?
