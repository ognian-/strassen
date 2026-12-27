# LV scope assessment · Four readings on an integer spiral

[Proposed scope](campaign55_plan.md) · [Spiral convention](liv_pilot/shells.py#L13-L34) · [Pilot](lv_pilot/rays.py) · [Evidence](../artifacts/campaign55_pilot/rays.json) · [Independent checks](../test_lv_rays.py)

**On four actual sites the spatial reading $x^2$ passes every three-site test for a polynomial in the integer label and fails the four-site test.** Conversely, the label has a linear direction absent from the spatial restriction model. I recommend testing both maps during LV. These deductions and checks are exploratory controls for that decision.

## The physical readings

Write $R(x,y)=(-y,x)$. Starting with label 1 at the origin, the four sides of ring $r\ge1$ have positions and labels
$$
 R^s(r,t-r),\qquad (2r-1)^2+2sr+t,\qquad
 s=0,1,2,3,\quad 1\le t\le2r .
$$
Each side takes $2r$ steps after the previous square. At its midpoints $t=r$, the readings at radius five are

| | East | North | West | South |
| --- | ---: | ---: | ---: | ---: |
| Label | 86 | 96 | 106 | 116 |
| $x^2$ | 25 | 0 | 25 | 0 |

Work modulo 125. A common polynomial in the label would have third forward difference divisible by 125. The observed difference is $-100$. Every triple works because the two differences in each quadratic interpolation denominator contribute exactly two powers of five, absorbed by the values. There are **15,625** jointly attainable tuples and **78,125** passing all triples. The pilot enumerates both using Newton columns and the tests independently generate the joint image by ordinary powers. This gives the [branch agreement hierarchy](campaign54_branches.md) a spatial witness.

For a direct count the first three readings have $125,25,5$ successive choices. The first fixes the common residue modulo five. The first two fix the affine pattern modulo 25 since all leading slopes are distinct modulo five. Any lift of the predicted fourth value from 25 to 125 passes the triple tests by the same quadratic interpolation argument. The full third difference fixes just one of these five lifts.

## An integral law for every ring

Take the $m=8d$ positions of radius $d$, in perimeter order starting at one. Dilate each position by a positive integer $h$. The chart formula gives
$$
 n_j=1+4d^2h^2+(j-4d)h,\qquad
 \prod_{i=1}^{k}(n_j-n_i)=\binom{j-1}{k}k!h^k .
$$
Changing from powers to the displayed monic polynomials is integral unit triangular. The remaining Pascal matrix is unit triangular too. Thus the exact Smith diagonal is $k!h^k$ for $0\le k<m$, already in divisibility order. Higher powers add nothing by monic division. Equivalently a list extends integrally exactly when each initial difference of order $k$ is divisible by $k!h^k$. This proof applies to any equally spaced list, including the [six addresses](lv_pilot/ulam_protocol.md#six-equally-spaced-addresses) with spacing $4k$ at ring $3k$. Moving the initial label by one preserves every price and image by integer translation of the polynomial.

**Any proper subset can be insufficient.** Set $j_*=2d$, the north-east corner. On the dilated points take the piecewise polynomial
$$
 (m-1)!\,h^{m-3}\max(0,x+y-(2d-1)h).
$$
It is zero except for value $(m-1)!h^{m-2}$ at $j_*$. Omit any other point. The product of $X-n_i$ over the remaining $m-2$ noncorner sites gives the required interpolant after multiplying by $(m-1)!/\prod_i(j_*-i)$. This coefficient is integral because the full absolute denominator is $(j_*-1)!(m-j_*)!$. Omitting the corner permits zero. On the full set the highest difference divided by the required diagonal entry is $\pm\binom{m-1}{j_*-1}/h$, nonintegral at $h=2^{m-1}$. These are actual integer positions at every size.

## Which functions pass through the origin?

For the four midpoint rays put $q=n-1-4r^2$. The coefficient vectors of $x,y,q$ at order one are
$$
 (1,0,-1,0),\qquad (0,1,0,-1),\qquad (-3,-1,1,3).
$$
Choose a formal extension with marked radius, over $\mathbb Q$ or $\mathbb F_5$. Inside $K[[r]]^4$ let $A$ be the image of power series in $r,x,y$ and $B$ that in $r,q$. At degree $j$, $A$ evaluates polynomials through degree $j$ in the first two vectors, $B$ in the third. The following dimensions determine the full images degreewise together with their specified generators.

| Degree | $A$ | $B$ | $A+B$ | $A\cap B$ |
| --- | ---: | ---: | ---: | ---: |
| 0 | 1 | 1 | 1 | 1 |
| 1 | 3 | 2 | 4 | 1 |
| 2 | 4 | 3 | 4 | 3 |
| Every higher degree | 4 | 4 | 4 | 4 |
| Total missing dimensions | 4 | 6 | 3 | 7 |

Indeed the constant vector and the three displayed vectors form a basis. For $A$ the square of the first replaces the third at degree two. For $B$ the four distinct slopes give a Vandermonde basis through degree three. Multiplication by $r$ preserves each coefficient space at higher degrees. The sum is exactly the ring of tuples with common constant term. All four rings contain $r^3 K[[r]]^4$, so they have the displayed product as normalization by finite birational inclusion. The difference map from $A\oplus B$ onto $A+B$ has diagonal kernel $A\cap B$ as modules over the intersection. This gives the union identity $4+6=3+7$.

The missing quadratic direction of $B$ is tested by $(-1,3,-3,1)$, pairing to $-4$ with the coefficient of $x^2$. The missing linear direction of $A$ is tested by $(1,-1,1,-1)$, pairing to $-4$ with the coefficient of $q$. Under the [installed reader rules](campaign54_branchmenus.md), every nonzero linear reading annihilating the quadratic label space uses all four sites. Two copies and eight connections are necessary and sufficient against one lost reading. Losing a source site before reading eliminates that obstruction altogether.

## Two tests for piecewise RDIC

1. **Keep the cut marked.** Extending each side formally to $t=0$ duplicates its starting corner. The two labels agree at three joins. The closing discrepancy is $8r$. Following the [occurrence rule](campaign29_piecewise.md#what-the-continuation-actually-supplies), keep both readings. Model the counter on the four-edge cycle with three identity transitions and one shear $\left(\begin{smallmatrix}1&8r\\0&1\end{smallmatrix}\right)$ acting on the counter and a homogeneous coordinate. Three tree edges eliminate three vertex pairs by unit operations. The remaining matrix is identity minus the shear. Thus the degree-one cokernel is $\mathbb Z\oplus\mathbb Z/(8r)$. Reversing the orientation preserves the Smith data and changes the marked discrepancy's sign. This local system encodes the chosen unwrapping.
2. **Preserve the boundary maps.** Use the [LIV regular transmission complex](campaign54_branchtransmission.md#an-actual-transmission-domain) over the reals with coefficient orders zero through two on separate channels. For either evaluation matrix $E$, its degreewise tensor with the identity intertwines $J,S$ since they act on the other tensor coordinate. Thus the image relation is preserved, as required by [Theory 321](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory321-rdic.md#L71-L88). With Euclidean endpoint metrics the two squared losses are $16/20=4/5$ and $16/4=4$. Tensoring with the closed vector $(0,1,1)$ yields $8/5$ and $8$. The channels are independent endpoint values. Realizing them as derivatives of one physical section would require a continuous higher trace on a specified domain.

The spiral supplies observations. The formal radius, extension at zero and admissible functions were choices. In particular removing radius from the spatial algebra can identify opposite rays as two algebraic lines. Any sheaf comparison must specify the base, overlap arrows and their compositions, attachments, conductor and compatibility with the actual readings, following [Theory 317](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory317-psrdic-sector.md#L7-L18). The [synthetic arithmetic comparison](campaign54_cohomology.md#what-the-sources-already-establish) needs its own coefficient categories, lengths and realization maps. These finite checks provide no such identification.

For LV, test which physical readings still descend when one or two rays arrive, then return the resulting new obstruction supports to the [continuation](campaign54_insertions.md) and reader problems. The pilot checked 16,640 physical positions, 52,224 Newton entries and 144 six-site lists. Replay with `python -B -m composition.lv_pilot.rays` and `python -B -m unittest test_lv_rays`.
