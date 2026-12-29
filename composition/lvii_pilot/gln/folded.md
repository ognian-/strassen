# Two and three groups recover the entire interaction table

[Review](../../campaign57_gln.md) · [Equivariant example](release.md) · [Sharp polygon test](polygon.md) · [Code](folded.py) · [Measurements](../../../artifacts/campaign57_pilot/gln_folded.json) · [Tests](../../../test_composition57_gln_folded.py)

In Liu's cofiber, after the determinant-line sign is included, a fixed-vertex trace is an alternating sum over cycles. This suggests an inverse problem. If one can release labels in groups and record only the highest contrast on the smaller cube, **which groupings recover all interactions?** The experiment below allows deliberate groupings. Only when an action, equivariant maps and the specified traces on fixed vertices exist does this calculate an equivariant trace. In particular, the natural rotations of the [physical boards](polygon.md) are all blind to the directions recovered here.

## The experiment and its price

Order $n$ labeled sites $X$ on a circle. Let $f:2^X\to\mathbb Z$ have multilinear degree at most $d$, with $2\le d\le n$. For a partition $\pi$ into $k\ge2$ nonempty blocks read **one** integer
\[
 M_\pi=\sum_{W\subseteq\pi}(-1)^{k-|W|}f(\bigcup W).
\]
Its boundary cost is the number of cyclic edges whose endpoints have different block labels. In a two-site circle count both transitions. The $n+1$ additional readings or *pins* are $f(\varnothing), f(X)$ and $f(\{i\})$ for all $i$ except a distinguished $o$. These fix the affine ambiguity. Prices count scalar outputs, arity in groups, and maximum boundary cost. Each contrast involves all $n$ sites. Evaluating it directly may take $2^k$ table evaluations. The results concern the cost of the specified linear measurements.

**Result.** There is one square panel of $\sum_{j=0}^d\binom nj$ integers, including the pins, using only two and three groups. It attains the smallest possible number of readings and the smallest possible maximum boundary cost, even allowing more groups. The latter is
\[
 R(n,d)=2\min\{\lfloor n/2\rfloor,\lceil d/2\rceil\},
 \qquad R(3,3)=3\text{ instead}.
\]
The Smith factors of this panel **and of all legal measurements together** are
\[
 1^{[n+1+\sum_{j=1}^{d-1}\binom{n-1}{j}]},
 \qquad 2^{[\sum_{j=2}^{d}\binom{n-1}{j}]} .
\]
Brackets denote multiplicity. Omit the $n+1$ unit factors and keep an affine kernel if the pins are absent. When $d\ge3$, two groups alone fail, even over $\mathbb Q$. Over odd residue rings no precision is lost. At two, **one** extra digit suffices for every degree and is necessary whenever a 2 occurs in this list, including if all other contrasts are offered for free.

Here and below the degree bound concerns the *unknown table*, not the number of arguments of a group read. At $n=6,d=5$ the panel has 7 pins, 30 cuts and 26 triples, with 37 unit factors and 26 twos. The degree-five sign table [whose deterministic depth is six](release.md) is among the replay cases.

## Construction and proof

Write $f(A)=\sum_{S\subseteq A} a_S$. Inclusion–exclusion gives
\[
 M_\pi=\sum_{S\text{ meeting every block}}a_S.
\]
Every such contrast kills affine functions, which have a unimodular evaluation on the pins. Thus the interactions and pins separate by an integral basis change. Counting the coefficients proves the scalar lower bound over $\mathbb Q$ and hence over the integers. This continues to hold if a new linear measurement is picked from past values. Along the branch at zero, any shorter list has a nonzero integer kernel vector indistinguishable from zero.

Put $U=X-\{o\}$ and take $A\subseteq U$. Define
\[
 g(A)=f(A)+f(A^c),\qquad h(A)=f(A)-f(A^c).
\]
In each variable of $U$, complement replaces $x$ by $1-x$. The coefficient of highest degree $d$ changes by $(-1)^d$ since a monomial involving $o$ leaves degree at most $d-1$. Hence $\deg g\le e$, $\deg h\le b$, where $e,b$ are the largest even and odd integers at most $d$. For a nonempty $A$ and for a nontrivial split $A=I\sqcup J$ respectively,
\[
 M_{A|A^c}=g(\varnothing)-g(A),\qquad
 M_{I|J|A^c}=h(I)+h(J)-h(A)-h(\varnothing).
\]
This is the reason no sequence of divisions is needed.

**Interpolation lemma.** On $L$ bits ordered from left to right with a fixed initial zero, the words having at most $s$ changes determine a degree-$s$ table by integral operations. The number of words is $\sum_{j=0}^s\binom Lj$ since a word is determined by the positions where it changes. To reconstruct, let the last bit repeat its predecessor. Substitution preserves the degree bound. On every prefix having at most $s-1$ changes both last bits are available. Their difference in order $1$ minus $0$ has degree at most $s-1$. Recurse on these two smaller tables, adding the difference times the last bit minus its predecessor to the repeating value. At length zero or degree zero just take the constant. The same proof works over every coefficient ring.

Walk from $o$ through the sites of $U$ in order, and count changes *before* the edge back to $o$.

* For $g$, read the cut of every nonempty $A$ with at most $e$ changes. The pins give $g(\varnothing),h(\varnothing)$ and, together with the cuts, $h(i)=2f(i)-g(i)$.
* For $h$ with $b=1$ the constant and singletons suffice. For $b\ge3$, process all $A$ of size at least two with at most $b$ changes in increasing size. Take $I$ to be the first run of ones and $J$ the remainder. For a single run take just its first site as $I$. Each part belongs to the smaller sets already known. The triple formula gives $h(A)$.
* Interpolate $g$ and $h$. Then $2f(A)=g(A)+h(A)$ and $2f(A^c)=g(A)-h(A)$.

