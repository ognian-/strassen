# Three and four moving vertices

[Study](campaign64_quartic.md) · [Prediction](campaign64_quartic_forecast.md) · [Two vertices](campaign63_quartic_glue.md) · [Old local meridians](campaign62_quartic_loops.md)

Take $r=3$ or $4$ different linear factors of $x_0^4+x_1^4$. On the Fermat quartic sixfold let their product define the central section. It consists of $r$ cones on the same smooth quartic fourfold $Y$. We use smooth members of a nearby family of degree $r$. Each vertex contributes a copy of the old integral local lattice $L$ of rank 729. Identify their links using the projective coordinates on $Y$ and the positive circle on the corresponding line. Let $R\subset L$ be the whole radical of rank 183.

**There is precisely one diagonal relation on these radicals.** The joint image in the middle homology of the smooth fivefold is primitive and has the integral presentation
$$
                 I_r=L^r/\Delta R .
$$
Its ranks are 2004 and 2733 respectively. A proper subset of the vertices gives a primitive *direct* sum. The predicted extra doubling of the parity loss at three fails. The three-vector block at all ends still misses exactly one bit, even at four ends. The geometry between the vertices now has positive genus. Reducing the proof to an invariant average of its smooth fiber would miss the primes dividing $r$.

## An actual comparison with a common interior

Write $P_r=\prod_{j=1}^r(x_0-\lambda_j x_1)$, with $\lambda_j^4=-1$, and $y=(x_2,\ldots,x_7)$. Use the section
$$
  P_r+s\tau_r(y)+\epsilon x_1^{r-2}\sum y_k^2+\epsilon^2 C(x_0,x_1)=0,
                 \qquad s>0,\quad\epsilon=s^{3/2},
$$
where $C$ is a binary form of degree $r$ with bounded coefficients. For $\tau_3$ take $\sum y_k^3$, and for $\tau_4$ take $\sum k y_k^4$ using the six distinct indices. The divisor $Z=\{\tau_r=0\}\subset Y$ is smooth. Proportional gradients in the cubic case would force all nonzero coordinates to coincide, and in the fourth-power case would force just one nonzero coordinate. Both contradict the equation of $Y$. The three-vertex central product uses $\mathbf Q(\zeta_8)$ since it omits one named root. The four-vertex central product is rational. The separate charts use the labelled roots, with no rationality assumption on an ordered path.

