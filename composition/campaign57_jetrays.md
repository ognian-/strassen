# Two clocks exchange the hard phases

[Question](fiftyseven/phasegraphs.md) · [The new physical pair](campaign57_thirdphase.md) · [Earlier return maps and coefficients](campaign56_sixthjet.md) · [Arithmetic identities](fiftyseven/jetrays.py) · [Tables](../artifacts/campaign57/jetrays.json) · [Direct composition and inverse](fiftyseven/jetslip.py) · [Checks](../artifacts/campaign57/jetslip.json)

For every $h\ge2$ take the two closed paths of length $n=18h$ with $p=6h$ in the three-phase construction. Allow **independent** starting points and clock origins, retaining repeats. The smallest order separating all pairs of starts in the common entire family is as follows. The results hold also when both traversals are reversed, and when reading the inverse germs.

| Chart | Orders needed | Number of pairs still tied just before the last order |
|---|---:|---:|
| Constant slope one with the original digits | 6 | $(12h-3)^2+(6h)^2+9$ |
| Shortcut wave with zero digits | 6 | $216h^2-72h+44$ |
| Ordinary wave with zero digits | 3 | $3n^2$ except $5n^2$ at $h=2$ |

This reverses the distinction between the clocks for the first LVI example. That example had 46 late pairs on ordinary time and none on shortcut time. Even at constant slope one its quartic sufficed. Here the two paths can have *identical occupation counts and first five return coefficients*. Reading one ordered second-level sum at the next order resolves them.

## Constant slope one

Write $q=2h$, $A=DNE$, $F=DNNEED$. Cutting three positions before the archived start gives the cyclic words
\[
  F A^{q-3} F A^{q-2} F A^{q-1},\qquad
  F A^{q-3} F A^{q-1} F A^{q-2}.
\]
Indeed each marker replaces two normal blocks across its left boundary. Use $c=C-K$ and $B$ of the earlier expansion. Each block map at the central point has linear coefficient one and quadratic zero. Its cubic and quartic vector, by direct composition with digits $(d_E,d_N,d_D)=(1,-1,0)$, is respectively
\[
   a=(3c-2,3B-c+1),\qquad
   f=2a+(0,2-2c).
\]
Reversing the letters in each block reverses the two quartic corrections to the base $3B,6B$. The same arguments apply with those signs.

For such tangent maps the two orders of composition agree through degree five. At degree six their difference is the determinant of their cubic and quartic vectors, up to sign. This follows by keeping the two cross terms with coefficients three and four. At the displayed cuts the words differ by one net interchange of $A$ and $F$. Thus the difference at six is $\pm(3c-2)(2-2c)$ and the common cubic and quartic vector is $R=3((q-2)a+f)$.

At two other starts the returns are conjugate by their respective prefixes. The quartic changes by the prefix quadratic times the total cubic, up to a common sign. The total cubic is nonzero. Thus these prefix sums must agree for a tie through four. They occur at levels $0,-1,-2$ with counts $6q-3,3q,3$ on each path, by inspecting the two blocks. The reversed counts are reflected. Undo one common conjugation. The relative prefix $D$ now has zero quadratic. In particular every quartic tie survives through five.

Its cubic and quartic entries are integral polynomials in $c,B$ of forms $r+sc$ and $r'+s'c+t'B$. In the local quartic $B-Kd$ the sum of the $-Kd$ terms cancels since the relative quadratic is zero. Inversion preserves that relation with the signs of the digits reversed. No two cubic terms can interact below degree five. The relative prefix changes the sixth difference by $\pm\det(R,(D_3,D_4))$. Every polynomial coefficient of this correction is divisible by three. The original constant term has magnitude four. Cancellation at the actual parameter is impossible. The monomials $1,c,c^2,B,cB$ have distinct degrees $0,3,6,4,7$ in $\pi$, which is transcendental.

## The two gain clocks

