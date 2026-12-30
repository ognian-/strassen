# The Geometry of Context

*How representations share information and realize operations*

A proposed central research line for the gadget, object-per-dimension and RDIC work. The initial proposal was developed during the campaign pause. The calculations below are deductions for explicit interfaces. No priority claim is intended.

## The question to reverse

We have often fixed a context and asked what a representation can recover. Now let the context be an unknown in the problem.

> Which rules, shared across representations, explain the operations we observe and correctly predict what will become possible, impossible or expensive when the context changes?

For a record $r$, the answer may depend on several quite different things.

* A **law** can be shared across many trials. Examples include the multiplication table, boundary attachments, an equation of motion and the readout allowed by a measuring device.
* A **state** can vary from trial to trial. Which origin, frame, calibration, path or branch is in force? Is it known before an irreversible step?
* A **task** says which future operations and distinctions must survive. Changing a task can change irreducibility, sufficient information and optimal implementation.
* A **cost** says who supplied the law and state, what can be reused, and what it costs to identify, install, compute, communicate or verify them. Keep these costs separate until there is an explicit conversion rule.

Physics can supply an operation at a small marginal cost to an observer. The physical arrangement, its calibration and the work of inferring the law may have quite different costs. A fixed decoder can expose information implicit in the record. Distinguishing two identical records with different correct answers requires some additional correlated input. A useful decomposition must say where that input came from.

