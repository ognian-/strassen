# Finite translated readings for a noncommutative Gaussian code

[Lean derivation](Translation.lean) · [Work 65 controls](translation.py) · [Tests](../../../test_composition57_gln_translation.py) · [Tables](../../../artifacts/campaign57_pilot/gln_translation.json) · [Three punctures](punctures.md)

A late step in the number-field argument has a precise consequence for our theory of search. Under the code assumptions in the clone, **every Lie quotient compatible with the complete translated observations can already be read with finitely many left marks**. This holds even when the flow is noncommutative. The theorem supplies existence. Our pure braid examples price the marks and the precision. They test an algebraic part of the argument and are not constructions of the analytic code.

## 1. A direct consequence in the actual definitions

Use [`Flow`, its Lie predicate and its quotients](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Foundations/Flow/Defs.lean#L7-L20), [`Code` and `Faithful`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Foundations/Defs/Code.lean#L25-L49), and the [translation theorems](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Foundations/CodesAndCurves/Translation.lean#L130-L178) of the pinned checkout. The position map is additive and has compact kernel $K$. Write $A(x)$ for the code value. The proof derives right translation invariance of the distance from intersection ranks. Its height argument also gives
\[
           A(x)=A(y)\quad\Longrightarrow\quad \operatorname{pos}x=\operatorname{pos}y .
\]
Faithfulness tests all $z$ in $A(zu)=A(z)$ for a common $u\in K$. The source's final step to injectivity of $A$ uses commutativity.

For a quotient $f:Z\to Y$ of flows assume that
\[
 u\in K,\quad A(gu)=A(g)\text{ for every }g
       \quad\Longrightarrow\quad f(u)=1.
\]
There is no need to assume that $Z$ is Lie. Assume the no-small-subgroups condition on $Y$ used in the source. Then there is a finite $T\subset Z$ such that
\[
         A(gx)=A(gy)\quad(g\in T)\qquad\Longrightarrow\qquad f(x)=f(y).
\]
Indeed $S_g=\{u:A(gu)=A(g)\}$ is closed by continuity. It is a subgroup because equality is stable under every common right translation. Apply [`Flow.Lie.exists_finset`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Foundations/Flow/LieNoSmallSubgroups.lean#L35-L44) to these subgroups. The proof of that lemma uses compactness to exclude points of $K$ mapping outside the interior of a no-small-subgroups neighborhood. The common surviving subgroup then has trivial image. Include the identity among the marks to recover position, right-translate equalities by $y^{-1}$ and use $u=xy^{-1}$.

With $Y=Z$ Lie and the code faithful this yields a **finite injective panel**. With the same faithfulness the single read is injective exactly when equality is also preserved by all left multiplications. This is a more precise test than asking whether the whole group commutes. All three deductions are in [Translation.lean](Translation.lean). Commutativity remains a hypothesis elsewhere in the source, including [`CodesGiveWeil`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Foundations/Defs/Code.lean#L47-L49).

There is an elementary stability consequence. Let $D(x,y)$ be the sum of the distances at these finitely many marks. It is right invariant. Fix an open neighborhood $V$ of the target identity. On the compact subset of $K$ mapping outside $V$, $D(u,1)$ has strictly positive minimum $\eta$ if the set is nonempty. For inputs of equal position, if $f(xy^{-1})^n$ leaves $V$, then $D(x,y)\ge\eta/n$ by telescoping the powers. Thus the time to escape supplies a lower bound for the observation scale. The Lean file covers the exact statements, with this quantitative argument given here separately.

**Controls.** For a permutation $g$ of three symbols read the image of just the third symbol in right-action order. Right continuations preserve all ties. The common stabilizer over all left marks is trivial, one observation leaves a two-element fibre and two different starting symbols suffice. This explains the missing implication in the noncommutative case. To see the role of the Lie hypothesis in the finite extraction, take a compact product of symmetric groups of growing degree, with a summably weighted discrete product metric. Read the first symbol at each coordinate. Every finite list of starting tuples leaves two unseen symbols in some coordinate, yet all left marks separate. One can adjoin a real position coordinate. These are controls for the group and observation properties only.

## 2. Braid readings with prescribed marks

Keep the row convention of [Work 65, (65.17)–(65.20)](file:///home/ogi-agent/poly_complex/poly_complex/work-65.md#L338). With the specified lifts take words in
\[
 X=\begin{pmatrix}1&2\\0&1\end{pmatrix},\qquad
 Y=\begin{pmatrix}1&0\\-2&1\end{pmatrix}
\]
and their inverses. The initial row is $(0,1)$. A mark is a fixed left prefix. Read the image of the row after prefix and unknown word, either up to **sign** as in Work 65, or up to **every unit** modulo $p^N$, which gives the projective reading. The goal is the matrix of the unknown word modulo $p^n$ up to sign. This is a matrix problem. No claim is made that the word itself is determined.

For odd $p$ the reductions generate all of $\mathrm{SL}_2(\mathbf Z/p^N)$, since two is a unit and elementary upper and lower operations eliminate entries over a local ring. For $p=2$ the reductions are exactly the determinant-one matrices with even off-diagonals and diagonal entries one modulo four at $N\ge2$. The constraints are closed under products. Eliminate the off-diagonal entries by even shears. For $u=1+bc$, with $b,c$ even, diagonal elimination follows from
\[
 \operatorname{diag}(u,u^{-1})=L(-c/u)\,U(b)\,L(c)\,U(-b/u).
\]
Here $L,U$ are lower and upper shears. Every $u\equiv1\bmod4$ is available with $b=2$. In particular two reachable matrices differing by an overall minus sign at precision at least two must be equal up to the **positive** choice. A nontrivial scalar square root of one at the prime two needs separate attention.

The results at the least sufficient precision are as follows. In the middle column one mark retains its row up to sign while all other readings are projective. Each entry gives the minimum input precision $N$ and the number of marks needed there. The identity prefix is counted.

| target | projective only | one row up to sign | two rows up to sign |
|---|---|---|---|
| odd $p$, other than $(p,n)=(3,1)$ | $n$, 3 | $n$, 2 | $n$, 2 |
| $(3,1)$ | 1, 2 | 1, 2 | 1, 2 |
| $p=2,n=2$ | 4, 2 | 4, 2 | 3, 2 |
| $p=2,n\ge3$ | $n+3$, 3 | $n+2$, 2 | $n+1$, 2 |

The target for $p=2,n=1$ is constant. The precision bounds survive arbitrary additional marks under the stated contract.

### Odd primes

A primitive row together with an independent projective direction determines the matrix up to sign by the determinant. Three pairwise distinct residue directions give a projective frame, hence determine the matrix up to a scalar with square one, just a sign here. The marks $1,Y,Y^{-1}$ realize the three directions. One marked row always has a nontrivial unipotent stabilizer. Two independent projective lines leave a diagonal subgroup. At depth one for $p=3$ this consists of signs only. In every other case a diagonal unit different from $\pm1$ is available. More generally, if there are at most two residue directions, then for $n>1$ a nonzero trace-zero matrix over the residue field fixing the lines infinitesimally gives a perturbation $I+p^{n-1}Q$ of determinant one modulo $p^n$. Thus the third direction is needed at the stated precision. Insufficient depth itself is detected by elementary shears.

### The prime two

The reachable projective rows are exactly $(r,1)$ with $r$ even, using $Y^j$. Multiplying all marks by the same element on the right is a coordinate change by conjugation for the stabilizer test. Normalize one mark to $0$, choosing an actual row when present. Since every actual row has second coordinate one modulo four, an equality up to sign at depth at least two has positive sign. For the relative matrix $M=\left(\begin{smallmatrix}a&b\\ c&d\end{smallmatrix}\right)$ of two histories the first projective mark gives $c=0$, so $d=a^{-1}$. The extra projective equation at $r$ is
\[
                       (a-d)r-br^2=0\bmod 2^N .
\]

* With two actual rows at $0,2$ one has $a=d=1$ and $2b=0$. With one actual row at zero the next projective reading gives only $4b=0$. In each case $b=2^{n-1}$ with diagonal one passes **all** the allowed readings at one digit less, after normalizing the single marked row if needed.
* With only projective readings, $r=2,-2$ give $8b=0$ and $a-d=2b\bmod 2^{N-1}$. Conversely these imply the entire family since $j(j-1)$ is even. At $N=n+3$ they force $b=0\bmod2^n$ and $a-d=0\bmod2^{n+1}$. Since $a=1\bmod4$, $v_2(a-a^{-1})=1+v_2(a-1)$, yielding the desired diagonal digits as well.
* For $n\ge3$ take $b=2^{n-1}$, $a=1+b$, $d=a^{-1}$ and $c=0$. Then $a-d-2b=-b^2/(1+b)$ is divisible by $2^{n+1}$. This passes **every** even direction at $N=n+2$ while changing the target. For $n=2$ the depth-three counterexample is the shear $b=2$. Already the mark $2$ with $0$ at depth four suffices, since $a-d$ is always divisible by eight.

### Erasures at the optimal precision

In the pure projective case $p=2,n\ge3$ the exact survivor condition at $N=n+3$ is **three different classes of $j\bmod4$** for rows $r=2j$. To see sufficiency, choose three distinct residues. Translate one member of the same-parity pair to zero, leaving one odd index and one congruent to two modulo four. Their equations give $a-d=b r_1\bmod2^{N-1}$ and $a-d=b r_2\bmod2^{N-2}$. The difference of the two slopes has valuation one, forcing $b$ divisible by $2^{N-3}$. The diagonal conclusion follows as above.

For necessity translate one surviving class to zero. If just the classes $0,j_1$ survive modulo four, put $s=2j_1$, $b=2^{n-1}$, $c=0$, $d=a^{-1}$ and choose $a$ as the exact solution
\[
                   a=bs/2+\sqrt{1+(bs/2)^2}
\]
in $1+4\mathbf Z_2$, possible since $bs/2$ is divisible by four. The square root near one exists by lifting odd squares one bit at a time. Now $a-d=bs$ and every surviving $r$ has $8\mid(r-s)$ or $8\mid r$. Since its other factor is even, $br(s-r)$ vanishes to depth $n+3$. This proves necessity. At $n=2$ or for two sign-only rows, the criterion is just both parities of $j$, using the shear for necessity.

In general let $q$ accessible residue classes be available, with $r$ distinct classes required. For $e$ arbitrary erased readings the minimum list length, allowing repeated classes, is
\[
             e+1+(r-1)\left\lceil(e+1)/(q-r+1)\right\rceil .
\]
The smallest $q-r+1$ multiplicities must sum to at least $e+1$. The last of them bounds the remaining entries from below. Balance the first block and repeat its largest entry. For the two-adic projective problem this gives $3,4,7,8$ marks for zero through three losses at target depths at least three. For odd primes all $p+1$ residue directions are accessible and the table determines whether two or three distinct directions are needed.

The cost here is external observation depth and number of marks. Prefix lengths and restrictions on storing the remaining rows would give different problems. The finite examples also show why one should record whether the old observation in a comparison is a marked row, a projective line or a common matrix.
