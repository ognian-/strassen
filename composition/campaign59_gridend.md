# LIX · Closing the unmarked span-sixteen case

[Forecast](fiftynine/participants.md#beyond-rational-slopes) · [Path reduction](campaign59_cellpath.md) · [Equations](fiftynine/projective.py) · [Bases](../artifacts/campaign59/projective.json) · [Branches](fiftynine/_curve.py) · [Test on every address list](fiftynine/gridend.py) · [Results](../artifacts/campaign59/gridend.json)

**In a minimal $X_{7,7}$ solution over the rationals the span pair, in increasing order, can only be $(7,7)$ or $(7,8)$.** The dimension sum has fallen twice, from the old bound 17 to 16, now to 15. Moreover a minimal solution in either surviving case has at most one singleton between the two sides by the [two-origin calculation](campaign59_twomarks.md). These are necessary conditions. Existence over the rationals is open here.

Use the same [four-site equation](campaign57_scalarcells.md), with independent local maps and a Walsh array of order 16. Minimize the dimension sum of the two rank-one lists, then total occupied positions. Use the [sum-seventeen exclusion](campaign56_fullspan.md) and [marked sum-sixteen exclusion](campaign57_jointside.md). It remains to rule out unmarked sum sixteen, selecting a five-by-three grid of pure scalar pairs in spans seven and nine, or four by four in spans eight and eight. The proof below actually excludes these unmarked configurations over every subfield of the reals missing $\sqrt5$, under the same component and minimality assumptions. We draw the conclusion about *all* smaller span pairs over the rationals, where the preceding marked elimination applies.

## Lose the scales before solving

The [six-cell calculation](campaign59_seventh.md) and earlier [real exclusions](campaign59_sixcells.md) require at least seven invertible cells on these fields. The [path argument](campaign59_cellpath.md) leaves 5,232 actual lists, with a signed permutation $R_i$ and a tag $a_i$ on each of the eight selected pairs. Each weight vector is proportional to
\[
                            v_i=R_i(1,t_{a_i})^\top.
\]
Every $t$ is finite and nonzero because both weights on every selected pair are nonzero. We retain only the direction consequence of the old propagation, even when it also determined relative magnitudes. This relaxation simplifies elimination in a dense graph.

For $J(x,y)=(y,-x)$ form the two boards on the **original chosen addresses**
\[
       A_{ij}=v_i^\top H_{ij}v_j,\qquad
       B_{ij}=(Jv_i)^\top H_{ij}Jv_j .
\]
Require all two-row two-column minors of both boards to vanish. Also require every $A_{ij}$ nonzero. These are precisely the direct and complementary scalar tests up to scales. Indeed the direct board must be one after rescaling, and the complementary board has rank at most one from the relation pairing. Conversely with a nonzero direct pivot at $i_0,j_0$, take row factors $1/A_{i j_0}$ and column factors $A_{i_0 j_0}/A_{i_0 j}$. The first board becomes one and the rank of the second stays fixed. Only a common reciprocal scaling remains. The construction certifies the scalar part alone.

A pilot using just pivot minors began to stall on exceptional components. The final calculation uses **all** minors before saturating. For each distinct normalized equation list and set of required nonzero factors, compute a standard basis over the rationals. For each required $f$ in turn adjoin $zf-1$, eliminate $z$, and recompute the basis. Any admissible solution remains after each step. If $f$ reduces to zero the system is impossible. The [script](fiftynine/projective.py) generates the actual input for Singular. In computing dimension remove the one unused auxiliary variable. Identical tests can reuse a basis, while no two original address lists are identified for the return test.

| Outcome | Polynomial systems | Original lists |
|---|---:|---:|
| Unit ideal | 3,931 | 4,858 |
| Same-sign even powers | 167 | 336 |
| Requires $\sqrt5$ | 12 | 16 |
| One-dimensional | 16 | 22 |

The finite cases include a displayed polynomial with all monomials nonzero and of the same sign on the real torus, or a univariate quadratic with roots requiring $\sqrt5$. We archive the polynomials, with indices into the original systems. No classification by an approximate root test is used.

## Every real branch of the curves

Only the four-by-four board remains. Its 22 lists have eight, twelve or sixteen invertible cells, respectively on eight, twelve and two lists. On each curve choose one nonzero slope $t$. Solve for another slope only by an equation linear in that remaining variable after prior substitutions. For $b(t)y+c(t)=0$ require that the numerators of $b,c$ have no common real root except possibly zero. The test factors their gcd and counts real roots. A denominator can vanish only at an already forbidden value of an earlier step. Thus no admissible vertical component disappears when $b$ is divided out. Pull every basis equation back to zero identically. For instance the ordered slopes on system 2400 are
\[
          t,\quad (t^3+1)/(t^3-1),\quad(-t-1)/(t-1).
\]
For list 3288 the integer gauges at $t=2$ give both readings constantly $-60$. It passes the selected scalar test. It is the unused part of the array that defeats it.

Apply the rescaling above, clearing denominators separately on each side and removing common polynomial content. Both homogeneous addresses of each pair must stay nonzero and the common direct reading must stay nonzero. The pivot for the complementary relation comes from an actual invertible cell. At every admissible specialization the cleared gauges span exactly the same projective solution. At any excluded specialization we either lost an essential nonzero or divided by a quantity which a prior equation requires nonzero. Removing a common factor can at worst allow an additional test point.

Each span-eight side requires a fifth scalar group plus a conic on at least five of the eight remaining positions. Therefore the scalar support uses two or three slots. For each of the 84 possible choices on each side apply the [direct differences and corrected relations](campaign59_sixcells.md#returning-every-possible-real-branch-to-its-addresses). The unknown weights must have full support, annihilate the direct differences, pair nontrivially with the original reference, and contain every corrected relation in their one-dimensional span on that support. Retain any ambiguity when these conditions are inconclusive.

Execute this test over the rational function field, recording irreducible factors of every tested nonzero polynomial. Any change of verdict has a first differing branch, where one of these factors must vanish. Repeat the test at each such irreducible having any real root. Zero tests use divisibility, which is the same at all conjugate roots of that factor. Across the 22 lists, 331 factors have no real roots. The remaining 663 list-factor tests account for 838 real roots with repetitions between lists. Of these tests 62 fail essential nonzero conditions. On all other 601 and all 22 generic tests, **neither side** admits even a single candidate support. Thus none can be realized.

## What survives in the other direction?

Over the golden field [two pentagons](campaign59_pentagon.md) do realize 49. The low-shell argument explicitly retains these configurations over the reals. The present result reaches a different obstruction. Whole continuous families satisfy both scalar readings on the installed pairs, yet lack space for the next scalar with its required incident values. Conversely, the arithmetic choice of a square root changes which families ever reach this test. Any approach to the remaining rational cases must allow a complementary rank of two or three. Reapplying the rank-one condition there would beg the question.

## Replaying elimination

Use a native Singular installation reachable as `Singular` or name the executable with `COMPOSITION_SINGULAR`. The two independent runs here used the binary in the local Sage 10.9 bundle with its compatibility launcher. The first attempted Sage subcommand was unavailable. The [builder](fiftynine/projective.py) supplies the entire script over the rationals. A different Singular version could choose a different ordering of the same reduced basis, which would require mathematical comparison before interpreting a byte difference.