The [object-per-dimension inventory](../../poly_complex_atg.md#object-per-dimension) separates the carrier, support, port counts and degrees. The [RDIC example](../../poly_complex_atg.md#7-rdic-metrics-and-spectra) has identical unlabelled snapshots but different maps between times. The [finite ATG comparison](../../poly_complex_atg.md#when-is-a-missing-label-already-supplied) prices a specified missing reading in a specified family of extensions. These give three different handles on the inverse question.

## A candidate common object

Take a common space $X$ of possible construction histories. Include actual shared choices of inputs and intermediate witnesses. For each admitted context $c$ and continuation $w$, let $F_{c,w}$ record the required response, including legality. Identify $x,x'$ exactly when all these responses agree. The quotient is the coarsest sufficient common record for these deterministic responses. Every sufficient encoder determines its class. This says nothing by itself about the cost of computing the class.

This has content only if the interfaces from the original representations to the common record are specified and tested. Require the maps to respect composition, including the use of one common witness where a port is shared. For a state updated after each move, test that the induced transition is well-defined. For a decision with several acceptable answers, require that a whole class share an acceptable answer. Pairwise agreement alone need not suffice.

For linear responses on $V$ the object is especially explicit,
\[
  V/K,\qquad K=\bigcap_{c,w}\ker F_{c,w}.
\]
A context contributes the relations it allows us to discard. Admitting another context can shrink the intersection and increase the necessary common record. When only scalar observations are given, two different underlying laws can induce the same quotient. Report the ambiguity and seek an intervention separating them.

### A compilation rule

Let $V=A\otimes B$ over a field. Each requested output is a linear map on $V$. Put $W\subset V^*$ equal to the sum of their row spaces. Choose scalar products before the context is disclosed and allow a context-dependent linear readout afterwards. No further access to the inputs is allowed. Then
\[
 \text{least products}=\min\{s: W\subseteq
 \operatorname{span}(\alpha_i\otimes\beta_i:1\le i\le s)\}.
\]
Indeed every output row must be a linear combination of retained product rows. Conversely such linear combinations implement all readouts. Restrict the rows to a given library to test that library. Over the integers use integral span. If legal inputs occupy only a proper subset, take rows as functions on that subset. If the record is required to support richer future operations, include those obligations before taking the span.

Thus a useful common object and the cheapest way of realizing it are separate mathematical questions. Even a two-dimensional answer space can need three products.

## A rotation experiment

Let $J$ and $K$ be fixed real linear operators on the output and input spaces with $J^2=K^2=-I$. They specify how each space represents a quarter turn. Let $T$ be a fixed nonzero real linear map between the spaces. Ask for the full operator
\[
       (aI+bJ)\,T\,(cI+dK).
\]
Charge only products of a linear form in $(a,b)$ with a linear form in $(c,d)$. Fixed real linear operations are free. The same count holds on pairs of unit circles, since each circle spans its plane and the two inputs vary independently. This is a bilinear model. For example, an angle adder with a trigonometric oracle has a different interface.

**Claim.** Three products are necessary and sufficient exactly when $JT=TK$ or $JT=-TK$. In every other case the minimum is four.

**Proof.** The coefficients of $ac,ad,bc,bd$ are $T,TK,JT,JTK$. Left multiplication by $J$ makes the space of maps a complex vector space. The four coefficient maps span the real space underlying the complex span of $T,TK$. If $TK=xT+yJT$, multiplying again on the right by $K$ forces
\[
  -T=(x^2-y^2)T+2xyJT .
\]
The two maps $T,JT$ are independent, so $x=0$ and $y=\pm1$. Otherwise the real span has dimension four, which requires four products and is realized by the expansion.

For $TK=\epsilon JT$ with $\epsilon=\pm1$, the two coordinates on $T,JT$ are
\[
       ac-\epsilon bd,\qquad bc+\epsilon ad .
\]
Use $ac$, $b(\epsilon d)$ and $(a+b)(c+\epsilon d)$. Two products cannot suffice. Choose a nonzero first input killing one first-side factor. The output would then have rank at most one as a linear function of the second input. Actual multiplication has rank two because $a^2+b^2>0$. This proves the claim.

The split
\[
       T_+=(T-JTK)/2,\qquad T_-=(T+JTK)/2
\]
shows which orientations are present. A coherent change of coordinates at either end preserves the test. Replacing just the interface can change the answer.

**A disclosure deadline.** Suppose the orientation is promised to be pure but its sign becomes known only after the products must be stored. To support both signs, the stored rows must span $ac-bd,bc+ad,ac+bd,bc-ad$. These span all four elementary products. The minimum rises from three to four. One bit given *before* multiplication restores the three-product choice, assuming both implementations are installed. This trades an earlier decision against a multiplication in this model. It does not equate their costs generally.

## Return to the original seven gadgets

In [the repository order](../../hub_composition.py#L19-L27) substitute the unmodified matrices
\[
  \begin{pmatrix}a&-b\\ b&a\end{pmatrix},
  \qquad
  \begin{pmatrix}c&-d\\ d&c\end{pmatrix}.
\]
Keep the seven scalar products and allow new linear output maps. The question is whether a subset can be reused. No change of the input forms is allowed here. The products are
\[
\begin{array}{lll}
M_1=4ac,&M_2=(a+b)c,&M_3=-a(c+d),\\
M_4=a(d-c),&M_5=(a-b)c,&M_6=-(a-b)(c-d),\\
M_7=-(a+b)(c+d).
\end{array}
\]

| Required coordinates | New products freely designed over the reals | Fixed seven, real readout | Fixed seven, integral readout |
|---|---:|---:|---:|
| $p=ac-bd,\ q=bc+ad$ | 3 | 3 | 4 |
| $r=ac+bd,\ s=bc-ad$ | 3 | 4 | 4 |
| Support either after disclosure | 4 | 4 | 4 |

For the first row the **unique** working triple in the library is $M_1,M_6,M_7$.
\[
      2p=M_1+M_6+M_7,\qquad 2q=M_6-M_7.
\]
To see uniqueness, write a product row as $(A,B,C,D)$ on $(ac,ad,bc,bd)$. Quotient by the desired plane by mapping the row to $(A+D,B-C)$. Any three products spanning that plane must project onto a single line. The projected rows fall in three directions with index sets $\{1,6,7\},\{2,4\},\{3,5\}$. Only the first has size three. Its rows are independent, so the halves in the readout cannot be avoided using that triple. For the other orientation the quotient is $(A-D,B+C)$, with groups $\{1\},\{2,3\},\{4,5\},\{6,7\}$. No triple qualifies.

Four of the original products work simultaneously with integer coefficients,
\[
 q=M_2+M_4,\qquad p=M_2+M_5+M_7+q,\qquad
 r=-M_7-q,\qquad s=-M_5-M_4.
\]
Allowing $d\mapsto-d$ before evaluating the products would immediately transport the ordinary triple to the reversed case. That input change is precisely the freedom withheld in the fixed library. The integral obstruction also disappears for a newly designed triple. The visit counts of the original full matrix tensor do not determine these prices.

## A test on the old moving frames

Use the [two physical walks and their fixed transport](../../composition/campaign56_transport.md). The measured one-lap return operators on the real octonions are
\[
 T_U=I,\qquad T_V=\operatorname{diag}(1,1,-1,-1,-1,-1,1,1)
\]
in the order $1,e_1,\ldots,e_7$. Both preserve octonionic multiplication. Take $J=K=L_u$, left multiplication by an imaginary unit $u$. Alternativity gives $L_u^2=-I$. Multiplication preservation gives $TL_u=L_{Tu}T$. In particular the pure cases are exactly $Tu=\pm u$. This uses composition of real linear maps with the written parentheses.

| Walk and number of laps | Axis $e_4$ | Axis $(e_4+e_6)/\sqrt2$ |
|---|---|---|
| AAABBABB, one | Preserved, 3 | Preserved, 3 |
| AABAABBB, one | Reversed, 3 | Mixed, 4 |
| AABAABBB, two | Preserved, 3 | Preserved, 3 |

The old pair agreed on projected edge counts and cyclic velocity powers. We use precisely their old return matrices and ask a new question about composing two rotation families across them. The price counts variable scalar products with fixed output maps. It excludes learning the return operator, implementing all its entries, transporting the marks, and applying the result to an additional variable vector.

On the first axis the *abstract* price agrees for one lap. One fixed triple of input measurements cannot attain that price on both paths if the path is disclosed late. On the second axis the minimum itself changes. A second lap removes the distinction. These are three experimentally distinct roles of context.

[check.py](check.py) reads the original seven formulas, checks all 35 triples by exact rational elimination, and verifies the displayed readouts. It reconstructs the walks from the stored edge rule, checks the operator relations and computes ranks on all eight basis vectors. Rescaling the mixed axis by $\sqrt2$ for the rank check leaves the ranks unchanged. This check is separate from the proof of the rank-three lower bound.

## How to search for the rule

Conceal the frame map, supply only its action on selected inputs, and reserve longer paths for testing. If multiplication preservation is known, the one vector $Tu$ certifies the price and the sign. If the promise is withdrawn, fixing $1$ and $u$ no longer certifies commutation. For example, take $u=e_4$ and reflect just $e_1$ while fixing every other basis vector. This fixes $1,u$, but fails commutation on $e_1$ and fails anticommutation on $1$. The price is four. Thus we can point to the exact inference contributed by an external law.

### An exact price for discovering which case holds

For the mixed test axis $u=(e_4+e_6)/\sqrt2$ above, fix a single unknown $T$ for the whole experiment. Each probe may choose any real octonion $x$, adaptively, and receives the full vector $Tx$ exactly. Require only the minimum product count for the eventual operation, with no error. The algorithm need not recover the whole frame or actually execute the readout.

* **One probe** is necessary and sufficient if $T$ is an octonion automorphism. Read $Tu$ and apply the test above. The two old paths prove that no constant answer suffices.
* **Seven probes** are necessary and sufficient for an arbitrary real orthogonal map fixing $1$. Querying the seven imaginary basis vectors suffices. For necessity, follow an adaptive strategy on the identity. After at most six probes there is a unit imaginary vector $w$ orthogonal to the imaginary parts of every queried vector. Reflection in $w^\perp$ fixes $1$ and gives exactly the same transcript. This reflection cannot commute with $J$, because its one-dimensional negative eigenspace would have to be stable under a real operator squaring to $-I$. It cannot anticommute either, because $J$ would exchange eigenspaces of dimensions one and seven. The reflection therefore costs four products and the identity costs three. This proves the lower bound against all deterministic adaptive strategies.

Thus the promise about multiplication saves **six exact vector queries in the worst case** for this one decision. The saving is relative to the observation protocol. It does not measure bits or the cost of certifying the promise. In particular a signed-permutation promise or a measurement that returns only a scalar would change the experiment.

### A second representation

Test the same prediction in a second representation before granting it generality. For a graph of real planes with orthogonal edge maps, signs multiply along a path. Flipping the chosen orientation at a vertex changes the signs on incident edges. A simultaneous choice making every edge preserving exists exactly when every cycle has positive sign. For sufficiency, choose orientations along a spanning forest and test the remaining edges. Each independent missing edge sign needs its own test in the worst case if tree signs are supplied and the others are unrestricted. A negative cycle obstructs a single orientation convention even though each edge separately admits a three-product algorithm. This is a question for the project's loop and gluing work. The analogous mixed octonion case requires tracking the transported axis, since a sign need not exist.

Finally, test whether the same interface rules predict a new gadget restriction, a changed Ulam centre or an allowed reassociation. A satisfactory common model must say which distinctions survive a change of representation, which are supplied by the environment, and exactly where its prediction fails.
