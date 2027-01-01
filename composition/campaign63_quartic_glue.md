# Gluing the two moving vertices integrally

[Study](campaign63_quartic.md) · [Prediction](campaign63_quartic_forecast.md) · [Single vertex and signed loops](campaign62_quartic_loops.md)

In the seven-branch family keep the original two smooth Milnor neighborhoods $F_+,F_-$ in the smooth fivefold $S$ with their common ordering of paths. Write $L_\pm=H_5(F_\pm,\mathbf Z)$. Denote the boundary images by $R_\pm\subset L_\pm$. Identify the two local lattices by the reflection of $x_1$ which interchanges the vertices. Use the same coordinates on the remaining six sites and the same orientations in the charts after eliminating $x_1$. All signs below use this comparison.

**The joint image is primitive, of rank 1275.** Its complete integral presentation is
$$
          (L_+\oplus L_-)/\{(r,r):r\in R\},
                 \qquad R=\operatorname{rad}(L),\qquad \operatorname{rank}R=183 .
$$
Thus a radical vector returns with a minus sign at the other vertex. The sum of both copies of the old two-vector block has saturation quotient $(\mathbf Z/2)^2$. After the third marked meridian this quotient is $\mathbf Z/2$. Resolving the two edge directions gives a primitive joint block. These changes occur although each of the single-vertex blocks was already primitive.

## The common boundary and its sign

