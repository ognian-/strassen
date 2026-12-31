# One eighth of the places can carry the entire distinction

[Extension to explicit rational curves](campaign59_nodecurves.md) · [Prediction](fiftynine/maskednodes.md) · [Threshold proof](campaign59_local.md#a-different-single-bit-recovers-the-optimal-seven-eighths-threshold) · [The old cubic and quarter-turn controls](lvii_pilot/gln/nodes.md) · [Finite calculation](fiftynine/maskednodes.py) · [Archive](../artifacts/campaign59/maskednodes.json) · [Checks](../test_composition59_maskednodes.py)

## What is the price of an erased reading?

For genus-two Jacobians over a common number field use the smooth Kummer count at each common good place of odd residue characteristic. Write $f$ for the number of rational two-torsion points there, including zero, equivalently the number of rational nodes before resolution. One optional observation reports $[f=4]$. The [component theorem and the finite-character argument](campaign59_local.md#a-different-single-bit-recovers-the-optimal-seven-eighths-threshold) give a sharp threshold for this fixed bit. Above upper Dirichlet density $7/8$ of agreement on both readings, the Jacobians are isogenous over the field after a quadratic twist.

**The entire separating set at the threshold can live in the optional reading.** We construct two twists of the Bolza curve over $k=\mathbb Q(\sqrt{-2})$ with the following properties away from the finite bad set.

* Their smooth counts agree on **every extension** of each residue field.
* Their exterior traces differ exactly when the quadratic signs of $-1,5,11$ are $(-,-,+)$ in that order. On that set their node counts are 4 and 8 in some order. On its complement the node counts agree.
* This set has density $1/8$. The Jacobians do not become isogenous over $k$ after a quadratic twist. On the separating set the difference persists on odd powers and disappears on even powers.

Here are two exact consequences under the hypotheses of the threshold theorem. Always compare the smooth counts. Treat a missing bit as imposing no further condition. Count places once, including places where the bit was unavailable.

| Observation rule | Greatest agreement compatible with failure of the twist conclusion |
|---|---:|
| Make the bit available independently with probability $p$ | $1-p/8$ almost surely |
| Permit selective erasure of the bit at upper density at most $e$ | $\min(1,7/8+e)$ |

Indeed, the lower Dirichlet density of disagreements on the complete data is at least $1/8$. A refusal due to the smooth count survives every erasure. In the first row, independently retaining fraction $p$ of the disagreements is a lower bound. For a fixed pair the centered sum of the retention indicators on any fixed subset, weighted by inverse place norm, converges almost surely since the variances are summable. Partial summation gives bounded centered error with weights $(N v)^{-s}$ as $s$ decreases to one. The error disappears in the density. A countable intersection allows all pairs over a fixed number field. In the second row at most $e$ can be lost. In our example the first bound is attained directly, and in the second row one can erase any desired fraction of the exceptional set, for instance by a fixed realization of independent thinning there. Full erasure at $e=1/8$ suffices even if every smooth extension count remains available.

## Realizing the two actions over the quadratic field

Use $C:y^2=x^5-x$, with $\zeta=\zeta_8$ chosen so that $\zeta-\zeta^{-1}=\sqrt{-2}$ and $\zeta^2=i$. Over $K=k(i)$ take
\[
  M(x,y)=(ix,\zeta y),\quad H(x,y)=(-1/x,y/x^3),\quad
  N(x,y)=((x+1)/(x-1),2\sqrt2\,y/(x-1)^3).
\]
Here $\sqrt2=\zeta+\zeta^{-1}$. These transformations preserve the equation. The branch rotations of $M,N$ generate the octahedral rotation group. They act transitively on the three pairs of antipodal vertices, inducing all six permutations of the pairs, and the conjugates of $\bar M^2$ give the three coordinate half-turns. Bars indicate rotations and $z=M^4$ is the hyperelliptic involution. This gives all 48 lifts used in the [octahedral comparison](campaign59_local.md#two-octahedra-sharing-only-their-axes).

The automorphism $\tau$ of $K/k$ sends $\zeta$ to $\zeta^3$. It acts on the lifts by conjugation by $H$. Indeed $H^2=z$, $HMH^{-1}=M^3$ and $HNH^{-1}=zN$ by substitution. On the branch set $\tau$ swaps $i,-i$, a reflection, equal to inversion times $\bar H$. Thus a semilinear element $(g,\tau^c)$ has effective rotation $r=\bar g\,\bar H^c$ and branch permutation $(-I)^c r$. Only the rotation expression factors out the central ambiguity from $H^2$.

### A radical extension of degree 32

Put $A=4+\sqrt5$, $B=4-\sqrt5$ and $u^8=AB^3$. Over $L=K(\sqrt5)$ this last extension has degree eight by the valuation one above $(A)$, since $AB=11$ and $K$ is unramified there. The three nontrivial quadratic subfields of $\mathbb Q(\zeta_8)$ exclude $\sqrt5$. On $L(u)$ use
\[
\begin{array}{c|ccc}
 &\zeta&\sqrt5&u\\ \hline
 m&\zeta&\sqrt5&\zeta u\\
 t&\zeta^3&\sqrt5&u\\
 s&\zeta&-\sqrt5&u^3/B .
\end{array}
\]
Indeed $(u^3/B)^8=A^3 B$ and $s^2u=u^9/(AB^3)=u$. The involutions $s,t$ commute and each conjugates $m$ to $m^3$. These give all 32 automorphisms over $k$. Write the restriction of $\sigma\in G_k$ as $m^j t^c s^e$. The two binary exponents are the signs of $i,\sqrt5$. The parity of $j$ is the third sign since $u^4/B$ squares to 11 and only $m$ negates it.

### The two errors in composing lifts

In the semidirect product with $\tau$ write ordinary curve automorphisms as elements with trivial field action. Take
\[
       S=MH,\qquad T_1=(M,\tau),\qquad T_2=(M^3,\tau).
\]
Each conjugates $M$ to $M^3$. But $S^2=1$, $T_i^2=z$, $ST_1=T_1S$ and $ST_2=zT_2S$. Consequently $M^jT_i^c S^e$ has a central multiplication error. For two inputs with exponents $(j,c,e),(j',c',e')$ the exponents of $z$ in the two errors are respectively
\[
                              cc',\qquad (c+e)c'\pmod2 .
\]
This sign has no effect on a single branch reading. A descent to actual curves requires correcting it.

In $K$ let $a_1=\sqrt{-2}+i$, $a_2=a_1(1+2i)$ with norms $-1,-5$ to $k$. Put $\delta_1=i$, $\delta_2=i\sqrt5$ and choose $\eta_i^2=a_i$. Define $\ell_i$ on **the absolute Galois group**, including its action on the square roots, by
\[
     \sigma\eta_i=(-1)^{\ell_i(\sigma)}
       \begin{cases}
           \eta_i&c=0,\\
           \delta_i/\eta_i&c=1 .
       \end{cases}
\]
The rule follows from $\delta_i^2=a_i\tau a_i$. Applying the rule twice adds exactly the sign of $\sigma\delta_i/\delta_i$ when $c'=1$. Thus
\[
                 \sigma\longmapsto M^j T_i^c S^e z^{\ell_i(\sigma)}
\]
is an honest homomorphism in each case. Its field part is the restriction to $K$. Its automorphism coordinate is therefore a cocycle for the original curve. Finite Galois descent supplies the claimed two curves over $k$.

The two rotations differ by $\bar M^{2c}$. The first is $\bar M^j(\bar M\bar H)^{c+e}$ in the dihedral group of order eight. The pair consisting of the first rotation and $c$ is uniform over sixteen possibilities. There are also all four central choices above each pair. The fourth power of any lift of $m$ contributes $(z,z)$ and the commutator of lifts of $s,t$ contributes $(1,z)$. These statements ignore no sign choices since those choices are central and disappear in both operations. This proves joint order 64. Replacing the relative half-turn by a quarter-turn destroys commutation already on the projected $s,t$ pair.

## Why every smooth extension count agrees

Use the same [degree-one representation](campaign59_local.md#two-octahedra-sharing-only-their-axes) $U\oplus U^\vee$ of the 48 lifts. With the convention giving Frobenius multiplier $q$, untwisted Frobenius implements conjugation by $H^c$ on those lifts. Removing that operator leaves an operator commuting with the whole group. It acts by scalars on the two nonisomorphic irreducibles, with product $q$ by polarization. Hence the two twisted Frobenius operators use the same scalar pair with the two operators $g_i H^c$. In the exterior square the two determinant terms agree because their relative rotation is a coordinate half-turn and the determinant is trivial on the normal four-group. The mixed term for each is $q(1+\operatorname{tr} r_i)$. Using inverse conventions in the finite image leaves the test unchanged.

For the node count use one plus the number of fixed unordered pairs of branch points. The normalized smooth count differs between the two curves by the difference of $\operatorname{tr} r_i+f_i$, by the [node formula](lvii_pilot/gln/nodes.md). At $c=0$ the two rotations agree. At $c=1$ the first rotation and its product with the central half-turn are conjugate inside the dihedral group except at the identity and the central half-turn. At those two rotations the branch permutation is inversion or inversion followed by a half-turn. The first exchanges all three antipodal pairs internally and fixes three unordered pairs. The second swaps a single pair and fixes seven unordered pairs. The two readings are therefore
\[
                 (3,4),\qquad (-1,8).
\]
Their sums are seven. Their differences would be $-1$ and $-9$, a check on the sign convention.

Here is the full table with multiplicities in the joint group.

| First rotation trace | First $f$ | Second rotation trace | Second $f$ | Elements |
|---:|---:|---:|---:|---:|
| $-1$ | 4 | $-1$ | 4 | 28 |
| $-1$ | 8 | $-1$ | 8 | 8 |
| $-1$ | 8 | 3 | 4 | 4 |
| 1 | 2 | 1 | 2 | 16 |
| 3 | 4 | $-1$ | 8 | 4 |
| 3 | 16 | 3 | 16 | 4 |

The only exceptional cases have $c=e=1$ and $j$ even. The signs prove both the asserted description and density by finite Chebotarev. Every power is another element of the same joint group. Even powers have all three signs trivial and odd powers retain the signs. The exterior traces disagree on a positive-density set, which excludes a quadratic twist up to isogeny. No reconstruction from smooth counts, even at all powers, can decide this comparison against a curve paired with itself.

## Sending the bit only where it matters

For this pair the public context can be useful before either count arrives. Require the receiver to recover the full discrepancy set by **actual matching bit receipts** at every discrepant place. An independent experiment costing one eighth of a bit on average catches one eighth of the discrepancies in expectation. A transmitter told all three signs can spend the same average and catch every discrepancy. This measures a requirement to supply the evidence itself. A receiver who knows the pair and signs can predict the locations with no bit purchases.

If a fixed subset of $r$ of the three named signs is available, and scheduling uses only these signs, the cheapest exact schedule costs $2^{-r}$. It must buy the entire indistinguishable cell containing $(-,-,+)$, and doing that suffices. If the signs themselves cost one probe each, testing them until the first wrong sign uses $1+1/2+1/4=7/4$ probes on average for the exact indicator. This is optimal among those tests since a surviving prefix allows both answers until all three have been read. Allowing an arbitrary externally supplied indicator is a different pricing problem.

The [finite checks](../test_composition59_maskednodes.py) use the six projective points directly, the failed quarter-turn commutation, both central defects, and the opposite sign in the node formula. The [prime calculation](fiftynine/maskednodes.py) works over both degree-one places at each split rational prime between 7 and 5,000, excluding 11. For each embedding of $\zeta,\sqrt5$ in $\mathbb F_{p^2}$ it tests the Frobenius equation
\[
          u^p=\zeta^{j3^e} u^{3^e}/B^e.
\]
Use $u^8=\alpha=AB^3$. After division the remaining exponent $p\bmod 8-3^e$ is zero or $\pm2$. In the second case the proposed value for the residual power must have fourth power $\alpha^{\pm1}$. This suffices since the eight roots give all four possible values. The test compares every admissible $j$ with the predicted signs and the two readings for powers one through four. The residue-field computation checks the finite action, without constructing equations for the descended curves or counting their points directly.

All 654 degree-one places passed. Of these, 78 over 39 rational primes fell in the exceptional cell. There was one possible $j$ at 68 places, two at 244 and four at 342. Every permitted choice gave the same predicted discrepancy. For a small comparison, 43 and 67 are both 3 modulo eight with 5 a nonsquare. The former gives 4 against 8 and the latter 2 against 2. These finite frequencies do not enter the density proof.

The [rational construction](campaign59_nodecurves.md) changes the dependence of the signs in order to descend, and gives a direct point-count test for that new pair. It also supplies a common schedule that can be chosen before the pair is known.
