# Gadget composition III · Rectangular tables and the cost of changing a basis

**17 December 2026** · [Campaign II](campaign2.md) · [Research overview](../README.md) · [Reproduction](#7-reproduction)

One of the two arithmetic tests from Campaign II breaks on rectangular tables. We can now distinguish two reasons a fixed-support solution modulo four fails to give integer signs. Sometimes **no correction reaches eight**. Sometimes an exact integer solution preserves every zero but needs an odd coefficient of magnitude three.

The free test survived. On every minimum binary presentation examined here, a free lift modulo four exists exactly when the presentation lifts to $\mathbb Z[1/3]$. There are also whole tables where **every** binary minimum fails freely modulo four. This never occurred in the three-symbol square census.

Independently, we optimized signed repairs of side-three multiplication over alternative quotient planes. None of the 101 blind windows from Campaign II admits a cheaper replacement under the stated cost model. A separate sample recovered the earlier five-addition saving. A new search through three extra dimensions recovered all 36 binary Strassen presentations without branching on an individual product.

## 1. Rectangular rank classification

For a shape $(a,b,c)$ take every function from an $a$ by $b$ grid to $c$ output symbols. The integral tensor is $T_{ijk}=[k=f(i,j)]$ with bit $(ib+j)c+k$ in the binary mask. Rank counts terms in a sum of products $x\otimes y\otimes z$. Write $B,L,I,S$ for the minima over $\mathbb F_2$, $\mathbb Z[1/3]$, the integers, and factors with entries in $\{-1,0,1\}$, respectively. Reduction and inclusion give $B\le L\le I\le S$.

| Shape | Table representatives | Labeled tables | Minimum recipes on representatives | Labeled table and recipe pairs |
|---|---:|---:|---:|---:|
| 2 × 3 → 4 | 33 | 4,096 | 1,393 | 131,524 |
| 2 × 4 → 3 | 58 | 6,561 | 1,506 | 153,507 |
| 3 × 3 → 4 | 408 | 262,144 | 16,931 | 10,709,980 |
| 3 × 4 → 3 | 897 | 531,441 | 51,842 | 32,065,911 |
| **Total** | **1,396** | **804,242** | **71,672** | **43,060,922** |

The four sets include degenerate operations. For example, some 3 × 3 → 4 tables use only three symbols. Each shape is a separate population. We quotient only by independent permutations of row, column and output labels. Relabeling gives a bijection on recipes that preserves each lifting condition. The last column weights the number of unordered minimum binary recipes by table orbit size. It does not divide by a stabilizer a second time.

**Finite result.** At the binary budget 802,370 tables have a localized solution, 798,650 have an integer solution and 791,522 have a signed solution. Every gap costs one extra product.

| $B$ | $L$ | $I$ | $S$ | Labeled tables |
|---:|---:|---:|---:|---:|
| 1 | 1 | 1 | 1 | 14 |
| 2 | 2 | 2 | 2 | 1,476 |
| 3 | 3 | 3 | 3 | 37,074 |
| 3 | 3 | 4 | 4 | 288 |
| 3 | 4 | 4 | 4 | 144 |
| 4 | 4 | 4 | 4 | 293,742 |
| 4 | 4 | 4 | 5 | 3,240 |
| 4 | 4 | 5 | 5 | 3,432 |
| 4 | 5 | 5 | 5 | 1,728 |
| 5 | 5 | 5 | 5 | 447,336 |
| 5 | 5 | 5 | 6 | 3,888 |
| 6 | 6 | 6 | 6 | 11,880 |

### How the ranks are certified

[rectangular.py](rectangular.py) enumerates every orbit. For each representative the [compiler](planes.py) reconstructs all minimum bases from a largest cut, searching through two dimensions of slack. A separate [C++ subset search](rectangular.cpp) always cuts on the four-dimensional leg. Its companion matrices have at most nine entries, hence at most 49 nonzero rank-one possibilities. It searches subsets in increasing size without using the compiler's quotient buckets, active-space restriction or predicted optimum.

Let $W$ be the row span of this unfolding. For a partial independent companion set spanning $V$, prune if $\dim(V+W)>k$. No $k$-space containing both can exist. At size $k$ the remaining condition is exactly $W\subseteq V$. Every minimum has independent companions, since a dependence would allow deletion of a term by changing first-leg coefficients. Conversely the row coordinates in each covering basis recover a unique recipe at the minimum. The oracle agrees on both minimum length and number of bases for **every** representative. The compiler checks every reconstructed tensor and rejects duplicates.

For any recipe at the binary minimum, the entries of the factors are prescribed residues. A free correction may change a binary zero to a nonzero even coefficient. A fixed correction must keep that entry zero. The [first digit solver](obstruction.py) supplies corrections or dual contradictions. A genuine solution at the same budget over any of the three integral models reduces to one of the enumerated minima. A disappearing term or repeated binary product would contradict binary minimality.

The census returns the following disjoint outcomes for the individual recipes.

| Outcome | On representatives | After table relabeling |
|---|---:|---:|
| Exact integer signs | 65,078 | 39,206,978 |
| Fixed integer lift exists, signs impossible | 2 | 1,728 |
| Fixed lift modulo four exists, fixed lift modulo eight impossible | 7 | 4,752 |
| Free lift exists, fixed lift modulo four impossible | 6,270 | 3,697,128 |
| Free lift modulo four impossible | 315 | 150,336 |

All signed witnesses replay over the integers. On each of the 6,279 further freely liftable representatives we reuse one Jacobian elimination along a path to modulus 256. We try different pivot orders, center each factor entry multiplied by three, and require the resulting integer numerators to reproduce $27T$ exactly and reduce to the original recipe. The search used at most 27 orders. The limit of 128 and modulus 256 are search choices. An exhausted search raises an unresolved case. Only the exact identities certify the lifts. Conversely $\mathbb Z[1/3]$ maps to $\mathbb Z/4$, so each failed free test excludes localization for that recipe.

There are 26 representative tables with no signed minimum. For each, the program finds and replays a signed witness with one additional product. It either supplies an exact integer witness at the original budget or excludes that budget by a ternary cut as in [Campaign II, Section 6](campaign2.md#6-the-three-exceptional-orbits). The rank profile is a statement about **targets**. We do not classify the integer liftability of every freely liftable presentation.

## 2. A quadratic on first corrections

Let $F$ sum the products from their factor entries, let $z$ be the zero-one representatives, and let $J=dF_z\bmod 2$ with columns for the allowed entries. The first equation is

$$
Jh=(T-F(z))/2\bmod 2.
$$

After a solution is found we work in its affine kernel. For each term, normalize the first occupied entry on each input leg to one. Both entries are units at every power of two. Divide the two input vectors by those units and compensate on the output leg. This preserves the product, zeros and binary reduction. For signs the scaling uses signs as well. These two independent choices per term remove $2k$ parameters from the first kernel.

Write $h(u)$ for the remaining affine binary corrections, $u\in\mathbb F_2^d$. For a solution modulo four, define

$$
Q(u)=\left[\frac{T-F(z+2h(u))}{4}\right]\in\operatorname{coker}J.
$$

Changing the representative of $h$ by $2a$ changes the quotient by $-Ja\bmod 2$. The class is well defined. A further correction $4b$ is possible precisely when $Q(u)=0$.

**Why degree two suffices.** Use an integer affine lift of $h(u)$, ignoring carries, since the class is unchanged. Expanding each triple modulo eight kills the cubic correction. The surviving expression has degree at most two and is divisible by four on the Boolean cube. Reducing powers by $u_i^2=u_i$, the coefficients are integer differences of values and hence divisible by four. Divide before reducing modulo two, then project linearly. This gives a vector-valued Boolean quadratic.

[second.py](second.py) samples the origin, the unit vectors and their pairwise sums. These $1+d+\binom d2$ evaluations determine every coefficient. The solver splits on a variable, updating the constant and linear terms, to count roots and return one. This search is still exponential in $d$. It distinguishes failure of a particular correction from failure of every correction. For the first counterexample below, the free model has 15 normalized parameters and **20,480 of 32,768** first corrections extend. The fixed model has two normalized choices and neither extends.

### A stronger test for exact signs

There is a useful variant with a general proof. In the fixed-support model each solution modulo four has unique sign representatives $z-2h(u)$, using zero-one digits for $h$. Keep the **entire** error

$$
Q_{\pm}(u)=\frac{T-F(z-2h(u))}{4}\bmod 2 .
$$

No independent $4b$ is allowed once the signs have been chosen. For the degree calculation, an XOR of parameter bits is their integer sum minus twice the pairwise products modulo four. A constant bit can be included in this identity. Multiplication by two makes these terms sufficient modulo eight. Products of three corrected entries again have degree at most two modulo eight. The same coefficient-division argument applies.

**Proposition.** Given a $k$-product binary recipe for an integer target with $k+\max_i |T_i|<8$, an exact signing exists if and only if the fixed first equation is solvable and $Q_{\pm}$ has a root.

Each signed cell is a sum of at most $k$ units. A root makes its error a multiple of eight, and the bound forces that error to vanish. The converse follows by reducing a signing. This covers all the rectangular minima because $k\le6$ and the tables are zero-one. The code checks the bound before applying the test. The older [parity and cardinality solver](lift.py) works without this small-error assumption.

The two solvers agreed on every one of the 71,672 representative minima. Both accepted 65,078 and excluded 6,594. This check is independent of the exact rational reconstruction.

## 3. Two ways the old sign test fails

All nine exceptional recipes are minima for 3 × 4 → 3 tables. They occur on five representative tables, each of which also has signed alternatives. Here are two reproducible examples. Rows in the displayed strings are successive output labels. The triples are the factor masks.

### The fixed family stops at four

Mask 10001720585 has rows `0021`, `1200`, `2100`. Consider

```
(1,4,3) (1,11,5) (3,14,6) (5,13,6) (7,12,5) (7,15,2)
```

The four-dimensional cut has rank four. Of the 49 companion points, three lie inside $W$ and the other points occupy 26 nonzero cosets. No one-coset extension has span rank above four. Thus five products cannot work. The independent enumeration gives 5,616 six-product minima for this table.

There are 39 occupied entries. The fixed Jacobian and its augmentation have rank 26. Normalizing the 12 input units leaves one parameter. Both normalized sign assignments compatible with the first equation give error $F-T=-4$ on zero-based cells 8 and 11 and zero elsewhere. The projected second error is the same nonzero class for both choices. With the descending bit pivots in the code its representative is mask 9. Both failures are independently replayed by the digit solver modulo eight.

### An odd entry of magnitude three

Mask 10001978130 has rows `1120`, `0210`, `2100`. Take

```
(1,2,5) (3,6,3) (5,3,5) (6,7,6) (7,5,7) (7,10,1)
```

The four-dimensional cut has rank four and the largest one-coset span again has rank four. There are 1,280 binary minima. This recipe has 37 occupied entries, fixed Jacobian rank 25 and augmented rank 25. After normalizing 12 input units, exactly one assignment modulo four remains. The following integer witness is emitted by the program.

| First input | Second input | Output |
|---|---|---|
| $(1,0,0)$ | $(0,1,0,0)$ | $(3,0,-1)$ |
| $(1,-1,0)$ | $(0,1,-1,0)$ | $(-1,1,0)$ |
| $(1,0,-1)$ | $(1,-1,0,0)$ | $(1,0,-1)$ |
| $(0,1,1)$ | $(1,1,1,0)$ | $(0,1,1)$ |
| $(1,-1,-1)$ | $(1,0,1,0)$ | $(-1,1,1)$ |
| $(1,1,1)$ | $(0,1,0,-1)$ | $(-1,0,0)$ |

Replacing 3 by its sign representative $-1$ changes just cell 3 by $-4$. Uniqueness modulo four after normalization excludes every signing of these supports. The projected quadratic vanishes. The sign quadratic does not.

## 4. Failure of an entire target

All 1,872 tables with $L>B$ come from three orbits on shape 3 × 4 → 3. For mask 9968329361 the rows are `0110`, `1010`, `1100`. Binary rank is three. Each of its three minimum recipes has free rank pair $(22,23)$. There is also a short certificate independent of the recipe. Unfold on the four-dimensional leg in cyclic order. Its first four columns have determinant $-2$, nonzero modulo four. A factorization through three products would make every such minor zero by determinant multilinearity. A signed four-product witness closes the gap.

The other masks are 9834206484 and 9834218772. Each has one minimum of length four. In each case the free obstruction excludes that minimum and a signed five-product reconstruction succeeds.

A separate integer case illustrates why failed reconstruction is inconclusive. For mask 10001990922 the pivot search for integer coefficients missed a length-five solution. Subtract the constant output $(1,1,-1)$ on every input pair. Each remaining output has coordinate sum zero. Seeking the other four products in that plane gives

| First input | Second input | Output |
|---|---|---|
| $(1,1,0)$ | $(-1,-1,-2,-1)$ | $(0,1,-1)$ |
| $(0,1,0)$ | $(-1,0,-2,-1)$ | $(1,-2,1)$ |
| $(-1,2,1)$ | $(1,0,1,1)$ | $(1,-1,0)$ |
| $(0,1,1)$ | $(-2,-1,-1,-1)$ | $(1,0,-1)$ |
| $(1,1,1)$ | $(1,1,1,1)$ | $(1,1,-1)$ |

The census checks this explicit formula on all 36 coefficients. Its binary rank gives the matching integer lower bound.

## 5. Compiler line · minimum-cost signed repairs

Fix a checked ordinary $3\times3$ multiplication scheme and a set of $k$ slots. Subtract the retained products from the integer target. The experiment selects windows whose binary residual has maximum cut rank $r=k-2$. Verify that the binary minimum really is $k$ before using basis enumeration to optimize that window. This held in every tested case. A shorter binary solution would require a separate analysis of longer, potentially dependent signed recipes.

[optimize.py](optimize.py) finds the cheapest feasible **changed support set** in each window, even if it costs more than keeping the original. It can therefore distinguish uniqueness from local optimality. For a whole host with $R$ products the [Campaign I cost](README.md) is

$$
\sum_i \bigl(|x_i|+|y_i|+|z_i|\bigr)-2R-9,
$$

where bars count nonzero entries. The model evaluates linear forms independently with unary signs free and no sharing. Every output is populated. With the number of products fixed, only the change in total support inside the window matters.

### A bound before sign search

For each minimum companion space, sort its rank-one points by the combined weights of their two factors. Given an independent prefix, add its weight to the weight of the cheapest remaining points needed to fill a basis, ignoring dependence. This lower-bounds the companion cost.

The missing-leg cost is the sum of the numbers of companions used in each unfolding row. Each such number is at least the binary matrix rank of that row reshaped on the other legs. A nonzero row absent from the ground set needs at least two summands. Sum these row bounds and add the companion bound. When the result reaches the best verified changed cost, the branch cannot improve it. Later first choices in the same suffix only increase the bound.

For each remaining candidate the optimizer recovers the missing labels, checks the binary coefficients, solves the signs and tests the actual host. The original signed occurrences must own the consumed slots, every retained slot is protected and support collisions are forbidden. [Installation](recovery.py) checks exact local equality. Every accepted host is compared with all 729 integer coefficients. Each final window choice also goes through the independent Brent checker. One signing per basis suffices for these predicates and this cost. A network with signed prerequisites can distinguish signings and still needs the separate [Plan 29 checks](hosts.py).

### Results

| Panel | Eligible windows | No changed basis accepted | Cheaper | Equal cost | More expensive |
|---|---:|---:|---:|---:|---:|
| Campaign II cyclic windows | 101 | 69 | 0 | 0 | 32 |
| All six-slot subsets | 511 | 14 | 0 | 0 | 497 |
| Selected scattered windows | 60 | 32 | 6 | 0 | 22 |

The rows describe overlapping experiments. Each window starts from the original host. Savings cannot be added.

* **Cyclic.** The same 590 windows of length six through ten as Campaign II yield 101 eligible cases. All 25 eligible block-26 windows have changed solutions, each more expensive than the original. Three Oh–Kim–Moon and four Smirnov windows also have costlier alternatives. We examined 1,100 spanning planes across the five hosts and reconstructed 1,138 candidate bases after pruning.
* **Six slots.** Screen all $\binom{26}{6}+4\binom{23}{6}=634{,}018$ subsets. The 511 eligible cases split as 504 local, one Courtois–Bard–Hulme, four Laderman, two Oh–Kim–Moon and zero Smirnov. There are 19,573 spanning planes. The cost bound allows the search to recover only 4,439 complete bases while still proving the best changed cost or excluding a change in each selected window.
* **Scattered.** For each host start a fresh random generator with seed 3. Draw 5,000 windows with size uniform from six through nine and slots sampled without replacement. Deduplicate and filter by slack. Prioritize the 12 largest differences between original support weight and the sum of all individual slice ranks across the three legs, breaking ties by descending slot tuple. Each occurrence of a factor coordinate contributes at most one to the rank of the corresponding slice, so this gap bounds possible savings. A large gap alone does not establish that the saving can be achieved.

The six improvements all come from the same pair of zero-based Courtois–Bard–Hulme slots, 8 and 19, inside larger windows. The independent cost drops from 107 to 102 at 23 products. This recovers [the earlier saving](README.md) once. We found no further gain on these panels. The exclusions apply only to the tested windows, fixed product budgets, host predicates and cost model.

## 6. Three extra dimensions

[planes.py](planes.py) now separates the enumeration of minimum companion spaces from the enumeration of their bases. The optional third level first exhausts the lower levels. A binary three-space in the quotient has seven nonzero keys. Order occupied keys by decreasing bucket size with a fixed key tie-break. Take the first two occupied keys $a,b$ and the first occupied key $c$ outside their plane. This uniquely describes each eligible three-space. The remaining keys are $a+b,a+c,b+c,a+b+c$ and any may be empty.

For an inside rank $d$, the nonzero buckets together must supply at least $r+3-d$ points. With sizes $n_x$ the successive upper bounds are $7n_a$, then $n_a+6n_b$, then $n_a+n_b+n_{a+b}+4n_c$. Reject insufficient partial choices, check canonical order, and test the actual rank of each surviving union. The completeness argument from [Campaign II](campaign2.md) applies because a minimum basis projects to a spanning set of the quotient. A restricted search with a larger budget still falls back to branching if a shorter unrestricted answer fails its restrictions.

The matched panel uses side-two multiplication, four single-bit perturbations at indices 0, 5, 10 and 15, and ten 64-bit words from seed 3. Every target has maximum cut rank four and receives budget seven.

| Work on the same 15 decisions | Branch to two extras | Extend a partial plane |
|---|---:|---:|
| Positive / negative decisions | 8 / 7 | 8 / 7 |
| Individual terms scored | 50,625 | 0 |
| Companion points constructed in quotient search | 1,570,710 | 3,375 |
| Plane rank tests | 15,023 | 428 |
| Triples visited | — | 1,478,213 |
| Three-space rank tests | — | 10,471 |

Two positive cases finish at the plane level. Directly exhausting the seven-product multiplication case reproduces the [36 Strassen recipes](../finite_normal_form.py), checked as a set. The operations in these columns have different costs. The cubic dependence on occupied buckets warrants keeping `max_slack=3` opt-in for `complete` and `minimum`. The explicit `minimum_recipes` iterator accepts budgets through $r+3$.

## 7. Reproduction

Run from the repository root with Python 3.11 or later. The rectangular command compiles its independent oracle in a temporary directory with g++ and C++17. The commands emit JSON. No sibling repository is required.

```sh
python -B -m composition.campaign3 rectangular
python -B -m composition.campaign3 rectangular --shape 343
python -B -m composition.campaign3 optimize
python -B -m composition.campaign3 three
python -B -m unittest -v test_composition3
```

Without a cache the optimization panel uses the local block-26 fixture. For the five-host panel use the [Campaign I verified cache](README.md#7-reproduce-the-campaign). The optional test switches enable the full comparison of both sign solvers on every representative minimum and replay the older host controls.

```sh
python -B -m composition.campaign3 optimize --cache "$COMPOSITION_CACHE"
COMPOSITION_QUADRATIC=1 COMPOSITION_HOSTS=1 python -B -m unittest -v test_composition test_composition2 test_composition3
```

To inspect the difference between the two quadratics in the odd-coefficient example, use the same normalized correction parameters.

```python
from composition.panels import bits
from composition.second import second_error

shape = (3, 4, 3)
target = bits(shape, 10001978130)
recipe = ((1,2,5), (3,6,3), (5,3,5), (6,7,6), (7,5,7), (7,10,1))
for signs in (False, True):
    q, at = second_error(shape, recipe, target, fixed=True, signs=signs)
    print(q.zeros(), q.constant)
```

The projected problem has one root. The sign problem has none. [Tests](../test_composition3.py) also compare the projected quadratic with direct digit computations away from the interpolation samples, check the optimizer against full signed lists with a rejected cheapest proposal and compare partial-plane generation with all three-spaces in a four-dimensional quotient.

## 8. Next questions

The [Campaign IV plan](campaign4_plan.md) carries both questions forward and adds
jets and marked transformations. The [Pascal simplex study](pascal.md)
gives the first reconstruction theorem and finite controls for that line.

**Arithmetic.** A fifth output or a four-by-four input grid could separate a first free lift from an exact localized solution. Start with presentations having a nonzero cokernel and study the full quadratic before attempting long digit paths. A rootless free quadratic would already be a certificate against any exact lift over $\mathbb Z[1/3]$. A failed reconstruction heuristic would leave the question open.

**Compiler.** Replace independent evaluation with a specified model of shared linear forms. Then sign choices and the unchanged part of the host can affect the saving. A sound lower bound for shared evaluation would let the compiler compare those alternatives without importing the independent-cost exclusions into a different model.