Use integer coefficients. Take the intervening piece $M$, base $Y$, section $\tau$, zero set $Z$ and line bundle from the [smooth comparison in LXII](campaign62_quartic_loops.md#a-local-lattice-survives-globally). In the resulting model
$$
 Y=\{\textstyle\sum_{k=2}^7x_k^4=0\}\subset\mathbf P^5,\quad
 Z=Y\cap\{\tau=0\},\quad\tau=\textstyle\sum_{k=2}^7x_k^2,\quad
 K=S(\mathcal O_Y(1)),\quad K_Z=K|_Z .
$$
The piece between the links retracts onto the circle family $uv=-s\tau(y)$ with $|u|=|v|$, a point over $Z$. Each boundary inclusion is a quotient $K\to M$ collapsing the circles over $Z$. The two phase coordinates above $Y\setminus Z$ are related by inversion times the unit phase of $-s\tau$. Factoring the binary quadratic with the two factors exchanged up to constant by $x_1\mapsto-x_1$ makes the identification of their separate $K$ coordinates agree with the reflection. The deformation to the model can use invariant metrics, since the base coordinates are unchanged, the binary factors are interchanged and the error in the normal equation is symmetric. Multiplication by a constant unit in a circle fiber does not affect its orientation.

By weak Lefschetz and duality $H_5(Y)=H_3(Y)=0$. The hyperplane square $h^2\in H^4(Y)$ is primitive, even by evaluation on a plane cut by three paired linear equations on this Fermat quartic. Therefore the Gysin sequence gives
$$
 H_5(K)=H_4(Y)/\mathbf Z\,\mathrm{PD}(h^2),\qquad
 H_4(K)\simeq\ker(h\cap-:H_4(Y)\to H_2(Y)).
$$
The first identification uses circle transfer and the second uses projection. Both groups are free of rank 183. Indeed the Euler characteristic of $Y$ is $4[h^4]\,(1+h)^6/(1+4h)=188$ and $b_4(Y)=184$. Poincaré duality on $K$ pairs the two groups perfectly.

Both maps $H_5(K)\to H_5(M)$ are injective. For the pushout $K\cup_{K_Z}Z$ one has $H_5(K_Z)=H^2(K_Z)=0$ and $H_5(Z)=0$. Moreover the two injections are **opposites**. To see the sign, pass to relative homology modulo $Z$, which is injective on $H_5(M)$. A circle transfer of $\gamma\in H_4(Y)$ restricts off $Z$ to the transfer of its locally finite restriction. It is the Poincaré dual of the pullback of $\mathrm{PD}_Y(\gamma)$, in the orientation given by the base and the oriented circle. The identification between the two descriptions over the open is the identity on the base and reverses the fiber orientation. Thus the images differ by minus one there, even when the multiplying phase has nontrivial winding. Here relative homology is locally finite homology of the open, by the compact pushout with the closed subset $Z$. This proves the integral sign on every transferred class. It avoids choosing a global angular coordinate or a logarithm of $\tau$.

Write $R_M$ for the common image. The quotient $H_5(M)/R_M$ is $H_3(Z)$, free of rank 180. Indeed the pushout sequence maps it isomorphically to the kernel of
$$
                        H_4(K_Z)\longrightarrow H_4(K)\oplus H_4(Z).
$$
Every class on the left is a circle transfer from $H_3(Z)$ by Gysin. The remaining possible contribution from $H_4(Z)$ is absent since $h\cap-:H_4(Z)\to H_2(Z)$ multiplies by eight. The transfer projects to zero on $Z$ and maps to the transfer of zero on $Y$. Freeness follows by weak Lefschetz, duality and universal coefficients, and $\chi(Z)=8[h^3]\,(1+h)^6/((1+2h)(1+4h))=-176$ gives the rank.

## Passing to the full smooth fiber

For each Milnor fiber, homotopy equivalent to a bouquet of 729 five-spheres, duality gives
$$
    0\longrightarrow H_5(K)\longrightarrow L
         \xrightarrow{b} L^*\longrightarrow H_4(K)\longrightarrow0 .
$$
Here $b$ is the signed skew form used in LXII. In particular $R$ is its whole radical, $L/R$ is free and the image of the form is primitive. In the gluing exact sequence for $S$ a relation among the two vertex images is exactly a pair of boundary transfers with vanishing sum in $H_5(M)$. By the sign just proved this gives precisely the displayed diagonal kernel. Denote the joint image by $I$. Thus $\operatorname{rank}I=2\cdot729-183=1275$.

The quotient $H_5(S)/I$ is an extension of a subgroup of $H_4(K)^2$ by $H_5(M)/R_M$. Both are free. To identify the subgroup, the boundary pair maps to zero on $Y$, so it is contained in the anti-diagonal under the projection description of $H_4(K)$. It fills the anti-diagonal. In fact the primitive image of $R_+$ in $H_5(S)$ has every integral dual by Poincaré duality. Primitivity follows from the single-vertex result, or from the displayed quotient and the freeness of $L/R$. Pairing with a boundary class is intersection with its dual at the cut, by the collar description of the connecting map. Hence the plus coordinate of the boundary pair is arbitrary by the perfect pairing on $K$. This also checks the total rank $1275+180+183=1638$, in agreement with the smooth $(2,4)$ complete intersection with Euler characteristic $8[h^5]\,(1+h)^8/((1+2h)(1+4h))=-1632$. The middle piece contributes an independent part of rank 180 which would be lost in a calculation retaining only the two Milnor fibers.

## Resolving the two edge directions changes the integral answer

Fix the two marked coordinate directions of [the local calculation](campaign62_quartic_loops.md#the-chamber-edge-signs-and-faces). Abbreviate $w_a=p,w_{b_0}=q,w=p+q$ and form
$$
      A=\langle v,w\rangle,\qquad B=\langle v,w,u\rangle,
              \qquad C=\langle v,p,q,u\rangle\subset L.
$$
Here $u$ uses the upper detour. The local distinguished basis is signed by the six coordinate reflections, which act by signed permutations within a level. The indicated character has precisely four orbits admitting a nonzero component. They are the vertices, the two types of edges and their common faces, of sizes $64,32,32,16$. Each displayed vector on its orbit has entries $\pm1$. This gives primitivity of all three single-vertex blocks directly. Every intersection functional against a vector of $C$ is in the dual character and is determined by one signed entry on each of those four orbits. By the intersection table the pairing of the four vectors in order is
$$
 \begin{pmatrix}
 0&-64&-64&64\\
 64&0&0&32\\
 64&0&0&32\\
 -64&-32&-32&0
 \end{pmatrix}.
$$
Dividing the columns by the four orbit sizes gives the values on single signed basis elements. In particular $b(p,-),b(u,-)$ have a determinant of absolute value one on a vertex and an edge of the first type. They span a **primitive** rank-two sublattice even of $L^*$. It follows that
$$
 C\cap R=\langle r=-v+w+2u,\ p-q\rangle,\qquad
 \bar C\subset L/R\text{ is primitive with basis }\bar p,\bar u.
$$
Indeed the two displayed relations give the entire kernel over the integers and the map $L/R\to L^*$ is injective. This also proves that the vector called radical on the old small block is genuinely in the radical of the whole local Milnor intersection form. The extra integral relation from the two edge directions is needed here.

Identify $I$ as an abelian group with $L\oplus(L/R)$ by sending a pair $(x,y)$ to $(x-y,\bar y)$. For any one of the three blocks $D$ the joint image is exactly $D\oplus\bar D$ in these coordinates. Modulo $R$ we have $\bar w=2\bar p$ and $\bar v=2\bar p+2\bar u$. The joint saturation in $H_5(S)$ is therefore read off from the following table.

| Local observations | Rank at both vertices together | Missing quotient to saturation | Actual missing classes, shown as a pair |
|---|---:|---|---|
| $A$ | 4 | $(\mathbf Z/2)^2$ | $(p,p)$ and $(u,u)$ |
| $B$ | 5 | $\mathbf Z/2$ | $(p,p)$ |
| $C$ | 6 | zero | none |

For instance $2(p,p)$ equals $(w,w)$ in $I$, since their difference is a common radical pair. Also $2(u,u)$ equals $(v-w,v-w)$. These are relations among honest integral homology classes. The quotient sizes are unrelated to the order 128 of the earlier intersection entry.

A reverse test uses the marked third continuation. In the [LXII convention](campaign62_quartic_loops.md#an-actual-extra-letter-two-prices) the return $YXZ$ sends $v$ to $-v+2r$. On $(v,v)$ the correction cancels identically in $S$. On the difference $(v,-v)$ it gives $4r_+$ after subtracting the negative identity, because $r_-=-r_+$. This is a nonzero integral class. Keeping the two vertices labelled therefore restores a measurement lost on the sum, even when the detour and all the local signs are fixed. The sign of this reading flips if the two names are exchanged. Exactly one prior bit to name the two origins suffices and is necessary on the promise of these two orders. The diagonal sum alone cannot supply it.

The calculation uses the original integral homology, also giving the stated presentations after any coefficient field change for the primitive images. The two unsaturated smaller joint images lose respectively two and one dimensions when mapped into ambient homology modulo two. At odd primes those losses disappear. The scalar two in the local monodromy and the scalar two in the gluing defect are different tests. A meridian alone gives multiples of the signed edge and face vectors. The table charges the vectors themselves once marked, as in the earlier saturated block.

## Ordered vertices over the original constants

The original normal at $s=\epsilon=0$ is $x_0^2+i x_1^2$. Over $k=\mathbf Q(i)$ the two vertices are one closed pair, with slopes $\pm\sqrt i$. Separating their algebraic names requires exactly $k(\zeta_8)$ since $i$ has no square root in $k$. The reflection $x_1\mapsto-x_1$ itself is defined over $k$ and preserves the whole family. It acts on the integral joint image by $\iota(x,y)=(y,x)$ in the chosen coordinates. This is a geometric symmetry and a model of loss of the vertex name. We do not identify its entire Betti action with a Galois action on unmarked homology.

The fixed lattice $I^+$ is precisely the image of the diagonal, of rank 546. Indeed an integral fixed pair would have $y-x=x-y$ in the free lattice $L$. The negative lattice $I^-$ is given by $x+y\in R$, of rank 729. The integral cost of splitting both names into invariant and anti-invariant parts is
$$
          I/(I^++I^-)\ \simeq\ (L/R)/2(L/R)
                    \ \simeq\ (\mathbf Z/2)^{546}.
$$
The map sends a pair to $\overline{x+y}$ modulo two. If the class vanishes, subtract an integral diagonal lifting the half sum in $L/R$ and the remaining pair belongs to $I^-$. This also computes the rank 546 of $\iota-I$ on $I$ modulo two. On the common radical the reflection acts by a negative sign. Thus the split over rational coefficients omits an entire collection of integral parity obligations that remains even if orientations at both ends have been calibrated.
