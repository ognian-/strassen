# LXV · When the last coefficient matters

[Forecast](campaign65_horizons_predictions.md) · [Earlier moment test](campaign64_horizons_bank.md#a-linear-system-for-every-mixture-of-two-three-and-four-omissions) · [Saturation checks](sixtyfive/horizons_polar.py) · [Tables](../artifacts/campaign65/horizons_polar.json)

## Exactly which binary sections need nonlinearity?

In the previous three-bit system each of the seven nonzero translation indices $r$ is a pin or has a pair, triple, plane or tetrahedron of omitted nuisance frequencies. A unit means total one on the integral lattice. A section is the translation $x(z)$ of its residue pattern, normalized at $z=0$. Linear and affine sections are equivalent under this normalization. Keep the two binary spaces separate. The following classification resolves the case where the difference spans have zero intersection. The earlier theorem covers nonzero intersection.

**A unit exists with no affine section if and only if** every row allows a plane
\[
                  K_r=\{k:k\cdot v_r=b_r\},
\]
the seven normals are the images $v_r=Br$ under one binary isomorphism, and $\sum_{r\ne0}b_r$ is odd. Such a unit uses **every one of the 28 allowed nonzero-row coefficients**. Removing any one of them raises its index to two. Replacing just one omitted plane by an arbitrary tetrahedral omission instead always admits an affine unit. Thus a change in the support geometry can matter even at the same support size.

### Only the quadratic terms can help

Write $f_r(z)=r\cdot x(z)$. Each $f_r$ has even total by the preceding row conditions. Its square-free polynomial therefore has degree at most two, and so
\[
 f_r(z)=(Ar)\cdot z+(Br)\cdot Q(z),\qquad
 Q(z)=(z_2z_3,z_3z_1,z_1z_2).
\]
Here $B$ is a linear map on the translation indices, defined by the three quadratic coefficients. The parity of the first moment $\sum_z zf_r(z)$ equals $Br$. On a pin $Ar=Br=0$. A tetrahedral omission forces $Br=0$. On a plane row the derivative in direction $v_r$ must equal $b_r$. The polar form of $(Br)\cdot Q$ is the determinant in three arguments with first argument $Br$. Hence $Br=0$ or $Br=v_r$, and the derivative constraint reads
\[
             (Ar)\cdot v_r=b_r+[Br=v_r]\,(v_r)_1(v_r)_2(v_r)_3 .
\]
When the difference intersection is zero, a linear choice satisfying the pin and plane constraints always gives a unit. The pair and triple restrictions and the total moment equation from LXIV then hold automatically. A pin always permits the zero character.

To remove the quadratic term replace $A$ by $A+LB$ and set $B$ to zero. It suffices to choose $L$ with
\[
             v\cdot Lv=v_1v_2v_3
\]
on the set of normals $v_r=Br$ in the derivative equation. On **any proper subset** of the seven nonzero points this is possible. The three coordinates and their three square-free products on those seven points are independent by square-free interpolation including zero. Their image on all seven points is exactly the even-weight space. Thus all seven normals must occur for a nonlinear section to be necessary, forcing all plane rows and invertible $B$. In particular nonlinearity cannot be needed in any mixture involving a pair, triple, pin or tetrahedron.

In the latter full-rank case the linear prescriptions $(Ar)\cdot Br$ also fill precisely the even-weight space. For any odd prescription take the quadratic part $B$, then choose the linear term for the residual even prescription. The signs $(-1)^{f_r(z)}$ already work with no correction, since their plane derivatives are prescribed, and their inverse translation transform at each $z$ is the point mass at $x(z)$. This proves both directions. Six normals of the form $Br$ already prescribe any six bits by a linear map. That map meets a tetrahedral replacement at the seventh row by the earlier lift test because the six plane spans have trivial intersection. This last assertion concerns a corrected integral lift. Its sign alone need not have the requested tetrahedral support.

### An individual missing coordinate is fatal

The transfer comes from the [two missing Fourier amplitudes](campaign64_scroll_modes.md#two-amplitudes-in-an-arbitrary-block). Their Laurent representatives can impose a common coefficient restriction even where independently enlarged spaces intersect. Here we can force it exactly. In every nonlinear case the quadratic part on each row has polar rank two with radical $\langle v_r\rangle$. For any allowed $k$ the Walsh sum of $(-1)^{f_r(z)+k\cdot z}$ is $\pm4$. Indeed squaring gives a sum over translations, and only zero and $v_r$ contribute, each by eight.

A correction in the integral lift can change the Walsh sum by a multiple of four. In this example it **cannot** cancel the coefficient. If one allowed frequency vanishes, use any one of the remaining three as an origin. Multiplying the row by that character leaves the span of $1,\chi_u,\chi_w$ with $u,w$ independent. Since all eight row values are odd integers, taking differences across the two signs shows that all three coefficients are integers. The value at zero is one modulo four. Reducing the row modulo four then makes the sign exponent $f_r$ linear, which contradicts the forced quadratic part. This distinction between an uncorrected Walsh sum and an actual coefficient is necessary for the conclusion.

Two still suffices by choosing a Fano line of translation indices avoiding the damaged row. The three respective plane normals are distinct. The map $(k_i,k_j)\mapsto k_i+k_j$ on the two allowed planes fills the nuisance space, so a compatible triple exists and the earlier doubled lift applies. With **one deletion on each of all seven rows**, index two remains attainable. On a given Fano line the first two surviving three-sets have sum of size at least seven. Their planes have a common kernel direction, and the addition of the original two planes gives two representations of every point. Removing one element on each side destroys both representations only for a point where the two missing inputs occur in different representations. There is at most one such point, namely the sum of the two removed elements translated by the nonzero common direction. The third three-set is still reachable.

For the converse design question, a restriction to a subspace of a row in a genuine Fourier problem should therefore be tested **before** choosing the common amplitude. Releasing a coefficient independently at each row here restores a unit, while retaining one literal deletion at an unknown row gives no such unit. No identification of the finite binary lift with a supported cycle, rational representative or embedding is assumed. The calculations cover every binary matrix, all odd and even prescriptions at the identity frame, the 56 tetrahedral replacements at each slot of the cubic example, exact saturation at each individual deletion, and the earlier controller tables. Changing the frame carries the canonical index classification over the 168 marked isomorphisms. Multiplication signs alone remain insufficient for [the edited controller](campaign64_horizons_bank.md#why-including-plane-losses-changes-two-answers).

## Five extra Catalan purchases are insufficient on all three original stocks

[Earlier installation and witnesses](campaign64_horizons_bank.md#none-of-the-three-catalan-boards-can-be-protected-with-four-purchases) · [Pair test](sixtyfive/horizons_stocks.py) · [Words and counts](../artifacts/campaign65/horizons_stocks.json)

Retain the pre-fourth-loss purchase baseline, every available purchase at its original address, and every new purchase as itself erasable. Prices for protection against five simultaneous losses on the two fields are now in **[6,84], [6,36], [6,292]**. The previous all-row ternary and binary certificates supply the upper ends. We change only the lower bounds.

| States | Available | Binary doubles | Binary singles | Prefix triples |
|---:|---:|---:|---:|---:|
|132|84|8|623|88,560|
|429|36|4|1,164|5,984|
|1,430|292|3|1,261|4,022,880|

Recompute the binary parity equations using the original state basis. A previously valid word of weight four needs at least two of its extension positions purchased. A weight-five word needs at least one. Otherwise loss of its entire installed support, including its nonzero purchased addresses, makes it indistinguishable from zero. The archived witnesses are explicit distinct-position words with vanishing old syndrome, extended by direct syndrome computations. Sampling by matching a disjoint pair and triple can miss witnesses. Every sampled equation is individually necessary.

Test every increasing triple of purchase positions. Group the last two purchases as bits indexed by unordered pairs, sorted by decreasing smaller endpoint. Those strictly later than the triple form an initial interval. For each demand use all pairs, the pairs hitting on one or both members, or the pairs hitting on both according as zero, one or two further incidences are required. No interval contains a pair surviving every demand. This prices a **common** installation. If the faulty word could be named first, the sampled obligations individually require at most two addresses. The reversal does not restore robust service across all possible unknown words.

The [product test](campaign65_horizons.md) also fixes actual placements and checks simultaneous obligations. Here keeping the extra rows as distinct decisions is decisive. A formal sum of their syndrome columns does not retain how many failures can fall on purchases. Conversely the low-weight words suffice for exclusion even before all ternary signed combinations are considered.

## Writable caps of size twenty and eighty-nine

[New frames](sixtyfive/horizons_caps.py) · [Pivots for both streams](../artifacts/campaign65/horizons_caps.json) · [Write and chronology rules](campaign64_horizons_bank.md#a-cap-larger-than-the-binary-cube-at-the-same-sharp-write-price)

At $t=4,6$ the even maxima covered at the sharp write price increase from 12 and 74 to **14 and 82**. The account still costs $m+2a+b+2$ at $k=2a$, $t=2(m-a)$, $b=a+1$. The last three writes and the immediate loss bound supplying that price are unchanged.

Let $C$ be the nine-point paraboloid $z=x^2+y^2$ over the ternary field. The first example takes layers zero and one with $C$ and its reflection in $z$, and layer two with $(0,0,\pm1)$. Two different layers of a line force the third. Horizontal cancellation on the first two layers would cancel their vertical contributions too. Thus there is no such line. In six coordinates, take nine outer positions $C$ in lexicographic order and at each place an inner copy of $C$, reflected in $z$ if the corresponding bit of 29 is set, low bit first. Add the two vertical points above each of
\[
                      001,\quad 020,\quad102,\quad111 .
\]
Each outer line hitting two old and one new position has opposite reflection bits. No outer line meets two new positions and another occupied position. The archive checks every pair and its negative sum as well.

Choose affine coordinates in which the checks occupy zero and the coordinate units, and the final cycle has successive adjacent supports, including the wrap. **Signed** coefficients are allowed. The old cycle uses only those supports, with the final checksum entry nonzero on the last pair. In particular a pair $(1,2)$ has checksum one. Append $1-\sum y_i$ to every point. Three resulting columns are independent by the cap condition and constant column sum. Every arrival first writes its lowest occupied check, updating it with its entire dependency so far. The last arrival writes the final two coordinates and the checksum. On the wrap and the successive pairs this order makes each last write final. The program checks the absence of future dependencies and the immediate protection of every arrival.

The small case $k=14$ needs more than a chronological path. An attempted unstructured split did not furnish all pivots. For two systematics of the same stream a useful preliminary filter asks for a pair of invertible pivots and an opposite-stream systematic vanishing on both. Among alternations ending in the prescribed cycle 210 choices of the other alternating slots survive that filter. The final placement uses both the stream order and the physical side map in the archive. For the larger case the six edge supports provide three disjoint guards per stream on the same side. The [earlier guard proof](campaign63_horizons_bank.md#a-one-step-gap-across-the-entire-stated-cube-range) applies to any even truncation $12\le k\le82$ retaining all six guards. The archive also checks all $342$ and $7,832$ individual requests at the two new endpoints. After the two deaths retain $k-1$ surviving positions. On the omitted systematics the retained checks span all requested units, and the two fresh positions can leave $t/2-1$ residual vacancies on **each** side. This preserves the response to the later hint, either permanent pair loss and the single missed report. The shorter cases and the three failed chain controls stay as in the earlier tests.

Products of these caps also work with the earlier factors. Across a block join the two units at opposite ends belong to separate factors and their sum is available. Internal edges retain their signed certificates. The same six guards suffice for even $t\ge6$ and even $\max(t,12)\le k\le\prod_i |C_i|-t-1$. No maximality of either finite cap is required.

## Subtraction needs a date accurate to order d plus one

[Calibrated roots and notation](campaign64_horizons_bank.md#which-subtraction-moves-the-heat-threshold) · [Bias test](sixtyfive/horizons_heat.py) · [Both gains](../artifacts/campaign65/horizons_heat.json)

At an actual sample date $x$ use $x+e$ in the subtraction, **before** the common gain. Let $|e|\le\delta=o(1)$ independently for each sample. On the compact date ranges at either first contact the additional term is
\[
         \eta^{d-1}e\,(U(x)+o(1)),\qquad U(x)=K/(2x^{3/2}).
\]
Indeed the differentiated off-mark integral has the same dominated rescaling as the original integral, now with the extra polynomial from differentiating the exponential. The mean-value expansion is uniform. It matters that the derivative is taken with respect to the actual scaled date.

Write $H'$ and $N$ for the earlier derivative and actual-subtraction numerator, with $A,B,D,E$ evaluated at the corresponding limiting contact. A systematic bias $e=f\eta^{d+1}$ changes the coefficient of $\eta^{2d}$ in the first jitter failure to $-(N+fJ)/H'$, where
\[
 J_{\rm known}=U(E)-U(A)>0,\qquad
 J_{\rm free}=\frac{U(A)}{F_1(A)}-\frac{U(B)}{F_1(B)}
       -\frac{U(E)}{F_0(E)}+\frac{U(D)}{F_0(D)}<0 .
\]
The ratio with $F_1$ increases on $[4,5]$, since its logarithmic derivative is at least $C-3/(2x)>0$. The ratio with $F_0$ decreases. Hence a sufficiently negative bias can reverse even the sign of the leading displacement. At $f=-N/J$ the displayed order cancels. The tests evaluate these crossover constants at both old dimensions and both off-five choices.

For independently adverse errors replace $fJ$ by the sum of the **absolute** constituent terms of $J$ multiplied by $\delta/\eta^{d+1}$ and by the sign of $H'$. This expression for the displacement has remainder $o(\eta^{2d}+\delta\eta^{d-1})$. All signs can be attained because the comparison dates are distinct within each record and each subtraction error can be selected independently. Strict endpoint derivatives preserve the old optimizing dates after taking these extremes. The old strict separation of competing nominal choices persists by compactness, with the same permutation, one false scalar and one erasure at the colliding records. Thus the worst shift stays of order $\eta^{2d}$ **exactly for** $\delta=O(\eta^{d+1})$. To retain the old leading coefficient uniformly requires little-oh instead. This is sharper than requiring the same sign of the shift. Logging only a nominal date still gives the earlier order $\eta^{d-1}$.
