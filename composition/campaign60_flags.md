# LX · A relative orientation for repeated letters

[Forecast](sixty/flags.md) · [Code](sixty/flags.py) · [Evidence](../artifacts/campaign60/flags.json) · [Positive contexts](campaign60_positive.md) · [Sources](context/irreducibility_handoff.md#1-what-the-context-must-retain)

Which orientation can an observer keep when repeated labels erase the ordinary signed cycle? For supplied multiplicities $m_i$, the answer costs exactly
$$
 d=\sum_i\left\lfloor m_i/2\right\rfloor
$$
occurrence marks. The first nonzero divided jet of the signed flag pushforward appears at **the same index** over the integers. Reducing the coefficients can separate these prices. There is also a companion jet after the identification whose order complements the first to $\lfloor\sum m_i/2\rfloor$.

Use [159](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-159.md) for the addressed proper interval and marked cyclic extensions, [160](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-160.md) for divided powers, and [162](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-162.md) for the oriented squarefree flags. The statements below concern a given labelled order and its refinements.

## The marked boundary

Let $P$ be a finite partial order on $N\ge2$ operations. An intermediate configuration is a proper nonempty order ideal. A chain of such ideals partitions the operations into successive increments, including the first and last. The complex of these chains has dimension $N-2$. Mark a cover relation $i\lessdot j$ and take as boundary every chain putting the two operations in a single increment. This is a subcomplex because removing an ideal only merges increments. Allow a union of such markings. Use augmented chains, including the degree $-1$ merger in the two-letter case, and the zero subcomplex when nothing is marked.

**Criterion.** The top relative group is $\mathbb Z$ exactly when every cover is marked. Otherwise it is zero. In the affirmative case a primitive generator is the signed sum of the maximal flags in linear extension order.

Indeed, a codimension-one panel is a single merger of consecutive operations. Incomparable operations have two refinements with opposite determinant signs, and comparable ones have one. The latter must form a cover, and each cover actually occurs. Place all predecessors of $j$ other than $i$ first, then $i,j$, then complete any extension. Adjacent swaps of incomparable operations connect all linear extensions, by moving each required next letter leftwards. The two-sided panels force every possible cycle to be a multiple of the signed sum. Even one remaining one-sided panel forces that multiple to vanish. There are no higher chains.

Geometrically take vectors in the real sum-zero hyperplane modulo positive scaling, using the unit sphere as a section. Sort the entries, imposing the order inequalities. Equal entries form blocks, with a threshold after each distinct value except the last. The positive gaps, normalized to sum one, give the barycentric coordinates on exactly the flag just described. Without inequalities this is the whole sphere. With a comparability it is a ball, whose boundary consists of the active cover equalities. To see the ball, split off the subspace on which all differences on comparable pairs vanish. In its orthogonal complement the cone is pointed and has a strictly positive functional given by the sum of cover gaps. Its section at value one is a convex polytope, hence a ball. Joining its radial section with the sphere of the free subspace gives a ball again.

With one mark buying every cover incident at that operation, the cost is the minimum vertex cover of the undirected Hasse graph. If only one merger has to be judged, disclosed before purchase, one incident mark suffices for a one-sided merger. The full relative complex must protect every such merger at once. With repeated purchases and $e$ lost marks the exact constraints are $x_i+x_j\ge e+1$ on every cover. In particular for disjoint chains alternately put $e+1$ at every second vertex. A disjoint matching of consecutive pairs proves optimality.

## Which historical loss was repaired?

For a supplied list of colours, put the $m_i$ occurrences of each colour in a chain, with distinct colours independent. Ideals are the exponent box. With all $m_i=1$ the ordinary signed cycle is the one of Theory 162. Otherwise the proper interval is nonempty and contractible. This differs even from an **empty** one-letter proper interval, detected by reduced degree $-1$. The first two copies of a repeated supplied prime label $p$ have a nonsplit marked extension
$$
 C_p\longrightarrow C_{p^2}\longrightarrow C_p
$$
with inclusion by multiplication by $p$. Every element killed by $p$ maps to zero. There is no such two-step flag for one occurrence. Unlike the unmarked contractible case, retaining these local occurrences as an allowed boundary recovers a primitive orientation in degree $N-2$. On interchanging two whole colour blocks this orientation changes by $(-1)^{m_i m_j}$, by counting the crossed occurrences. Thus order and permission to collapse a face are two independent pieces of context.

The occurrence mark price on this graph is $d$. It refers to identifying an occurrence **in its ordered colour chain**. Granting one free rule to mark all repeated letters would change that price.


## Before and after identifying occurrences

Give each labelled permutation weight $q^{\mathrm{inv}}$, with reference order by colour and then occurrence. Retain the word of colours $w$ only. The polynomial on a fixed fibre is exactly
$$
 q^{\mathrm{inv}(w)}\prod_i [m_i]_q!,
 \qquad [m]_q!=\prod_{j=1}^m(1+q+\cdots+q^{j-1}).
$$
Indeed, the cross-colour inversions are fixed. Inserting a largest remaining letter contributes the next geometric sum to its internal inversion polynomial. Evaluating at one counts the lifts that a divided-power incidence convention must handle. Evaluating at $-1$ makes every repeated fibre vanish.

Put $q=-1+v$. Each odd factor has constant one. The factor at $j=2h$ has first term $hv$. Hence the first nonzero coefficient on this fibre is
$$
 [v^d]=(-1)^{\mathrm{inv}(w)}\prod_i\lfloor m_i/2\rfloor!.
$$
Dividing the common integer restores the primitive relative orientation. The actual derivative would also include $d!$. After identification alone, sum $q^{\mathrm{inv}(w)}$ once per distinct word. Multiplication by the internal polynomial gives $[N]_q!$, so the order of this second test is exactly $\lfloor N/2\rfloor-d$. Its leading coefficient is $\lfloor N/2\rfloor!/\prod_i\lfloor m_i/2\rfloor!$.

At an odd prime $\ell$, an even factor $j$ contributes order $\ell^{v_\ell(j)}$ by the power law for $1-q^j$. Odd factors are units. At two, $q=-1$ is one, and every $j$ contributes $2^{v_2(j)}-1$ after removing $1-q$. The same product identity still gives complementary orders. For a single chain of four equal letters two marks suffice. The integral divided coefficient at order two is 2. Over $\mathbb F_2$ one needs order **four** for this same inversion probe. This is a failure of a particular recovery operation. The marked relative cycle remains primitive.

## Two returns

* **Proof dependencies.** Keep exactly the direct-use comparison in [LIX](campaign59_supports.md). Use $0,1,2$ for the assembled statement, `tpt` and `tpu`, with arrows $01,12,02$. Attach the two removed direct uses as incoming arrows $30,40$, or replace them by the single new $30$. This is an induced experiment on the listed arrows only. The shortcut $02$ supplies no additional one-sided merger. The two histories have respectively two and one linear extensions. Both have minimum mark cost two, but their optimal pairs are respectively $\{01,02\}$ and $\{01,02,13\}$. If the shared changed statement 0 cannot be marked, costs separate at three and two. The [paid name calculation](campaign60_clients.md) uses actual file membership as a separate observation.
* **A repeated Jones control.** The occurrences in $ts,thw$ are $t,t,s,h,w$. Retain them as a labelled instrument with no precedence except the order of the two $t$ occurrences. The first occurrence jet is in degree one, with unit leading magnitude. The scalar interleaving polynomial still vanishes at $-1$, with leading coefficient two in degree one. Send the five occurrences to the [actual octonion left operators](campaign60_pencil.md) $E_1,E_1,E_2,E_3,E_4$ respectively. For every one of the 60 distinct words, multiplying the ordered operator by the determinant sign gives the same matrix $-E_2E_3E_4$. Unlike letters anticommute. The equal pair squares to $-I$. With exterior multiplication every word would vanish. After summing, the common matrix acquires factor 60 and disappears at two, three and five. Retaining one ordered term prevents all three losses. This test specifies a map on the control occurrences. It does not impose a new operator multiplication on the [polynomial chart](campaign60_rings.md).

The [checker](sixty/flags.py) compares every labelled permutation, panel cancellation and sign jet for the 28 integer partitions of two through six, in characteristic zero and at two, three and five. Run `python -B -m composition.sixty.flags --out /tmp/flags.json` for both this study and [the polynomial price](campaign60_positive.md).

The matching of the two costs used disjoint chains. With branching, ask which partial orders admit a weighted pushforward whose first jet still has order the vertex-cover number. Require the signed coefficient on every maximal flag and distinguish loss of a source label from loss of one resulting panel.
