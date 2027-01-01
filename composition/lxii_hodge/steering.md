# Rational Hodge after Campaign LXI — detecting a class before carrying it

Steering note for the main thread · 1 January 2027 · Reviewed through commit **1bd7a47**

Read alongside [the campaign synthesis](../campaign61_algebraic.md), [the inherited Hodge scope](../lxi_hodge/scope.md), [the follow-up](../lxi_hodge/followup.md) and [the LXII plan](../campaign62_plan.md). This proposes an additional discovery question. Keep the existing support, cycle, arithmetic, continuation and measurement questions alive.

## 1. Decision for the next investigation

**Can one find a singular divisor on which a prescribed primitive rational Hodge class has a nonzero reading, before knowing how to carry the whole class on a divisor?**

There is a specific reason to prioritize this question. The Thomas–Totaro reduction discussed by Saito makes this weaker existence question sufficient inductively for the rational Hodge conjecture. LXI gave us a way to compute the space of possible readings in an important range. We should try to reverse that computation to construct a section with a specified nonzero reading.

On the exceptional Fermat fourfold, run two searches in parallel conceptually.

* Keep the planned search in degrees **34 through 50** for a support of a nonzero rational class confined to the exceptional summand $E$. Use the actual degree-51 scroll as a positive control.
* Begin at **degree 9** for a section detecting $E$ through a supported class that may have other components. The finite first-variation calculation in §5 of this note excludes degrees 1 through 8. At degree 9 it retains 1,537 possible equation monomials. They need not occur in any actual solution.

The second search tests whether allowing mixed classes lowers the first degree at which the exceptional information is visible. The currently justified intervals overlap. No strict saving has been shown. The original upper bound on the cost of representing every integral vector on one common section remains 359.

**Evidence.** Sections 2–3 distinguish campaign results from the classical reduction. Sections 4–5 give deductions and a new finite calculation from this review, including replay code. Sections 6–7 propose further tests. The campaign contains mathematical proofs for review and exact computational checks. Its [251 paired reproductions](../sixtyone/protocol.md) concern the implementations. No formal verification, literature priority or general proof is claimed here.

## 2. What LXI actually changed

Fix a smooth degree-$d$ hypersurface $X=V(F)\subset\mathbb P^{2p+1}$, $p\ge1$. Write $H$ for the hyperplane class. Let $D=V_X(f)_{\mathrm{red}}$ be a proper divisor of section degree $k$ and put
\[
 S_D=\ker\big[H^{2p}(X,\mathbb Q)\longrightarrow H^{2p}(X\setminus D,\mathbb Q)\big].
\]
The support depends on the underlying closed set. An equation, a chosen cycle and a continuously marked choice can have different costs. Throughout this note rationality is a condition on the Betti vector and on coefficients in a cycle. It does not impose rational defining equations for every subvariety.

| Earlier question | LXI conclusion and its boundary |
|---|---|
| Can global transport recognize a support? | For $1\le k\le d$ the [incidence argument](../campaign61_invariant.md) gives $S_D=H^{2p}(X)^{\pi_1(B_f)}$, where $B_f$ is the full smooth locus of $F+fg$, $g\in S_{d-k}$. A sufficiently general radial pencil suffices. Special pencils can lose information. |
| Can local differential information suffice? | For primitive rational Hodge inputs the full germ tests finiteness of the orbit. For $k<d$, $d\ge3$ and $M=(p+1)(d-2)\ge d$, [the moving-part proof](../campaign61_invariant_moving.md) forces every finite rational orbit to be fixed, even with singular or powered base. At $k=d$ a diagonal Fermat pencil can pass every local test and reverse a class around a loop. |
| Can one stop after a known number of derivatives? | [The connection and Smith lengths](../campaign61_invariant_jets.md) give a uniform finite bound in the moving-part range. At degree 33 on a fourfold that bound exceeds $10^{24}$. Use smaller systems, symmetry and early obstructions in practice. |
| Can a successful test produce a cycle? | For the specified primitive complete-intersection class with $F=\sum_{i=0}^p f_i g_i$ and positive complementary degrees, [the constructive split theorem](../campaign61_rulersplit.md) has sharp uniform depth $\lfloor d/(d-k)\rfloor$ over the stated split types for $k<d$. Repeated linear membership in one ideal and elimination produce the specified rational Chow class on the support. The input already supplies a special algebraic presentation. |
| What did the original Hessian example reveal? | At $d=2m,\ k=m,\ m\ge2$ the annihilator finds eight coordinates and the Hessian recovers a dual quadric. [Rival quartics](../campaign61_rulerinverse.md) share their marked moment table and annihilator yet have different optimal loci, a smooth six-dimensional quadric and a singular five-dimensional cone. The ambient polynomial and pairing matter. |
| What does hypercomplex geometry add? | For a marked null direction $c$, the [octonionic planes](../campaign61_spinorplanes.md) $c\mathbb O$ and $\mathbb O c$ realize opposite rulings. The [graded calculation](../campaign61_spinorsigns.md) compares supertrace, ordinary trace and Chern characters. Carrying a sign, a plane or a frame are separate transport tasks. |
| Do these methods reach beyond pairwise constructions? | The [septic surface](../campaign61_weave.md) realizes the 48 specified configurations with no universally cancelling pair. The [four-of-28 support result](../campaign61_weave_support.md) is relative to that dictionary. General correspondences and arbitrary CM types need their own arguments. |

