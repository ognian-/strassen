# One good-place count recognizes these three K3 models

[Review](../../campaign57_gln.md) · [Local tensor formula](kummer.md) · [Explicit coordinate graph](k3graph.md) · [Which projector?](k3lattice.md) · [Tests](recognition.py) · [Finite records](../../../artifacts/campaign57_pilot/gln_recognition.json)

Here is a **restricted converse to taking traces**. Use precisely $Y,Y',K$ of [the three-model study](kummer.md) at the **same** parameter $a$. We compare smooth projective surfaces with no marking imposed. Write $u=a-1,\ v=a+1,\ D=uv,\ k=u/v$. Assume $a\ne0,\pm1$. The argument uses the polynomials of Works 43901 and 44001, with the original choice of diagonal subgroup.

**Result over a finite field $F=\mathbb F_q$ of characteristic $p>3$.** For any of the three pairs the following are equivalent.

1. Their counts over $F$ agree.
2. Their complete zeta functions over $F$ agree.
3. They are $F$-isomorphic.
4. The corresponding entry in the second column holds.

**Result over a number field $F$.** Replace the first and second tests by equality at all but finitely many places of good reduction. The same equivalence holds. In fact the last column gives the exact Dirichlet density of equality of counts, which also equals the density of equality of the whole local polynomials. Write $F_i=F(i)$, $d_i=[F_i:F]$, $i^2=-1$.

| Pair | Conditions over $F$ | Density over a number field |
|---|---|---|
| $Y',K$ | $\mu_3\subset F$, $k\in F^{\times3}$ | $1/[F(\mu_3,\sqrt[3]k):F]$ |
| $Y,K$ | $\mu_{12}\subset F$, $u,v\in F^{\times3}$ | $1/[F(\mu_{12},\sqrt[3]u,\sqrt[3]v):F]$ |
| $Y,Y'$ | $i\in F$, $D\in F^{\times3}$ | $1/d_i$ times $1$, $1/3$ or $2/3$ as below |

For the last entry use $1$ if $D$ is a cube over $F_i$. Otherwise use $1/3$ if $\mu_3\subset F_i$, and $2/3$ if $\mu_3\not\subset F_i$.

Thus **strictly more than two thirds** suffices across the three pairs. At $a=2$ over $\mathbb Q(i)$ the last pair attains two thirds without descending. Indeed $D=3$, $T^3-3$ is irreducible over $\mathbb Q$ and stays irreducible over a quadratic extension, and $\mu_3$ is absent. For either pair with $K$, strictly more than one half suffices. This bound too is sharp. For $Y',K$ take $k$ a rational nontrivial cube with $a=(1+k)/(1-k)$ over $\mathbb Q$. For $Y,K$ take $a=2$ over $\mathbb Q(\mu_3,\sqrt[3]3)$, an extension with unique quadratic subfield $\mathbb Q(\mu_3)$, hence without $i$.

### Why descent suffices

The [graph](k3graph.md) gives $K\simeq Y'$ under the listed condition. For $Y'\to Y$ scale $x,y$ by $\lambda^2,\lambda^3$ with $\lambda=i\sqrt[3]D$, so $\lambda^6=-D^2$. Compose for $K\to Y$. An isomorphism gives equality over every finite extension of the residue field. For number fields it spreads out with its inverse outside a finite set of places. These implications are insensitive to Picard rank.

## Proof of the single-count test

