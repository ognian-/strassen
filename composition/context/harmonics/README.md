# Geometry of Context · What does a multiplication gadget keep?

30 December 2026 · Independent research pilot · [Interactive experiment](index.html) · [Verification](checks.txt) · [Study protocol](../atlas/study-sheet.md)

**A multiplication algorithm exposes more structure than its answer.** The extra structure becomes measurable when someone can insert a motion, reverse a signal, change a metric, or ask which products are still available at a later assembly step. A particularly effective test is to apply representation theory twice. First represent the external operation by matrices. Then study how the *individual products of the algorithm* transform under a symmetry that fixes the matrix answer.

Start with [the two loop experiments](loops.md) for the geometric surprise, [the seven-product test](square.md) for the smallest example, or [the recursive bound](recursive.md) for the proposed next search.

## 1. Locate the subject

| Aspect | What is present | What we can move and what must be given |
|---|---|---|
| Incidence and topology | Products couple input coordinates to labelled outputs. Deleting a site may kill a shared product. In the plane every rectangle here is contractible. | Keep an address, delete a site, inspect a loop, or move a cut past a merge. A contractible loop can have nontrivial transport. |
| Metric and angular | The ordinary contraction needs a pairing. It does not specify which basis is orthonormal. | Prescribe a positive form, forget its scale, insert a rotation, or admit reflections. Distinguish a passive change of frame from a physical change of metric. |
| Discrete and smooth | The eight square symmetries supply a finite experiment. A specific two-dimensional representation extends its rotations to the circle. | Compare four samples with one derivative. Keep alternative extensions, since frequency five agrees with frequency one on the quarter-turns. |
| Differential | A connection determines a transport rule. Torsion and curvature can be measured in the coordinate frame. | Hold both fixed, vary the connection itself, then probe third-order mixed derivatives or four signed rectangles. |
| Algebra and arithmetic | The square-group transform uses $1/8$. The phase completion can use rational coefficients. The historical merges use binary masks. | Use genuine real products with free linear maps for the main study. Return separately to the binary examples. The group splitting and signs do not transfer verbatim. |
| Memory and chronology | The sum $AB$, the individual scalar products and the recipe for recreating a product are different resources. | Fix the slots before the future reading. For a priced extension keep them and allow new products of the original inputs. If those inputs have gone, only the retained span can be read linearly. |
| Implementation | The bilinear model counts multiplications of variable quantities. | Addition count, memory, constants, conditioning, data motion and legal local moves require separate witnesses. |

A small blind pair already lives in the square group. Two identities and two identical reflections give the same product. A quarter-turn between the inputs comes out with opposite orientations. The group supplies the law that converts a geometric change into a new matrix request.

## 2. First crossing, from harmonics to the individual products

The [eight-element Fourier experiment](square.md) turns convolution, insertion and correlation into one two-dimensional block and four scalar characters. On the block, changing just the internal basis to $A'=-AJ,\ B'=JB$ preserves $AB$. The trace product of Strassen then carries the missing difference $B_{12}-B_{21}$. The standard seven take **four** new products to recover $AB^T$ as well. The rotated seven take **three**, attaining the global ten-product minimum. After completion for arbitrary angles the same two installations become interchangeable for this metric test.

| Fixed beginning | Ordinary | Ordinary and transpose | All rotations | All rotations and transpose |
|---|---:|---:|---:|---:|
| Eight direct products | 8 | 12 | 12 | 16 |
| Seven repository products | 7 | 11 | 11 | 14 |
| Seven with the internal quarter-turn | 7 | 10 | 11 | 14 |

Each column starts anew with the named products. The final naïve entry follows since its opposite space consists of real matrices, whose intersection with the Euclidean correction space is zero. The four character products of the group problem are additional.

Write $x_i=A_{i1}+iA_{i2}$, $y_j=B_{1j}-iB_{2j}$. Under a common change of the intermediate orthonormal frame, **each** real scalar product has a part that stays fixed and a part that turns at twice the angle. The latter must cancel from the ordinary answer. Its real span $L$ controls how much work is necessary to support the larger family. For the real span $M$ of any retained installation for $\langle a,2,c\rangle$, the [exact completion rule](rotations.md) is
\[
           \#\text{new slots for all turns}=2ac+\dim L-\dim M .
\]
An explicit phase change attains the dimension bound. For the project seven, repeat slots 1, 2, 3 and 6 with changed coefficients. The [certificate](certificates.json) stores the products and readouts. This is a rule for composing a new operation with an existing algorithm.

