# LVI pilot · Returning to a point and returning to a frame

[LV closed visits](campaign55_holonomy.md) · [Guarded comparison](campaign56_guardlength.md) · [Exact calculation](lvi_pilot/transport.py) · [Checks](../test_lvi_transport.py) · [LVI plan](campaign56_plan.md)

**One common octonion connection gives different returns on the two LV paths.** On the first path every vector returns. On the second only four real dimensions return after one lap, and all eight return after two. The quadratic orbit can have identical real part and norm at every visit. One extra quadratic step with a specified bracketing distinguishes the endpoints. Reassociating one triple erases that distinction.

## What literal squaring can see

Use the real octonions with $e_0=1$, the Euclidean scalar product and $G_2=\operatorname{Aut}(\mathbb O)$ as in [Baez, §4.1](https://math.ucr.edu/home/baez/octonions/node14.html). For $x=r+u$ with $u$ imaginary, $u^2=-\|u\|^2$. Thus the literal update with $c_j=s_j+v_j$ is
\[
           (r,u)\longmapsto (r^2-\|u\|^2+s_j,\ 2ru+v_j).
\]
Changing $v_j$ can take the orbit outside the first quaternion subalgebra. Still, the entire recurrence commutes with **every** simultaneous orthogonal change on the imaginary space, including changes outside $G_2$. With transports $g_j$ between visits use $x_{j+1}=g_j(x_j^2+c_j)$. Pull each $c_j$ back along the accumulated transport to the starting fibre. There the same formula applies. Every imaginary iterate is a real linear combination of the initial imaginary vector and these pulled-back inputs. Their Gram matrix determines all scalar and norm trajectories, by induction.

For example, exchanging $e_3,e_4$ preserves this experiment even though it takes the triple $(e_1,e_2,e_3)$ to $(e_1,e_2,e_4)$, changing the squared associator norm from zero to four. A bare square cannot inspect that difference. An extra multiplication or a parameter defined from an oriented triple can supply it. For imaginary $a,b,u$ the form $\varphi(a,b,u)=\langle ab,u\rangle$ and the vector $[a,b,u]=(ab)u-a(bu)$ are separate observations.

## A common physical connection

Follow [the LV path](campaign55_holonomy.md#the-first-collision-up-to-cyclic-shift) on the cylinder $x\bmod 4$. Each block visits $(0,0),(1,0),(1,2),(3,0),(4,0)$ for A, replacing $(1,2)$ by $(3,2)$ for B, translated by $4j$. Close along the baseline. Use the same upward cuts from $(3/2,1)$ and $(5/2,1)$ for both words. A crosses the first cut on the descent, B the second on the ascent, both at height $3/2$. Across each cut left to right apply the corresponding column action below. Use inverse transport backwards and identity elsewhere. The row lists signed images of the seven imaginary units.

| Cut | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|
| $A$ | 1 | 2 | 3 | 5 | −4 | 7 | −6 |
| $B$ | 1 | 4 | 5 | 2 | 3 | −6 | −7 |

Use the [Theory 315 convention](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory315-rdic.md) for all three Cayley–Dickson doublings,
\[
            (a,b)(c,d)=(ac-\bar d b,\ da+b\bar c).
\]
The [checker](lvi_pilot/transport.py) verifies multiplication preservation on all 64 ordered basis pairs for each signed permutation. Bilinearity and invertibility give automorphisms. The disjoint cuts specify a flat local system on the punctured cylinder. This transport was chosen for the pilot. The geometry specifies which cuts it encounters.

Write $U=\mathrm{AAABBABB}$ and $V=\mathrm{AABAABBB}$. They use the same 33 LV labels with equal projected edge counts and equal cyclic velocity powers. Since $A^2$ negates exactly $e_4,\ldots,e_7$ and $B^2=I$, time-ordered multiplication gives
\[
 H_U=B^2 A B^2 A^3=I,\qquad
 H_V=(B A^2 B)A^2=\operatorname{diag}(1,1,-1,-1,-1,-1,1,1).
\]
Rotating a word conjugates its product by a prefix. Both products commute with $A$ and $B$, so the same answers hold on **all eight** LV pairs obtained by rotating the blocks while keeping the closing chord last. The two tables below apply to them as well.

The second return fixes the quaternion space spanned by $1,e_1,e_6,e_7$. On the integral basis, eliminating successive edge residuals leaves $H-I$ at the seam. For $V$ the cokernel is $\mathbb Z^4\oplus(\mathbb Z/2)^4$. Both residual matrices vanish modulo two. A second lap makes them equal integrally as well.

Changing chart at visit $j$ by $h_j$ changes a transition to $h_{j+1}g_j h_j^{-1}$. On a closed path $h_n=h_0$, so $H$ changes by conjugation. A connection made solely from chart differences $h_{j+1}h_j^{-1}$ would have trivial return. A nonidentity return preserves the multiplication law while moving the frame. The tests use nonconstant chart changes on physical sites, including one that changes the displayed diagonal. All marks at the seam transform by the same $h_0$.

## What a continuation can read

Start at $x_0=1/2+u_0$ and use the real constant $c=1/4+\|u_0\|^2$. The map $x^2+c$ fixes the entire sphere $1/2+u$ with $\|u\|=\|u_0\|$. Thus after each edge the state is precisely the transported initial state. The scalar time series agree on both paths. At the return compare to marks **installed at the base**. Transporting all marks along with the state instead preserves every reading below by equivariance.

**Orientation at fixed associator norm.** Take $u_0=e_4$, $c=5/4$. The returned states are $x=1/2\pm e_4$ respectively. Then $(e_1e_2)x=e_3/2\pm e_7$ while $e_1(e_2x)=e_3/2\mp e_7$. The associator has squared norm four in both cases. The oriented scalar $\varphi(e_3,\operatorname{Im}x,e_7)$ is $+1$ and $-1$. Adding $e_7$ to the first product yields squared norms $17/4,1/4$. Adding it to the second gives the reverse order.

**A genuinely bracket-sensitive quadratic step.** Take $u_0=b=e_4+e_6$, $c=9/4$, $a=e_1$. After $U$ the imaginary part is $b$. After $V$ it is $v=-e_4+e_6$. Append one of the following updates at the same seam,
\[
         F_L(x)=((ab)x)x+e_3,\qquad
         F_R(x)=(a(bx))x+e_3 .
\]

| Word | $\|[a,b,x]\|^2$ | $\|F_L(x)\|^2$ | $\|F_R(x)\|^2$ |
|---|---:|---:|---:|
| $U$ | 0 | $89/8$ | $89/8$ |
| $V$ | 16 | $57/8$ | $89/8$ |

Indeed $ab=e_5-e_7$, $(ab)b=a(bb)=-2e_1$, $(ab)v=-2e_3$ and $a(bv)=2e_3$. Thus the second associator is $-4e_3$. Before adding $e_3$ both outputs have squared norm $2(9/4)^2=81/8$ by multiplicativity. The left product is $(ab)x^2$ by alternativity. Its $e_3$ coordinate is zero on $U$ and $-2$ on $V$. On $V$ the right product adds $4e_3 x$, whose $e_3$ coordinate is two. This proves the table. The different update laws are explicit. No claim about the boundary dimension of a Julia set follows from these finite returns.

## What this adds to LVI

The [earlier periodic descent](campaign55_holonomy.md#exact-periodic-compatibility) priced a return through fixed vectors. Here a change of parentheses at one installed reader determines whether its norm can detect the return. Determine the fewest fixed marks needed for one bracketed quadratic reader to separate the two conjugacy classes, allowing a controlled orthogonal error in each mark. Predict when a new pair of equal-ledger words escapes that reader and test the prediction with common cut maps. In reverse, take the shortest separating bracket from that search and predict its first failure when marks can travel, the starting cut is hidden or one extra lap is compulsory. Keep the chart changes, the physical transports and the parenthesized updates separate.