At a good finite field use the [complete count formula](kummer.md). Write $A$ for the trace of $E_+$, $B$ for that of $E_-:\eta^2=1-\xi^3$, and $C$ for that of $\eta^2=-D^2-\xi^3$. After subtracting $1+q^2$, the three counts in order $Y,Y',K$ are
\[
 q\,n_Y+AC,\qquad q\,n_{Y'}+AB,\qquad q\,n_K+AB. \tag{1}
\]
Keep the product term until the end. At $a=3$ over $\mathbb F_7$ the three $n$ are $6,12,6$, and $(A,C,B)=(-1,4,-4)$. The three counts are $88,138,96$. The first and last divisor traces alone would give a false positive.

Put $\epsilon=\chi(-1)$. If $q\equiv2\bmod3$, cubing is bijective and $B=C=0$. Each cubic permutation is a transposition. The three $n$ are $11+3\epsilon,14,6$, exactly as required.

Suppose $q\equiv1\bmod3$. Identify the cube classes of $u,v$ with $x,y\in\mathbb F_3$ using the same generator. The brackets below are indicators.
\[
 n_Y=9+3\epsilon+3[x=0]+3[y=0],\qquad
 n_{Y'}=12+6[x=y],\qquad n_K=6+12[x=y]. \tag{2}
\]
This settles $Y',K$ immediately. The two displayed marked points $P,Q$ have order three, so $A\equiv B\equiv2\bmod3$. For $C$, the point $(0,iD)$ has order three and is defined over the quadratic field with sign $\epsilon$. For $\epsilon=-1$ one can equivalently take a quadratic twist in which that point is rational and the trace negates. Thus $C\equiv2\epsilon\bmod3$. When $\epsilon=-1$, neither difference with $Y$ can vanish, by reduction of (1) modulo three.

Assume $\epsilon=1$. If $x+y=0$, the scaling already gives $C=B$ and (2) settles both comparisons. Otherwise $-D^2$ is a square in a nontrivial cube class. There are only two patterns.

| Pattern | $n_Y-n_{Y'}$ | $n_Y-n_K$ |
|---|---:|---:|
| $x=y\ne0$ | $-6$ | $-6$ |
| Exactly one of $x,y$ is zero | $3$ | $9$ |

In both cases
\[
 B^2+BC+C^2=3q,\qquad 3(C-B)^2+9(C+B)^2=36q . \tag{3}
\]
For the first identity the cubic character sum for $B$ is a sum of two conjugate terms. For $C$ they are multiplied by opposite primitive cube roots. Their product is $q$ by the Jacobi sum identity. To see the norm directly, a nontrivial character has Gauss sum of squared modulus $q$ by additive orthogonality. Grouping a product of two Gauss sums by the sum of their arguments gives $G(\psi)G(\chi)=J(\psi,\chi)G(\psi\chi)$, and all three characters are nontrivial. Expanding proves the first identity and the second is equivalent to it.

If $p\equiv1\bmod3$, $B$ is a $p$-unit. Over the prime field Euler's criterion shows that $B$ modulo $p$ is the nonzero coefficient of $X^{p-1}$ in $(1-X^3)^{(p-1)/2}$. The curve trace recurrence preserves this unit property at all powers. If $p\mid C-B$, (3) would give $3B^2\equiv0\bmod p$. Thus equality in (1) requires $q\mid A$, impossible since $A\equiv2\bmod3$ and $|A|\le2\sqrt q<q$ by [Hasse's bound](https://math.mit.edu/classes/18.783/2015/LectureNotes8.pdf#page=1).

If $p\equiv2\bmod3$, $q=p^{2m}$. The prime-field trace is zero, so $B=2L$ with $L=(-p)^m\equiv1\bmod3$. Then (3) gives $C=-L$. Equality with either of the other counts would require
\[
              A=\tfrac13(n_Y-n_{\rm other})L .
\]
The three possible multipliers $-2,1,3$ are all incompatible with $A\equiv2\bmod3$. This completes the proof, including the case in which both elliptic traces are divisible by the characteristic.

## Global comparison

Put $M=F(\mu_{12},\sqrt[3]u,\sqrt[3]v)$. Outside finitely many places, reduction of these labels carries the permutation of Frobenius. The first two comparisons ask for identity on the corresponding splitting field. For the third, first require identity on $F_i$. Inside that subgroup require a fixed point on the roots of $T^3-D$. The action is trivial on a root when a cube root already belongs to $F_i$. Otherwise it is a transitive cyclic action of degree three if $\mu_3$ is present, and the full $S_3$ action if it is absent, by the discriminant $-27D^2$. The proportions of permutations with a fixed point are $1/3$ and $4/6$. Apply [Chebotarev, Theorem 28.9](https://math.mit.edu/classes/18.785/2021fa/LectureNotes28.pdf#page=6) to these conjugacy-stable sets. This proves the density table and necessity over every number field.

For $a=2$ over $\mathbb Q$, in table order the matching densities are $1/6,1/12,1/3$. The least fields for the pairs with $K$ are $\mathbb Q(\mu_3,\sqrt[3]3)$ and $\mathbb Q(\mu_{12},\sqrt[3]3)$. For the scaling pair, the three degree-six fields generated by $i$ and an individual cube root of 3 are incomparable. This last distinction would be lost by demanding triviality on the full splitting field.

**Interpretation for Langlands.** At the matching primes even every power of the spherical Frobenius observation agrees. Choosing many places within that set cannot remove the ambiguity. Conversely the scalar trace already recognizes the whole matching set in this restricted family. There is no inference of a general multiplicity-one threshold or of a general isomorphism criterion for K3 surfaces. An isomorphism of the surfaces can also fail to compare their chosen rotations, as [the integral calculation](k3lattice.md) shows.

## Checks and adverse examples

[The check](recognition.py) independently evaluates the singular-fibre and elliptic formulas over 2,138 field and parameter choices, all admissible parameters in every prime field from 5 through 97 and in fields of sizes 25, 49, 125, 343 and 625. It compares the direct counts with the root criteria and checks the first twelve extension degrees by Frobenius recurrences, with 14 further direct overlaps between base and extension panels. It finds all ten observed triples of first matching times in [the archive](../../../artifacts/campaign57_pilot/gln_recognition.json). Each individual first time is $1,2,3$ or $6$. The argument for all degrees is to apply the theorem to the corresponding powers of Frobenius. The allowed powers form a subgroup of the cyclic Galois action in each test, including the fixed-root test since an element of $S_3$ is identity, transposition or three-cycle.

The code checks the density formula on all 78 subgroups of $(\mathbb F_3^2\rtimes\{\pm1\})\times\{\pm1\}$, producing 25 distinct signatures. This checks the group calculation only. We make no assertion that all subgroups occur for specializations over a specified ground field.
