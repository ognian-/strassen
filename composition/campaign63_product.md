# Rational degree eighteen fails at the second reading

[Forecast](campaign63_product_forecast.md) · [Starting constraints](campaign62_product.md) · [Checker](sixtythree/product.py) · [Receipt](../artifacts/campaign63/product.json) · [Independent checks](../test_composition63_product.py)

On $X:\sum x_i^{33}=0$ consider the twenty-character summand marked by $(19,7,13,10,28,22)$. A **rational-coefficient equation** detecting this summand, allowing a rational primitive Betti witness with a nonzero projection there and arbitrary other Hodge components, has degree **at least nineteen**. This concerns the field of the section. The argument puts no field requirement on an algebraic representative. The finite steps below use the [LXII exclusions](lxii_hodge/README.md) through seventeen and the rational reduction at eighteen.

There is a sharp first-order control. In the cubed variables $y_i=x_i^3$ set
\[
 h_6(y)=\sum_{|u|=6}y^u .
\]
This passes first order with a genuine rational witness of the required projection. Conversely every rational degree-eighteen candidate must be a scalar multiple of this polynomial and its exceptional coefficients must alternate. An order-two test of the **same equation and witness** gives a nonzero multiple of six.

## The fifteen coordinate lines must all be filled

Assume a rational equation exists. By [the mixed reduction](campaign62_product.md#the-first-rational-degree-forces-a-sextic-with-wide-support) its equation is $F(x^3)$ with $F$ a homogeneous rational sextic. Use the raw coefficients $c_v$ of the rational Betti vector in [the period convention](lxii_hodge/grades.md). The exceptional labels are all permutations of
\[
 v=3w+d\mathbf1,\qquad
\begin{array}{c|c|c}
 &d&w\text{ in increasing order}\\ \hline
 D&1&(0,1,5,7,8,10)\\
 C&1&(2,3,4,6,7,9)\\
 B&2&(0,2,3,5,9,10)\\
 A&2&(1,3,4,6,7,8).
\end{array}
\]
Every active exceptional label brings its entire orbit of twenty under unit multiplication modulo 33. At a target $z$ with $0\le z_i\le10$ the first-order equation is
\[
                  \sum_w c_{3w+d\mathbf1} F_{z-w}=0.                  \tag{1}
\]
Take $|z|=37$ at $d=1$ and $|z|=35$ at $d=2$. Use that grade only, with missing terms zero. The two grades have different residues and no other eligible labels have either constant residue.

### First a finite support deduction

Write $J$ for the set of axes on which an active exceptional label has an entry divisible by eleven. Each orbit singles out precisely one such axis and each of its labels singles out the same one. All subsequent rows must use the **same** $J$.

1. Some active monomial has exponent five on an axis in $J$.
2. Starting at that monomial and an orbit marked at the same axis forces **all thirty** ordered $5+1$ monomials and **all 144** orbits.

Here are the exact finite checks. To disprove the negation of 1, start with every possible pair of a monomial and an orbit, transporting that orbit by a slot permutation to the designated orbit. Keep its axis set $J$ in the transported coordinates, so it contains axis 5. Initially forbid exponent five anywhere in $J$. In each of the 4,935 live contributions across that orbit and the 462 monomials require a distinct partner $(u,p)$ in (1). For a source $(s,o)$ all three pairs $(u,o),(s,p),(u,p)$ must still be possible. Transport $J$ too when putting $p$ into the designated coordinates. If its marked axis lies outside $J$ the test automatically fails. Delete failed pairs synchronously. An actual set of active pairs would survive by induction, including every simultaneous permutation of that set. Thus the fixed transport used for a partner need not agree with an earlier choice of ordering for that orbit.

| Size of $J$ | Initial count | Last positive | Passes to zero |
|---:|---:|---:|---:|
|1|457|35|11|
|2|2260|10|7|
|3|4470|205|6|
|4|4420|230|6|
|5|2185|50|7|
|6|432|11|11|

For 2 keep the seventeen binary target shapes in `BINARY` and all their permutations. Enumerate the two decompositions of each, using every possible exceptional label. Whenever the monomial of one occurs and its label orbit occurs, force the opposite monomial and label orbit. Start at the fixed marked orbit and each of the five choices of the other axis in $5+1$. Every closure reaches **285** forced monomials including all $5+1$, and all orbits. This is a joint implication on two supports. Counting labels without remembering which axis sees eleven leaves a false escape in step 1.

### Then the coefficients

For a fixed label shape take a ratio of two coefficients related by swapping entries. If rational, the same ratio holds after multiplying **both** labels by any unit modulo 33. Indeed in [equation (3)](lxii_hodge/grades.md#the-common-coefficient-normalization) the common symmetric Gamma product cancels. The rational Fourier evaluations give $\sigma_t u_v=u_{tv}$. The factor $(-1)^{j-1}/(i\sin(\pi j/33))$ is $-2/(\zeta^{17j}-\zeta^{-17j})$ and transforms in the same way. This assertion requires a ratio on a common shape and does not individually fix the transcendental period.

At $B$ take $z=(0,2,6,8,9,10)$. Exactly two terms occur. Their labels swap $w=3,5$ at axes $i,j$, giving respectively $F_{3i+3j}$ and $F_{i+5j}$ in multi-index notation. Consequently the coefficient ratio after moving the special entry from $i$ to $j$ is
\[
                    r_{ij}=-F_{3i+3j}/F_{i+5j}\in\mathbb Q^\times.
\]
It is independent of the other slots. Multiplying both labels by all units transports this rule to swapping the special entry with **any** other entry, on all four shapes. The units preserving $B$ already rotate its five nonspecial entries transitively. In particular $r_{ij}r_{ji}=1$.

Moving the special entry round $i,j,k,i$ transposes the two nonspecial entries at $j,k$, with ratio $r_{ij}r_{jk}r_{ki}$. At fixed $i$ this defines a character on permutations of the other five slots because each ratio is independent of the contents. All transpositions have the same sign $\epsilon$. Moving the special entry to a fourth slot commutes with the disjoint transposition and preserves the ratio, so this sign is independent of $i$.

Use these four binary targets on $D$, in every slot order. We display exponents of $F$ in the original slot order. The first term uses $w=(0,1,5,7,8,10)$.

| $z$ | First term | Second term | Swapped values |
|---|---|---|---|
|$(0,6,6,7,8,10)$|$(0,5,1,0,0,0)$|$(0,1,5,0,0,0)$|1,5|
|$(0,5,6,7,9,10)$|$(0,4,1,0,1,0)$|$(0,0,5,0,1,0)$|1,5|
|$(1,4,6,7,9,10)$|$(1,3,1,0,1,0)$|$(0,4,1,0,1,0)$|0,1|
|$(0,4,6,8,9,10)$|$(0,3,1,1,1,0)$|$(0,3,1,0,2,0)$|7,8|

By the second row $F_{4i+j+k}=-\epsilon F_{5j+k}$. Symmetry in $j,k$ and the first row force $\epsilon=-1$. By the third row $F_{3i+j+k+l}=F_{5k+l}$. Permuting $j,k,l$ shows all the ordered $5+1$ entries have the same value $t\ne0$. All $411$ and $3111$ entries equal $t$ too. In the fourth row the second monomial has fixed shape $321$ on three axes. For the ratio $r_{ij}$ the destination $j$ is its exponent-two slot and the source $i$ can be any of the unused three axes. Thus $r_{ij}$ is independent of $i$ at fixed $j$, by varying the other two occupied axes as well. Reciprocity forces all these numbers to be the same sign, which the three-step transposition forces to be $-1$. This gives full alternation on each label shape and $F_{321}=F_{33}=t$ on every assignment.

### A converse before the second observation

For an alternating coefficient array on any one shape, $h_6$ solves (1). The sum up to the common factor is the determinant of $[w_j\le z_i]$ with the $w_j$ increasing. For nonvanishing the sorted $z$ must interlace, $w_j\le z_j<w_{j+1}$ up to the last and $w_5\le z_5\le10$. This gives $\sum(z_j-w_j)\le10-5-w_0<6$.

The reverse implication now uses the same rows on $F-t h_6$. The known zero shapes are $51,33,411,3111,321$. Each next row has exactly one term outside the already zero shapes. All label coefficients are nonzero. Read every permutation of the row to force the entire new shape.

| Target $z$ | Forced zero shape |
|---|---|
|$(1,4,5,8,9,10)$|42|
|$(1,5,6,7,8,10)$|6|
|$(0,4,5,7,9,10)$|222|
|$(0,3,7,8,9,10)$|2211|
|$(1,2,7,8,9,10)$|21111|
|$(3,4,5,7,8,10)$|111111|

In particular merely checking that a term exists on each coordinate line loses information. Every one of the fifteen restrictions has the **same** seven coefficients.

To realize the positive first-order control take the [rational vector with $u=1$](campaign61_orbit_arithmetic.md#what-is-measured) in the designated summand and sum its pullbacks by all six-coordinate permutations. On the original orbit its coefficients agree within each sorted shape, since the special slot is fixed. Each shape has five such labels related by five-cycles on the first five slots. Hence each coefficient receives five equal signed contributions, with the sign from the volume form. This gives a rational class with nonzero required projection and exactly the alternating behavior just used.

## The geometric obstruction

Scale the equation to $h_6(x^3)$. Use [the tube formula](campaign62_scroll_tube.md) in order two at
\[
 h=(31,28,16,10,4,1),\qquad |h|=90=60+2(33-18).
\]
Since every exponent of the square is divisible by three, the residue condition selects only $v\equiv\mathbf1\bmod3$. It excludes all other Hodge summands except types $D,C$ including their permutations. Write $z=(0,1,5,7,9,10)$. For a label $v=3w+\mathbf1$ and reduction on axis $i$, the requested square coefficient is that at $z-w+11e_i$ in $h_6^2$. Charge the [factor](campaign61_meridian_higher.md#one-pole-convention-for-all-the-tests) $(33-v_i)/99$. The raw complementary pairing has a common nonzero scale by [the Fermat convention](campaign61_orbit.md#why-the-raw-coefficients-are-the-right-ones).

Sum the signed counts of ordered decompositions multiplied by $33-v_i$. There are 1,408 contributions on $D$, giving $(0,0,0,0,2,4)$ over the six reduction axes. Type $C$ contributes nothing. The result is therefore $6c_{(1,4,16,22,25,31)}/99$ times the common nonzero scale. This contradicts geometric support, even with other characters available. Averaging over the possible reductions after erasing their factors would not give the same test.

This result excludes rational equations at eighteen. It leaves unrestricted complex coefficients at ten and the first actual rational detector open. The incidence and signed counts are finite calculations with reproducible witnesses, separate from a machine-checked proof.
