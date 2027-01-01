# Two local halves and the price of an unmarked origin

[Study](campaign63_strata.md) · [Pilot and source link](campaign62_atc_context.md#6-a-common-half-can-preserve-a-lost-torsion-measurement) · [Finite tests](sixtythree/strata.py)

## What is really observed at thirteen?

Use the elliptic curve $E:y^2=x^3-25x$, $Q=(-4,6)$, $R=(-10+5i,25+25i)$. Substitution and the chord law give
$$
      2R=Q,\qquad \bar R-R=(-5,0).
$$
All three nonzero two-torsion points are rational. Thus $R+E[2]$ is the entire set of halves, none rational, and the cocycle $\sigma\mapsto\sigma R-R$ is the nonzero class factoring through the indicated quadratic field. It becomes zero over that field. In the two places at 13 given by $i=\pm5$ the reductions are
$$
 R_+=(2,7),\quad R_-=(4,4),\qquad 2R_\pm=(9,6).
$$
Put $A=(8,0)$, $B=(5,0)$ and $C=(0,0)$ in the reduced curve. The four halves are
$$
                    R_+,\quad R_-,\quad R_++B,\quad R_++C .
$$
Here $A+B=C$ and $R_- -R_+=A$. In particular the measurement inserts a comparison between two local lifts of a class which has already split locally. It is not a nonzero local connecting class at thirteen.

For any one common local half $H$, both labels $R_\pm-H$ lie in $V=E[2]$. Subtract them in $V$. The result is **exactly $A$ even if the two places are exchanged**, since $-A=A$. Subtracting each received point as its own origin instead gives two zeros. The four-label description persists on lifting these same halves to $\mathbf Z_{13}$ because of good reduction and étaleness of multiplication by two. The two roots of $-1$ lift uniquely, and reduction is bijective on this fiber, already split into four sections.

There is a second type of orientation. The automorphism $(x,y)\mapsto(-x,5y)$ interchanges $A,B$ and fixes $C$. Its action $J$ on $V$ is the involution
$$
        aA+cC\longmapsto aA+(c+a)C\quad(a,c\in\mathbf F_2).
$$
Use it on the **labels after subtraction**. Acting directly on the points of the original torsor would move the double as well.

## Cost before and after the readings arrive

A constant answer on the fixed pair alone would require no receiver. Instead test the actual set of halves, containing this pair, and specify a promise on their difference. Allow a reference half in each place and an exchange of the label orientation in each place. The receiver gets two labels $x_j=(a_j,c_j)$ after subtracting the private references and applying the stated exchanges. The true difference in the original axes is
$$
      D=J^{e_1}x_1+J^{e_2}x_2+(p,q)
        =(a_1+a_2+p,\ c_1+c_2+e_1a_1+e_2a_2+q).
$$
Here $(p,q)$ is the difference of the references. For fixed calibration every pair of labels occurs, by translation of the actual four halves. A sender knows the calibration before the observations, or learns the pair as well at the later date. A message selects a decoder valid for every promised pair. Prices are numbers of messages in a fixed alphabet.

| Allowed orientations and origins | Early, all $D$ | Early, $D\in\{A,B\}$ | Late, all $D$ | Late, $D\in\{A,B\}$ |
|---|---:|---:|---:|---:|
| Fixed axes, arbitrary relative origin | 4 | 2 | 4 | 2 |
| Common exchange, common origin | 2 | 2 | 2 | 2 |
| Common exchange, arbitrary relative origin | 8 | 2 | 4 | 2 |
| Independent exchanges, arbitrary relative origin | 16 | 4 | 4 | 2 |

For unrestricted inputs the early cost is precisely the number of different displayed functions. Changing a calibration parameter changes the function at some pair of labels. Late cost is the maximum number of answers at a single pair. Thus one **relative two-torsion label**, two bits, is exact for an unreported origin change with known axes.

On the exchanged-pair promise $a_2=1+p+a_1$. To recover the second output coordinate the only additional information needed is the affine function
$$
                    (e_1+e_2)a_1+q+e_2(1+p).
$$
A common exchange leaves just its intercept. With independent exchanges both coefficients are needed before disclosure. Fix $p$ and each of the four functions can occur. Two different ones conflict at an allowed $a_1$, proving the lower bound. After disclosure just its value suffices. The two answers at a fixed pair prove necessity. The [ledger](../artifacts/campaign63/strata.json) also tests the costs directly by conflicts, cliques and attaining partitions.

## Reverse test on a K3 where the labels are part of the geometry

Return to the [actual reduction at five](campaign62_strata_reduction.md#two-quotients-of-one-curve). The genus-two curve $v^2=r^6-1$ has two elliptic quotients to $E_0:y^2=x^3+1728$ over $\mathbf F_{25}$. Their joint pullback $E_0^2\to J(C)$ has kernel
$$
              \{(T,\pi T):T\in E_0[2]\}
$$
where $\pi$ is the fifth-power Frobenius. The three nonzero points have abscissae $\rho,\rho\zeta,\rho\zeta^2$ for $\rho=-12$, $\zeta$ of order three. The first is fixed by $\pi$ and the other two are exchanged. This gives exactly the preceding involution on two-torsion after labeling the fixed nonzero point $C$. The actual matching on the six Weierstrass points uses $r^{10}=r^{-2}$.

Label the two section blocks by $P,Q_0$ as in that calculation, with $\mathcal O=\mathbb Z[\zeta]$. The geometric quotient gives the sharp condition
$$
       (aP+bQ_0)/2\text{ is a section}\quad\Longleftrightarrow\quad
                                  a=b\bmod 2\mathcal O.
$$
Losing a **common** choice of $\zeta$ does not change admissibility. Independent choices require one bit to test all pairs. Indeed the reported coefficients $(\zeta,\zeta)$ modulo two can mean a permissible pair or $(\zeta,\zeta^2)$, which fails. The relative orientation recovers the answer and is necessary. Measuring the matching at just the fixed two-torsion point cannot provide the bit. One specified non-rational point supplies it.

If each instrument may also change by multiplication by $\zeta$, the possible relative permutations of the three nonzero points form $S_3$. All **six** early instructions are necessary and sufficient for an arbitrary coefficient pair. Different permutations disagree at a nonzero point, so one can hold the data fixed and reverse the answer. A single named nonzero-point image leaves a transposition unresolved, whereas two named images suffice. After learning just the first coefficient, three messages naming its image suffice and are necessary on nonzero inputs. The earlier origin translations would be illegal for this geometric test. A nonzero translation does not preserve the identity of the quotient kernel. This is the first place the half-torsor calibration model would overcharge the actual K3 comparison.
