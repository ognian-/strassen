# Campaign XXX · The cost of recognizing an attachment

[Register](campaign30.md) · [Earlier model and sources](campaign30_collatz.md) · [Code](thirty/attachments.py) · [Finite witnesses](../artifacts/campaign30/attachments.json)

**The supplied branch changes the information question.** A learner who sees the start once and discards it before seeing the branch may have to preserve linearly many bits. The test can allow *any* join by the deadline, even when both inputs are genuine paths to 1. This conclusion requires a deadline. An algorithm that keeps the integer and follows its orbit has no such communication bottleneck.

## A bounded any-join theorem

Use the positive $3n+1$ map, contracting from odd to odd. A step to $(3n+1)/2^a$ has ordinary price $1+a$, where $a$ is the exact valuation at 2. Stop on first arrival at 1. Fix $q=3^t$, leaves $n\equiv3\bmod 6$, $0<n<6q$, and horizon $H=\lceil10.46\ln q\rceil+7$.

The sender sees only $n$. After the message the receiver gets a certified list of **odd** vertices from $v$ through first arrival at 1. The question is whether any member of this list occurs on the sender's orbit by public ordinary deadline $D$. Require correctness even with the promise that both orbits finish within $H$.

**Claim.** For any fixed $0<\alpha<3\log_2(3)/7$ take $k=\lfloor\alpha t\rfloor$. For all sufficiently large $t$ there is a public $D$ for which the answer table contains an identity of order $\Omega(3^k/k^2)$. A deterministic one-way message then requires at least $k\log_2 3-O(\log k)$ bits in the worst case. The threshold on $\alpha$ is about 0.6793. The [pilot](campaign30_collatz.md#many-distinctions-survive-a-logarithmic-clock) used $k$ near $t/2$ with a prescribed word.

### Supply and price

Use the pilot's [application of Lau, Theorem 1.3](https://hexagonmath.org/pdf/2610.00249v2#page=1). Apply the stated density theorem with target 1 and cutoff $\lfloor3^k/2\rfloor$. Replace each multiple of three by its next odd value. Each resulting unit has at most one original of each possible inverse exponent $a\le12k$, but that crude bound alone would lose density. For clarity, at exponent $a>A$ the number of such originals is at most $3^k/2^A+1$, since they occupy one class modulo $2^A$. Choose **fixed** $A$ large compared with the reciprocal density on a logarithmic scale, discard these, and bound the remaining multiplicity by $A+1$. The odd successor is at most twice its input. Removing 1 leaves $\Omega(3^k)$ odd units $1<v<3^k$ with remaining ordinary depth $L(v)\le12k$. This input uses Lau's theorem as stated. We did not rebuild its formalization.

Prepend $k$ inverse letters. From unit $y$ try $a=1$ for residue 2, otherwise 2. Write $P_a(y)=(2^a y-1)/3$. For the first $k-1$ letters repair a multiple of three by increasing $a$ by two, since $P_{a+2}=4P_a+1$. Finish with the unique exponent in 1 through 6 giving a multiple of three.

Over **all** units modulo $3^k$, each tentative residue $R_i=P_a(y)\bmod 3$ is uniform conditional on the initial low digit and earlier tentative residues. Indeed varying the next digit by one adds a unit to the tentative residue. Once that digit is fixed, the affine repair preserves uniform higher digits. Thus $R_1,\ldots,R_{k-1}$ are independent. This is a count of addresses. There is no independence hypothesis on the selected suffixes.

The subsequent base exponent is 2 on tentative residues 0 and 1, and 1 on residue 2. Pair this next base cost with the current fallback cost. The three totals are $4,2,1$. Up to bounded endpoint corrections the exponent sum $S$ therefore has mean $7k/3$ and variance $O(k)$, a sharper estimate than charging 2 for every base. Discarding deviations larger than $k^{2/3}$ removes $o(3^k)$ addresses. Each remaining $v$ has a distinct residue in this count. Inverting gives

\[
 0<n<2^S v/3^k<2^S<6q,\qquad
 S+k+L(v)\le(7/3+1+12+o(1))k<H.
\]

Both inequalities have slack at the stated strict threshold. Each prefix maps forward exactly to $v$ and cannot visit 1 earlier.

### Why the receiver may accept any vertex

Group by the **two** integer prices $D=S+k$ and $L=L(v)$. There are $O(k^2)$ groups. Use a largest group and give each receiver its own suffix. Distinct $v$ give distinct starts by determinism of the forward map. At any earlier odd time $d<D$ the sender still has $D+L-d>L$ steps left. Every receiver vertex has depth at most $L$. At $D$ only the first vertex of any receiver list has the right depth. It matches exactly on the diagonal. Distinct rows require different messages, including for a search protocol that must answer “absent” when no attachment is possible on time.

Allow an additional $e$ steps. The rows now group by the last odd suffix vertex reached by time $e$. Two suffixes meeting within that allowance meet at the same ordinary time since they have equal depths, then run together. Equality of those last vertices also implies a meeting. The matrix is a disjoint union of all-ones blocks and has rank equal to their number over any field. At $e=L$ the rank is one. This explains why the parent **set and height** from the [phylogenetic comparison](campaign30_collatz.md) matter.

| Inverse letters | $t=k$ | $t=\lceil3k/2\rceil$ | $t=2k$ |
|---:|---:|---:|---:|
| 6 | 2 | 3 | 4 |
| 8 | 4 | 7 | 7 |
| 10 | 13 | 35 | 35 |
| 11 | 26 | 82 | 82 |

These are explicit identity sizes, with every pair checked, without claims of maximality. At $(11,17)$ the ordinary cut is 39 with 69 remaining. Delays $0,4,8,34,69$ give ranks $82,82,81,53,1$. The diagonal also exists at $t=k$ in these samples. The proof does not reach that regime.

## What the last trit sees

Use the [pilot's cyclic index](campaign30_collatz.md#a-concrete-connection-to-the-cyclic-control) $F^j(3)$ modulo $6q$, $F(n)=64n+21$. Let $A,B$ indicate visits to 1 and 5. At $t=11$ and 32 ordinary steps on the plus map there are 329 and 490 hits, with overlap 181. The pair counts for valuations $8,9,10$ are **6, 2, 0**. At the registered 134-step horizon they rise to 799,504, 266,809 and 88,809. At 512 the top count is 332,220 of 354,294. At 134 on the minus map it is 23,292 with no overlap. The archive includes label shuffles preserving both field ranks, and a disjoint-residue control with zero high layers. No finite count gives a uniform lower bound.

## A rank construction and its price

An instructive trap is to test the sum alone. In $\mathbf F_4$ take $\omega^2+\omega+1=0$. On $t$ trits take the $9t$ listed linear forms $\ell$ over $\mathbf F_3$, starting with the coordinate basis. Give a cell of symbol $x$ the scalar letters $\omega^{\ell(x)},\omega^{-\ell(x)}$ per form. Put the identity plus the two respective tensor products on each workspace diagonal. Its entry is $1+\omega^{\ell(\sum x)}+\omega^{-\ell(\sum x)}$, exactly the zero indicator of that trit. The workspace dimension is $9t$, with $18t$ scalar letters. At $t=8$ the zero sum gives rank 72, every nonzero sum gives at most 38 by enumeration. This example ignores the orbit sets entirely.

The catch is the **common template list** in the [pilot's test model](campaign30_collatz.md#a-direct-obstruction-to-the-literal-diagonal). The coordinate basis forces $3^t$ distinct scalar tuples. Scalar conjugation cannot identify any two. More generally, if two symbols have the same scalar tuple, choosing the other cells to cancel one produces indistinguishable zero and nonzero sums. The construction therefore supplies no cheap splitting or Tate contradiction. The direct exact diagonal still has the pilot's $D+1\ge q$ letter obstruction.

**Scope.** These statements concern a delayed input interface, functions of finite labelled sets, and a supplied certificate. They give no divergence criterion, no unconditional time lower bound for finding a path from a known integer, and no proof of the Collatz conjecture.
