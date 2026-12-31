# Knots from the eight-site test

[Earlier closure observer](campaign26_knots.md) · [Prediction](fiftynine/closures.md) · [General theorem](campaign59_colourbits.md) · [Short search](fiftynine/closures.py) · [Data](../artifacts/campaign59/closures.json) · [Independent polynomials](fiftynine/colourcheck.py) · [Coefficients](../artifacts/campaign59/colourcheck.json)

**Two 24-crossing diagrams produce different knots even though their Alexander, Jones and HOMFLY-PT polynomials agree.** The shortest directed addition to this pair that again gives knots and distinguishes by determinant costs two crossings. Directed continuation is a measurement on a chosen presentation. The number of colourings needs no such marking.

## A pair one can write out

Use $a=\sigma_0,b=\sigma_1$ and capitals for inverse crossings. Read the signs $++-+-+--$ as $ab$ and $baBa$ respectively. Reverse the sequence of **blocks**, retaining their internal order. The words are

~~~text
ababbaBaabbaBaabbaBabaBa
baBabaBaabbaBaabbaBaabab
~~~

Their reduced Burau matrices at $-1$ in the [Work 65 convention](campaign26_knots.md#1-which-closures-are-allowed) are
\[
 P=\begin{pmatrix}-53&-125\\-39&-92\end{pmatrix},
 \qquad Q=\begin{pmatrix}-111&49\\77&-34\end{pmatrix}.
\]
Both have determinant one and trace $-145$. The knot determinant is 147 in both cases. The Smith lists of the differences from the identity are $(1,147)$ and $(7,21)$. At seven this gives 49 and 343 colourings including constants. Both endpoints are three-cycles. A single additional crossing gives an odd permutation, ruling out a knot. Appending $aa$ gives knot determinants **225 and 7**. The first reading can thus be selected by a short directed continuation even though it cannot be selected by these three polynomials on the original closures.

An entirely positive control uses $ab$ and $aaaabb$. It gives 32-crossing diagrams with the same determinant 147 and the two colour counts in reverse order. No claim is made here of equality of polynomials *between* the two families.

## What counts as a knot reading

The permutation is a three-cycle exactly when $\operatorname{tr}P$ is odd. This follows by reducing the two generator matrices modulo two. For Fox colourings put colours $(x,y,z)$ on the three strands of a slice. Apply a positive crossing to two consecutive entries by $(u,v)\mapsto(2u-v,u)$ and use its inverse at a negative crossing, composing rightmost first. This is the ordinary linear crossing rule. Its solution count is invariant under Reidemeister moves by unique extension over the first two and the identity $2u-(2v-w)=2(2u-v)-(2u-w)$ for the third. Compare the [fixed-point description](https://arxiv.org/abs/2608.29046).

In coordinates $(y-z,x-y,x-y+z)$ the action splits integrally as the Work 65 matrices $A,B$ on the first two coordinates and the identity on the last. The change is invertible, since $z$ is the third coordinate minus the second. Closing the strands means taking fixed points. With Smith factors $g,d$ of $P-I$, the number of colourings modulo any $q$ is therefore
\[
                        q\gcd(q,g)\gcd(q,d).
\]
In particular the proposed distinction is a genuine invariant of the closed knot. The [small search](fiftynine/closures.py) also enumerates all $7^3$ assignments directly. Transport the input and output basis together at a cut and this count does not change. Changing just the output modifies the closing equation. Changing just the suffix under a new basis can likewise change a marked measurement.

## Why the polynomials agree

Write $\psi$ for the reduced Burau representation with
\[
 \psi(a)=\begin{pmatrix}-t&1\\0&1\end{pmatrix},\qquad
 \psi(b)=\begin{pmatrix}1&0\\t&-t\end{pmatrix}.
\]
Binary reversal in two fixed blocks preserves the trace over the entire Laurent ring by Cayley–Hamilton. The writhe $w$ agrees by counts, so the determinant $(-t)^w$ also agrees. The Alexander polynomial is $\det(I-\psi)/(1+t+t^2)$ up to a Laurent unit by the [Burau closure formula](https://www.mit.edu/~anser/files/burau.pdf#page=3). The Jones polynomial is $(-\sqrt t)^w(t+t^{-1}+\operatorname{tr}\psi)$ by [Stoimenow, equation (2.8)](https://www.emis.de/journals/SIGMA/2014/105/sigma14-105.pdf#page=7).

For completeness here is the stronger skein implication in this normalization. Use $v^{-1}P_+-vP_-=zP_0$ for HOMFLY-PT as in [Stoimenow, equation (2)](https://arxiv.org/pdf/math/0606435#page=6). Normalize a closed braid by multiplying its polynomial by $v^{-w}$. This gives a cyclic functional satisfying $T-T^{-1}=z$ at each generator. Every such functional is determined by its three values on $1,a,ab$. Eliminate inverses and reduce squares by $T^2=1+zT$. A cyclically alternating positive word of length at least four acquires a square by replacing its initial $aba$ by $bab$ or conversely. One-letter words are conjugate, and the two alternating pairs are cyclic shifts.

Substitute $t=s^2,z=s^{-1}-s$. The two scalar representations with generator values $s^{-1}$ and $-s$, and the matrix trace of $s^{-w}\psi$, satisfy these same relations. Their value triples are
\[
 (1,s^{-1},s^{-2}),\quad (1,-s,s^2),\quad (2,z,-1).
\]
They are independent over the rational function field, already independent at $s=1$. Thus every cyclic skein evaluation is a linear combination of the three. Equality of writhe and Burau trace gives equality of the normalized evaluations and then of HOMFLY-PT, since the substitution for $z$ is injective. This is the dimension-three trace argument specialized to the precise observer used here.

The [independent calculation](fiftynine/colourcheck.py) multiplies the Laurent matrices, divides the Alexander numerator exactly and computes the Jones coefficients. It separately multiplies crossings on the six permutation basis elements of the Hecke algebra. An ascent gives the new permutation. A descent also contributes $z$ times the old one. For an inverse crossing subtract $z$ times the old one in either case. In the cyclic functional the longest element $aba$ contributes the value at $a$ plus $z$ times the value at $ab$. The archived skein entries are coefficients of the three formal trace values in powers of $z$, allowing comparison before any evaluation of $v$.

## What has been minimized

For this fixed eight-block word, allow any two nonempty three-braid blocks. Charge the sum of their written crossing lengths. Require knots and different Smith lists at $-1$. The exact minimum is **six** for signed blocks and **eight** for positive blocks. Breadth-first enumeration retains each reachable integral matrix only at its least cost. This projection is sufficient for the two acceptance conditions and each matrix retains a realizing word. Replacing a block by a shorter one with the same matrix preserves those conditions. A scalar block commutes with the other and cannot help. In the signed search, at the optimum 2,472 of 3,716 matrix pairs produce knots, 88 of those split. With positive blocks the counts are 566 of 904 and 36 splits. Every diagram costs four times the block sum. This is a minimum in the stated representation, with no minimization over Reidemeister moves or over other sign words.

## Four short simultaneous witnesses

A second use of [block reversal](campaign59_colourbits.md#substitution-preserving-every-trace) gives a less expensive finite test than the general construction. Put $X=$ `bbbbAbbbbAAb`. Form $Y$ by concatenating either the following list or its reverse, and likewise $W$ from the second list.
\[
    (X^2,a^{-1},X,a^2),\qquad (Y^4,a^{-6},Y,a^{-1}).
\]
The two reversals are independent. In the proof of (3) take $Z=a$ and allow the displayed signed exponents. The same trace argument works over the Laurent field since the inverse of $a$ is a linear combination of the identity and $a$ by its characteristic equation. Alternatively the archive checks the three traces directly. Each word has 202 crossings, writhe 88 and trace $192726743763874550958704769487$ at $-1$. All four are knots.

| First reversal | Second reversal | First divisor | Colourings at 7 | Colourings at 11 |
|---|---|---:|---:|---:|
| no | no | 77 | 343 | 1,331 |
| no | yes | 7 | 343 | 121 |
| yes | no | 11 | 49 | 1,331 |
| yes | yes | 1 | 49 | 121 |

The construction was found by prescribing a common invariant line at seven and eleven. The lower-left entry of $X$ is $-77$, and the upper-left is 16. The latter has order three modulo seven and order five modulo eleven. After the first stage, at seven the second exponent pair sums to $-7$, so the second reversal leaves the first choice readable. The finite construction is a witness, without a shortest-length claim. A signed search and a positive existence proof meet different implementation requirements.