Away from small vertex neighborhoods project to the $y$ coordinates as in [the two-ended comparison](campaign62_quartic_loops.md#a-local-lattice-survives-globally). In a fixed large disk bundle in $\mathcal O(1)^{\oplus2}$ over $\mathbf P^5$, subtract the binary complementary factor times the section from the quartic equation. This leaves $\sum y_k^4+O(s)$ with the same bound on first derivatives. Solve normally for the nearby base $Y$. After smooth bundle identification the intervening piece is diffeomorphic relative to the labelled boundary components to
$$
 M=\{P_r(u,v)=-s\tau_r(y)\},\qquad
                  (u,v)\in\mathcal O_Y(1)^{\oplus2}
$$
in the fixed large disk. Indeed divide the equation by $s$ and interpolate the error $O(s^{1/2})$ in $C^1$ to zero. Near $Z$ the transverse base derivative stays onto, using local holomorphic frames. Away from $Z$, $\|(u,v)\|\ge c s^{1/r}$ on these levels and $\|\nabla P_r\|\ge c'\|(u,v)\|^{r-1}$ by distinctness of the factors. Thus the divided fiber derivative stays onto. At the outer cut each line is transverse to the sphere and this persists. Compact smooth triviality with boundary gives the comparison. Each cut on a central cone corresponds to a standard small distance from its vertex in the affine chart $x_1=1$. The cut maps to $Y$ on the model, with the positive circle parameter on that line factor.

The vertex family is smooth for the claimed choices of paths. In the chart $x_1=1$ eliminate $x_0$ near $\lambda_j$ and set $y=\sqrt\epsilon\,\xi$. Dividing the remaining equation by $\epsilon^2$ gives on compact sets
$$
 \sum \xi_k^4 -b_j\sum \xi_k^2-b_j C(\lambda_j,1)+o(1)=0,\qquad
 b_j=4\lambda_j^3/P_r'(\lambda_j,1)\ne0
$$
where the prime is the first partial derivative. In particular $s\epsilon^{r/2-2}\to0$ even at $r=3$. The error and its derivatives converge to zero. Put $\xi=\sqrt{b_j/2}\,\eta$. The limiting equation is the [old cube](campaign62_quartic_loops.md#the-chamber-edge-signs-and-faces)
$$
       \sum(\eta_k^2-1)^2=6+4 C(\lambda_j,1)/b_j .
$$
These $r$ parameters can be prescribed independently by interpolation. Choose the base value $1/2$ at all vertices, then vary any chosen one on the old ordered meridian paths, keeping the others fixed.

For completeness, after elimination the gradient of the local equation equals the Fermat gradient in $y$ plus $O(s|y|^{r-1}+\epsilon|y|)$ in a small fixed ball. On $|y|\ge A\sqrt\epsilon$ the error divided by $|y|^3$ is bounded by a constant times $s/(A\sqrt\epsilon)+1/A^2$ for $r=3$, and $s+1/A^2$ for $r=4$. Thus all possible critical points occur on the controlled scaled region. Large scaled spheres are regular cuts by transversality for the smooth projective Fermat leading form, also on the intermediate annuli by these bounds and the corresponding function estimates. Each regular perturbed local fiber has the Milnor lattice of the quartic cone. One can connect it inside the small regular deformation complement to the ordinary Milnor fiber, keeping the link identified outside. The ordered paths stay away from the limiting critical values and preserve the full cluster meridians even when individual critical points split. The scalar change of all six affine variables does not move the projective base of the limiting link, and its circle rotation preserves orientation. Thus the same marked radical in the scaled charts gives the common link identification. The maps of local lattices into the global one commute with transport along the paths by the inclusion of the cut families.

## The new handles and the ramified prime

Write $U=Y\setminus Z$ and $j:U\hookrightarrow Y$. We compute the boundary image in $H_5(M)$ over each field $k$, including the two exceptional characteristics. Over $U$ the fibers are compact connected oriented surfaces with $r$ boundary circles. Radial projection to the line of $(u,v)$ identifies the uncut affine fiber with a cyclic $r$-fold unbranched cover of $\mathbf P^1$ minus the $r$ roots. Each puncture lifts to one end, since $P_r$ has a simple zero there. This also proves connectedness. The Euler characteristic is $r(2-r)$ and the genus is $(r-1)(r-2)/2$. The monodromy is through scalar multiplication by $\mu_r$, using a local $r$-th root of the nonzero section to trivialize the equation and collars to adjust the cutoff. Over $Z$ the fibers are truncated unions of lines with a common point and are contractible.

Let $\mathcal L$ be the local system of fiber $H_1$ on $U$. Its boundary subspace is the constant system
$$
              B=k^r/k\mathbf1\ \hookrightarrow\ \mathcal L.
$$
Here each circle is positive in its line coordinate. The single relation is their sum by the oriented surface fundamental class, including the same sign at every puncture. Put $E=\mathcal L/B$. The genus makes $E$ nonzero. For $h=c_1(\mathcal O_Y(1))$, the required injection modulo the one ambient direction is expressed by
$$
 \ker\big[ H^4(U;B)\longrightarrow H^4(U;\mathcal L)\big]
                       \ \subseteq\ h^2 B.                         \tag{1}
$$
If the characteristic does not divide $r$, average a linear retraction over $\mu_r$. Otherwise $r$ is a power of that characteristic. The cyclic action is unipotent, so $E$ has a filtration with trivial one-dimensional successive quotients.

Over such a field multiplication by $h$ gives isomorphisms $H^a(U;k)\to H^{a+2}(U;k)$ for $a=0,1$, and an injection for $a=2$. In fact weak Lefschetz gives $H^1(Y)=H^3(Y)=H^1(Z)=0$ and $H^2(Y)=k h,\ H^2(Z)=k h|_Z$. In the Gysin sequence the relevant pushes of $1,h|_Z$ give $rh,rh^2$, both zero here. Thus $H^2(U)=k h$ and $H^1(U),H^3(U)$ are identified by residue with $H^0(Z),H^2(Z)$, compatibly with $h$. The square $h^2$ is nonzero even after restriction, by the same sequence and its unit value on a plane of $Y$.

We only need **surjectivity at one**, and **injectivity at two**. These two properties alone persist under extensions. For $0\to A\to D\to C\to0$, a class in $H^3(D)$ maps to one in $H^3(C)$ which lifts through $h$ from $H^1(C)$. Its connecting image in $H^2(A)$ is killed by $h$, so is zero. Lift to $H^1(D)$ and correct the difference by $H^3(A)$ using surjectivity there. A class in $H^2(D)$ killed by $h$ comes from $H^2(A)$, and after multiplying by $h$ that lift is a boundary from $H^3(C)$. Subtract the boundary of its preimage in $H^1(C)$ and apply injectivity on $A$. This proves both properties by induction. In particular $H^3(U;E)=h H^1(U;E)$. The connecting map for $B\subset\mathcal L$ commutes with $h$, so its image in $H^4(U;B)$ lies in $hH^2(U;B)=h^2B$. This proves (1).

## Why this computes all relations

Here are details on the passage from the open surface bundle to the compact piece. Use the cohomology Leray sequence of the proper projection $M\to Y$. Its only nonzero rows are $k$ and $j_!\mathcal L^*$ in degrees zero and one, by proper base change and the contractible special fibers. This stalk calculation can also be made by local compact triangulation of the proper map. The degree-one sheaf with zero stalk on $Z$ is extension by zero by the adjunction from $j_!$. Since $H^5(Y)=0$, dualizing over the field and using oriented duality on $U$ gives
$$
 H_5(M;k)\simeq
 H^4(U;\mathcal L)\big/\operatorname{im}
       \big(H_6(Y;k)\xrightarrow{d_2^\vee} H^4(U;\mathcal L)\big).
$$
Indeed $H_c^4(U;\mathcal L^*)$ and $H^4(U;\mathcal L)$ pair perfectly. For one boundary link the same formula uses $H^4(Y;k)$ and the dual transgression of the positive circle bundle, with image $k h^2$. The induced map on the numerator is restriction to $U$ followed by its boundary-circle inclusion. By naturality the image of $d_2^\vee$ for $M$ is the image of that same $k h^2$ from any one link. This also proves that the transgression cannot introduce a primitive relation.

The kernel of $H^4(Y)\to H^4(U)$ is contained in $k h^2$ by Gysin. Thus (1) shows that the map from the $r$ boundary groups into $H_5(M)$ has exactly the common diagonal kernel on $H^4(Y)/k h^2$. As before $H_5(K)\to L$ injects with primitive image $R$ equal to the radical, for each link $K$. Mayer–Vietoris now gives the claimed presentation over every field. The global smooth complete intersection has free middle homology. The integral diagonal relations therefore follow from the rational ones, and the quotient by $\Delta R$ is free. Injectivity over all prime fields proves that its image is primitive. This proof includes $r=3$ at three and $r=4$ at two, where there need not be a splitting of the fiber homology as boundary and handle modules.

## The false price prediction and two actual paths

With the first $r-1$ differences from the last component and its image modulo $R$, the presentation gives
$$
                I_r\simeq L^{r-1}\oplus L/R .
$$
For each [old marked block](campaign63_quartic_glue.md#resolving-the-two-edge-directions-changes-the-integral-answer) $D$ the joint image is $D^{r-1}\oplus\bar D$. Only the last term can be unsaturated. The blocks $\langle v,w\rangle$, $\langle v,w,u\rangle$ and $\langle v,p,q,u\rangle$ have respective ranks $2r,3r-1,4r-2$ at all vertices together. Their saturation quotients are still $(\mathbf Z/2)^2,\mathbf Z/2,0$. In the middle block the missing class is the constant $r$-tuple of $p$'s. Its double equals the constant tuple of $w$'s. A missing vertex changes this answer to an already saturated direct sum. This is a compatibility check requiring **all** $r$ inputs.

Use the actual meridians $X,Y_1,Z_2$ at levels $0,1,2$ and let $T=Y_1 X Z_2$, acting rightmost first. The [local computation](campaign62_quartic_loops.md#an-actual-extra-letter-two-prices) gives $Tv=-v+2r_0$, $Tw=-w+2r_0$, with $r_0=-v+w+2u$ in the common radical, and $Y_1v=v-2w$. Thus
$$
        T v=-v+2r_0,\qquad (Y_1^{-1}T Y_1)v=-v-2r_0.
$$
On this marked three-vector block both paths are the central minus sign modulo the radical. On the tuple of $v$'s the two constant choices coincide after gluing. A mixed choice with plus set $A$ differs from that common return by $4\sum_{j\in A}(r_0)_j$. The only equality between different choices is the original pair of constant choices, by the integral diagonal relation. Hence an adviser knowing all the paths needs exactly $2^r-1$ messages to give the full integral return to a receiver who sees just the projected returns. A receiver asked only to test whether that common answer was obtained needs two. If the advice must work before the input tuple is requested, all $2^r$ choices are necessary, since a single supported $v$ separates the two constant choices. The two orders of information therefore differ even on the same smooth geometric fiber.
