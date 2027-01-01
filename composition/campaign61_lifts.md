# A pairing can survive on just one of the two blocks

[Predictions](sixtyone/lifts.md) · [Pairings](campaign61_planes.md) · [Signed families](campaign61_sweep.md) · [Calculations](sixtyone/lifts.py) · [Exact evidence](../artifacts/campaign61/lifts.json) · [Tests](../test_composition61_lifts.py)

The [last forecast](sixtyone/lifts.md#before-transporting-the-bank) failed. Under one common algebra automorphism, one quaternion block of the selected operator can change its matching while the other is held fixed. This is a property of the **integral octaves**. In the coordinate order the two always move together. In the double there is no restriction between them. The failure buys us three early products with no worst-case penalty under a particular late disclosure.

## Three different kinds of signs

Write $E_i=L_{e_i}$, $J=E_4E_5$, $\Omega=E_4E_5E_6E_7$ and $H=J\Omega=-E_6E_7$. On the two quaternion blocks $J$ is right multiplication by $e_1$ on the first and left multiplication by $e_1$ on the second, by expanding the Cayley–Dickson product. Put
\[
           A=(J+H)/2,\qquad B=(J-H)/2 .
\]
These have the same respective actions supported on just one block. The entries are integral by disjoint support after this division. In the original chart $A$ uses edges 01 and 23, $B$ uses 45 and 67. A sign on the whole scalar can be corrected by the final reader for free. A sign on just the first of the two coefficients of $J,H$ exchanges the two requests up to sign. It changes what must have been purchased.

The proposed association to the [swept pair degrees](lxi_pilot/assessment.md#predict-a-decision-before-searching) uses a named pairing and an output for each pair. A half-turn on a complex axis preserves each pair orientation. Reflection reverses just the one involving that axis. Both extend the same real sign flip. Here is a lift on actual matrices. Put $U=E_1E_4$ and let $D$ reverse $e_1,e_4$. Conjugation by $U$ takes $L_y$ to $L_{Dy}$, by anticommutation on the seven signed generators. It reverses $J$, preserves $H$, and exchanges $A$ with $-B$. The permanent generator $E_1$ has also changed sign. Its commutation requirement is unchanged. This realizes the relative sign at the bank. The association of a measured sign to a request is still an external instruction.

## Why the two halves need separate labels

Retain the three signed quaternion axes as a set. Use the complete [frame lists](sixtyone/planes.py) for the group of automorphisms preserving the order and those axes. Record each half by the XOR difference of its two matched pairs after conjugation. We get the following complete joint distribution, with each allowed ordered pair occurring **64** times.

| Order | Possible pairs | Distinct first labels per fixed second label |
|---|---|---:|
| Coordinate | $(1,1),(2,2),(3,3)$ | 1 |
| Double | All nine in $\{1,2,3\}^2$ | 3 |
| Integral octaves | $(1,1),(2,1),(3,1)$ | 3 |

This is a finite exhaustive proof. One can also see the effect on the maps $(a,b)\mapsto(g(a),u g(b))$. On the first half the new right multiplier is $g(e_1)$. The second left multiplier is $u g(e_1)\bar u$. In the coordinate chart $u$ is a signed coordinate unit and conjugation preserves each line. Half-units can change the line. In the octaves the gluing restriction ties the half-unit to the first permutation. For instance the cyclic motion in the [plane test](campaign61_planes.md) sends $e_1$ to $e_2$ while $u=(-1-e_1-e_2+e_3)/2$ takes $e_2$ back to $e_1$ under conjugation. Thus merely naming the moved matching on the second half provides **no** distinction between the first three possibilities there. The forecast of a permutation fails even though both outputs retain signed monomial supports.

It matters that the **operator** moves with the frame. If only a pairing of axes drawn in the new frame is named, the multiplication operators still exchange those moved axes. Pulling that picture back without specifying which arguments travel can give a wrong reading. The simultaneous frame motion above also has the restriction of integrality. Over the reals take $g=1$, $u=(2+e_2)/\sqrt5$. Then $u e_1\bar u=(3e_1-4e_3)/5$ and the second block has both edge sets. A fixed matching bank misses entries. Changing the first and second arguments at different dates need not even preserve skewness. For instance changing just the right argument by $J$ takes $J$ to $-I$. Changing the left by $U$ gives $UJ$ up to sign. Changing both gives $UJU^\top=-J$. The former has XOR difference $1\oplus4\oplus1=4$, disjoint from the installed difference one.

## Prices on the rectangular pentagon

Retain the [rectangular chain](campaign60_lieproducts.md#4-which-edges-of-a-rectangular-associahedron-are-legal) $XTYd$ of sizes $1\times8,8\times8,8\times2,2\times1$, $d=(1,1)^\top$. Each internal node needs its own value. Work over the rationals. Buy rank-one products of linear forms on independent $X,Y$, counting even unused purchases. Keep the eight coordinate products per independent channel $Y_1+Y_2,Y_2$ as sunk terms. Use the actual $T=A$ or $B$.

* On the three vertices $X((TY)d), X(T(Yd)), (XT)(Yd)$, one sum channel suffices.
* On $((XT)Y)d,(X(TY))d$ both channels must be available. The step from $(XT)(Yd)$ to $((XT)Y)d$ can therefore fail with an unchanged final scalar.

Suppose $k$ additional separated products must be installed before the sign is revealed. Then the final scalar is due. Further purchases remain possible before a subsequent demand for all vertices. Both deadlines have a **common optimal purchase history**, with worst total charges up to each date
\[
 c_1(k)=\max(k,2+\lceil k/2\rceil),\qquad
 c_2(k)=4+\lceil k/2\rceil,\qquad 0\le k\le8 .
\]
Indeed per edge $ij$ use $(X_i+X_j)(y_j-y_i)$ with the coordinate corrections and the requested sign. On each channel alternate the halves, buying all sum products before the second channel. After disclosure complete just the named half at each date. For necessity, a union of two continuations costing at most $c$ each buys at most $2c-k$ products. It must support both halves. On one channel this costs at least four. Restrict $X$ to one end per edge and $Y$ to the opposite ends. The sunk terms vanish and the sum of the two targets has rank four. With two channels flatten the eight independent remaining $Y$ coordinates against the $X$ coordinates and the two output labels. This has rank eight, regardless of terms mixing channels. These two bounds prove the formulas. The checker verifies actual dyad identities and spanning ranks on every prefix. Using $J\pm H$ in place of the halves over the rationals leaves these charges unchanged. After reduction at two the undivided requests both vanish, so the convention cannot be suppressed.

**Change the disclosure.** Keep the coordinate products fixed. The sign naming a half arrives after $k$ purchases and before further purchases are allowed. The actual integral-octave frame arrives only at linear readout. Require the final scalar on the sum channel. One sign therefore needs all three turns on the first quaternion block. The other needs just the fixed two-edge turn on the second. These costs are five by the [one-cycle theorem](campaign60_lieproducts.md#5-when-three-pairs-are-admissible-together) and two by the edge test.

The joint price is exactly **seven**, even for terms mixing blocks. The restriction to the second block of the left factors must have rank at least two by the two-edge lower bound. Choose two independent ones. Substitute the second block of $X$ as a linear function of the first which annihilates both selected factors. Restrict $Y$ to the first block. The three first-block targets are unchanged, the first diagonal terms remain, and the second diagonal terms vanish. At least five other products are necessary. Disjoint purchases attain this. Consequently the new optimum at $0\le k\le7$ is
\[
               \max\{5,\lceil(7+k)/2\rceil\}.
\]
Buy the first three of the harder half first and then alternate with the other half. The same union lower bound proves necessity. Thus three terms can be committed with **no** surcharge. Even the first early term was expensive when only the sign was unknown. Merely enlarging the late uncertainty changed which successive decisions are compatible.

This computation has one scalar terminal. We do not infer additivity for two full three-turn blocks or for arbitrary changes to the retained product basis.

## A triality test where the common action fails

Use $C:x\mapsto\bar x$ and $U'=CUC$. On the three cyclic labels of the [null flags](campaign60_lieflags.md#2-a-triality-on-every-incidence) the lift is $(U,D,U')$. The actual tensor identities are
\[
  (Dy)(Ux)=U(yx),\qquad (U'z)(Dy)=U'(zy),\qquad
  (Ux)(U'z)=D(xz).
\]
The first follows from conjugating the generators, the second by conjugating the product, the third by cyclicity of the real part of a triple product and orthogonality. We also checked them on all basis pairs in each order. The maps preserve the lattices by unit closure and the binary description of the orders. They preserve the three incidences even on reduction. At three take
\[
    a=e_1+e_2+e_3,\qquad b=\bar a e_4,\qquad ab=3e_4 .
\]
They are nonzero null labels modulo three. In all three lattices $(Da)(Db)=e_4+2e_6-2e_7$ is nonzero modulo three. In contrast $(Da)(Ub)=3Ue_4$. The common action fails before any choice of winding weights. It also fails as a common transport on product flags. Here the incidence is restored by naming the sites. No identification of the two rank-eleven reflection spaces follows.

## What survives a unit inserted in the middle?

Use $a_u=au,b_u=\bar u b$ for each actual unit. The observed value is $c_u=a_u b_u$. On the left retain the intermediate lattice $L_{a_u}\Lambda$ and the composite image $L_{a_u}L_{b_u}\Lambda$. On the right these are $R_{b_u}\Lambda$ and $R_{b_u}R_{a_u}\Lambda$. Record whether replacing either composite by multiplication by $c_u$ gives the same lattice. This is a separate reading from applying the composite to the vector 1.

| Order | Units | Same value and both intermediates | Same value, both intermediates changed | Changed value, both composite images retained | Everything changed among those five tests |
|---|---:|---:|---:|---:|---:|
| Coordinate | 16 | 2 | 2 | 0 | 12 |
| Double | 48 | 6 | 6 | 0 | 36 |
| Octaves | 240 | 6 | 6 | 12 | 216 |

In the first two success columns both composite images are retained. Exactly two different intermediate lattices occur on either side at the original endpoint in every order. The choice $u=-e_4$ witnesses the change. The twelve additional units in the octaves include $u=(-e_2+e_3-e_6+e_7)/2$. For them both intermediates change while the composite images agree with their originals. **Neither** composite can be replaced by multiplication by $c_u$ at any of the 304 unit addresses. Left and right composite images agree exactly in the first three success columns. This makes the example sensitive to the order, to retaining the intermediate, and to retaining the parenthesization.

For the exact lattice test write $P$ for the original arrow and $Q$ for the one being compared. A single factor multiplies squared norm by three and its inverse is the conjugate factor divided by three. The two-factor inverse uses reversed conjugate factors divided by nine. Thus $P^{-1}Q$ must have integral entries in the actual order basis. The determinant magnitudes agree so this suffices for equality. The individual intermediate images contain $3\Lambda$, so computing their subspaces modulo three suffices to classify them. They have index $3^4$ and each composite has index $3^8$. The equality tests for the composites retain the full denominator nine. This gives a concrete test for changing an intermediate in [the historical local comparison](campaign60_irreducibility.md#which-tests-return-to-the-historical-work). A context recording just the endpoint can authorize a different substitution from a context that records which intermediate was available.
