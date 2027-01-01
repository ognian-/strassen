# The third law and the last useful reading

[Joint 4](campaign63_plan.md) · [Prediction](campaign63_aperture_forecast.md) · [Measured baseline](campaign62_aperture.md) · [Octonion products and real calendar](sixtythree/aperture.py) · [Frame maps and optimal purchases](../artifacts/campaign63/aperture.json)

**Exactly three distinct laws can hide a common quaternion in the following family.** All two-history experiments, even with both full multiplications up to a shared allowed change of frame, can agree. One ordered return distinguishes the two outcomes. With **four or more distinct laws** the pair measurements alone already decide whether one quaternion works for all. The reverse implication uses the geometry of the rank-one matrices of the quaternion lifts. Neither a count of the unknown parameters nor the individual heat spectrum gives that result.

## Keep the interval, change the product

Use the [LXI boundary family](campaign61_aperture_transport.md) and [LXII three intervals](campaign62_aperture.md). Keep the unit, Euclidean norm, $H=\langle 1,e_1,e_2,e_3\rangle$ inside the actual Cayley multiplication, the distinguished doubling generator $\ell=e_4$, and
$$
 F(a,b)=(a,-b),\qquad (a,b)\in H\oplus H .
$$
The edge is the native angular shift by $1/3$ times $F$. The action of the three-edge return is $F$ itself. At each law require an $F$-stable unital subspace containing $\ell$, closed under the product. Require the restrictions of the laws to coincide on **the same operands**. In the interval problem install this subspace on the chosen common free sector of measure $1/4$. The new mark is a line with sign transport. It need not supply a nonzero **parallel vector** fixed after one circuit. If only such vectors are allowed, they lie in $H$ and all the laws below already agree there. Over six edges every transported vector returns unchanged.

For $R\in SO(3)$ write $R$ also for the quaternion automorphism fixing the real coordinate. Pull back the historical product by $(a,b)\mapsto(Ra,b)$. In the table convention this gives
$$
 (a,b)*_R(c,d)=(ac-R^{-1}(\bar d b),\ d R(a)+ b\overline{R(c)}).
$$
All individual laws are octonion products. They have the same $F$ and $H$ projectors and every ordinary multiplication within $H$ agrees. Orthogonal conjugation preserves the individual commutant traces when the controls are transported with the law. In our explicit comparison only signed permutations of the three ordinary axes are needed. The measured base, trace and angular shift, transverse operator, and boundary operator are held fixed. In particular one may retain the LXII numerical family with sector trace $t_0$, Hausdorff dimension $1+\log 2/(-\log\rho)$, counting exponent $1+\log 2/\log b$ and identical heat at all times. This comparison does not fix marked off-plane multiplication matrices. The common subalgebra below is an additional client on the free sector. Its projector need not commute with the entire unrestricted octonion multiplication algebra.

## A common axis is necessary and sufficient

Write $W=U\oplus V$ by $F$ stability, $U,V\subset H$. Multiplying $(a,0)$ by $\ell$ and then multiplying $(0,b)$ by $-\ell$ shows $V=R_i U$ for each installed law and $R_i|_U=R_0|_U$ for every $i$. Thus
$$
 U\subseteq C=\bigcap_i\operatorname{Fix}(R_0^{-1}R_i).
$$
Conversely $C$ is a subalgebra and the displayed product on $C\oplus R_0 C$ is the same for every law. This is the unique largest common object for the prescribed mark. When at least two rotations are distinct, $C$ is a complex line algebra if all nonidentity relative rotations have the same axis, and is real otherwise. Thus the maximum mixed subalgebra has real dimension four or two. Any pair of distinct rotations gives four.

A physical relative map is available via two ordered right multiplications,
$$
 X_{ij}(a)=(a *_j \ell)*_i(-\ell)=R_i^{-1}R_j(a)\quad (a\in H).
$$
Here and below take traces on $\operatorname{Im}H$. Under the allowed frame $(a,b)\mapsto(Aa,Bb)$ with $A,B\in SO(3)$ the labels transform by $R_i\mapsto B R_i A^{-1}$. On one pair, equality of $\operatorname{tr} X_{ij}$ is sufficient for such a simultaneous identification. First conjugate the two relative rotations, then choose $B$ to identify the first label. This keeps both $F$ and $\ell$.

## Where the third bit is needed

Pick unit quaternion lifts $q_i$ for the rotations by conjugation. Changing either lift sign does not change
$$
 M_{ij}=\frac{1+\operatorname{tr} X_{ij}}4
       =\langle q_i,q_j\rangle^2
       =\langle q_i q_i^T,q_j q_j^T\rangle_{\rm Frobenius}.
$$
The middle identity follows by rotating the imaginary space with the relative unit quaternion of real part $\langle q_i,q_j\rangle$. Left multiplication by $q_0^{-1}$ sends a compatible family to the unit circle in the span of $1$ and one imaginary axis, and the converse holds. Hence compatibility is equivalent to real span of the lifts of dimension at most two.

* Remove repetitions using $M_{ij}=1$. Up to two distinct labels always admit a common marked quaternion.
* At four or more distinct labels compatibility is **equivalent to $\operatorname{rank}M\le3$**. In a plane the symmetric squares span at most three dimensions. In the converse direction three independent lift vectors give three independent projectors. If those spanned all projectors, transform the three vectors to the first three coordinate vectors by one invertible map. Congruence sends their projectors to coordinate projectors. A rank-one matrix in this span is on just one of these three lines. A fourth distinct projector is impossible.
* At three distinct labels put $a,b,c$ equal to the three unsigned inner products. Their ordinary Gram determinant is $1-a^2-b^2-c^2\pm2abc$. If $abc=0$ the decision is already known. Otherwise both outcomes for the common quaternion occur precisely when $1-a^2-b^2-c^2=2abc$. Then one determinant vanishes and the other is positive. Both sign patterns give actual unit vectors by positive semidefiniteness, since the two-by-two minors are positive. If the condition fails, only one of the outcomes is possible on realizable data.

