# Gadget composition II · Completing planes and lifting recipes

**17 December 2026** · [Campaign I](README.md) · [Research overview](../README.md) · [Run the experiments](#7-reproduction)

A binary search can stop two dimensions above its largest cut and solve for all remaining products at once. Keeping the alternative solutions matters. Some minimum recipes fail their first arithmetic lift even when the same tensor has a signed recipe of the same length.

We ran two independent experiments. The first constructs binary completions and checks signed substitutions in actual products. The second studies marked arithmetic laws, then checks the equations for lifting a given presentation. They meet in a finite classification.

## 1. Three-symbol operations

For a labeled table $f$ on three symbols take the **integer** tensor $T_{ijk}=[k=f(i,j)]$. A product is $a\otimes b\otimes c$. Ranks count the minimum number of products for a sum equal to the specified target. Binary rank uses reduction modulo two. Integer rank allows arbitrary integer entries. Signed rank restricts every factor entry to $\{-1,0,1\}$. These are ranks of the trilinear arrays obtained by extending the table on basis vectors. They do not measure the cost of a Boolean circuit for its labels.

**Finite classification.** The following counts exhaust the $3^9$ tables.

| Binary rank | Integer rank | Signed rank | Labeled tables |
|---:|---:|---:|---:|
| 1 | 1 | 1 | 3 |
| 2 | 2 | 2 | 252 |
| 3 | 3 | 3 | 3,846 |
| 3 | 4 | 4 | 36 |
| 4 | 4 | 4 | 12,978 |
| 4 | 4 | 5 | 108 |
| 4 | 5 | 5 | 12 |
| 5 | 5 | 5 | 2,448 |

Thus 19,635 tables attain their binary rank over the integers and 19,527 attain it with signs. All 19,683 attain it over $\mathbb Z[1/3]$. Reduction modulo two supplies a lower bound over each of these coefficient models.

There is a stronger statement for a **specified minimum binary presentation**. Keep the binary factor entries as prescribed residues. A binary zero can become a nonzero even coefficient in a free lift. In a fixed-support lift it must remain zero. A signed lift must assign a sign to every nonzero entry.

| Exact outcome, in order of increasing freedom | Presentations across labeled tables |
|---|---:|
| Signed | 437,307 |
| Integer lift exists, signs impossible | 21,060 |
| Lift over $\mathbb Z[1/3]$ exists, integer lift impossible | 144 |
| Even a free lift modulo four is impossible | 432 |
| **Total** | **458,943** |

For this entire finite set the following tests are exact.

1. A fixed-support lift modulo four exists if and only if a signed lift exists.
2. A free lift modulo four exists if and only if a lift over $\mathbb Z[1/3]$ exists.
3. An integer lift exists if and only if the free test passes and the target has rank at most the recipe length over $\mathbb F_3$.

The necessity statements follow by reduction. Sufficiency here rests on recovered exact witnesses. In particular a lift at two can coexist with a rank obstruction at three. No general local-to-global assertion follows. Even the first equivalence fails for the scalar target 3 and a single product. Taking one factor equal to 3 works modulo four but no three signs multiply to 3.

### How the finite proof is organized

* [tables.cpp](tables.cpp) independently computes binary distances by forming sums through three products, then testing one or two further summands. Its new mass-path mode also returns one optimum recipe for each labeled table.
* [census.py](census.py) rebuilds each target from its nine base-three digits and checks each path. Independent permutations of the three alphabets give 139 table orbits. No transpose or general change of basis is needed. Permuting coordinates preserves all the coefficient conditions here.
* On one representative per orbit the compiler enumerates through $r+2$, with $r$ the largest binary unfolding rank. It checks every returned recipe, the absence of duplicates and agreement with the independent distances for every table in the orbit. There are 3,176 minimum recipes on the representatives. The 14 orbits of binary rank five, containing 2,448 tables, genuinely require the plane step. Each binary minimum is an unordered set since equal terms would cancel.
* The lifting tests cover every one of those 3,176 recipes. Transport by any fixed relabeling gives a bijection of the two sets of recipes. Multiplying each count by the table orbit size therefore counts **labeled tables with their recipes**, without dividing again by stabilizers.
* Every positive entry in the classification has an exact replay. Every negative result comes from a modulo-four dual witness or the ternary rank test in Section 6. If a binary minimum length were also attainable with integer or signed products, reducing those products would give a binary minimum with no vanishing term or repeated term. This is why the exhaustive minimum list suffices for the exclusions. For the three exceptional orbits the program also finds and replays a signed witness one product longer.

## 2. Compiler line · two extra dimensions

Let $W$ be the row space of a largest unfolding of the residual, of rank $r$. Its columns are indexed by the two other legs. Call $b_i\otimes c_i$ the companion matrices of the products on this cut.

**Completeness at the minimum.** If the companions are dependent, express one through the others and absorb its first-leg vector into their first-leg factors. This deletes a term. Thus in a minimum presentation the companions are independent on every cut. Their independence makes the corresponding first-leg vectors span exactly the column space of that unfolding. Applying this on all cuts lets us restrict the two companion factors to the active column spaces. A length-$k$ minimum gives a $k$-space $U$ spanned by rank-one points and containing $W$. Conversely a rank-one basis of $U$ expresses each row of $W$ uniquely. Reading these coordinates down the rows supplies the missing leg. At the first successful dimension no recovered term can vanish.

[planes.py](planes.py) reduces every active rank-one point modulo $W$ by clearing descending binary pivots. This choice of coset key is linear. Group points by key and let $d$ be the rank of the points with key zero.

1. If $d=r$, enumerate bases inside $W$.
2. Otherwise test each occupied nonzero key together with the zero bucket. If any span dimension $r+1$, enumerate all bases at this level.
3. Otherwise a plane in the quotient has keys $0,a,b,a+b$. At least two nonzero buckets must be occupied. **The third may be empty.** For uniqueness use the first two occupied keys in decreasing size order, breaking ties by key.
4. Let $n_1,n_2,n_3$ be their nonincreasing counts, using zero for an empty third bucket. To fill a plane we need at least $r+2-d$ points outside zero. The upper bounds $3n_1$ and $n_1+2n_2$ allow early termination. Moreover any one line has rank at most $r$ after step 2 fails. A single point outside that line cannot suffice. Test the rank of each remaining union, then enumerate independent subsets by extending only independent prefixes.

The span of a chosen basis determines its quotient plane, so no successful minimum can be generated by two different planes. The empty tensor has the empty basis. A failed exhaustive search through the requested dimension excludes that binary budget. The worst-case pair search is still quadratic in the number of occupied cosets, and the number of bases can itself be large.

[search.py](search.py) exposes the full iterator as `minimum_recipes(shape, tensor, budget)`. Stopping after a witness returns only a prefix of its statistics. The general decision search uses planes by default and retains the old one-extra search via `max_slack=1`. When a cap or dictionary rejects a shorter unrestricted minimum, dependent companions can still realize the larger restricted budget. The solver falls back to ordinary branching in that case. An arithmetic rejection is never used to reject a binary target.

### Matched binary decisions

The common input panel contains side-two multiplication with budget six, the seven residuals after taking one product from a fixed seven-product host, and seven perturbations of those residuals. The host comes from the earlier mass order. Residual $i$ is perturbed by toggling coefficient $9i$ in zero-based Brent order. Each decision receives the tensor and budget alone. All 15 have maximum cut rank four. Eight admit a completion, including one perturbation. Both searches exclude the other seven.

| Work on the same 15 inputs | Branch until one extra | Close through two extras |
|---|---:|---:|
| Search nodes | 1,358 | 15 |
| Individual atom candidates scored | 50,625 | 0 |
| Calls to constructive closure | 1,343 | 15 |
| Quotient pairs visited | — | 8,929 |
| Plane rank tests | — | 1,627 |

These are different units of work. For the six-product exclusion alone the plane search constructs 225 points in 198 occupied nonzero cosets, visits 351 of 19,503 potential pairs and tests 18 ranks. The earlier solver scores 3,375 first moves and makes 216 one-extra calls. This panel measures decisions and operation counts without inferring a general time ratio.

### The full side-two product

At seven products take each of the 3,375 possible first terms and enumerate **every** completion of length six. Exactly 252 first terms have one completion each and 3,123 have none. Each of the 36 unordered recipes arises seven times. Their actual masks agree with the [existing Strassen orbit](../finite_normal_form.py) and the [earlier classification](../theory-2.md). Thus any one admissible product determines the other six in this binary problem. The mass tie at the second step in Campaign I was a choice among terms and dead ends.

All 36 admit integer signs. The free Jacobian rank is always 61 on 84 entries. Fixing supports gives ranks 19, 23 and 25 on 4, 24 and 8 recipes respectively. Fixing a zero pattern depends on the basis even within one orbit under the larger target action.

### Blind repairs at side three

[panels.py](panels.py) considers every cyclic deletion window of length six through ten in the stored order. Compute the residual by subtracting the **retained** signed terms from the 729 coefficients of multiplication. Keep precisely the windows with $k-r=2$. Only the residual and slot count enter the repair search. Require exact signs, slot ownership, preservation of every retained term, absence of support collisions and agreement on every integer coefficient. The first installation in each host also goes through the independent Brent checker.

| Host | Windows | Eligible and installed | Changed support sets |
|---|---:|---:|---:|
| Local block-26 fixture | 130 | 25 | 13 |
| Courtois–Bard–Hulme | 115 | 16 | 0 |
| Laderman | 115 | 42 | 0 |
| Oh–Kim–Moon | 115 | 6 | 1 |
| Smirnov | 115 | 12 | 0 |
| **Total** | **590** | **101** | **14** |

There were 2, 5, 16, 29 and 49 eligible windows at sizes 6 through 10 respectively. The first basis signed successfully in all 101 cases. Across those searches the implementation visited 20,009,186 pairs and made 769,100 plane rank tests before stopping. These are known-solvable, overlapping windows. A changed repair still uses the original number of products. The [Plan 29 host checks](hosts.py) remain separate for networks with prerequisites.

## 3. Arithmetic line · marked laws and Witt translation

This line starts with the marked extension in [poly_complex Work 1079][work] and the two polynomial fixtures in [Theory 162's probes][probes]. The unmarked differential identity appears in [OpenAI's elimination of the last slots][abc]. The [translation derivatives in the Vojta manuscript][vojta] motivate the higher-length control. The local calculations below require no global assumptions from those manuscripts.

Write $P_p(x,y)=((x+y)^p-x^p-y^p)/p$, dividing over the integers **before** reducing. On $\mathbb Z$ put $\delta_p(a)=(a-a^p)/p$. For a mark $m\in\mathbb F_p$ use the laws

$$
\begin{aligned}
(a,u)+(b,v)&=(a+b,u+v-mP_p(a,b)),\\
(a,u)(b,v)&=(ab,a^pv+b^pu).
\end{aligned}
$$

The second component is in $\mathbb F_p$. There are two choices of first component.

* Over $\mathbb Z/p^2$ the section $a\mapsto(a,m\delta_p(a))$ respects both laws. Expand $\delta_p(a+b)$ and $\delta_p(ab)$, dropping the product term $p\delta_p(a)\delta_p(b)$ in the second coordinate. Subtracting $m\delta_p(a)$ from the independent mark splits this full extension for every $m$.
* Over $\mathbb F_p$ the reduced law at $m=1$ is $W_2(\mathbb F_p)$. The section followed by reduction is bijective because $\delta_p(a+ph)=\delta_p(a)+h\bmod p$. The previous splitting depends on the lift of $a$. Adding $(1,0)$ to itself $p$ times gives $(0,m)$, distinguishing the split control $m=0$ from every nonzero mark. Rescaling $u$ by $c\ne0$ transports $m$ to $cm$.

For the **polynomial** additive group, extract the linear coefficient of $t$ in translation by $(t,0)$. This gives

$$
D_m=\partial_x-m x^{p-1}\partial_u,\qquad D_m^p=m\partial_u.
$$

The iterated Leibniz rule makes $D_m^p$ a derivation in characteristic $p$. On $x$ it vanishes and on $u$ it gives $-m(p-1)!=m$. Changing the polynomial representative can matter. The rules $x^p$ and $x$ agree on residue points but their derivatives differ and their values at $1+p$ differ modulo $p^2$.

### Ordinary longer lengths

For slot $n$ solve the integral ghost equations recursively for the addition polynomials

$$
S_n=X_n+Y_n+
\frac{\sum_{j<n}p^j(X_j^{p^{n-j}}+Y_j^{p^{n-j}}-S_j^{p^{n-j}})}{p^n}.
$$

[witt.py](witt.py) checks every coefficient division, homogeneity for slot weights $p^j$, and equality to independently generated shorter lengths after padding exponents. Extract $D_i X_j$ as the coefficient of $Y_i$ with all other $Y$-exponents zero. Iterate on every generator. At length $s$ the test is $D_i^p=D_{i+1}$ for $i<s-1$ and $D_{s-1}^p=0$. Indeed the iterates are invariant derivations. Weight permits only the next coordinate at the origin. Setting earlier slots to zero and truncating to the adjacent pair gives the two-slot calculation there. An invariant derivation is determined by its value at the identity.

| Prime | Ordered pairs per mark over $\mathbb Z/p^2$ | Marked monomial checks | Integral term counts in $S_0,S_1,S_2,S_3$ |
|---:|---:|---:|---|
| 2 | 16 | 50 | 2, 3, 8, 40 |
| 3 | 81 | 147 | 2, 4, 24, 640 |
| 5 | 625 | 605 | Two slots only |
| 7 | 2,401 | 1,575 | Two slots only |

The section panel includes all marks, hence 3,123 ordered pairs for $m=1$ alone. The 2,377 monomial checks range over every $m$ and $x^iu^j$ with $0\le i,j\le2p$. The longer-length calculations use ordinary unmarked Witt addition. No independently marked tower is assumed.

### Shared occurrences and deformation controls

For every ordered pair of lifted inputs the circuits $(x+y)x$ and $x^2+yx$ agree with direct integer evaluation in $W_2$. With $x=1,y=0$ their value is $(1,0)$. Giving just the last occurrence of $x$ the independent lift $1+p$ changes it to $(1,1)$. A copied input shares one lift. Execution histories and costs still depend on the circuit.

The rings $(\mathbb Z/p^2)[t]/(t^2-cp)$ for $c=0,1$ have the same special fibre. A scalar-preserving Frobenius lift must send $t$ to $p(a+bt)$. The linearization of the relation at zero is the zero map on the two-dimensional special fibre. The relation error divided by $p$ is $(-c,0)$ in its cokernel, independent of the chosen image. Exhausting the $p^2$ choices gives $p^2$ lifts for $c=0$ and zero for $c=1$. This computes the equation obstruction for these presentations. No identification with a general cotangent-complex class is used.

Keep $\delta$ on the integral lift. A scalar rule on the truncated ring itself would force $\delta_p(p^2)=p\bmod p^2$ even though $p^2=0$. Also $\delta_2(\delta_3(2))=-3$ whereas $\delta_3(\delta_2(2))=0$. Naive commutation of corrections would fail even on integers.

## 4. From a lifted product to a certificate

Let $F(z)$ be the sum of products with factor entries $z$ and fix the integer target $T$. Given representatives $\tilde z$ solving modulo $p^s$, $s\ge1$, set

$$
J=dF_{z\bmod p},\qquad e=(T-F(\tilde z))/p^s\bmod p.
$$

Every correction with two or more increments is divisible by $p^{s+1}$. Thus $\tilde z+p^s h$ solves at the next digit exactly when $Jh=e$. A column of $J$ replaces one factor by a coordinate unit vector. For fixed support, require literal zeros at forbidden entries and remove their columns. This generalizes the [Brent Jacobian](../deformation.py) to any three-leg format.

[obstruction.py](obstruction.py) carries preimages during column elimination. Each dependent column yields a kernel vector with a new leading variable, giving a basis of $\ker J$. The reduced error represents $[e]$ in the cokernel. A change of allowed representatives by $p^s a$ changes $e$ by $-Ja$. The class stays fixed. Positive results include a correction, verified by nonlinear replay, and the full affine solution family $h+\ker J$. Negative results give a dual vector $y$ with $yJ=0$ and $ye=1$. Each relation and pairing is checked.

At $s=1$ independently evaluate each factor, product and sum in $W_2(\mathbb F_p)$. The first slots of $T$ and $F$ agree. The difference of their second slots equals $e$ by the section identity. This is the bridge between the two calculations. The invariant derivative $D_m$ acts on functions on the additive group. The Jacobian $J$ differentiates the presentation map in its factor entries.

For classical Strassen, the free and fixed matrices have ranks 61 and 19, with kernel dimensions 23 and 17. On **each** minimum of cyclic convolution of length three the rank pairs $(\operatorname{rank}J,\operatorname{rank}[J\mid e])$ are $(24,24)$ free and $(19,20)$ fixed. The kernel dimensions are 12 and 8. The program shifts representatives and checks the cokernel class in each model.

### Alternative bases repair a failed choice

On the original labeled inputs, choose one optimum recipe by the [Campaign I mass rule](README.md), resolving ties by ascending factor masks after the same flattening filter. Exact signing succeeds 19,065 times. Another 582 choices pass only the free test. The remaining 36 choices fail even that test.

Those 36 are split equally across two orbits of size 108, with representative masks 19440292 and 19441804. Each table in either orbit has eight minimum recipes. Three sign, three require newly nonzero even entries and two are blocked. For example, take mask 19440292 and

```
(4,3,5) (5,3,6) (6,5,3) (7,7,2)
```

Here and below bit $9i+3j+k$ is the coefficient of $(i,j,k)$. With zero-one representatives the free ranks are $(25,26)$. A dual witness has support $\{2,5,8,10,11,13,14,15,19,22,24,26\}$. Summing these rows kills every Jacobian column and gives one on the error. This discards precisely that presentation in the free lifting problem. Across all tables there are 216 with at least one blocked minimum and zero for which every minimum is blocked.

## 5. Exact reconstruction beyond the first digit

One successful digit need not extend along the solver's chosen path. For mask 19441825 and

```
(2,3,5) (3,2,5) (3,5,3) (5,6,3) (7,7,2)
```

the default correction solves modulo four and has no continuation modulo eight. The free rank pair changes from $(26,26)$ to $(26,27)$. A different choice in the affine family leads to the following **integer** solution in the same order.

| First factor | Second factor | Output |
|---|---|---|
| $(0,1,0)$ | $(1,1,0)$ | $(-3,2,1)$ |
| $(1,-1,0)$ | $(0,1,0)$ | $(-1,0,1)$ |
| $(1,-1,2)$ | $(-1,0,1)$ | $(1,-1,0)$ |
| $(1,0,1)$ | $(0,-1,-3)$ | $(1,-1,0)$ |
| $(1,1,1)$ | $(1,1,1)$ | $(2,-1,0)$ |

The search heuristic varies the order of the Jacobian columns, thereby varying which free coefficients are set to zero. Each trial starts from the binary recipe. Hold the order fixed along that path and lift through modulus 256. For an odd candidate denominator $d$, center $dx\bmod256$ in $[-128,127]$ for every factor entry and try those numerators divided by $d$. A small representative is a guess. **Certification consists of exact rational replay, entrywise reduction to the input masks and an independent integer replay of the numerators against $d^3 T$.**

On the representatives, 3,030 minima sign and four fail freely. For the other 142 the denominator-three search succeeded within nine orders, including 90 on the first. Six face a ternary rank obstruction. For all remaining 136, denominator one succeeded within 125 orders, including 51 on the first. The limits of nine and 128 trials, modulus 256 and the seed are empirical choices from this panel. The program raises an unresolved case if reconstruction fails. Exhausting these trials would give no impossibility certificate.

## 6. The three exceptional orbits

Each string below lists the three rows of output labels. Relabeling the three axes independently generates the full exception set. In all three rows every binary minimum passes the free test and fails the fixed test.

| Tensor mask | Rows | Orbit size | Binary minima per table | Binary / integer / signed |
|---:|---|---:|---:|---|
| 19440265 | 001, 010, 100 | 36 | 3 | 3 / 4 / 4 |
| 19441828 | 221, 210, 100 | 108 | 1 | 4 / 4 / 5 |
| 22102794 | 102, 021, 210 | 12 | 3 | 4 / 5 / 5 |

For the signed upper bounds [census.py](census.py) fixes an extra product in ascending mask order, enumerates binary minima of the residual when in range, and signs the combined recipe. All three exact witnesses are emitted by the census command. The lower bounds follow from the fixed-support certificates on the complete lists at the binary optimum.

### The two-output table

Write $E$ for the all-ones matrix and $M$ for the reverse permutation matrix. The two nonzero output slices are $E-M$ and $M$. Over $\mathbb F_3$, if three products sufficed, the invertible slice $M$ would force both input factor matrices $U,V$ to be invertible. We would have $M=U D V^\top$ and $E=U D' V^\top$ with $D,D'$ diagonal and $D$ invertible. Hence $EM^{-1}$ would be diagonalizable. But $EM^{-1}=E\ne0$ and $E^2=3E=0$ in this field. This excludes every three-product integral formula.

### An even coefficient saves a product

For the middle row use $L_v=(v^\top a)(v^\top b)$. Write $A=L_{010}, B=L_{110}, C=L_{011}, D=L_{111}$ with subscripts in coordinate order. The three outputs are

$$
(C-A,\ D-B-C+2A,\ B-A).
$$

The middle entry of the output vector of $A$ is zero modulo two. Allowing it to become 2 recovers an exact four-product algorithm on the prescribed residues. The table therefore separates the integer and signed questions.

### Length-three cyclic convolution

The last row is a relabeling of $k=i+j\bmod 3$. For cyclic convolution write $a=a_0+a_1X+a_2X^2$ and likewise $b$. Put $A=a_0-a_2$, $B=a_1-a_2$, $C=b_0-b_2$, $D=b_1-b_2$. Use four products

$$
S=a(1)b(1),\qquad P=AC,\qquad Q=BD,\qquad R=(A+B)(C+D).
$$

Modulo $X^2+X+1$ the result is $u+vX$ with $u=P-Q$, $v=R-P-2Q$. Set $h=(S-u-v)/3$. Then $(u+h,v+h,h)$ is the cyclic product. Division by three works over $\mathbb Z[1/3]$ and at every power of two. [controls.py](controls.py) verifies the exact formula, checks compatible reductions through $2^8$ against the digit equations, and translates one input and the output together to recover all three binary minima. This proves rank four at every power of two.

Over $\mathbb F_3$, setting $t=X-1$ gives $B_0=\mathbb F_3[t]/(t^3)$. Multiplication by $a$ is invertible exactly when its constant term $\lambda(a)$ in the $t$ basis is nonzero. Suppose four products suffice, padding with zeros if needed. The first linear forms span $B_0^*$ since multiplying by the unit recovers the first argument. Pick three independent forms. When any two vanish on $a$, at most two products remain to implement multiplication by $a$. Its rank is at most two, forcing $\lambda(a)=0$. Thus $\lambda$ lies in every pairwise span of the three forms. Their intersection is zero, a contradiction. This proves **integer rank five** together with the [signed five-product witness](README.md#4-a-change-of-optimum-under-signing).

### Independent ternary exclusion

The executable check uses no algebra identification. For the first unfolding over $\mathbb F_3$, form $W$ and enumerate the $13^2$ projective rank-one points on the other legs. Normalize each nonzero coset modulo $W$ by its first nonzero coordinate. A length-$r$ minimum requires the inside points to span $W$. If that fails, a length-$(r+1)$ minimum requires the inside points together with one quotient direction to have rank $r+1$. Zero rows or disappearing terms under reduction can only shorten an integral recipe.

| Mask | $\dim W$ | Inside rank | Occupied directions | Maximum rank with one direction |
|---:|---:|---:|---:|---:|
| 19440265 | 3 | 2 | 106 | 4 |
| 19441828 | 3 | 0 | 133 | 4 |
| 22102794 | 3 | 1 | 145 | 3 |

The first and third rows exclude the binary budget. In the middle row we have the integral witness above. Elsewhere in the table census a positive integer witness settles the relevant ternary feasibility by reduction. The implementation uses this one-cut exclusion only where the budget is at most one above the ternary cut.

## 7. Reproduction

Run at repository root with Python 3.11 or later and g++ supporting C++17 for the census. The commands write JSON to standard output. The census builds the C++ distance oracle in a temporary directory. No sibling checkout or network access is required.

```sh
python -B -m composition.campaign2 planes
python -B -m composition.campaign2 matrix
python -B -m composition.campaign2 deep
python -B -m composition.campaign2 arithmetic
python -B -m composition.campaign2 census
python -B -m unittest -v test_composition test_composition2
```

For all five side-three hosts, use the [Campaign I cache instructions](README.md#7-reproduce-the-campaign) or reuse an already verified corpus. The last command also runs the archived Plan 29 checks.

```sh
python -B -m composition.campaign2 deep --cache "$COMPOSITION_CACHE"
COMPOSITION_HOSTS=1 python -B -m unittest -v test_composition test_composition2
```

To regenerate a particular certificate, call the public functions directly. The denominator-one case below returns the five integer terms of Section 5. For a negative case, inspect the sparse dual vector returned by the digit solver.

```python
from composition.census import SHAPE, certificate
from composition.obstruction import compare
from composition.panels import bits

recipe = ((2,3,5), (3,2,5), (3,5,3), (5,6,3), (7,7,2))
print(certificate(19441825, recipe, denominator=1))
blocked = ((4,3,5), (5,3,6), (6,5,3), (7,7,2))
free, fixed = compare(SHAPE, blocked, bits(SHAPE, 19440292))
print(free.ranks, sorted(free.dual))
```

The [new tests](../test_composition2.py) independently enumerate all minimum recipes for all 139 representatives. They build 343 binary atoms directly from coefficients, index pairs by their XOR, then join with singletons, pairs and triples in increasing total length. Requiring all indices to increase counts each set once. The two enumerators agree on the actual 3,176 recipes, including all 55 five-product presentations for mask 19441825.

The tests also check a missing third bucket, a larger restricted budget requiring dependent companions, kernel parameterizations against exhaustive odd-prime corrections, corrupted dual witnesses, representative changes and a failed higher digit with a successful alternative.

## 8. Next questions

[Campaign III](campaign3.md) follows up both questions. It finds fixed-support
counterexamples on rectangular tables and computes the second error explicitly.

**Compiler.** When a changed repair exists, minimize its addition count across alternative planes and require the actual host checks before accepting it. The current blind run stops at the first successful signing. For three extra dimensions a quotient has seven nonzero keys. Compare a partial-plane extension with ordinary branching on matched exclusions before making it the default.

**Arithmetic.** Test the two modulo-four equivalences on a new family with an independently known binary optimum, such as rectangular basis tables. Keep separate records for failure of a basis, failure of a correction and failure of the entire target. The affine kernel already supplies explicit parameters for finding which first corrections extend another digit. A useful next calculation is the induced second error on those parameters modulo the image of the same Jacobian.

The result concerns based tensors and local equations. Nonsplit descent, a comparison with an arithmetic Kodaira–Spencer class, global gluing, quantitative ATG estimates and absolute shtukas remain open directions here. The finite calculations make no priority claim.

[work]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-1079.md
[probes]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/apoly/theory162_probes.py
[abc]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/The-abc-conjecture-December-11-2026/build/main.tex#L1194-L1239
[vojta]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Vojtas-conjecture-and-strong-Bombieri-Lang-December-11-2026/build/main.tex#L5985-L5995
