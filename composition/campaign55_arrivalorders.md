# Campaign LV · Two delayed arrivals and one broken connection

[Images](campaign54_branchtransmission.md) · [Insertion](campaign54_insertions.md) · [Public orders](campaign54_branchmenus.md) · [Prediction](fiftyfive/integral_protocol.md) · [Panel](fiftyfive/arrivalorders.py) · [Evidence](../artifacts/campaign55/arrivalorders.json) · [Tests](../test_composition55_arrivalorders.py)

**On five labelled branches, storing every answer for the current slope order can take one symbol. Protecting all continuations can take all five.** A second result concerns physical readers that can revisit the sources. With four readers already at risk, one more broken tap raises the minimum final cost from 35–36 to 42–43 connections. There is an attainable two-step update at the static minima in every one of the 120 cases.

Use $\mathbb F_7[t]/t^4$ with points $a_i t + b_i t^2+c_i t^3$. The $b_i$ are public. The independent $c_i$ stay with the physical labels. A public order assigns all seven slopes bijectively to the labels. Two allowed orders are known in advance. The response is the entire joint polynomial image in that order. By the [top coefficient theorem](campaign54_branchtransmission.md#arbitrary-delay-and-its-exact-quotient) changes of $c$ invisible to this response are exactly the evaluations of cubics. Compare five, then six, then all seven physical labels.

## One pass through the sources

First install a summary. Read each incoming $c_i$ once. Allow the assignment to be disclosed after installation and either assignment to be requested at each stage. The first is identity, the second $b$ below denotes a slope permutation independently of the public lower coefficients. Normalize its first two entries to 0 and 1 by an affine map. The remaining five form the 120 cases. For general initial assignments relabel the first five physical entries and affinely normalize the two future slopes to 5 and 6.

At a prefix of size $m$, a change on the old labels must survive extension by zero at *both* missing positions. For assignment $a$ this allows precisely the subspace
$$
 K_a(m)=
 \left\{\left(P(a_i)\prod_{j=m}^6(a_i-a_j)\right)_{i<m}
       \colon \deg P\le m-4\right\}.
$$
The divisibility follows from the required roots and suffices by the image theorem. Thus the exact number of states is $7^{d_m}$ with $d_m=m-\dim(K_a(m)\cap K_b(m))$. Necessity holds even for nonlinear summaries by the identity polynomial test at completion. To update, pick any coset representative, append the literal new coefficient and reduce in the next quotient. A difference in the old intersection extends into the new one. Projection recovers every shorter response.

| $d_5$ | $d_6$ | Number of orders | Initial protected readings | Initial taps |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 3 | 1 | 4 | 12 |
| 3 | 4 | 1 | 4 | 12 |
| 4 | 4 | 20 | 5 | 10 |
| 4 | 5 | 18 | 5 | 10 |
| 5 | 5 | 80 | 6 | 10 |

With one assignment alone, current, single-arrival and two-arrival prices at five sites are respectively 1, 2 and 3 symbols for a fixed choice of the extension positions. Knowing *both* single-arrival quotient values here suffices for the joint answer, by uniqueness of the cubic on five points. This fails on three old sites and two new ones at five distinct slopes over $\mathbb F_5$. All single-arrival images are constant in $c$, while the joint quotient measures $\sum c_i$ since $(1,-4,6,-4,1)$ reduces to the ones vector. The old sum is necessary and sufficient. Two copies of that sum use the minimum six taps against one fault. Thus the prediction about separate advice holds on this inherited tree.

For protection count a severed incoming connection as invalidating its entire scalar reading. Require recovery when one invalid reading is identified. Charge installed connections, allowing fanout. With a minimal $d+1$ scalar readings every remaining $d$ must form a basis of the quotient dual. Even allowing nuisance linear observations cannot help at that count since every surviving set of $d$ has to span the desired $d$ rows. The last column of the table is sharp by the following constructions on five labels.

* For $d=3$ the ambiguity is an affine function with known nonzero coordinate weights. Every annihilator needs at least three taps by interpolation. Keep one anchor and the four triples joining the anchor to consecutive vertices of a cycle on the others. Each triple supplies its unique relation. Deleting any relation leaves a tree and leaf elimination proves independence.
* For $d=4$ the ambiguity is a vector $v$ with at most one zero. On its nonzero positions take the cycle readings $v_j c_i-v_i c_j$. If there is a zero, add its singleton to one cycle reading and keep that singleton separately. With the singleton erased the cycle dependency recovers it. With another row erased subtract the known singleton and solve on the tree. Without a zero all five rows need two taps. With a zero at most one singleton is possible and a second occurrence of that coordinate needs at least two other taps. Hence at least ten either way.
* For $d=5$ every coordinate needs two occurrences. Use the identity and the sum.

These prices apply at installation. The summary can be re-encoded after every arrival using a basis plus parity. This counts stored symbols, with no bound on update arithmetic.

## Revisit the sources

Now use readers for the current image only, with preinstalled sets of incoming taps. Upon disclosure of either order the weights may be set afresh. A tap failure invalidates its row and the decoder knows which rows are missing. Protect $e$ losses, including the case of four reader erasures and a distinct fifth row with a broken tap. Require a working panel at each prefix, allowing rewiring between stages. Minimize readers first, then taps, then replacements of old supports.

| Total losses $e$ | Five sources | Six sources | Seven sources | Final distribution |
| ---: | ---: | ---: | ---: | --- |
| 1 | 2 / 10 | 3 / 15 | 4 / 20 | all 120 |
| 4 | 5 / 25 | 6 / 30 | 7 / 35 or 36 | 1 at 35, 119 at 36 |
| 5 | 6 / 30 | 7 / 36 | 8 / 42 or 43 | 64 at 42, 56 at 43 |

Entries are readers / connections. With $d=m-4$ current linear responses we need $d+e$ readers. At this minimum every $d$ rows form a basis of the annihilator of cubics. Hence each has at least five taps. For one fault keep three common anchors and pair the remaining sites cyclically. At five sites this gives a doubled edge. At each insertion subdivide one edge, preserving the other supports. The same tree argument works. For four or five losses repeat the five-site observation. At six sites any row is proportional to
$$
 (P(a_i)/V'(a_i))_i,\qquad V(X)=\prod_i(X-a_i),\quad\deg P\le m-5.
$$
This formula holds at all three stages by interpolation and dimension. Take the six distinct single omissions and if necessary one full row using $P=1$. Distinct projective linear polynomials are required, so all prices through here are sharp.

At seven sites every omitted pair specifies a unique projective quadratic. It cannot repeat. No three omissions may involve the same vertex since evaluation there is one linear constraint. Thus the pairs form paths and cycles, with single omissions only at spare incidences. Enumerate these shapes including isolated vertices and complete their slots with all 57 projective quadratics over the field, discarding repeats and collinear triples. The two assignments may complete the same supports independently. Normalize both slope lists at the first two positions on each shape, then undo the first normalization by every affine substitution to place the labels in physical order. This ranges over all graph placements and all normalized second orders. Increasing cost until every case is reached proves the last column. A tapped connection may receive weight zero in one assignment. [Readback](fiftyfive/arrivalorders.py) checks the literal annihilators and all triples and records examples for identical orders and for the first transposition. The latter costs 36 and 42.

**Each insertion needs exactly $e$ old slots rewritten and one new reader.** Old supports omit the newly arrived label, so in the enlarged response space they span at most the previous dimension. At six positions retain one of the old rows. At seven the enumeration repeated with two width-five rows omitting the new arrival attains every static price. They omit different additional labels and are therefore present in the six-site panel. Preserve those two. This includes the case where the first retained row must eventually be rewritten. With an irreversible installation one needs at least $e+1$ new readers involving each new position for protection. Keeping four common anchors and repeating one width-five reading per remaining label $e+1$ times attains $3(e+1)$ readers and $15(e+1)$ taps over the whole sequence.

## Return a lost label to calibration

On the five-slope example changing the location of one unit of the last coefficient leaves *all* joint observations unchanged. This is a distinction a downstream decision can demand. Transfer the five possible marked locations to the five models of the [six-axis star](campaign54_forestrepair.md#why-the-answer-is-five-or-three). The old transcript allows all of them. A further pair query has two values and separates leaves $i,j$ exactly when the pair joins one of them to a vertex outside $i,j,k$, with $k$ the centre. Under one erased additional pair query there must be two such tests for every comparison. Conversely this suffices for every ambiguity in the full LIV model by its outside-vertex theorem.

| Possible centres for comparisons | Minimum fixed queries | Optimal labelled multisets |
| ---: | ---: | ---: |
| 1 | 4 | 20 |
| 2 | 4 | 3 |
| 6 | 8 | 915 |

Enumerate pair multisets on six sites and require every such obligation covered twice. Fewer than four questions already fail by the binary alphabet on one star after an erasure. The two-centre promise restricts which triples $i,j,k$ must be covered. The panel gives actual query lists. In reverse, testing the branch *quotient* instead of the named leaves collapses the entire distinction again. Pair calibration assumes access to the actual model. No function of a polynomial image can implement it on those five representatives.

Reproduce with `python -B -m composition.campaign55 arrivalorders` and `python -B -m unittest test_composition55_arrivalorders`. The prices assume exact field operations, flagged failed rows, public slope tables and separate installation and storage clocks. They do not model residual output from a damaged adder or lost source labels.