The decisive change of representation in the monodromy proof is worth transferring. For $e=d-k>0$, close the graph of $[\nu_e(x):F(x)/f(x)]$ in the cone over the Veronese image. Away from the vertex the model has equation $F=wf$. The potentially complicated base becomes a model with at most isolated singularities. The ratio in $df=b\,dF$ on the proportionality locus lives in a negative line bundle and vanishes on its positive-dimensional reduced components. The hyperplane theorem of [Di Gennaro–Franco, §3](https://arxiv.org/pdf/0803.1627#page=6) then gives irreducibility of the moving part. The period differential excludes finite monodromy on that whole part in the stated degree range.

This is a concrete Geometry of Context operation. A change of ambient model exposes a rigidity theorem. The work above degree $d$ needs another such operation. Substituting $k>d$ into the same construction leaves no nonzero polynomial multipliers.

## 3. From exact support to detection

### Why the weaker question matters

[R. P. Thomas, *Nodes and the Hodge conjecture*](https://arxiv.org/abs/math/0212216) relates the conjecture to homology of very ample nodal divisors. [M. Saito, *Generalized Thomas hyperplane sections and relations between vanishing cycles*, introduction and Theorems 1–2](https://arxiv.org/pdf/0806.1461#page=1) explains Totaro's observation and the inductive formulation. For a smooth complex projective variety of dimension $2p$, a nonzero primitive rational Hodge class $\alpha$ in middle degree and an ample line bundle $L$, seek some sufficiently ample power and a singular member $i:D\hookrightarrow X$ with
\[
                              i^*\alpha\ne0 .
\]
One may seek ordinary double points in the classical reduction. Saito relates the detection test to pairings with classes produced by suitable Hodge-theoretic relations among vanishing cycles. His hypotheses on the local variation, the unipotent part and the Hodge type of a relation matter. A deficit in a numerical rank calculation alone cannot certify a specified class.

| Objective | Precise condition |
|---|---|
| Detect a marked $\alpha$ | $i^*\alpha\ne0$ in $H^{2p}(D)$ |
| Support that $\alpha$ | $\alpha|_{X\setminus D}=0$ |
| Represent that $\alpha$ | Give a rational algebraic cycle with the specified class, including the comparison and any ambient correction |
| Continue a choice | Supply the cycle or correspondence over the stated family, field or cover |

For a nonzero primitive rational Hodge class the second condition implies the first by the Hodge–Riemann pairing. A smooth ample divisor gives neither, by weak Lefschetz and Gysin. A singular member can pair nontrivially with the target while carrying a different direction.

### The exact linear bridge

By localization and Poincaré duality, $S_D$ identifies with the image of $H_{2p}(D,\mathbb Q)$ in $H_{2p}(X,\mathbb Q)$. For any middle class, evaluation of its restriction on a cycle in $D$ gives
\[
 \boxed{
 i^*\alpha\ne0\quad\Longleftrightarrow\quad
 \exists\beta\in S_D\text{ with }\int_X\alpha\smile\beta\ne0 .}
\]
No duality on a singular $D$ is required. This uses the ordinary evaluation pairing on $D$ over $\mathbb Q$ and duality on smooth $X$. For a rational Hodge input, $S_D$ is a rational Hodge substructure and the displayed functional is a morphism to a Tate line. A nonzero such morphism splits by polarizability. Hence a rational $(p,p)$ witness $\beta$ exists. On a projective hypersurface remove its ambient component if desired. The class $H^p$ is supported on any positive-degree divisor by intersecting the section with $p-1$ general hyperplanes and dividing by $k$.

For $1\le k\le d$ on LXI's hypersurfaces this makes detection equivalent to a nonzero pairing with a monodromy-fixed vector for $F+fg$. In particular the target itself can move around a loop while a different fixed vector detects it.

### Why this closes an inductive step

A resolution of the components of a divisor supplies the pure homological image needed above by the weight filtration for proper varieties. Splitting the resulting map of polarizable Hodge structures lifts a supported rational $(p,p)$ class to classes of type $(p-1,p-1)$ on smooth resolutions, with the dimension shift from Gysin. On a fourfold these are divisor classes, so Lefschetz $(1,1)$ makes the supported rational Hodge witness algebraic. In higher dimension this is where induction is needed. See [Voisin on coniveau and Hodge structures](https://cmsa.fas.harvard.edu/media/Voisin_HSTAVharvardrevision.pdf#page=23).

The logic of detection is to apply it to a hypothetical primitive Hodge direction orthogonal to the span already proved algebraic. With the lower-dimensional and Lefschetz reductions in place, the lift and pushforward yield an algebraic class pairing nontrivially with that direction, a contradiction. Finding one witness for one marked vector proves no such spanning statement. The universal quantifier over residual directions is essential. The full reduction also ranges over smooth projective varieties beyond hypersurfaces in projective space.

## 4. The decisive test on the degree-33 fourfold

Let $X=\{\sum_{i=0}^5 x_i^{33}=0\}\subset\mathbb P^5$ and $a=(19,7,13,10,28,22)$. Let $E$ be the twenty-dimensional rational primitive Hodge summand on the unit multiples of $a$ modulo 33. Use the rational orthogonal projector $\pi_E$ for the cup product. Its existence also follows by summing the Galois orbit of diagonal character projectors. These characters include their inverses.

### Keep the existing achievements attached to their exact targets

* The [weighted comparison](../campaign61_orbit.md) treats the actual rational Betti coefficients. Freely varying complex weights give a false positive at 29. [Higher rows and meridians](../campaign61_meridian_higher.md) then exclude all $k\le33$ for any nonzero rational class confined to $E$. The single-vector bound supersedes the earlier 29 and proposed simultaneous 33 in the follow-up.
* [The cubic graph](../campaign61_scroll_graph.md), [both scrolls](../campaign61_scroll_surface.md) and [the absolute period calculation](../campaign61_scroll_period.md) give actual nonzero exceptional classes. The positive construction used literature guidance. The [first failed attempt](../campaign61_scroll_negative.md) remains informative. Each family alone misses index $3^5$ in the marked lattice. [Together they generate integrally](../campaign61_scroll_lattice.md).
* For a [specified physical lift](../campaign61_single.md), section degree 51 is exact and the containing equation is unique up to scale. Its sign can be lost. [All 33 chosen translates](../campaign61_scroll_support.md) cost 396. [A common carrier for integral representatives](../campaign61_traces_paired.md) costs at most 359. The interpolation count at 358 leaves a deficit of 32 conditions and proves no impossibility there. Descent of a class, its representative and a containing section are distinct problems.

### Three prices to report

Define $k_{\rm det}(E)$ by the first degree with $\pi_E(S_D)\ne0$, and $k_{\rm pure}(E)$ by the first degree with $S_D\cap E\ne0$. Let $k_{\rm named}$ refer to containment of one specified lifted scroll, including its whole physical support. Then the present conclusions are
\[
 9\le k_{\rm det}(E)\le k_{\rm pure}(E)\le k_{\rm named}=51,
 \qquad 34\le k_{\rm pure}(E).
\]
The lower endpoint 9 uses the new finite argument below. Neither minimum is claimed to be attained at its lower bound.

For an individual $D$, the projected space may see some targets in $E$ and miss others. For the minimum over all divisors, the diagonal action changes this. A nonzero projected witness generates $E$ rationally under the cyclic action with minimal polynomial $\Phi_{33}$. Its translates therefore detect every prescribed nonzero target in $E$ on some translate of $D$, of the same degree. This gives a common **degree**, with the divisor allowed to depend on the target. For a common divisor detecting every target one needs $\pi_E(S_D)=E$. For the stronger requirement of supporting every target one needs $E\subset S_D$.

### A necessary cost of breaking symmetry

Write $G=(\mu_{33})^6/\mu_{33}$ and $K=\ker(a:G\to\mu_{33})$. The [LXI character calculation](../campaign61_scroll_graph.md) gives $|K|=33^4$. Its invariant primitive cohomology has 22 characters. Twenty give $E$ and the remaining two have types $(3,1)$ and $(1,3)$. Therefore averaging any primitive rational $(2,2)$ class over $K$ gives precisely its projection onto $E$.

Suppose $D$ detects $E$. By §3 choose a rational primitive Hodge witness $\beta\in S_D$ with $\pi_E\beta\ne0$. If $D$ is $K$-stable then its average remains supported on $D$, contradicting the pure bound for $k\le33$. In general, let $r$ be the number of distinct translates of the underlying divisor under $K$. Their union supports the average. Taking a product of one translated equation per distinct set produces a section of degree $rk$, with multiplicities allowed. Hence
\[
                         \boxed{r k\ge34.}
\]
This is a deduction from the campaign's pure bound. It gives a cheap rejection test. For instance, for degrees 9 through 11, $r$ must exceed three and divide $33^4$, so it is at least nine. At degrees 12 through 33, $r$ is at least three. Neither inequality supplies an example. The subgroup $K$ here differs from the cyclic group used to generate the twenty-dimensional target from a nonzero projection.

## 5. A first obstruction for detection allowing mixed classes

**Finding from this review.** No divisor of section degree through 8 detects $E$, even allowing the supported witness to have arbitrary additional rational Hodge components. This uses a necessary first-order condition only. The finite counts below were checked by two implementations, one evaluating the ten unit representatives up to sign and the other all twenty. They are computational evidence attached to the following argument and can be independently replayed.

### Why rationality helps even before coefficient comparison

For a hypothetical detector choose $\beta$ as in §4. In the Fermat Jacobian presentation
\[
 R=\mathbb C[x_0,\dots,x_5]/(x_i^{32})_{0\le i\le5},
 \qquad P_\beta=\sum_w c_w x^{w-\mathbf1}\in R_{93}.
\]
An index $w$ with nonzero coefficient must have all entries in $1,\ldots,32$. Every Galois conjugate of its diagonal character also occurs, since the Betti vector is rational. Each must still have type $(2,2)$. In particular
\[
 \sum_i [t w_i]_{33}=99\quad
     \text{for every }t\in(\mathbb Z/33)^\times ,
\]
where the brackets denote least positive residues. Call these indices eligible. This condition permits many additional directions. It imposes no guessed numerical values on $c_w$. Crucially every one of the twenty indices $v=[ta]_{33}$ must occur because the projection to $E$ is nonzero and rational.

The first variation requires $P_\beta f=0$ in $R$ for a supporting equation $f$. Start with all monomials $x^b$ of degree $k$ as candidates for nonzero coefficients of $f$. For each mandatory character $v$ form the shifted output $z=b+v$. If some coordinate exceeds 32 the product is zero. Otherwise the contribution at $z$ is nonzero when the coefficient of $x^b$ is nonzero. Cancellation requires a **different** surviving equation monomial $x^c$ with $w=z-c$ an eligible character. For the same $b$ the character producing that row is unique.

Delete $b$ if even one surviving mandatory row has no such partner. Iterate. At each step the true monomial support of any solution would have to remain inside the surviving list. We allow a fresh arbitrary eligible character at every row, ignore coefficient consistency and impose no Galois propagation on the additional terms. All these relaxations favor survival. Empty output proves exclusion.

| Section degree | Numbers of candidate monomials through successive simultaneous deletions |
|---:|---|
| 1–4 | Each list empties on the first round |
| 5 | 252, 6, 0 |
| 6 | 462, 92, 1, 0 |
| 7 | 792, 382, 132, 22, 0 |
| 8 | 1,287, 917, 712, 577, 472, 372, 297, 182, 62, 1, 0 |
| 9 | 2,002, 1,732, 1,647, 1,612, 1,587, 1,567, 1,552, 1,542, 1,537, then stable |

Degree 8 alone excludes all smaller degrees by multiplying a putative equation by a suitable power of $x_0$. Multiplication preserves first-order annihilation and gives a nonzero polynomial. The degree-9 survivors are individual possible monomials in this relaxed test. They do not give 1,537 divisors, a kernel dimension or a positive detection result.

### Replay with Python 3

Use the standard library with assertions enabled. Packed sums are exact integers. Each residue sum occupies one byte because six residues add to at most 192. The positivity checks before the table lookup also ensure each index lies in the Jacobian box.

```python
from math import gcd

units = [t for t in range(1, 33) if gcd(t, 33) == 1]
a = (19, 7, 13, 10, 28, 22)
mandatory = [tuple(t*x % 33 for x in a) for t in units]
assert len(set(mandatory)) == 20
assert {sum(v) for v in mandatory} == {99}

def parts(k, n=6):
    if n == 1:
        yield (k,)
    else:
        for i in range(k+1):
            for tail in parts(k-i, n-1):
                yield (i,) + tail

code = [sum((x*t % 33) << (8*j) for j,t in enumerate(units))
        for x in range(33)]
target = sum(99 << (8*j) for j in range(len(units)))

def counts(k):
    live = list(parts(k))
    sizes = [len(live)]

    def partner(b, z):
        i,j,h,p,q,r = z
        for c in live:
            if c == b:
                continue
            u,v,w,x,y,s = c
            if u<i and v<j and w<h and x<p and y<q and s<r:
                total = (code[i-u]+code[j-v]+code[h-w]
                         +code[p-x]+code[q-y]+code[r-s])
                if total == target:
                    return True
        return False

    def survives(b):
        for v in mandatory:
            z = tuple(x+y for x,y in zip(b,v))
            if max(z) <= 32 and not partner(b,z):
                return False
        return True

    while live:
        new = [b for b in live if survives(b)]
        if len(new) == len(live):
            break
        live = new
        sizes.append(len(live))
    return sizes

expected = [[6,0], [21,0], [56,0], [126,0], [252,6,0],
            [462,92,1,0], [792,382,132,22,0],
            [1287,917,712,577,472,372,297,182,62,1,0],
            [2002,1732,1647,1612,1587,1567,1552,1542,1537]]
for k, answer in enumerate(expected, 1):
    observed = counts(k)
    print(k, observed)
    assert observed == answer
```

## 6. The 128-node family as a calibration of the inverse problem

Use [the seven-branch calculation](../campaign61_collapse.md) on the quartic sixfold, keeping the sixfold fixed and varying its degree-two section.

| Missing coordinates | Nodes | Independent vanishing classes | Primitive supported rank |
|---:|---:|---:|---:|
| 0 | 128 | 127 | 1 |
| 1 | 384 | 369 | 15 |
| 2 | 480 | 450 | 30 |
| 3 | 320 | 315 | 5 |
| 4 | 120 | 120 | 0 |
| 5 | 24 | 24 | 0 |
| 6 | 2 | 2 | 0 |

For this family the defect counts the supported primitive directions. At $m=2$ the formula $\binom6{2j}C_j$ for $0\le j\le3$ links incidence labels and Catalan matchings. The common two-cone limit has primitive support rank 366. No moving node reaches the newly singular common fourfold. A calculation based only on tracked points misses a stratum. At $m=8,j=3$ the campaign obtains dimensions 575, 515 and 455 after passing from topological directions to the required Hodge type and then to rational Hodge directions. That is a direct control against confusing a numerical defect with a rational realization.

**Proposed reverse experiment**

1. Withhold the ruling difference from the construction of the nodal relations. Recover the signed relation on the 128 nodes and identify its image under the actual specialization and duality maps in Saito's formulation. Compare its pairing with the marked $\gamma$ against the independently normalized intersection number. Track any scalar and orientation changes.
2. Repeat on the rank-15 and rank-30 branches. Form the matrix of pairings of their rational Hodge witnesses with the marked directions. Predict which targets are detected and which are actually carried. A positive rank alone answers neither question for a specified target. Include the three rank-zero branches as controls.
3. Reverse the input. Supply a desired nonzero row of pairings and ask which relations can occur in an algebraic section. Subject a proposed node configuration on $X$ to the first-jet conditions $f(x_i)=0$, $d(f|_X)_{x_i}=0$, and nonsingularity of the local Hessians. Verify the total singular locus and compute the global vanishing map. Satisfying the local conditions leaves the global relation to prove.
4. Use the [two-loop calculation](../campaign61_collapse_cycles.md) to compare a signed relation and its transport. Carry chains, forms and orientations together as in the [overlap experiment](../campaign61_collapse_glue.md). Track the new common stratum via a legitimate resolution or degeneration before invoking cobordism or inclusion/exclusion.

This connects the braid and linking observations to actual monodromy, Catalan matching to relations, and Green-type boundary measurements to restriction. Keep the two motions separate. In §2 the hypersurface moves with the base fixed. In this experiment the divisor moves inside a fixed variety. Their local systems and invariant spaces differ.

## 7. Recommended sequence and standards of success

### A. Pursue detection and exact realization together

For the degree-9 survivors return from individual monomials to the joint unknowns. A coefficient allowed at one output fixes the same character coefficient at every other output. Propagate its unit orbit and impose the actual Betti comparison when comparing weights. Use the products around incidence cycles from [the degree-29 triangle study](../campaign61_orbit_triangles.md) to rule out inconsistent choices. Keep a negative result conditional on precisely the supports, coefficient restrictions and search space tested.

For a proposed section of degree below 33, an exact linear test is also available in principle. Let $J(f)$ collect enough period equations as rows on the **full** primitive $(2,2)$ space, using the [complex-input argument](../campaign61_invariant_moving.md) and its finite stopping criterion. Use the character projection $P_E$ on this space. Then detection is the rank jump
\[
             \operatorname{rank}\begin{pmatrix}J(f)\\P_E\end{pmatrix}
                      >\operatorname{rank}J(f).
\]
Here $P_E$ is the linear projection onto $E_{\mathbb C}$. A jump means a vector in $\ker J(f)$ has nonzero exceptional component. To justify the rational conclusion, use the rational Hodge substructure $S_D$ and split its nonzero projection to the Tate summand as in §3. A truncated necessary test can reject when no projection survives. A surviving vector at arbitrary truncation does not establish support. At degree 33 also check the full loop action.

For $34\le k\le50$, use the varying-divisor geometry on fixed $X$. For each proposed $D$, calculate the image from its resolved components or the restriction to the complement, including the contribution of the singular strata. Compare the subspace's intersection with $E$ and its projection onto $E$. Use the degree-51 transpose pair to check the ambient correction and the lost sign. Keep the 358 versus 359 interpolation question separate from the first existence question.

### B. Make the transfer bidirectional

* **Search, union and arithmetic cohomology.** Compare local partners, simultaneous coefficient solutions and realizable cycles. Give a concrete obstruction on a triple or loop that passes every pairwise check, and test the same obstruction in the existing restoration problems. Supply actual maps and a square-zero identity before assigning a cohomology group.
* **Polynomial and hypercomplex contexts.** On the rival quartics recover the missing pairing from the ambient equation. Ask when a matrix factorization or geometric correspondence supplies a detecting direction outside the initially paired subspace. Validate by a nonzero cycle pairing, independent of the internal matrix trace.
* **Differential and discrete contexts.** Compare the observed order of first failure with the module length bound and the sharp split depth. Test a new nonpaired class. The most useful improvement is an effective small order accompanied by a proof that no delayed obstruction was missed.
* **Transport and dimension reduction.** Carry one selected witness through resolution and one nontrivial loop. Compare returning a cohomology class, a signed cycle and a specified irreducible representative. Preserve the difference between rational coefficients, integrality, and the fields of the object and its presentation.

### C. The four obligations that remain for a general proof

1. **Existence.** Prove that for each residual nonzero primitive rational Hodge direction there exists a sufficiently ample section detecting it. The main open point is converting the prescribed nonzero pairing into actual global algebraic singularity data. A universal explicit degree bound would be valuable but is not required for the existential conjecture.
2. **Range.** Make the argument work beyond the degree of the ambient equation and on arbitrary smooth projective varieties. Preserve inherited ambient classes in any replacement of the projective-space monodromy argument.
3. **Rationality and production.** Track Hodge type, rational structure and comparison through the relation, the resolution and the pushforward. Produce normalized algebraic witnesses using the lower-dimensional induction. A local analytic relation or arbitrary complex kernel vector by itself falls short.
4. **Spanning and induction.** Show that no orthogonal rational Hodge direction remains after accounting for the algebraic span. Verify the reductions across dimensions and the actual correspondences used. A detection theorem confined to one symmetry orbit cannot settle the universal quantifier.

The central question for Geometry of Context is whether changing the representation of a marked class can make an algebraically realizable detecting relation inevitable. LXI repeatedly showed how to read a given geometry. The next discovery would be a reason why an appropriate geometry must exist.