Representation-theoretic constructions of ordinary multiplication already have precedents. Grochow and Moore look for [decompositions by group orbits](https://arxiv.org/abs/1612.01527) and derive [Strassen's algorithm using designs](https://arxiv.org/abs/1708.09398). Here the starting point is an existing decomposition, possibly without the symmetry. The test asks which components cancel, which can later be read, and which prevent further simplification.

## 3. Study the contexts themselves

[Positive metrics modulo scale](metrics.md) occupy a half-plane of complex projective directions. Every optimal eleven-product rotation scheme has exactly four exceptional projective directions. Their positions determine which individual adjoints take three new products in place of four. Four prescribed positive metrics can all receive the saving precisely when the four distinct points avoid a common generalized circle. By contrast **every seven-product ordinary start** extendible within that eleven-dimensional space forces at least three of the four directions to be real. Thus optimizing two different positive metric rays already excludes that start. The [converse criterion](prefix.md) also tests the left directions.

This gives a concrete interpretation of distance between contexts. The relevant comparison can be incidence with a circle, rather than closeness of two angle readings. For an open set of possible metrics, however small, a uniform promise of at most three more products requires thirteen installed products. A twelfth helps an entire circle without improving the worst case on any open patch.

The [Cartan experiment](loops.md) takes a different route to the same requests. Two sources of identical curvature are a derivative and a matrix commutator. We vary continuously between them with torsion zero and curvature $2J\,dx\wedge dy$ unchanged. Four signed rectangles of side $\log 2$ separate the resulting directions. **At one endpoint the price is eleven, everywhere else sixteen.** The first separating Taylor coefficients are cubic. A small calibration error can conceal them. The algebra of the sign averages and the smooth order of the response are complementary evidence.

## 4. Return to the project's rectangles and larger squares

| Test | Result | What it establishes |
|---|---|---|
| [Two outer rows](rotations.md) | $\langle2,2,c\rangle$ costs $\lceil11c/2\rceil$ with all turns | Sharp, and the proof gives the ordinary lower bound $\lceil7c/2\rceil$ in reverse |
| [Three sites](larger.md) | $\langle3,2,3\rangle$ costs 24 with all turns | A real span obstruction excludes 23. The ordinary bound of 15 follows too. |
| [XLIX labelled family](local.md) | $3n+5\binom n2$ with all turns | Sharp when deletion only discards named slots, and sharp retaining the original family |
| [Six sites](larger.md) | 91 achievable instead of 93 | Redesign can beat the local rule. The unrestricted optimum remains undetermined. |
| [Recursive four-by-four](recursive.md) | 49 retained, 22–28 additional | Exactly 28 if all new left factors separate by level or all right factors do. A saving needs cancellation outside the local eleven-dimensional space. |
| [Binary XLIX witnesses](binary.md) | 59 successes in 84 choices of output leg | Recovering separately needed scalar products differs from executing a legal merge. A terminal length-three state can still be stuck. |

In particular the direction that cancels at one interface can be **precisely what a larger computation must leave available**. The first recommended test is whether allowing a controlled excursion outside the locally completed space can produce the four-by-four inserted operation in at most 27 additional products. Compare that with a proof forbidding it. Both would inform the next compiler.

## 5. Prospective experiments and their failure tests

These are future tests, separate from the deductions and retrospective checks above.

1. **Allow one extra direction outside the local span.** For each candidate in the four-by-four search retain its projection modulo the local eleven-dimensional space. The final decoder must cancel that projection. Reject a list whose left or right outer-versus-inner ranks sum to less than 28. Compare one extra direction, then two, against unrestricted mixing. A proposed 27-slot witness must recover every coefficient for all input pairs. Report linear recoverability and the legal rewrite path separately.
2. **Ask when a symmetric computation has a symmetric construction.** In [the existing binary calculation](../../../theory-2.md#96-fixed-sections-and-the-six-dimensional-cohomology-obstruction) the invariant relation space has dimension 76 and invariant move images dimension 70. For a mark with stabilizer $H$, measure which of the six missing directions enter the image of the $H$-fixed moves. Charge the orbit size for the mark. Test whether two marks with the same individual price behave differently after composition. This comparison uses actual binary moves, with no division by group order.
3. **Vary the geometric context first.** Give the loop observer only signed areas, then all four sign averages, then a noise budget. Test which of the geometric differences survive an unknown frame. Compare the order sensitivity with [the two central excursions](../../../composition/campaign57_sharedmotion.md). Equality of their sign patterns would need an intertwining map and a legality test before identifying the two mechanisms.
4. **Transfer back to harmonic observations.** On a second group with several frequency blocks, keep the same physical angle across blocks. Test which independent characters are actually required. The four-scalar quotient argument above does not justify adding arbitrary block ranks. Comparing common and independent angles is a direct control for where the external law saves information.

## Reproduction and limits

[Exact replays](checks.txt) · [Product checker](verify.py) · [Loop, metric and six-site checks](examples.py) · [Binary replay](binary.py) · [Browser checks](browser-checks.txt)

From this directory use Python 3.10+ with assertions enabled. These commands default to the enclosing checkout. Supply an alternate checkout as the first argument to each script if needed. No external Python packages or campaign runner are required.

- `python3 -B verify.py`
- `python3 -B examples.py`
- `python3 -B binary.py`

The reference checkout at the time of this pilot was `7b84677`. The first script reads the seven products directly and imports the labelled formula. The JSON uses row order for the left operand, column order for the right and row order for output coordinates. Fractions in strings are exact. The six-site certificate uses the angles $k\pi/6$ and $l\pi/10$ in the two-pencil proof. The sample names `k/l` denote the two line indices. A primitive sixtieth root is specialized to 2 modulo 61. The nonzero minors there imply nonzero algebraic minors, since the denominators are invertible at this specialization. Conjugate rows are formed before specializing. The analytic upper bound supplies the other inequality for the 19-dimensional span. This verifies an explicit construction over real algebraic coefficients, without asserting a 91-product algorithm over the rationals.

This is an exploratory proof note, with no priority claim or formal proof-assistant verification. The results price scalar bilinear products. They do not measure execution time or assert an improved ordinary four-by-four multiplication algorithm. The experiments were developed during the pause and adopted at campaign close.