After fixing pairwise data there is only one possible missing sign, the product of the three signed inner products. A physical measurement is $\operatorname{tr}(X_{01}X_{02})$. Orient both lifts against the first so that $a=\langle q_0,q_1\rangle,b=\langle q_0,q_2\rangle$ are positive. The real part of the composed quaternion is $2ab\mp c$. The two traces differ in absolute value by $32abc$. Thus one binary comparison suffices. The experiment evaluates each multiplication in order. Even though the trigonometric calculation occurs in an associative group, the product it tests is the transported octonion law.

## Actual operands, erasure and a fourth reference

Choose the cyclic coordinate permutation $R:e_1\mapsto e_2\mapsto e_3\mapsto e_1$ and $S=\operatorname{diag}(-1,-1,1)$. Compare the two labelled triples
$$
  (I,R,R^{-1}),\qquad (I,R,SR^{-1}S).
$$
Every distinct pair has relative trace zero. The first has a common axis $(1,1,1)$, the second has none. The [archive](../artifacts/campaign63/aperture.json) gives all nine signed-permutation frame matches covering two named laws, verifying each on the actual eight-by-eight multiplication table. There is no single frame matching all three. Every order of the three positions gives ordered return trace 3 in the first case, $-1$ in the second.

For a frame-independent binary test one may even use only two perpendicular unit operands in the imaginary plane of choice. For the identity the sum of their diagonal readings is two. For a half-turn with unit axis $v$ it is $2\|P v\|^2-2\le0$, with $P$ projection onto the test plane. One operand cannot give a uniform separation under an unknown frame. A half-turn can fix that operand. Erasing one law before measurement reduces these records to indistinguishable pairs. Losing one scalar afterwards is harmless with two separately transmitted return traces on different orders. This comparison assumes a frame may be changed once per surviving experiment. Fixed raw coordinates at two of the positions would be stronger data.

Reverse the construction by introducing an **independently marked fourth law**, the half-turn $D$ about $(1,1,1)$. Its pair traces against the three original laws are
$$
 (-1,2,2),\qquad (-1,2,-2/3).
$$
The actual fourth measurement now resolves the decision even using only pairs. An arbitrary fourth direction could change the subject. The rank criterion addresses common compatibility of *all* the displayed laws, and this particular fourth preserves the original two decisions.

## A common pointwise product can fail to supply a continuous generator

There is a second distinction on the underlying circle. Take labels $I$ and the half-turn $2v(t)v(t)^T-I$ with $v(t)=(\cos(3\pi t),\sin(3\pi t),0)$. These matrices are smooth and invariant under $t\mapsto t+1/3$. They preserve the same $F$ and give a common quaternion bundle at each position. The common imaginary axis inside $H$ has projector $v v^T$. A real continuous unit generator there would have to be a locally constant sign times $v(t)$ on the universal cover. The sign cannot compensate for $v(t+1)=-v(t)$. A fixed axis gives exactly the same two-law relative trace, yet admits a global choice. The obstruction disappears on each open cut interval and is lost on passing to measurable frames. It concerns a generator of a prescribed line. The projector and product bundle themselves exist smoothly. The underlying heat and trace under comparison are those of the fixed measured system, without adding derivatives of the unknown multiplication as new observed fields.

## Paying for the late answer at the moving point

Use the [physical 55 calendar](campaign62_aperture.md#one-false-niven-reply), one primitive point, fixed purchases, the original one-error budget and the stable sector chosen at date five. Couple the old hidden action $u=0,1$ to the first or second triple. At the final date require the width, the same sector still legal, and the common-product decision. At unit multiplicity convention $e=0$ the results are as follows. Bills count the Niven purchases. The two trace rows also pay **one ordered comparison**, specifically four right multiplications per test operand and one binary transmission. This is a separate resource.

| Additional answer after date five | Earliest date and Niven bill | First minimum through 18 |
|---|---:|---:|
| None | 11 at 30 | 17 at 26 |
| Trusted trace bit | 10 at 22 | 13 at 18 |
| Trace bit subject to the same possible lie | 10 at 27 | 17 at 22 |
| Trusted, must replace the last ordinary slot | 11 at 22 | 14 at 18 |
| Subject to error, must replace the last slot | 11 at 27 | 18 at 22 |

The second and third rows work either with a second lane on the last date or with a vacant ordinary slot after the fifth. In the latter case date six already works. The last two controls remove that timing right. All calendars are optimized over the actual ordinary options at every date. For each count of $A,B,C,D$ probes cap the count at three since a single error cannot obscure a triplicated bit. First require a common stable choice over every received prefix. Keep the cheapest realizations at each count and reserved date. The new row is the parity mask 4 on the eight physical histories. Intersect the actual actions over the entire radius-one ball of each final observation, with corruption of that row allowed only in the damaged cases. The stable prefix can coexist with the final decision because it was safe at every surviving history's optimal width. One error total is used, including the prefix. The archive retains the paid schedules and intermediate price changes.

The [knot continuation](campaign62_movement_knot.md) motivates distinguishing authorization to change the next probe from a reading that resolves the unknown. The ordered return here is a physical reading. It does not import a controller bit from a different instrument. Conversely the triple example supplies a test to any proposed early decision based on two-chart labels. Delete one input **before** the ordered product, then compare that loss with deleting the final scalar after redundant orders were evaluated. The two losses have different consequences even when all individual and pairwise charts have been retained.
