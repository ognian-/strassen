# Can the circuit see a jet hidden by an entire pair of planes?

[Forecast](sixtyone/spinor.md#closing-the-return-from-a-hidden-normal-phase) · [One-point reconstruction](campaign61_spinorplanes.md#reconstructing-the-product-and-pricing-the-missing-jet) · [Actual products](campaign61_spinorgames.md) · [Exact verifier](sixtyone/spinorphase.py) · [All active addresses](../artifacts/campaign61/spinorphase.json)

Use the same eight-coordinate product with one surviving grade of known name. The hidden orientation is $d=\pm1$ as before. In place of the binary reindexing apply the real one-parameter rotation which fixes **both** planes at $u=e_1+i e_2$ while changing their first transverse pairing. Both circuits still compute the same matrix at every angle. Two observations of the recursive circuit recover the entire multiplication and the independent orientation, even if only terms with nonzero trace coefficient are eligible. On the full classical circuit this takes three. Restricting to its terms with nonzero trace coefficient destroys exact recovery at any price.

The cheapest strategies change again if readings arrive with no addresses. One missing scalar then costs **eight classical against four recursive**. The second answer improves the original predicted six, by using two different signs and magnitudes **already installed** for the same trigonometric factor.

## The transported operands

Write $H=\langle 1,e_1,e_2,e_3\rangle$ and let $G$ fix $H$ and act by $L_3$ on $H^\perp$. Take $g_\theta$ equal to the identity on $H$ and $c I+s L_3$ on the complement, $c=\cos\theta,s=\sin\theta$. Transport multiplication as
\[
           a\star b=g_\theta((g_\theta^{-1}a)(g_\theta^{-1}b))
\]
and take the generators with labels $g_\theta e_j$. For $X=L_1L_2L_4$ let $Y=G X G^\top$. Since $X$ exchanges the two four-spaces,
\[
           X_\theta=g_\theta Xg_\theta^\top=c X+s Y .
\]
The two signed permutation supports are disjoint, with displacements 7 and 4. The upper operands are $X_\theta$ and $d X_\theta^\top$, the lower have an extra minus on the left. Their products are $d I,-d I$ respectively. This is a true simultaneous transport, verified by contracting all three legs at the basis angles and the rotations $(3/5,\pm4/5),(5/13,12/13)$. A complex unitary operation that changes the bilinear norm, for instance sending $e_1$ to $i e_1$ alone, cannot serve as this transport.

In fixed physical coordinates write $C=\cos 2\theta$, $S=\sin 2\theta$. On the quaternion complement the two actions become
\[
             L_1^\theta=C L_1-S L_2,\qquad
             L_2^\theta=C L_2+S L_1 .
\]
In particular $e_1\star e_4=C e_5-S e_6$. The normal derivative at $u$ is now $(C-i S)\omega_0$ by the scalar formula in the [plane calculation](campaign61_spinorplanes.md#reconstructing-the-product-and-pricing-the-missing-jet). The signed complex number determines the entire product there. It predicts, for example, the new left plane at $1+i e_1$ via the $-i$ eigenspace of $L_1^\theta$. The information recovered is $2\theta\bmod 2\pi$. The multiplication does not distinguish $\theta$ and $\theta+\pi$. A demand for the undoubled angle would fail on every product below.

## The charge for one common angle

Each scalar term of the installed bank evaluates two forms, say $pc+qs$ and $d(rc+ts)$. In the whole chapter use **twice the raw product**, with the same factor two for every address. It is
\[
          d(k+xC+yS),\qquad (k,x,y)=(pr+qt,pr-qt,pt+qr).
\]
The output matrices weighted by the three columns of coefficients add to $2I,0,0$. Absolute units are those of the [two installed circuits](campaign61_spinorgames.md#the-two-legal-implementations). No rescaling by individual address is allowed prior to losing the names.

First give every probe a name. The purchase is fixed. A missing probe, if any, is known by its address. The following counts are exact over the full real circle.

| Demand | Loss | Classical | Recursive |
|---|---:|---|---|
| Phase, given $d$ | 0 | 2 at 128,131 | 2 at 98,106 |
| Phase, given $d$ | 1 | 4 at 128,149,131,143 | 3 at 98,106,109 |
| Both | 0 | 3 at 128,131,140 | 2 at 98,138 |
| Both | 1 | 6 at 128,149,131,143,140,153 | 4 at 98,104,138,139 |

For instance 98 and 138 are $4d(1-C),2d(1-S)$. They cannot both vanish, so first read $d$ then both coordinates. These two also determine $d$ given the phase **after** purchase. A phase receipt **before** purchase permits selecting a single nonzero address. The classical counterparts for this orientation-only task are 128 and 140. One fixed probe is impossible even with a late phase since its first scalar factor has a real zero. With one loss, early phase needs two copies of a surviving test. Late phase needs four classical or three recursive. Use 98,138,145 for the latter, with distinct zero angles. The classical lower bound follows at the two points $C=\pm1$, where only one of its three types survives.

For the phase demands let $R$ have rows $(x,y)$ and let $k$ now denote the vector of constants. Given $d$ the criterion is rank two for $R$. Otherwise a line projection collapses points of the circle. With $d$ unknown also exclude
\[
          k\in\operatorname{im} R,\qquad \|R^{-1} k\|\le1
\]
where the inverse is on the image. Indeed the averages of two circle points fill the closed disk, so precisely in that case two histories with opposite signs can agree. This gives an exact determinant test including tangency. Up to nonzero scaling the full classical tape has rows $1-C,1+C,S$. The recursive tape has just five, $1-C,1-C\pm S,1\pm S$. The [verifier](sixtyone/spinorphase.py) tests subsets of these types, with repetitions up to available multiplicity in the loss case, applying the criterion after every possible loss. For example a three-purchase solution to the last row would require all its pairs to pass the signed test. No triangle in the five-type list has this property.

The initial prediction that a classical product could read only the cosine was **false**. The classical address 131 gives $-dS$. Terms on off-diagonal entries are still present before cancellation. Now retain only terms whose own output matrix has nonzero trace. In this experiment the classical sine disappears completely and all four phase demands fail. The recursive bank retains **all** its listed active addresses, so its prices stay unchanged.

## Anonymous measurements and one loss

The phase and the orientation are both unknown. Remove all address names after the fixed purchase. With one possible disappearance its name is also withheld. If there is no disappearance the receiver can discard a reading. The charge is independent of the cost of installing the entire circuit.

| Anonymous demand | Classical | Recursive |
|---|---|---|
| Without loss | 4 at 128,149,140,143 | 3 at 98,138,139 |
| Any one loss | 8 at 128,149,170,191,140,153,143,154 | 4 at 98,107,138,139 |

For two anonymous probes to work they must first work when ordered. Let their sum and difference at $d=+1$ be $a+s\cdot z,b+t\cdot z$, where $z=(C,S)$. A zero sum loses the sign even at a fixed phase by exchanging the values. Otherwise the sum determines $d$ and fixes the projection onto $s$. With rank two, the only ambiguity is a pair of different phases reflected across that axis. For those phases the midpoint is $\kappa s$, $|\kappa|<1/\|s\|$. The unsigned differences coincide precisely when $b+\kappa s\cdot t=0$. Thus the complete extra test is
\[
              a^2>\|s\|^2,\qquad b\ne0,\qquad
              b^2\|s\|^2\ge(s\cdot t)^2 .
\]
Of the twelve distinct raw recursive coefficient pairs passing the ordered test, **none** pass this one. This includes every address pair up to exact coefficient identity. With three addresses duplicate $2d(1-S)$ to label it by multiplicity against $4d(1-C)$. If all three are equal the same decoding applies.

In the one-loss case put $A=1-C$, $B=2(1-S)$. The four recursive addresses supply
\[
                          d\{4A,-A,B,B\}.
\]
Suppose first $A,B>0$. The majority sign after one loss is $d$. Remove it. If all readings are positive, the repeated value gives $B$ and the remaining entry is $4A$. Otherwise the negative reading gives $-A$. Either the positive entries are equal, or one equals $4A$ and the other is $B$. In the equal case their value is always $B$. If there are zeros, $A=0$ gives only magnitudes 0 and 2, all surviving nonzero signs equal to $d$. At $B=0$ the nonzero magnitudes are drawn from 4 and 1 and at least one survives. Their signs reveal $d$ with the known minus on 1. This covers the full circle. The named lower bound already excludes three.

For the classical bank put $A=1-C$ and $D=1+C$. With only three probes all of $A,D,\pm S$ are necessary even with addresses. But $C\mapsto-C$ leaves that anonymous triple unchanged. Four suffice using $d\{A,A,D,S\}$. The sum has sign $d$ since $3-C+S>0$. The repeated value reveals $A$ unless two distinct values occur twice each. In that case $D=S$ forces $(C,S)=(-1,0)$, since the only other solution $(0,1)$ makes all four equal. After $A$ is known subtract the known $D$ as a multiset member to recover $S$.

With one loss at least two of each of the three types are necessary. At total six or seven one can always delete an entry so the $A,D$ counts match, recreating the reflection ambiguity whatever signs were used on $S$. Use four $A$, two $D$ and two $S$ for the eight-probe plan. After one deletion the sum still has sign $d$, as is seen by minimizing each of $5-C+2S,5-3C+2S,6-2C+S$ on the circle. If all three values are distinct then $A$ alone occurs at least three times. Knowing $A$ and hence $D$ leaves the third value $S$. Coincidences occur only at the four axis points. At $C=1$ there are one or two surviving twos, at $C=-1$ three or four. At $S=1$ the entries are all ones and at $S=-1$ both signs occur. These cases are disjoint and exhaust all collisions.

## How long must the readings share a context?

Finally demand $d$ alone and allow a different unknown doubled angle at each named address, all in one unknown closed circular arc of length $L$. This is a timing constraint. Exact determination of a common phase is no longer the question. The worst-case prices are

| Arc length | Classical | Recursive | Classical with one loss | Recursive with one loss |
|---|---:|---:|---:|---:|
| $0\le L<\pi/2$ | 2 | 2 | 4 | 3 |
| $\pi/2\le L<\pi$ | 2 | 2 | 4 | 4 |
| $L\ge\pi$ | Impossible | Impossible | Impossible | Impossible |

The sign-definite classical choices $1\pm C$ and recursive choices $1\pm S$ have antipodal zeros. For a shorter arc at least one cannot vanish. Duplicate them for one loss. In an arc shorter than a quarter turn the three recursive tests at 98,138,145 have at most one possible zero, so three suffice. Since any single product can vanish, two probes with one loss are impossible.

At a quarter turn use the two alternative arcs $[-\pi/2,0]$ and $[0,\pi/2]$. Every recursive profile has a zero in at least one of these arcs. On each arc at least two selected addresses must lack zeros there to withstand an erasure. The two sets of required addresses are disjoint. The analogous classical obstruction at the two points $0,\pi$ holds even with no variation. At a half turn one arc meets every zero set in each bank, so independent choices can give the all-zero tape. This also proves failure for completely unrelated times. The known surviving grade suffices throughout, and withholding its name again loses the sign.

Thus additional addresses can replace a common time constraint up to a sharp boundary. A prospective transfer to the binary controller is to let its three-bit frame change only by one legal edit during the purchase. In reverse, constrain the common continuous phase by a supplied physical controller and compare the width actually needed to retain one loss at the three-observation price.