The interpolation counts give exactly $\sum_{j=0}^d\binom nj$ readings by Pascal's identity, including in the affine $h$ case. A cut has at most $e$ cyclic changes. Splitting off an entire run adds none. Dividing a single run into two uses three. Thus the stated boundary cap suffices, including when $d=n$ and there are only $n-1$ sites in $U$. The integral inverse for twice the table bounds every Smith factor by two.

**Sharp rank at two.** Work in the Boolean function algebra over $\mathbb F_2$. Put $u=x_o$, $y_i=x_i+u$. The invertible linear change preserves degree bounds in both directions after reducing squares. Write $f=A(y)+u B(y)$ with $\deg B\le d-1$. Complement toggles $u$ only, so complementary pairs sum to $B(y)$. For every $k\ge2$, a full contrast is a sum of $2^{k-1}$ such pair readings and kills the constant of $B$. The selected cuts recover $B-B(0)$ since $e\ge d-1$. Every such $B$ occurs, by choosing $uB(y)$. Thus the contrast rank is exactly $\sum_{j=1}^{d-1}\binom{n-1}{j}$. Adding the pins gives the stated factors. The few selected rows generate the same integral row lattice as the full family by inclusion and equality of indices. In particular at $d=n$ **every higher partition contrast is an integer combination of cuts and triples**, without the pins. Applying this last fact on the set of blocks of one partition even allows using just coarsenings of that partition.

**Sharp boundary.** If the claimed bound is an even $r\ge4$, use $r$ consecutive sites and the function $\prod_{i=1}^{r-1}(x_i-x_{i+1})$. After reducing powers it has degree at most $r-1\le d$. It vanishes on the pins. Nonzero values require an alternating segment with $r-1$ changes. Closing the circle requires at least one more. A union of blocks can only remove changes from the partition. All cheaper probes therefore vanish. At $r=2$, $x_o x_i-x_o$ suffices for the pins. For the exception and the two-group obstruction take two sites $i,j$ distinct from $o$ and use
\[
 x_i x_j(1-x_o)-(1-x_i)(1-x_j)x_o .
\]
This degree-three table is odd under complement, kills the pins, and gives zero on every two-group read. Three blocks need at least three changes. It also exhibits the lost bit, since every full contrast is even and some table entries are units. For $d=2,n\ge3$ use $x_ix_j+x_ix_o+x_jx_o-3x_o$ with the same pins. Each cut of the three sites crosses zero or two of the three quadratic edges. Scaling by $2^{a-1}$ makes precision $a$ insufficient to recover modulo $2^a$.

## The single homogeneous layer

There is a separate exact answer if only $d$-block readings of a degree-$d$ table are allowed. They see only the degree-$d$ coefficients, by the hit formula. With columns indexed by $d$-sets and rows by partitions of $X$ into $d$ nonempty parts, the transversal incidence matrix has Smith factors
\[
 1^{[\binom{n-1}{d-1}]},\qquad 2^{[\binom{n-1}{d}]} .
\]
For a $(d-1)$-set $A\subset U$, isolate its sites as singleton blocks with one remainder. This gives $b_A=\sum_{j\notin A}a_{A+j}$, a unit pivot on $A+o$. For $T\subset U$ of size $d$ choose two sites $i,j$ of $T$, isolate the other $d-2$, and use $\{i,j\}$ and $X-T$ as the last two blocks. The reading is
\[
 b_{T-i}+b_{T-j}-2a_T .
\]
These rows already attain the stated factors. For any partition put the block containing $o$ last and sum $b_A$ over choices of one element from each earlier block. Every transversal occurs once. Every extraneous set with a double selection in an earlier block occurs twice. Thus no other row improves the binary rank. The binary kernel is the simplicial cycle space, using the boundary on $d$-sets. In fact the missing star rows containing $o$ are sums of the rows avoiding it by the boundary-square relation.

## Union atoms and the price of forgetting

For a finite family $S_i$, let $w_T$ count elements occurring at exactly the nonempty set $T$ of labels. Then $f(A)=|\bigcup_{i\in A}S_i|$ has $f(\varnothing)=0$ and
\[
 f(X)-f(A^c)=\sum_{T\subseteq A}w_T,\qquad
 M_\pi=(-1)^{k+1}\sum_{T\text{ meeting every block}}w_T .
\]
The first formula has an integer Möbius inverse. If all supports have size at most $d$, this is exactly the degree bound, by the triangular coefficient formula $a_S=(-1)^{|S|+1}\sum_{T\supseteq S}w_T$ for $S\ne\varnothing$. One may use the $n$ singleton sizes in place of the pins. The missing $f(X)$ follows from the singleton cut at $o$ when available. For the bounded-degree panel, that cut uses $A=U$ with one internal change. The change of measurements is unimodular after removing the known empty value. There is one fewer unit factor.

The linear rank bound also applies to fixed scalar panels on unbounded nonnegative populations. Translate a nonzero signed integer null vector into two nonnegative populations. For a concrete binary collision on three sites compare two private elements per site with one element on each pair of sites. Singleton sizes agree, all cuts read zero versus minus two, and the triple vanishes in both. The populations differ modulo two. Retaining ordinary partial unions would change the allowed readings and the price.

The [tests](../../../test_composition57_gln_folded.py) independently compute integer determinants, ranks modulo two against all partitions, monomial reconstructions and the boundary lower witnesses through six sites. The [replay](folded.py) also checks the 1,155 nonempty-board partitions through seven sites and the archived release tables. No inference about the existence of a Frobenius action follows from a choice of grouping.
