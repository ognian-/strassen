# Can a third-order sensor carry a seventh difference?

[Forecast](fiftysix/triples_plan.md) · [Angular experiment](campaign56_anglesweep.md) · [Physical addresses](campaign56_physicalodd.md) · [Exact check](fiftysix/sliding.py) · [Data](../artifacts/campaign56/sliding.json) · [Tests](../test_composition56_anglesweep.py)

The answer depends on the retained sign. With seven independently switchable marks in the imaginary octonions and a full constant Gram matrix, **every squared associator is constant**. Retain the signed three-form and a three-visit experiment already gives a nonzero seventh difference. For an integral unit it takes at least seven visits in the scalar model below. Seven consecutive cyclic triples attain it. At six marks, two disjoint squared readings attain a unit. The same marks on four sliding windows give its negative.

## The information bound

At site $i$ write the mark as $c_i+s_i d_i$ with $s_i=\pm1$ and $d_i\ne0$. Taking the coefficients of $s_i$, $s_j$ and $s_i s_j$ in every Gram entry, including the diagonal, gives
\[
  \langle d_i,c_j\rangle=0\quad\text{for all }i,j,\qquad
  \langle d_i,d_j\rangle=0\quad(i\ne j).
\]
With seven sites the differences span. All centres vanish. Trilinearity multiplies either the three-form $\varphi$ or the associator vector on a triple by the product of its signs. The norm, the square and every future scalar depending only on those squares are blind. This uses one mark per independent site and a fixed multiplication. A transported common law preserves the statement.

For signed visits on fixed triples, omit zero forms and form the binary matrix $B$ of triple supports. The observations are exactly the parity bits $Bx$ for $s_i=(-1)^{x_i}$, after dividing by the known nonzero values at the reference. Every integral response to those bits is constant on the fibres. The seventh Boolean difference is zero if the all-ones vector is outside the row span, by cancellation along an odd vector in the kernel. Otherwise it is a multiple of $2^{7-\mathrm{rank}(B)}$. The indicator of zero output gives precisely the negative of that number. Even if the triple choice depends on previous signs, each leaf fixes at most the number of parities read. Summing over leaves gives the same divisibility bound with the worst-case number of visits in place of the rank. Every nonzero top difference requires covering seven marks, hence at least three visits.

In the original basis read the Fano star $123,145,167$. Each coefficient is nonzero, the rows are independent, and their sum covers each site oddly. The result is $-16$. For the cyclic order read $123,234,\ldots,712$. These seven rows are independent because a kernel word must be 3-periodic by subtracting successive equations, hence constant by the cycle of length seven, then zero. Each column has weight three. Uniqueness forces **all** the rows to detect even a nonzero seventh difference using this menu. Adjacent triples cannot both be Fano lines of a basis of homogeneous units. Use the same orthogonal reflection as in the six-site trial below. Direct evaluation gives seven nonzero signed calibrations. Their product of zero-parity tests gives $-1$. The known menu of seven calibration factors and the reference sign are extra data.

## Making the test a critical-orbit decision

Use periodic complex maps $z\mapsto z^2+c$. At each signed visit put $c=17/64$ for agreement with the reference sign, zero otherwise. The root condition is that the critical orbit escapes. For each of the 128 assignments the checker certifies escape in every phase exactly for the all-high word, and trapping in every other case. This implements the previous indicator with a fixed affine conversion per signed reading.

In the six-site experiment let $w=(5,1,6,3,2,1,1)$, $D=w^tw$ and $R=I-2ww^t/D$ on the imaginary part. Use
\[
 u_i=R\bigl((-1)^{x_i}e_i+\tfrac83 e_7\bigr), \qquad 1\le i\le 6 .
\]
This choice of reflection was selected in an exploratory search. The Gram matrix is $I+(64/9)J$ with every three-site principal determinant $67/3$. For each visit apply the original unsigned coupling
\[
 c=\frac{\|[u_i,u_j,u_k]\|^2}{320}
   =\frac{67/3-\varphi(u_i,u_j,u_k)^2}{80}.
\]
Across the 64 assignments the two phases $123,456$ give 23 escaping words and difference $+1$. The four phases $123,234,345,456$ give 25 and $-1$. A single visit misses a site. In a prescribed consecutive stream starting at 123, the first three visits still miss site six. These give sharp visit counts in the two classes. Storing the last two marks suffices for the sliding readout. In the signed seven-cycle an early decision that every observed parity agrees needs only one accumulated flag besides the position and the triple inputs. Retaining individual signed answers is a different task.

Every assertion about dynamics above permits complex errors of modulus at most $2^{-21}$ per phase. [The certificate routine](fiftysix/anglesweep.py) checks strict cyclic discs or outward-rounded escape from each critical phase. The radii and exit bounds are in units of $10^{-14}$. Periodic errors define a return polynomial, whose critical points map to zero at a phase by the chain rule. This justifies using the connectedness test from the [pilot](campaign56_octonions.md). For arbitrary nonperiodic errors the same inequalities certify boundedness or escape alone.

## Replay on labelled populations

For each supplied positive and negative realization in the two address banks, read the lexicographically first unit coordinate of its signed column. Use the recorded radius, start and mask and pool all cyclic starts of each selected record, keeping multiplicities. There is no resampling after observing the triple outcomes. On $m$ chosen coordinates, inclusion–exclusion annihilates every monomial of degree less than $m$ against this signed population. Therefore the exact change in the number of escaping records must be the coordinate times the top difference. The checker counts each side directly for the prime and shortcut records with stored addresses. The normalization is one count per cyclic start. These are top differences of a calibrated geometric reading on supplied data. Neither the octonion multiplication nor the choice of real frame is inferred from the integers.

There are 32 bank and column combinations on twelve slots and 268 on fourteen. For example, on shortcut 6, start convention 1, band beginning at radius 4,096, the first twelve-slot pair has 144 pooled records per side. The two disjoint visits give 50 and 51 escapes. The four sliding visits give 53 and 52. On the fourteen-slot prime bank beginning at 49,152, convention 2, column 21 has 126 per side. The Fano star gives 7 and 23, the sliding cycle gives 0 and 1. Combinations in one bank can reuse records. These figures are exact comparisons of the selected populations.
