# LXIV · An erased swap with two different gains

[Predictions](campaign64_calibrations.md#forecasts-before-the-new-tests) · [The marked quartic and its transport law](campaign63_ruler.md) · [Exact checks](sixtyfour/ruler.py) · [Witnesses](../artifacts/campaign64/ruler.json)

Keep the four distinct finite labelled complex roots, the same monic binary polynomial, the normalized mark and the ordered, independently restarted loops of LXIII. The motion service exchanges labels along legal paths in the fixed-sum hyperplane. Its path, polynomial and coefficients are hidden. We pay for one **transposition** and read the numerical moment on return. A common nonzero gain can be calibrated once by the original moment. With a different unknown gain at each reading only the line through the returned moment is available. The task is to recover all four labelled roots.

| Observation | Preselected | Preselected with one announced loss | Adaptive | Adaptive with one announced loss |
|---|---:|---:|---:|---:|
| Common gain, all quartics | 5 | 6 | **3** | **4** |
| Drifting gain, exclude even quartics | **5** | **6** | 4 to 5 | 5 to 6 |

The upper bounds use no repeated purchases. At drifting gain we can also recognize the even exception. On that exception even every permutation can fail, as on the two older rivals with magnitudes $1,6$ and $2,3$. Thus one missing swap does not increase the price of drift on a fixed list off this exceptional family. Drift does cost at least one purchase if the next address is chosen from the replies. None of the minima below prices a general permutation as one operation.

## Two incident absolute readings leave at most two possibilities

Write $M=(0,1,0)$ and
$$
 v_i=(1,r_i,r_i^2)/P'(r_i),\quad A_i=r_i(r_i-\sum r_j),\qquad
 X_{ij}=M+(A_j-A_i)(v_i-v_j).
$$
We use $\sum v_i=0,\ \sum A_i v_i=M$, independence of any three vertices, and the cone $Q(x,y,z)=y^2-xz=0$ with polar form $B$ normalized by $B(v,v)=Q(v)$.

Buy swaps 01 and 02. If the first gives $M$, the last two roots are $b,-b$ and the first two are $u,v$. Then
$$
 X_{02}-M = \frac{v-b}{(u-v)(u+b)}(1,u,u^2)-\frac1{2b}(1,b,b^2).
$$
Adding back the last term and imposing the cone gives a quadratic in $b$ after multiplication by $b$. It is nontrivial. Otherwise both exterior coordinates of $X_{02}-M$ vanish, forcing $u^2=b^2$. Each possible $b$ gives $u$ by a coordinate ratio and then $v$ by an invertible linear fractional equation. Interchange labels 1 and 2 when the second swap gives $M$. Two incident swaps cannot both give $M$.

In the other case put $D=X_{01}-M,\ E=X_{02}-M,\ d_j=A_j-A_0,\ p=d_2/d_1,\ t=d_3/d_1,\ x=d_1 v_0$. The known $D,E$ are independent with nonzero $Q$. In this scale the remaining vertices are $x-D,x-E/p,C-3x$ with $C=D+E/p$. The cone equations imply
$$
 2B(x,D)=Q(D),\quad 2B(x,E)=Q(E)/p,\qquad
 p^2 Q(D)-p B(D,E)+Q(E)=0 .
$$
For the last equality use $Q(C)=6B(C,x)$. The known vector
$$
 H=M+D+E=(1+p-3t)x+tC
$$
controls the remaining multiplicity.

* If $H$ belongs to the plane of $D,E$, then $1+p=3t$ since $x$ is outside. Read $p$ from the ratio in $H=tC$, or take $p=-1$ if $H=0$. The two polar conditions leave a line for $x$, meeting the cone at most twice. A whole line on the cone would pass through the origin, excluded by $Q(D)\ne0$.
* Otherwise each candidate $p$ gives at most one $x$. Two distinct candidates for this **same** $p$ would differ by a vector perpendicular to the plane. If the perpendicular is isotropic, the cone condition already fixes $x$ uniquely since $x$ is outside the plane. Otherwise the plane is nondegenerate and the two candidates are reflections. Project $H$ onto the plane. Its coefficient of $t$ is the projection of $C-3x$, which cannot vanish since this nonzero null vector cannot be purely normal. Thus $t$ is the same in both reconstructions. The nonzero perpendicular component of $H$ now fixes $x$ as well.

Reject spurious candidates by substituting the actual roots obtained by coordinate ratios. The [five-swap theorem](campaign63_ruler.md#exactly-five-fixed-transpositions-recover-arbitrary-labelled-roots) implies that two different survivors disagree at **at least two** of the remaining addresses. Buy any one distinguishing swap. If it is lost, buy the other. If there was an earlier loss, complete a pair of surviving adjacent swaps first. These choices cost three successful replies in every case.

For necessity answer the first swap 01 with $M$. An opposite second swap still allows every even example. For an adjacent swap use the two [old triples](campaign63_ruler.md#three-star-readings-usually-suffice-and-one-adaptive-return-always-does) on $(28,-7,14,-14)$ and $(13,-52,26,-26)$, relabelled through 01. Both give $M$ and the same absolute second reading. This proves the adaptive lower bound. Erasing the first reply proves its one-loss version.

## Projective geometry from the two exterior coordinates

Now retain only the direction of each $X_{ij}$. Write $v_i=(p_{i,x},y_i,p_{i,z})$, with planar projection $p_i$. Up to a common scale the affine dependence among these four points is $a_i=A_i-\frac14\sum A_j$. Their centroid vanishes. The points span the plane, since the four vertices span three dimensions. In particular

* a triple is collinear exactly when its omitted coefficient is zero,
* $p_i=p_j$ exactly when the other two coefficients are both zero,
* the projected reading is zero exactly when $a_i=a_j$ or $p_i=p_j$.

These statements include the multiplicities. Equality of two weights means that the opposite roots sum to zero. Two equalities force the even case since zero edges form a matching. Two vanishing centered coefficients likewise form an equal pair, with the **other** projected pair coincident. These are different exceptions.

When the projected reading is nonzero it supplies the direction of $p_i-p_j$. Once those differences have been reconstructed to a common scale, multiply the observed projective vector by the unique scalar giving these exterior coordinates. Its middle coordinate is
$$
 l_{ij}=y_i-y_j-\frac{c}{a_i-a_j},\qquad c=\sum a_i y_i\ne0 .                 \tag{1}
$$
This works for any common scaling of the vertices and any scaling of their affine dependence. We will recover the middle coordinates in the same scale as the planar coordinates. Then $r_i=y_i/p_{i,x}$. In the proof fix the erased edge at 23, without loss of generality.

### A repeated weight or two coincident projections

First handle the presence of a zero projected reading. If 01 and 23 would both have zero projection, either the quartic is even or exactly one of the pairs has coincident projections. The four crossings are all nonzero. On the even case opposite crossings are parallel in pairs, with two distinct directions. In the coincident case the parallel pairs are adjacent, sharing the same endpoint **outside** the coincident pair. Three crossings suffice to distinguish these patterns. Even if 23 was erased and only 01 appears zero, the pattern diagnoses this situation. Parallelism of both adjacent pairs forces a coincidence by the collinearity criterion. Parallelism of both opposite pairs makes the quadrilateral a parallelogram, so its unique affine dependence has two pairs of equal weights. If a crossing is erased instead, the two observed zeros already force one of these patterns.

Suppose $p_2=p_3$. Thus $a_0=a_1=0$ and $a_2=-a_3$. Normalize $p_0-p_2$ arbitrarily and use the two observed crossings from 0, exchanging 0 and 1 if necessary. Since $y_2=-y_3$, equation (1) gives $l_{02}=y_0-y_3$ and $l_{03}=y_0-y_2$. These recover $y_0,y_2,y_3$ and hence $y_1=-y_0$. The remaining crossing from 1 now has known middle coordinate, either $-l_{02}$ or $-l_{03}$, determining the other planar difference in the same scale. Neither middle coordinate is zero. Otherwise all four $y_i^2$ would agree, nonzero as $v_2,v_3$ are distinct. Then $p_0,p_1$ and their midpoint $-p_2$ would be three different collinear points on $xz=y_2^2$, impossible. The centroid finishes reconstruction.

In the remaining case let 01 be the sole equal-weight pair, so $a_0=a_1\ne0$, relabelling the loss as necessary.

* If a crossing is missing, say 03, the noncollinear triangle 123 fixes its vertices up to scale and translation. Point 0 lies on the observed line through 2 and its midpoint with 1 belongs to the line through 2 and 3 by the affine relation. These determine 0 since triangle 023 is noncollinear. The centroid fixes translation.
* If 23 is missing, take $d=A_2-A_0,\ e=A_3-A_0$. The four full crossing vectors are $d v_i+e v_3,\ e v_i+d v_2$ for $i=0,1$. They have a unique dependence up to scale. The determinant of $X_{02},X_{12},X_{03}$ in the basis $v_0,v_1,v_2$ has magnitude up to sign $d(d-e)^2\ne0$. Their four exterior projections, divided by $d,e$ respectively, must close the quadrilateral. This is also a dependence of the **full** vectors, since the two differences within each pair after division are both $v_0-v_1$. Thus the observed rays determine the four oriented planar differences in a common scale.

For the first case (1) has a unique solution. For the difference of two solutions let the changes be $\delta_i,\sigma$ in $y_i,c$. As $a_0=a_1$, the common neighbor 2 forces $\delta_0=\delta_1$. On both cases this then gives
$$
 \sigma=(a_2-a_0)(\delta_2-\delta_0)+(a_3-a_0)(\delta_3-\delta_0)=2\sigma,
$$
so all changes vanish using $\sum\delta_i=0$.

### Five nonzero exterior readings with two triangles

If triangles 012 and 013 are both noncollinear, their five directions suffice to draw the entire planar configuration by joining them along 01. Again solve (1). If $\sigma\ne0$, then
$$
 \delta_i-\delta_j=\sigma/(a_i-a_j)
$$
on the five measured edges. Replace all $a_i$ by their translates and common multiples so that $a_0=1,a_1=-1$, rescaling $\sigma$ accordingly. Summing around each triangle forces $a_2^2=a_3^2=-3$. On the other hand
$$
 4\sigma=\sum_{i<j}(a_i-a_j)(\delta_i-\delta_j)
         =5\sigma+(a_2-a_3)(\delta_2-\delta_3).
$$
If $a_2=a_3$ this is impossible. Otherwise the last term equals $3\sigma$ by substitution using neighbor 0. This rules out a nonzero change and finishes the two-triangle case.


### The exceptional collinear triangle

It remains possible that $p_0,p_1,p_2$ are collinear even though every measured projection is nonzero. Then $a_3=0$. The triple 013 is noncollinear. Fix a scale on that triangle and put
$$
 D=p_1-p_0,\quad F=p_3-p_0,\quad p_2-p_0=tD,\quad
 a=(t-1,-t,1,0).
$$
Here $t\notin\{-1,0,1/2,1,2\}$ because of the five nonzero readings. Put $l_{02}=t\alpha,\ l_{12}=(t-1)\beta,\ l_{01}=\gamma$. These three Greek letters are known even before $t$ is known. Write $\Delta=\alpha-\beta$. Substitution of (1) into $c=(t-1)(y_0-y_2)-t(y_1-y_2)$ and the sum around triangle 012 gives
$$
 (t^2-t+1)c=-t(t-1)(t-2)(t+1)\Delta,\qquad
 \gamma-\beta=\frac{t(2-t)}{2t-1}\Delta .                                  \tag{2}
$$
This takes the ambiguity down to two candidates, but solving (1) alone need not select a root. The cone of the **original vertices** supplies an independent compatibility test.

Write $L=(1+t)/3,\ \lambda_i=i-L$ for $i=0,1$ and $\lambda_2=t-L$. Let $p_i=q+\lambda_i D$ on the triple, so $p_3=-3q$. The $\lambda_i$ sum to zero. Put $m=2(t^2-t+1)/9,\ k=c/[t(t-1)],\ P=\lambda_0\lambda_1\lambda_2$. Interpolation in the three $\lambda$'s expresses
$$
 y_i=s+u\lambda_i+k(\lambda_i^2-m),\quad y_3=-3s,\quad
 u=k(2t-1)/3-\gamma-c/(2t-1).
$$
Indeed the quadratic coefficient follows from $c=\sum a_i y_i$, and the linear one from $y_0-y_1$. For the planar form $N(x,z)=xz$ with polar form $J$, $N(q)=s^2$. The polynomial
$$
 (s+u\lambda+k(\lambda^2-m))^2-N(q+\lambda D)
 =(\lambda^3-3m\lambda/2-P)(k^2\lambda+2ku)
$$
has the indicated factorization by its three known zeros and two leading coefficients. Therefore
$$
 2ms=km^2+2uP,\quad E=N(D)=u^2+2ks-mk^2/2.
$$
Since $4p_0=-F-(1+t)D$, the same fixed planar triangle also requires
$$
 J_0=J(D,F)=(1-t)E-2(y_1^2-y_0^2),\quad
 K=N(F)=16y_0^2-2(1+t)J_0-(1+t)^2 E.                                    \tag{3}
$$

For $\Delta\ne0$ rescale the entire configuration so that $\Delta=1$. Then $m\ne0$. All quantities in (3) are now determined for each candidate $t$. The other root in (2) is $t'=(t-2)/(2t-1)$. Write $[R]=R(t)-R(t')$. Substitution gives
$$
 \left[K\right]+\frac{2t(t-2)}{2t-1}[J_0]
 =\frac{-8t(t-2)(t-1)(t+1)\gamma}{(2t-1)(t^2-t+1)}.
$$
Thus agreement would force $\gamma=0$, but at zero
$$
 [J_0]=
 \frac{-2t^2(t-2)^2(t-1)^2(t+1)^2}{(2t-1)^3(t^2-t+1)}\ne0.
$$
These are ordinary rational identities. The [companion calculation](sixtyfour/ruler.py) keeps the common-denominator checks separately from the sample quartics.

For $\Delta=0$, (2) implies $t^2-t+1=0$. Then $m=0,\ u=0$ since $P\ne0$, and $c=-k$. Formula (1) gives
$$
 l_{03}=4s-2kt/3,\qquad l_{13}=4s-2k(1-t)/3 .
$$
For each choice of $t$ these determine $s,k$. Agreement on the other choice $1-t$ would send $k$ to $-k$ and $s$ to $s-k/6$. Equality of $E=2ks$ forces $s=k/12$. But then $J_0=k^2(3t-1)/6$ changes. This disposes of the last exceptional pair. Thus any five projected transpositions suffice off the even locus.

### Necessity and adaptive control

The [old ambiguity on two adjacent omissions](campaign63_ruler.md#three-star-readings-usually-suffice-and-one-adaptive-return-always-does) uses two noneven quartics with equal **absolute** readings. For disjoint omissions keep 01,23,02,13. Use $(28,-7,14,-14)$, for which $A_0=A_1$ and $p_2=p_3$. The readings at 01 and 23 both project to the line of $M$. Exchanging labels by $(02)(13)$ preserves the other two readings exactly while interchanging the first two projective readings. This gives another noneven ordered quartic. It proves the five-purchase lower bound and hence the six-purchase lower bound with one erased transposition.

For an adaptive lower bound answer the first swap 01 with the ray of $M$. If the next is 23, any third crossing remains ambiguous by the disjoint-omission example after relabelling. Otherwise suppose the next is 02 and reply by the above balanced example. For a third swap 13 or 23 use the same disjoint-omission ambiguity. For 03 use the old pair of examples. For 12 exchange labels by $(02)(13)$ on **both** old examples. This keeps 02 unchanged, interchanges the two constant rays and changes the ambiguous address 03 into 12. Thus three adaptive purchases cannot suffice. Repetition adds no information in any of these lower bounds. We leave the four versus five adaptive question at drifting gain open.

**Return.** A lost absolute reading can be recovered by addition of the other five. With independent scales this operation is inadmissible. Two projected triangles often replace it, but a collinear triangle requires the cone equation of the original root representation. Conversely, observing just which directions coincide detects an exceptional equation of the original geometry. A reciprocal pair of zero projections with adjacent parallel crossings detects a repeated projection, while opposite parallel crossings detect the even family. This distinction already changes which address must be bought after two replies. The paid experiments require neither a choice of coefficients for a new marking nor a test of a conjecture on unrestricted cohomology.


**Independent checks.** At $(-6,-5,-2,-4)$ the exceptional triangle gives $t=4/11$, $\Delta=-341/5040$ and different $J_0$ values for the two possibilities. The rational identities in that case are also tested by interpolation at 101 values of $t$ and three values of $\gamma$. In each entry (3), a denominator dividing $(t^2-t+1)^4(2t-1)^2$ suffices, with numerator of degree at most 18 in $t$ and two in $\gamma$, by direct degree counting above. Substitution of the other fractional-linear root gives numerators and denominators of degree at most 18 after clearing the substitution denominator. Even the combined identities therefore have degree below 101 after clearing the displayed additional factors. These checks cover algebra in the cone calculation. The deduction for arbitrary roots is by the case argument.

## Announcing the inverse budget after a tangent purchase

[Precision at one site](campaign63_ruler.md#an-early-phase-with-unannounced-role) · [Two physical contacts](campaign62_displaced.md) · [Earlier interval proofs](campaign61_displacedphase.md#why-allowing-local-choices-introduces-a-new-contact) · [Rational designs and receipts](../artifacts/campaign64/ruler.json)

Use the original nine sites, two fixed primaries, two additional rational half-angle tangents per site, both signs and the one-error local tariff. Retain the upper endpoint of each LXI one-error bill under either one or two deletions. A common additional tangent is purchased per site before knowing the sign, the other after. Either may take either role. Charge the largest absolute numerator or denominator over **all** additional tangents in reduced form. The other budget is the integer ceiling $B$ of the largest inverse charge
$$
 I(x,y)=\frac{(1+x^2)(1+y^2)}{2|(x-y)(1+xy)|}
$$
on any pair on any site.

The exact common height is
$$
 \begin{array}{c|c|c}
 B &\text{least height}&\text{early tangent on } b\\ \hline
 B<140805 & \text{infeasible}&\\
 140805 &2112082&2112082/2112067\\
 B\ge140806 &501461&140806/140805.
 \end{array}
$$
The second displayed tangent is a witness throughout the last interval. To see the lower bound there, only use the **bill**, leaving $B$ unrestricted. On $b$ at least one of the purchased directions for each sign must occupy its contact interval below $-1$ by the original inequalities. Magnitudes in those intervals lie strictly between the respective neighbors

| Sign | Left | Right | First possible magnitude |
|---|---:|---:|---:|
| $-$ | $217558/64153$ | $19581/5774$ | $237139/69927$ |
| $+$ | $455992/248309$ | $45469/24760$ | $501461/273069$ |

Each bounding pair has determinant one in absolute value. An integral point strictly between the rays has both basis coefficients positive integers, so its numerator and denominator are at least the two sums. The two mediants in the table pass the actual bill. Use their negatives as the late purchase on $b$. For the other late purchases round the earlier rational $u$ to the nearest fraction with denominator at most $25000$ if $|u|\le1$ and at most $8333$ otherwise. Keep all earlier $w$ off $b$. The [two replays](sixtyfour/ruler.py) use the full signed coordinate tables and check all local pairs, guards and the outward rounding margin. At $B=140805$ the previous necessary bound at the controlling early site already forces 2112082. This time every other site's required precision fits the same budget.

**Decision before the second input.** Offer just $(140805,2112082)$ and $(140806,501461)$ as the possible inverse and height budgets. Both are attainable. No common early purchase handles both since the first requires an early tangent on $b$ exceeding the second height. Thus one bit before installation is necessary and sufficient. If the two choices can instead be installed as alternatives, exactly one extra early tangent at that one site suffices, charging only the selected tangents against the revealed height. Charging every stored tangent to that height would defeat this option. The reverse test replaces each tight initial bound by its rounded contact while keeping every late coordinate fixed. The resulting two valid invoices isolate the early inverse constraint as the source of the decision. Coincident ceilings or common surviving addresses alone do not ensure common rational implementations.