At date $i$ use $a_i=2^{e_i}$ with $e_i$ the horizontal displacement times the current clock sign. Rotate the resulting stream, retaining all initial alignments. Let $z_i=\sum_{j<i}e_j$. After removal of the final multiplier the cubic is $CU-KV$ where
\[
 U_i=2^{2z_i-e_i},\quad V_i=2^{2z_i},\quad Y_i=2^{3z_i-e_i},\qquad
 U=\sum U_i,\quad V=\sum V_i,\quad Y=\sum Y_i .
\]
Equality at matched multiplier requires equality of $U,V$ since $C/K$ is irrational. A common multiset of $(z_i,e_i)$ forces agreement through order five. By the [ordered term calculation](campaign56_sixthjet.md#unmarked-clocks-and-the-first-order-six-test), equality through six then requires both
\[
          P=\sum_{i<j} U_i Y_j,\qquad T=\sum_{i<j} V_iY_j
\]
to agree. These tests are over the actual real chart. Reversion preserves the first differing degree by composition with two invertible series.

### Ordinary time

The exponent totals for the three origins on either word are $-12h+18,-6,12h-12$. This gives the stated multiplier ties. For any total divisible by six, rotating past a prefix scales $U,V$ together by a power of four modulo $4^6-1=4095$. Moving a term past the end adds a multiple of six to its exponent coordinate, and two is a unit.

For each origin and each of $h_0=2,3,4$, the two signatures modulo 4095 are affine in $i$ at $h=h_0+3i$. Every gap receives six copies of $A$ per increment, returning the clock and contributing an exponent divisible by six. All existing contributions retain their residue and the inserted contributions repeat. This works also after reversing the streams. Thus a test of the first **two** signatures followed by all $0\le i<4095$ and all six powers of four is exhaustive. There are no matches in both coordinates, including in the two extra comparisons of origins at $h=2$ checked separately. The archive gives the seed values and the zero counts. Quadratics vanish and cubic always finishes the task.

### Shortcut time

Both totals are zero. With initial origin $m=0,1$ on the left, use $1-m$ on the right, and subtract $s=2-4m$ from each right $z_i$. Both occupation multisets now agree. In reverse use $-s$. This follows by counting at $h=2,3$ since adding two copies of $A$ per gap restores both clock and exponent and hence makes every multiplicity affine. On the right a rotation by seven dates actually realizes the shift, or by $n-7$ in reverse. No other origin pairing can tie even after rotations. The two left ratios $U/V$ differ by the nonzero cross numerator
\[
 (714h+195)(504h+585)-(1428h+1905)(252h+45)=28350(1-h).
\]
In reverse their roles exchange. For the matched origins the cubic ties exactly when the two starts have the same adjusted $z$. Summing the squares of the counts at each $z$ gives $108h^2-36h+22$ per origin. Values at three sizes suffice by the same affine insertion.

In the common coordinates let $\Delta P=P_L-2^{-5s}P_R$ and similarly for $T$. A change of start after a prefix ending at level $v$ gives
\[
 P'=2^{-5v}(P+U Y_{\rm pre}-Y U_{\rm pre})
\]
and the same formula for $T$ with $V$ replacing $U$. For a tied pair the rescaling factors agree. Therefore agreement through six would require
\[
                 (V\Delta P-U\Delta T)/Y \ \in\ \mathbb Z[1/2].
\]
This eliminates the two unknown prefixes. The numerator is at most quadratic here. Each of $P,T$ is at most quadratic by insertion, and their **differences** are affine, as the three sizes in the archive verify exactly.

For reproducibility the table gives $Y/21$ and $(V\Delta P-U\Delta T)/21$ up to powers of two, with the latter left as an integer quotient for easy comparison to the raw ordered sums.

| Orientation and origin | $ah+b$ | $dh^2+eh+f$ |
|---|---|---|
| Forward 0 | $244h+273$ | $(114598260h^2+119225925h-15035895)/21$ |
| Forward 1 | $488h+1533$ | $(-229196520h^2-869412285h-459424980)/21$ |
| Reverse 0 | $488h+1533$ | $(61334280h^2+185296545h-33127920)/21$ |
| Reverse 1 | $244h+273$ | $(-30667140h^2-20707785h+20195595)/21$ |

The linear denominator is odd, so it must divide $db^2-abe+a^2 f$ after multiplication by $a^2$. The odd part of each absolute constant is $61^2\cdot14805$. The denominator is coprime to 61. Neither progression for $h\ge2$ contains a divisor of 14805. The code just tries the finitely many terms no larger than this bound. This proves separation for every pair of starts.

## Independent return calculations

For $n=36,54$ the code expands the original window $\exp(-8u^2)\cos^8(\pi u)$, sine and local correction separately through order six, substitutes the formal parameter values 3 and 17 modulo 1000003 and composes in every phase. It computes the inverse by reverting each local map in reverse composition order and checks both products and reversion of the return itself. The first differing orders agree with the real coefficient proof. For example at 36 the constant chart has 702 quartic and 594 sixth-order separations. Shortcut has 4,420 cubic and 764 sixth-order ones. Ordinary has 5,184 first and 6,480 cubic ones. The independent reductions test the algebra. The real conclusion rests on the preceding proof. The old two placements and all three previous pairs on both clocks are replayed as controls.
