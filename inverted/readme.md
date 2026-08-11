# Arithmetic Polyhedral Complexes

## An encoding of polynomial arithmetic, its topology, rewrite theory, and connections with incidence geometry, knots, ribbon categories, tensor networks, and discrete Morse theory

## Abstract

This document develops a formal version of a proposed encoding in which:

* vertices carry scalar or variable labels;
* each boundary (2)-cell evaluates to the product of the labels on its vertices;
* a (3)-dimensional carrier evaluates to the sum of its boundary-face products;
* arbitrarily many vertices may carry the constants (0), (1), and (-1).

The encoding naturally represents elements of the polynomial ring

[
R=\mathbb Z[X],
]

where (X={a,b,c,\ldots}) is the set of variable labels. Its essential invariant is not the ordinary topology of the carrier but a signed multiset of monomials contributed by its boundary faces. Ordinary homology and homotopy are therefore too coarse to classify algebraic equality. Algebraic equivalence can, however, be expressed as equality of a decorated top cohomology class, or as homotopy of maps into an Eilenberg–Mac Lane space.

Addition is realized by disjoint union or gluing through zero-valued ports. Multiplication is convolution of signed face-monomial data. The quotient of arithmetic complexes by equality of their evaluations is canonically the polynomial ring (\mathbb Z[X]). A local geometric replacement is valid precisely when it conserves its signed monomial contribution. This criterion shows why ordinary barycentric subdivision usually fails and suggests three remedies: semantic macrofaces, transferred face cochains, or correction complexes.

The theory then admits several extensions. Projective incidence configurations can implement addition and multiplication by join-and-intersection constructions. Embedded incidence or wiring graphs lead to braid groups and Reidemeister moves. Ribbon and hypergraph categories make copying, braiding, distributivity, and cancellation explicit. Tensor networks provide a factorized syntax and complexity measures. Discrete and algebraic Morse theory can remove geometric scaffolding while transferring the arithmetic decoration. Finally, higher-dimensional rewriting organizes rules, relations among rules, and relations among those relations.

---

## 1. The basic encoding

### 1.1 Formal labels

Let

[
X={a,b,c,\ldots}
]

be a set of indeterminates, and let

[
R=\mathbb Z[X]
]

be the free commutative polynomial ring on (X).

An **arithmetic polyhedral complex** consists of:

1. a finite regular polyhedral complex (K) of dimension at most (3);
2. a vertex-labeling map
   [
   \ell:K^{(0)}\longrightarrow X\sqcup{-1,0,1};
   ]
3. a specification of which (2)-cells are externally visible boundary faces.

For a manifold-like (3)-complex, the external faces are simply the cells in the topological boundary. More combinatorially, they may be taken to be the (2)-cells incident to exactly one (3)-cell.

Interpret the label of a vertex as the corresponding element of (R). For an external (2)-cell (F), define its monomial value by

[
m_\ell(F)=\prod_{v\in V(F)}\ell(v).
]

Distinct vertices carrying the same variable label count separately. Thus a face with two different vertices both labeled (a) contributes (a^2).

The value of the entire complex is

[
\boxed{
\Phi(K,\ell)=
\sum_{F\subseteq\partial K}
m_\ell(F)
}
\tag{1}
]

where the sum ranges over the external boundary (2)-cells.

When there is no risk of ambiguity, write simply (\Phi(K)).

---

### 1.2 Why the external-boundary convention matters

One could initially define the value of each (3)-cell (C) by

[
\operatorname{val}(C)
=====================

\sum_{F\subseteq\partial C}m(F).
]

This works for a single (3)-cell. For a complex containing several (3)-cells, however, summing (\operatorname{val}(C)) over all (C) counts every shared internal face twice.

There are therefore two distinct interpretations:

1. **Global state-sum semantics.**
   Only external boundary faces contribute. This is the convention in equation (1).

2. **Circuit semantics.**
   Each (3)-cell is an operation node with its own output, and shared (2)-cells act as internal wires or intermediate values. In that setting, one should retain the value of every (3)-cell rather than collapse the whole complex to one scalar.

The global convention is best for studying a polynomial invariant of a closed carrier. The circuit convention is better for retaining factorization and the syntax of expressions.

---

### 1.3 The pyramid for (a+b)

Take a square pyramid with apex labeled (1). Label the four base vertices cyclically by

[
a,\quad 0,\quad b,\quad 1,
]

so that (a) and (b) are opposite and (0) and (1) are opposite. Triangulate the square base along the diagonal joining the (0)-vertex to the (1)-vertex.

The six triangular boundary faces contribute:

[
\begin{array}{c|c}
\text{Vertex labels of face} & \text{Value}\
\hline
(1,a,0) & 0\
(1,0,b) & 0\
(1,b,1) & b\
(1,1,a) & a\
(a,0,1) & 0\
(b,0,1) & 0
\end{array}
]

and therefore

[
\Phi(K)=a+b.
]

Replacing the vertex labeled (b) by a vertex labeled (1) gives

[
\Phi(K)=a+1.
]

The (0)-vertices suppress unwanted faces, while the (1)-vertices permit geometric padding without changing active monomials.

---

### 1.4 The example (ab+ac+b)

In the proposed construction for

[
ab+ac+b,
]

the nonzero external faces are arranged to have label products

[
ab,\qquad ac,\qquad b,
]

while every other exposed face contains a (0)-vertex. Consequently,

[
\Phi(K)=ab+ac+b.
]

The detailed geometry is not algebraically essential. What matters is the signed multiset of monomials on the external faces.

---

## 2. The complete algebraic invariant

### 2.1 Exponent vectors and face signs

Let

[
\mathcal M=\mathbb N^{(X)}
]

be the free commutative monoid of finitely supported exponent vectors.

For every boundary face (F) that does not contain a (0)-vertex, define

[
\alpha_F(x)
===========

#{v\in V(F):\ell(v)=x},
\qquad x\in X.
]

Thus (\alpha_F) records the multiset of variable labels on (F).

Define its sign by

[
\varepsilon_F
=============

(-1)^{n_{-1}(F)},
]

where (n_{-1}(F)) is the number of vertices of (F) labeled (-1). Vertices labeled (1) do not affect either the sign or the exponent vector.

Now define the finite-support function

[
c_K:\mathcal M\longrightarrow\mathbb Z
]

by

[
c_K(\alpha)
===========

\sum_{\substack{
F\subseteq\partial K\
0\notin\ell(V(F))\
\alpha_F=\alpha
}}
\varepsilon_F.
\tag{2}
]

This is the **signed monomial signature** of (K).

---

### 2.2 Reconstruction of the polynomial

For an exponent vector (\alpha), write

[
X^\alpha=\prod_{x\in X}x^{\alpha(x)}.
]

Then

[
\boxed{
\Phi(K)=
\sum_{\alpha\in\mathcal M}
c_K(\alpha)X^\alpha.
}
\tag{3}
]

The monoid algebra of (\mathcal M) is naturally

[
\mathbb Z[\mathcal M]\cong\mathbb Z[X].
]

Therefore the signature and the polynomial contain exactly the same information.

### Proposition 2.1 — Completeness of the signature

For arithmetic complexes (K) and (L),

[
\boxed{
\Phi(K)=\Phi(L)
\quad\Longleftrightarrow\quad
c_K=c_L.
}
\tag{4}
]

#### Proof

The monomials (X^\alpha) form a (\mathbb Z)-basis of (\mathbb Z[X]). Two polynomials are equal precisely when the coefficient of every monomial agrees. Those coefficients are exactly the values (c_K(\alpha)). (\square)

Thus algebraic equivalence can be checked without studying the geometry of the carrier:

1. remove every face containing (0);
2. ignore every (1)-vertex;
3. reduce the number of (-1)-vertices modulo (2);
4. sort the remaining variable multiset;
5. collect identical monomials;
6. cancel opposite signs.

---

### 2.3 Three different notions of equality

The intended coefficient ring must be specified.

#### Formal polynomial equality

[
\Phi(K)=\Phi(L)\quad\text{in }\mathbb Z[X].
]

This means the identity holds universally for formal commuting variables.

#### Equality subject to relations

If the variables satisfy an ideal of relations (I\subseteq\mathbb Z[X]), define

[
K\sim_I L
\quad\Longleftrightarrow\quad
\Phi(K)-\Phi(L)\in I.
]

For example, Boolean variables may satisfy

[
x^2-x=0.
]

#### Equality under one numerical assignment

Given a commutative ring (A) and an assignment

[
\rho:X\longrightarrow A,
]

there is a unique ring homomorphism

[
\bar\rho:\mathbb Z[X]\longrightarrow A.
]

The numerical values agree when

[
\bar\rho(\Phi(K))=\bar\rho(\Phi(L)).
]

This is weaker than formal equality. Over finite rings, different polynomials can even define the same polynomial function.

---

## 3. Realizing arbitrary polynomials

### 3.1 A monomial pyramid

Let

[
M=\varepsilon x_1x_2\cdots x_d,
\qquad \varepsilon\in{1,-1}.
]

Construct a polygon whose cyclic vertex labels are

[
\varepsilon,\quad x_1,\ldots,x_d,\quad 1,\quad 1.
]

Cone this polygon to an apex labeled (0).

The base face contributes

[
\varepsilon x_1\cdots x_d=M.
]

Every lateral face contains the (0)-apex and hence contributes zero.

The adjacent pair of (1)-vertices gives a distinguished lateral triangular face labeled

[
(0,1,1).
]

This is a standard **zero port**.

For a constant monomial, pad the base with enough (1)-vertices to form a polygon.

---

### 3.2 Integer coefficients

If

[
p=\sum_\alpha c_\alpha X^\alpha,
]

use (|c_\alpha|) copies of the corresponding monomial pyramid, choosing the sign of the base according to the sign of (c_\alpha).

Disjoint union gives a realization of (p). A connected realization is obtained by gluing the monomial pyramids successively along their standard ((0,1,1)) ports. Gluing two (3)-balls along a boundary disk again gives a (3)-ball, and only zero-valued faces are removed.

### Proposition 3.1 — Realization theorem

Every polynomial

[
p\in\mathbb Z[X]
]

has a realization by a connected arithmetic polyhedral complex whose carrier is a PL (3)-ball.

This immediately shows that the encoding is algebraically universal for commutative integer-coefficient polynomial arithmetic.

---

## 4. Two structural consequences

### 4.1 Active-face minimality

Call a boundary face **active** when its product is nonzero. Let

[
A(K)
====

#{F\subseteq\partial K:m(F)\neq0}.
]

For each monomial (\alpha), let (n_+(\alpha)) and (n_-(\alpha)) count the positive and negative active faces carrying that monomial. Then

[
c_K(\alpha)=n_+(\alpha)-n_-(\alpha).
]

Therefore

[
n_+(\alpha)+n_-(\alpha)\geq |c_K(\alpha)|.
]

Summing over all monomials gives

[
\boxed{
A(K)\geq
\sum_\alpha |c_K(\alpha)|.
}
\tag{5}
]

The standard monomial-pyramid realization attains equality.

### Proposition 4.1 — Minimal number of active faces

For a fixed polynomial (p), the minimum possible number of active boundary faces among all literal face-sum realizations is

[
\boxed{
|p|_{\mathrm{coeff},1}
======================

\sum_\alpha |[X^\alpha]p|.
}
\tag{6}
]

Thus the expanded normal form is already optimal with respect to the number of active faces.

It may not be optimal with respect to:

* total number of vertices;
* zero-valued scaffolding faces;
* total (3)-cells;
* genus or embedding complexity;
* arithmetic-circuit size.

This is an important separation. Compression by factorization is impossible at the level of active face count because the face semantics is intrinsically an expanded sum of monomials. A separate circuit layer is required to represent (a(b+c)) more compactly than (ab+ac).

---

### 4.2 A simplicial degree obstruction

If every semantic (2)-cell is a triangle, an active face contains at most three variable-labeled vertices. Consequently, it can contribute only a monomial of total degree at most (3).

Therefore a literal simplicial version of the encoding cannot represent a monomial such as

[
abcd
]

using vertex products alone.

Arbitrary polynomial degree requires at least one of:

1. polygonal semantic faces of unbounded valence;
2. weighted triangles whose weights are not recomputed only from their vertices;
3. macrofaces consisting of several triangles but treated as one semantic cell;
4. a hierarchical multiplication circuit.

This issue is fundamental, not merely technical.

---

## 5. Why ordinary homology and homotopy do not classify algebra

### 5.1 Same topology, different polynomial

Every connected realization supplied by Proposition 3.1 is a (3)-ball. Thus complexes encoding

[
a+b,\qquad ab+ac+b,\qquad a^7-3bc+1
]

may all have contractible carriers with boundary (S^2).

Their ordinary homology is identical:

[
H_0(K)\cong\mathbb Z,
\qquad
\widetilde H_i(K)=0.
]

Their boundaries likewise have

[
H_0(S^2)\cong H_2(S^2)\cong\mathbb Z,
\qquad
H_1(S^2)=0.
]

Hence ordinary homotopy equivalence does not imply algebraic equality.

---

### 5.2 Same polynomial, different topology

Under external-boundary semantics, adjoining a closed (3)-complex contributes no boundary faces. Thus

[
\Phi(K\sqcup M)=\Phi(K)
]

for any closed (3)-complex (M), while the topology generally changes.

If nonmanifold carriers are allowed, one can make a connected example by attaching a closed complex at a vertex. If carriers are restricted to (3)-balls, all carriers are already homotopy equivalent, so ordinary topology becomes completely unable to distinguish terms.

Thus ordinary homotopy or homology is neither a sound nor a complete invariant of polynomial equality.

---

## 6. A decorated cohomology class that does encode the polynomial

Let

[
S=\partial K
]

be a connected oriented closed surface. Orient every (2)-cell compatibly with the orientation of (S).

Define a cellular (2)-cochain

[
\mu_K\in C^2(S;R)
]

by

[
\mu_K(F)=m(F).
]

Because (S) has no (3)-cells,

[
\delta\mu_K=0,
]

so (\mu_K) defines a class

[
[\mu_K]\in H^2(S;R).
]

Let

[
[S]\in H_2(S;\mathbb Z)
]

be the fundamental class. Then

[
\boxed{
\langle[\mu_K],[S]\rangle
=========================

\Phi(K).
}
\tag{7}
]

For a connected oriented closed surface,

[
H^2(S;R)\cong R.
]

Under this isomorphism, the class ([\mu_K]) is determined exactly by the sum of its values on the oriented (2)-cells.

---

### 6.1 Sphere-boundary equivalence

Suppose (K) and (L) are (3)-balls, so that both boundaries are oriented (2)-spheres.

Define a decorated weak equivalence to be an orientation-preserving homotopy equivalence

[
h:\partial K\longrightarrow\partial L
]

such that

[
h^*[\mu_L]=[\mu_K].
]

Since

[
H^2(S^2;R)\cong R,
]

one obtains

[
\boxed{
(K,[\mu_K])\simeq (L,[\mu_L])
\quad\Longleftrightarrow\quad
\Phi(K)=\Phi(L).
}
\tag{8}
]

This is a genuine homotopical formulation, but the decoration is essential. The homotopy type of the carrier alone does not suffice.

---

### 6.2 Eilenberg–Mac Lane formulation

Since cohomology is represented by Eilenberg–Mac Lane spaces,

[
H^2(S;R)\cong [S,K(R,2)].
]

The decorated complex therefore determines a homotopy class of maps

[
f_K:S\longrightarrow K(R,2).
]

For sphere-boundary carriers,

[
\Phi(K)=\Phi(L)
]

if and only if, after identifying their oriented boundary spheres,

[
f_K\simeq f_L.
]

Thus algebraic equivalence is homotopy equivalence of the **decoration maps**, rather than of the underlying polyhedra.

---

### 6.3 Multiple boundary components

If

[
\partial K=S_1\sqcup\cdots\sqcup S_r,
]

then

[
H^2(\partial K;R)\cong R^r.
]

The cohomology class remembers the componentwise vector

[
\boldsymbol{\Phi}(K)
====================

\bigl(\Phi_{S_1}(K),\ldots,\Phi_{S_r}(K)\bigr).
]

The original scalar (\Phi(K)) is the sum of these components. The componentwise invariant is often more useful for gluing and compositional constructions.

---

## 7. Addition, negation, and multiplication

### 7.1 Addition by disjoint union

Define

[
K\oplus L=K\sqcup L.
]

Then

[
\boxed{
\Phi(K\oplus L)=\Phi(K)+\Phi(L).
}
\tag{9}
]

If a connected carrier is required, glue the complexes through standard zero ports. Since the removed port faces contribute zero, the value remains the sum.

---

### 7.2 The correction term for arbitrary gluing

Suppose (K) and (L) are glued along label-preserving isomorphic boundary patches (P_K) and (P_L), both having value (\Phi(P)). Those patches disappear from the external boundary. Hence

[
\boxed{
\Phi(K\cup_P L)
===============

\Phi(K)+\Phi(L)-2\Phi(P).
}
\tag{10}
]

This formula explains why zero ports are convenient: they make the correction term vanish.

---

### 7.3 A relative gluing invariant

For a complex regarded as a bordism

[
K:S_{\mathrm{in}}\longrightarrow S_{\mathrm{out}},
]

define

[
\Psi(K)
=======

## \Phi(S_{\mathrm{out}})

\Phi(S_{\mathrm{in}}).
\tag{11}
]

When two bordisms are composed along a common labeled interface, the intermediate contribution cancels:

[
\Psi(L\circ K)
==============

\Psi(K)+\Psi(L).
\tag{12}
]

This signed relative convention is more categorical than the unsigned external-boundary sum. It turns gluing into addition without requiring the interface value to be zero.

---

### 7.4 Negation

At the signature level, negation is simply

[
c_{-K}=-c_K.
]

A geometric representative can be obtained by replacing every standard positive monomial gadget by the corresponding negative one, or equivalently by multiplying by a standard complex representing (-1).

Then

[
\Phi(-K)=-\Phi(K).
]

Subtraction is

[
K\ominus L=K\oplus(-L).
]

---

### 7.5 Multiplication as convolution

For two signatures (c_K,c_L:\mathcal M\to\mathbb Z), define

[
(c_K*c_L)(\alpha)
=================

\sum_{\beta+\gamma=\alpha}
c_K(\beta)c_L(\gamma).
\tag{13}
]

This is convolution in the free commutative monoid (\mathcal M).

Because exponent vectors add under multiplication of monomials,

[
\sum_\alpha(c_K*c_L)(\alpha)X^\alpha
====================================

\left(\sum_\beta c_K(\beta)X^\beta\right)
\left(\sum_\gamma c_L(\gamma)X^\gamma\right).
]

Define (K\otimes L) to be any standard geometric realization of (c_K*c_L). Then

[
\boxed{
\Phi(K\otimes L)=\Phi(K)\Phi(L).
}
\tag{14}
]

A direct geometric construction is obtained by taking every pair of active boundary faces

[
F\subseteq\partial K,\qquad G\subseteq\partial L,
]

forming the product monomial

[
m(F)m(G),
]

realizing it by a monomial pyramid, and adding all such pairwise gadgets by zero-port gluing.

---

### 7.6 The quotient ring

Define

[
K\sim_{\mathrm{alg}}L
\quad\Longleftrightarrow\quad
\Phi(K)=\Phi(L).
]

Let (\mathfrak A) be the set of arithmetic complexes modulo this equivalence.

### Theorem 7.1 — Algebra of equivalence classes

With operations induced by (\oplus), (-), and (\otimes),

[
\boxed{
\mathfrak A\cong\mathbb Z[X]
}
\tag{15}
]

as commutative rings.

#### Reason

The evaluation map

[
[K]\longmapsto\Phi(K)
]

is well-defined and injective by definition of the equivalence relation. It is surjective by the realization theorem and respects addition, negation, and multiplication.

The geometric operations are not unique on raw complexes, but they are canonical on algebraic equivalence classes.

---

## 8. Distributivity and the loss of syntax

Let (A,B,C) be complexes representing (a,b,c). Then

[
A\otimes(B\oplus C)
]

has signature

[
c_A*(c_B+c_C).
]

By distributivity of convolution,

[
c_A*(c_B+c_C)
=============

c_A*c_B+c_A*c_C.
]

Therefore

[
\boxed{
A\otimes(B\oplus C)
\sim_{\mathrm{alg}}
(A\otimes B)\oplus(A\otimes C).
}
\tag{16}
]

Thus

[
a(b+c)\sim_{\mathrm{alg}}ab+ac.
]

The two raw complexes need not be:

* combinatorially isomorphic;
* PL-isomorphic;
* related by ordinary subdivision;
* related by any particular finite set of local moves.

They are equivalent because their signed monomial signatures agree.

---

### 8.1 Syntax versus semantics

The face-sum invariant remembers only the expanded polynomial. It forgets:

* parentheses;
* shared subexpressions;
* the distinction between (a(b+c)) and (ab+ac);
* the number of times a variable was computed before being reused;
* the order in which operations were performed.

To retain this information, introduce a separate **arithmetic circuit layer** with:

* input wires for variables;
* addition nodes;
* multiplication nodes;
* negation nodes;
* copy nodes;
* output wires.

There is then an evaluation map

[
\operatorname{eval}:
{\text{circuits}}
\longrightarrow
\mathbb Z[X].
]

Different circuits may lie in the same fiber of this map. Polynomial equality and circuit minimization become separate problems.

---

## 9. Classification of local geometric rules

### 9.1 Boundary patches

Let (P) and (Q) be two polyhedral patches filling the same labeled outer interface. For example, both may be cell decompositions of a disk with the same labeled boundary cycle.

Define their relative values by summing the monomials of their exposed (2)-cells:

[
\Phi_{\mathrm{rel}}(P),
\qquad
\Phi_{\mathrm{rel}}(Q).
]

### Theorem 9.1 — Context-independent local replacement

The replacement

[
P\longleftrightarrow Q
]

preserves (\Phi) in every surrounding complex if and only if

[
\boxed{
\Phi_{\mathrm{rel}}(P)
======================

\Phi_{\mathrm{rel}}(Q).
}
\tag{17}
]

Equivalently,

[
c_P=c_Q.
]

#### Proof

When (P) is replaced by (Q), every face outside the patch is unchanged. The change in the total value is precisely

[
\Phi_{\mathrm{rel}}(Q)-\Phi_{\mathrm{rel}}(P).
]

This vanishes in every context exactly when the two relative values agree. (\square)

Define the **defect** of a proposed move by

[
D_{P,Q}
=======

## \Phi_{\mathrm{rel}}(P)

\Phi_{\mathrm{rel}}(Q).
\tag{18}
]

Then:

* the rule is universally valid when (D_{P,Q}=0) in (\mathbb Z[X]);
* it is valid modulo relations (I) when (D_{P,Q}\in I);
* it is valid at one numerical assignment when that assignment annihilates (D_{P,Q}).

---

### 9.2 Finite rule discovery

For patches of bounded size, rules can be discovered algorithmically:

1. enumerate pairs of patches with the same outer interface;
2. label interface vertices by formal variables;
3. label auxiliary vertices by (0,\pm1), or by a chosen finite label set;
4. compute both signatures;
5. retain exactly the pairs whose signatures agree;
6. quotient by interface-preserving combinatorial isomorphism.

When auxiliary labels are restricted to a finite set, this is a finite search. If auxiliary labels are allowed to be unknown ring elements, the conservation condition becomes a system of polynomial equations.

---

## 10. Why ordinary subdivision usually fails

### 10.1 Stellar subdivision of a polygon

Suppose an (n)-gon has cyclic vertex labels

[
x_1,\ldots,x_n
]

and therefore contributes

[
M=x_1x_2\cdots x_n.
]

Insert a central vertex labeled (t) and replace the polygon by triangles

[
(t,x_i,x_{i+1}),
\qquad x_{n+1}=x_1.
]

The new contribution is

[
t\sum_{i=1}^n x_ix_{i+1}.
\tag{19}
]

For the subdivision to preserve the value, one needs

[
\boxed{
x_1x_2\cdots x_n
================

t\sum_{i=1}^n x_ix_{i+1}.
}
\tag{20}
]

For algebraically independent labels and

[
t\in{-1,0,1},
]

this is generically impossible.

---

### 10.2 Degree obstruction

Suppose an old active face contains (d) variable-labeled vertices. Its monomial has total variable degree (d).

Assume that, after subdivision:

* every new vertex has label in ({-1,0,1});
* every child face contains at most (q) variable-labeled old vertices.

Then every new face monomial has degree at most (q), so their sum also has degree at most (q).

### Proposition 10.1 — Degree obstruction

If

[
d>q,
]

the subdivision cannot preserve the old face value as a formal polynomial.

Consequences:

* in a central stellar triangulation, (q\leq2);
* in a true barycentric subdivision of a polygon, every small triangle contains at most one original vertex, so (q\leq1);
* a generic face carrying a product of several variables cannot be barycentrically subdivided while labels on all new vertices remain in ({-1,0,1}).

Strategic constant placement can suppress or negate terms, but it cannot recreate missing variable degree.

---

### 10.3 Exact local conservation law

If an old face (F) is replaced by a patch (\mathcal P), the necessary and sufficient condition is simply

[
\boxed{
m(F)
====

\sum_{G\in\mathcal P}m(G).
}
\tag{21}
]

This is the local arithmetic analogue of a conservation law.

Valid examples include:

* subdividing a zero face into faces that all contain a (0)-vertex;
* inserting a (1)-vertex along the boundary of a face without splitting its semantic identity;
* inserting two (-1)-vertices into a face boundary;
* allowing one child face to retain the complete monomial while every other child is zero;
* adding pairs of identical child monomials with opposite signs.

---

## 11. Three robust ways to make subdivision compatible

### 11.1 Semantic macrofaces

Maintain two cell structures:

[
T\xrightarrow{\pi}S.
]

Here:

* (S) is the coarse semantic polyhedral complex;
* (T) is a triangulation or computational mesh refining (S);
* every small triangle of (T) is tagged by the semantic face of (S) to which it belongs.

The arithmetic evaluation is performed on the faces of (S), not independently on every triangle of (T).

Then barycentric subdivision alters (T) while leaving (S) and (\Phi) unchanged.

This is the cleanest solution when triangulations are needed for geometric or computational purposes.

---

### 11.2 Independent face weights

Assign each semantic face an explicit weight

[
\mu(F)\in R.
]

Initially one may set

[
\mu(F)=\prod_{v\in V(F)}\ell(v).
]

After subdividing (F) into (F_1,\ldots,F_r), require only

[
\mu(F)=\sum_{i=1}^r\mu(F_i).
\tag{22}
]

The new weights need not be recomputed solely from the new vertex sets.

For a disk face, this is preservation of a relative top cohomology class in

[
H^2(D^2,S^1;R)\cong R.
]

---

### 11.3 Correction complexes

Suppose a geometric subdivision changes a face contribution from (M) to (S). Attach a zero-port complex representing

[
M-S.
]

Then the combined contribution is again (M).

Because every polynomial has a monomial-pyramid realization, every subdivision defect can be corrected in principle. The drawback is geometric growth: a simple mesh refinement may require many compensating cells.

---

## 12. Pachner moves and topological state sums

Pachner moves relate triangulations of the same PL manifold. In dimension (3), the elementary interior moves are the (1\leftrightarrow4) and (2\leftrightarrow3) moves. Pachner’s theorem concerns the PL topology of triangulations, not arbitrary label-dependent arithmetic evaluations. ([ScienceDirect][1])

For the present external-boundary invariant:

* an interior Pachner move is automatically harmless if it leaves the external boundary unchanged;
* a boundary Pachner move must additionally satisfy the local conservation law (21).

A more advanced state-sum theory assigns labels to internal cells, sums over those labels, and chooses tetrahedral and lower-dimensional weights so that the state sum is invariant under all Pachner moves. Turaev–Viro invariants and their spherical-category generalizations follow exactly this pattern: their algebraic weights satisfy identities corresponding to retriangulation moves. ([PDMI][2])

This suggests a major extension:

[
\boxed{
\text{Replace arbitrary strategic constants by local categorical weights
that solve the Pachner equations.}
}
]

The present face polynomial would then appear as a boundary specialization or decategorified sector of a genuinely topological state sum.

---

## 13. Normal forms and simplification

A complete expanded normal form is obtained as follows:

1. delete all zero-valued faces;
2. remove all (1)-labels from monomial records;
3. reduce the number of (-1)-labels modulo (2);
4. sort variable labels on each face;
5. collect equal monomials;
6. cancel opposite copies;
7. realize the remaining coefficient list by ordered standard monomial pyramids.

Call the result (N(K)). Then

[
\boxed{
N(K)=N(L)
\quad\Longleftrightarrow\quad
\Phi(K)=\Phi(L).
}
\tag{23}
]

This gives a terminating and confluent semantic normalization procedure.

---

### 13.1 Equality versus optimization

The expanded normal form is canonical and active-face minimal, but it may be poor with respect to circuit complexity.

For example, as a circuit,

[
a(b+c)
]

uses one multiplication, one addition, and one occurrence of the (a)-input before copying is considered. Its expanded form

[
ab+ac
]

uses two multiplication nodes.

Thus one should distinguish:

[
\textbf{Equality problem:}\quad
\Phi(K)=\Phi(L),
]

from

[
\textbf{Optimization problem:}\quad
\text{find a low-cost representation of }\Phi(K).
]

Possible costs include:

* total cell count;
* active-face count;
* number of multiplication nodes;
* number of copy nodes;
* number of repeated variable occurrences;
* maximum face valence;
* tensor-network contraction width;
* embedding or knot complexity.

Reverse distributivity and factorization are optimization rules, not necessary equality-testing rules.

---

## 14. Higher-dimensional rewrite theory

Construct a rewrite complex or higher category whose:

* (0)-cells are arithmetic complexes or circuits;
* (1)-cells are elementary value-preserving moves;
* (2)-cells identify parallel rewrite sequences, such as commuting squares, associativity pentagons, or Reidemeister relations;
* (3)-cells encode relations among those (2)-dimensional coherences;
* higher cells encode higher syzygies.

Then:

[
\pi_0
]

classifies terms modulo the chosen moves,

[
\pi_1
]

records loops of rewrites or inequivalent proofs of equality, and higher homotopy groups record coherence among those proofs.

If the rule system is sound and complete, the connected components are indexed by elements of

[
\mathbb Z[X].
]

Polygraphs provide a formal setting in which generators, rewrite rules, critical branchings, identities among relations, and higher coherence cells are treated uniformly. ([arXiv][3])

A central research question is therefore not merely whether two complexes have the same polynomial, but whether the kernel congruence

[
\ker\Phi
========

{(K,L):\Phi(K)=\Phi(L)}
]

is generated by a manageable finite family of local geometric moves.

---

## 15. Point-incidence geometry

### 15.1 Projective arithmetic

Fix a projective line with distinguished points representing

[
0,\qquad 1,\qquad \infty.
]

A scalar (x) is represented by another point (P_x) on the line. Classical von Staudt constructions use only:

* joining two points by a line;
* intersecting two lines;

to produce points representing

[
x+y
\qquad\text{and}\qquad
xy.
]

These gadgets can be composed to realize arbitrary integer-coefficient polynomials by point-line incidences. Explicit functional-arrangement formulations show that every integer polynomial can be represented in this way. ([arXiv][4])

This gives a second semantics for arithmetic complexes:

* a label (x) refers to a projective point (P_x);
* multiplication cells are replaced by incidence multiplication gadgets;
* addition cells are replaced by incidence addition gadgets;
* equality means coincidence of output points.

In that formulation,

[
a(b+c)=ab+ac
]

can become a projective incidence theorem rather than an imposed polynomial rewrite.

Skew-linear versions of von Staudt constructions also exist, allowing incidence geometry over division rings and therefore suggesting noncommutative arithmetic variants. ([arXiv][5])

---

### 15.2 Bracket coordinates and incidence ideals

Represent projective points by nonzero vectors

[
v_i\in k^3.
]

Define the bracket

[
[ijk]=\det(v_i,v_j,v_k).
]

Then

[
[ijk]=0
]

means that the corresponding three projective points are collinear.

All brackets satisfy Grassmann–Plücker relations. If certain incidences are imposed, form an ideal

[
J_{\mathrm{inc}}
================

\left\langle
\text{Plücker relations},
\text{ required vanishing brackets}
\right\rangle.
]

Two arithmetic complexes may then be declared incidence-equivalent when

[
\Phi(K)-\Phi(L)\in J_{\mathrm{inc}}.
\tag{24}
]

This discovers identities that are not universally true for arbitrary independent scalars but become true on the chosen geometric realization space.

---

### 15.3 Oriented-matroid circuits as candidate rules

A circuit of a point configuration is a minimally supported signed affine dependence. Schematically,

[
\sum_{i\in C^+}\lambda_i p_i
============================

\sum_{j\in C^-}\mu_j p_j,
\qquad
\lambda_i,\mu_j>0.
]

Such a circuit supports two alternative local triangulations. Replacing one by the other is a geometric bistellar flip.

For a circuit (C), define the arithmetic defect

[
D_C
===

\Phi(P_C^+)-\Phi(P_C^-).
\tag{25}
]

Then:

[
D_C=0
]

means the circuit flip is universally arithmetic-preserving, while

[
D_C\in J_{\mathrm{inc}}
]

means it is valid under the chosen incidence constraints.

Geometric bistellar flips and secondary polytopes provide a systematic organization of triangulations and their elementary transitions. Cycles around (2)-faces of an associated secondary polytope can be interpreted as relations among flip sequences. ([arXiv][6])

---

### 15.4 Incidence-sensitive cohomology

For a hyperplane arrangement, the Orlik–Solomon algebra is generated by symbols for the hyperplanes, with relations derived from dependent sets and circuit boundaries. For a complex hyperplane arrangement, it computes the cohomology ring of the arrangement complement. ([EuDML][7])

This suggests a second invariant alongside (\Phi):

* (\Phi) records products of scalar labels;
* an Orlik–Solomon-type invariant records dependencies among the incidence constraints that support those labels.

This is more relevant than the ordinary homology of the polyhedral carrier when the geometry of point-line dependence is part of the semantics.

---

### 15.5 Realization complexity

Point-incidence realizability can be dramatically harder than polynomial normalization. Von Staudt gadgets allow arbitrary polynomial constraints to be embedded into realization problems, and real matroid representability is known to have (\exists\mathbb R)-complete formulations. ([DMTCS][8])

Thus there are at least three different computational problems:

1. compute (\Phi(K));
2. decide whether two (\Phi)-values are equal;
3. decide whether a prescribed incidence realization exists.

The first two are ordinary symbolic algebra. The third may inherit the full complexity of real algebraic feasibility.

---

## 16. Configuration spaces and braid groups

Suppose the projective or affine points used to realize the labels are allowed to move continuously while forbidden coincidences and incidences are avoided.

For (n) unordered distinct points in the plane, the fundamental group of the configuration space is the braid group (B_n). The corresponding ordered configuration space gives the pure braid group. This configuration-space interpretation is classical. ([Nick Salter][9])

Let (\mathcal R_K) be a realization space of a given arithmetic incidence structure. Then:

[
\pi_0(\mathcal R_K)
]

records disconnected realization families, while

[
\pi_1(\mathcal R_K)
]

records loops of realizations, including possible braiding.

If the evaluation data vary in a local system, one can seek a monodromy representation

[
\pi_1(\mathcal R_K)
\longrightarrow
\operatorname{Aut}(Z(K)).
\tag{26}
]

Two complexes may therefore encode the same polynomial while having different realization-space topology or monodromy.

---

## 17. Knot theory and Reidemeister moves

### 17.1 An abstract complex has no knot type

A polyhedral complex does not acquire knot-theoretic information merely from its incidence structure. One must specify an embedded (1)-dimensional object, such as:

* the dual graph of the cell decomposition;
* strands connecting repeated occurrences of a variable;
* defect lines through the (3)-cells;
* the Levi graph of a point-face incidence structure;
* an explicit arithmetic circuit embedded in the carrier.

Let

[
\iota:G\hookrightarrow |K|
\quad\text{or}\quad
\iota:G\hookrightarrow\mathbb R^3
]

be such an embedding.

A generic plane projection of (G) produces crossings. Knot or tangle invariance then requires relations corresponding to the Reidemeister moves.

---

### 17.2 Crossing operators

Let (R) denote the operator assigned to a positive crossing.

Schematically:

[
\text{Reidemeister II:}\qquad
R^{-1}R=I,
\tag{27}
]

[
\text{Reidemeister III:}\qquad
R_{12}R_{23}R_{12}
==================

R_{23}R_{12}R_{23}.
\tag{28}
]

Equation (28) is the Yang–Baxter equation.

Reidemeister I requires a compatible twist or framing operator.

---

### 17.3 Why the original scalar semantics is knot-blind

In the original theory, all labels lie in a commutative ring and crossing two scalar strands merely exchanges their order:

[
ab=ba.
]

Thus the crossing has no nontrivial effect on (\Phi). Knotting cannot be detected by the commutative boundary polynomial alone.

To obtain knot-sensitive data, one may replace the scalar labels by:

* objects in a non-symmetric braided category;
* modules carrying an (R)-matrix;
* elements of a noncommutative or (q)-commutative algebra;
* representations of a ribbon Hopf algebra.

For example, a crossing may impose

[
ab=q_{ab},ba.
]

The commutative theory is recovered when all (q_{ab}=1).

---

### 17.4 A noncommutative face variant

For an oriented, based polygonal face with cyclically ordered vertices

[
(v_1,\ldots,v_n),
]

one may define

[
m_{\mathrm{nc}}(F)
==================

\ell(v_1)\ell(v_2)\cdots\ell(v_n)
]

in the free associative algebra

[
\mathbb Z\langle X\rangle.
]

If no basepoint is chosen, the result may instead be regarded as a cyclic word or evaluated through a trace.

This variant retains order around the face and therefore gives braidings and crossings something nontrivial on which to act.

---

### 17.5 Skein extensions

A crossing may be assigned a local resolution rule

[
Z(\text{crossing})
==================

\alpha,Z(\text{first smoothing})
+
\beta,Z(\text{second smoothing}).
\tag{29}
]

The Reidemeister conditions become polynomial equations in:

* (\alpha);
* (\beta);
* the value of a closed loop;
* the twist factor.

This turns the theory into a state sum over all crossing resolutions.

---

### 17.6 An arithmetic categorification

A possible categorification would assign a chain complex

[
\mathsf C(K)
]

to an arithmetic complex or embedded arithmetic diagram, with

[
\chi_q(\mathsf C(K))=\Phi(K)
]

or a specialization of (\Phi(K)).

A proposed construction is:

1. choose binary resolutions for crossings, distributive expansions, or ambiguous triangulations;
2. form the cube of all resolutions;
3. attach a module generated by the monomial states to every vertex of the cube;
4. define differentials using elementary local transitions;
5. choose signs so that each square anticommutes and (d^2=0);
6. prove that allowed geometric moves induce chain-homotopy equivalences.

Khovanov’s construction is the main precedent: it assigns a bigraded cohomology theory to links whose graded Euler characteristic recovers the Jones polynomial and whose invariance is proved through Reidemeister moves. ([arXiv][10])

An arithmetic version could distinguish complexes with the same (\Phi) but different resolution or factorization structures.

---

## 18. Ribbon categories and categorical arithmetic

### 18.1 A category of arithmetic complexes

Define a category

[
\mathsf{APoly}
]

whose:

* objects are labeled boundary interfaces;
* morphisms are decorated polyhedral complexes between interfaces;
* composition is gluing;
* monoidal product is disjoint union.

Because arbitrary gluing changes the unsigned value by equation (10), one may either:

* restrict composition to zero ports;
* use the signed relative invariant (\Psi);
* retain complete boundary states rather than a single scalar.

An evaluation theory is then a monoidal functor

[
Z:\mathsf{APoly}\longrightarrow\mathcal C
]

into an additive symmetric, braided, or ribbon monoidal category (\mathcal C).

A local rule is valid when its two patches have the same image under (Z).

---

### 18.2 An internal arithmetic object

Let (A\in\mathcal C) represent scalar values. Introduce morphisms

[
m_+:A\otimes A\longrightarrow A,
\qquad
\eta_0:\mathbf1\longrightarrow A,
]

[
m_\times:A\otimes A\longrightarrow A,
\qquad
\eta_1:\mathbf1\longrightarrow A,
]

and

[
S:A\longrightarrow A
]

for addition, zero, multiplication, one, and negation.

Associativity and unit laws become commutative diagrams in (\mathcal C). If the operations are commutative, the braiding appears in the commutativity equations.

---

### 18.3 Repeated variables require copying

The expression

[
ab+ac
]

uses (a) twice. In the vertex-label formalism this duplication is implicit: two different vertices are simply given the same label.

In a general monoidal category, however, there is no canonical operation that copies an arbitrary object. One must specify

[
\Delta:A\longrightarrow A\otimes A
]

and usually a deletion map

[
\epsilon:A\longrightarrow\mathbf1.
]

Thus repeated labels hide a major structural assumption:

[
\boxed{
\text{Variable reuse implicitly assumes a chosen copying operation.}
}
]

Hypergraph categories make this explicit by equipping each object with a special commutative Frobenius structure. Such structures support graphical copy, merge, create, and delete operations and admit strong connected-diagram normal forms. ([arXiv][11])

---

### 18.4 Distributivity as a categorical equation

On input

[
a\otimes b\otimes c,
]

the left side of distributivity is represented by

[
m_\times\circ
(\operatorname{id}\otimes m_+).
]

The expanded right side first copies (a), reorders the factors using the braiding, performs two multiplications, and adds the results:

[
\boxed{
m_\times\circ
(\operatorname{id}\otimes m_+)
==============================

m_+\circ
(m_\times\otimes m_\times)
\circ
(\operatorname{id}\otimes c_{A,A}\otimes\operatorname{id})
\circ
(\Delta\otimes\operatorname{id}\otimes\operatorname{id}).
}
\tag{30}
]

This is the precise categorical form of

[
a(b+c)=ab+ac.
]

It also explains why distributivity cannot even be stated correctly in a generic linear monoidal category without addressing copying.

---

### 18.5 Negation and zero

An antipode-like cancellation equation is

[
m_+\circ
(\operatorname{id}\otimes S)
\circ\Delta
===========

\eta_0\circ\epsilon.
\tag{31}
]

It expresses

[
a+(-a)=0.
]

Multiplicative annihilation by zero becomes

[
m_\times\circ
(\eta_0\otimes\operatorname{id})
================================

\eta_0\circ\epsilon,
\tag{32}
]

and the multiplicative unit law is

[
m_\times\circ
(\eta_1\otimes\operatorname{id})
================================

\operatorname{id}.
\tag{33}
]

The strategic (0), (1), and (-1) vertices in the original encoding are decategorified versions of these unit, counit, annihilation, and inverse equations.

---

### 18.6 Ribbon structure

A ribbon category supplies:

* a braiding
  [
  c_{A,B}:A\otimes B\to B\otimes A;
  ]
* dual objects, represented by cups and caps;
* a twist
  [
  \theta_A:A\to A;
  ]
* a graphical calculus for framed ribbons and tangles.

Braided tensor categories provide the algebraic setting for braid relations, while tortile or ribbon categories incorporate twists and duality. The free ribbon category on one object is modeled by framed oriented tangles, and Reshetikhin–Turaev constructions use ribbon-category data to define invariants of embedded ribbon graphs. ([Macquarie University][12])

Thus:

* Reidemeister II corresponds to invertibility of the braiding;
* Reidemeister III corresponds to braided coherence or Yang–Baxter;
* framed Reidemeister I is controlled by the twist.

---

### 18.7 Rig or bimonoidal categories

There is another categorical model in which addition and multiplication are not two operations on one object but two monoidal products:

[
\oplus
\qquad\text{and}\qquad
\otimes.
]

A bimonoidal or rig category includes distributivity isomorphisms between them. Sheet-diagram calculi have been developed precisely for these two interacting monoidal structures. ([arXiv][13])

This may be a better syntax for polynomial expressions:

* (\oplus) represents formal addition;
* (\otimes) represents multiplication;
* distributivity is categorical coherence;
* a separate copying structure handles repeated variables.

---

## 19. Tensor-network interpretation

### 19.1 The incidence formula

Let (B_{Fx}) count the number of vertices on face (F) carrying variable (x). Let

[
\sigma_F=
\begin{cases}
0,&F\text{ contains a }0\text{-vertex},\
(-1)^{n_{-1}(F)},&\text{otherwise}.
\end{cases}
]

Then

[
\boxed{
\Phi(K)
=======

\sum_F
\sigma_F
\prod_{x\in X}x^{B_{Fx}}.
}
\tag{34}
]

This is a sparse factor-hypergraph expression:

* variable nodes carry the values (x);
* face nodes multiply incident values;
* a final node sums the face outputs.

The bipartite point-face incidence graph is therefore a canonical tensor-network skeleton.

---

### 19.2 Tensor-network moves

Several transformations preserve the contracted value.

#### Reassociation

The order in which a tensor network is contracted can change without changing the final scalar.

#### Gauge transformations

On an internal bond, insert

[
GG^{-1}.
]

Absorb (G) into one adjacent tensor and (G^{-1}) into the other. The local tensors change, but the global contraction does not.

#### Exact factorization

A high-valence tensor may be factored into several smaller tensors, or a subnetwork may be contracted into a macro-tensor.

#### Copy tensors

Repeated variables can be represented explicitly by diagonal tensors such as

[
\Delta_{ijk}
============

\begin{cases}
1,&i=j=k,\
0,&\text{otherwise}.
\end{cases}
]

This is the finite-dimensional tensor form of a Frobenius copy operation.

#### Yang–Baxter and (F)-moves

Special tensors may satisfy local identities corresponding to:

* Reidemeister III;
* braid relations;
* fusion (F)-moves;
* pentagon equations;
* star–triangle transformations.

These generate equivalences that need not arise from ordinary subdivision of the carrier.

---

### 19.3 Factorized and expanded networks

The network for

[
a(b+c)
]

contains:

* one (a)-input;
* one addition node;
* one multiplication node.

The network for

[
ab+ac
]

contains:

* a copy node for (a);
* two multiplication nodes;
* one addition node.

The networks are equal only when equation (30) is imposed. In a generic monoidal category, they may represent genuinely different morphisms.

Tensor networks therefore retain factorization information that the scalar face polynomial erases.

---

### 19.4 Complexity invariants

For a polynomial (p), one may minimize over all networks (N) satisfying (Z(N)=p):

[
\operatorname{width}(p)
=======================

\min_{Z(N)=p}
{\text{contraction width of }N},
]

or minimize:

* tensor rank;
* bond dimension;
* treewidth;
* number of multiplication tensors;
* number of copy tensors;
* maximum tensor valence;
* total arithmetic-circuit size.

These are invariants of efficient representation, not merely of polynomial equality.

---

## 20. The signed lattice-measure and Newton-polytope viewpoints

### 20.1 A signed atomic measure

The signature (c_K) can be viewed as a signed atomic measure on the exponent lattice:

[
c_K
===

\sum_F\varepsilon_F,\delta_{\alpha_F}.
]

Then:

* addition of complexes is addition of measures;
* negation changes the sign of the measure;
* multiplication is convolution of measures;
* (\Phi(K)) is the multivariate generating function of the measure.

This is the exact algebraic core of the encoding.

---

### 20.2 Newton polytopes

Define

[
\operatorname{supp}(K)
======================

{\alpha:c_K(\alpha)\neq0}
]

and

[
\operatorname{Newt}(K)
======================

\operatorname{conv}\bigl(\operatorname{supp}(K)\bigr).
]

For nonzero polynomials,

[
\boxed{
\operatorname{Newt}(K\otimes L)
===============================

\operatorname{Newt}(K)
+
\operatorname{Newt}(L),
}
\tag{35}
]

where the right side is Minkowski sum.

For addition,

[
\operatorname{Newt}(K\oplus L)
\subseteq
\operatorname{conv}
\bigl(
\operatorname{Newt}(K)\cup
\operatorname{Newt}(L)
\bigr),
\tag{36}
]

with strict containment possible because of coefficient cancellation.

Consequences include:

* a nontrivial polynomial factorization forces a Minkowski decomposition of its Newton polytope;
* Minkowski indecomposability can obstruct certain factorizations;
* geometric properties of exponent vectors can provide lower bounds on circuit or face structure;
* tropicalization replaces multiplication of monomials by addition of exponent vectors and addition by a minimum or maximum operation.

This gives a direct bridge from the polyhedral carrier to a second, algebraic polytope attached to its polynomial.

---

## 21. Discrete Morse theory

### 21.1 Ordinary Morse reduction is not automatically semantic

Discrete Morse theory reduces a cell complex to a homotopy-equivalent complex with fewer cells by means of acyclic matchings. ([ScienceDirect][14])

A Morse cancellation preserves the homotopy type of the carrier, but it need not preserve the face polynomial. Removing or merging an active boundary face can change (\Phi).

Two safe approaches are available.

---

### 21.2 Relative Morse reduction

Freeze all active semantic boundary faces and apply a Morse matching only to:

* interior cells;
* zero-valued boundary scaffolding;
* auxiliary structures known to cancel locally;
* subdivisions inside a fixed macroface.

Then (\Phi) is visibly unchanged.

This is the simplest approach when the main objective is to remove unnecessary (0)-scaffolding.

---

### 21.3 Algebraic Morse transfer

Let

[
S=\partial K,
]

let

[
\mu\in C^2(S;R)
]

be the arithmetic cochain, and let

[
z\in C_2(S;R)
]

be the fundamental cycle. Then

[
\Phi(K)=\langle\mu,z\rangle.
]

Suppose a Morse matching gives a smaller chain complex (M_*(S)) and chain maps

[
C_*(S)
\underset{i}{\stackrel{p}{\rightleftarrows}}
M_*(S)
]

with

[
pi=\operatorname{id},
\qquad
ip\simeq\operatorname{id}.
]

Transfer the cycle and cochain by

[
z_M=p(z),
\qquad
\mu_M=i^*(\mu)=\mu\circ i.
]

Then

[
\boxed{
\langle\mu_M,z_M\rangle
=======================

\langle\mu,z\rangle.
}
\tag{37}
]

Indeed, if

[
ip-\operatorname{id}=dh+hd,
]

then for a cycle (z),

[
ip(z)-z=dh(z),
]

and a cocycle (\mu) vanishes on this boundary.

Algebraic Morse theory generalizes this contraction principle to chain complexes of modules and constructs smaller chain-homotopy-equivalent complexes. ([School of Mathematics][15])

---

### 21.4 Consequence of transfer

After Morse reduction, a surviving critical (2)-cell may carry an arbitrary polynomial weight

[
\mu_M(F)\in R,
]

not necessarily the product of its remaining vertex labels.

Thus semantic Morse reduction naturally leads from:

[
\text{vertex-product complexes}
]

to

[
\text{polynomially weighted cell complexes}.
]

To return to the original syntax, re-realize each polynomial critical weight using monomial pyramids.

---

### 21.5 Morse theory on the rewrite complex

Discrete Morse theory may also be applied to the higher rewrite complex rather than to one term carrier.

Then:

[
\begin{array}{ccl}
\text{critical }0\text{-cells}
&=&
\text{essential normal forms},\
\text{critical }1\text{-cells}
&=&
\text{independent rewrite loops or ambiguities},\
\text{critical }2\text{-cells}
&=&
\text{essential coherence relations},\
\text{higher critical cells}
&=&
\text{higher syzygies among rules}.
\end{array}
]

A critical loop may signal:

* a missing confluence relation;
* a genuine braid-group action;
* nontrivial monodromy of a realization space;
* an unavoidable ambiguity in simplification.

---

## 22. A unified hierarchy

The different theories address different layers of the construction.

| Layer                | Main object                     | Natural equivalence                        | What it detects                          |                            |                               |
| -------------------- | ------------------------------- | ------------------------------------------ | ---------------------------------------- | -------------------------- | ----------------------------- |
| Carrier topology     | Polyhedral space (              | K                                          | )                                        | Homotopy or PL equivalence | Holes, handles, manifold type |
| Arithmetic semantics | Signed monomial signature (c_K) | Equality in (\mathbb Z[X])                 | Polynomial value                         |                            |                               |
| Decorated topology   | ((\partial K,[\mu_K]))          | Homotopy preserving the cohomology class   | Topology plus arithmetic class           |                            |                               |
| Incidence geometry   | Point-line realization          | Projective or oriented-matroid equivalence | Geometric dependencies                   |                            |                               |
| Circuit syntax       | Operation graph                 | Semiring or ring rewrites                  | Factorization and variable reuse         |                            |                               |
| Embedded wiring      | Knotted graph or tangle         | Ambient isotopy                            | Braiding and knotting                    |                            |                               |
| Ribbon semantics     | Morphism in a ribbon category   | Categorical equality                       | Quantum or braided refinements           |                            |                               |
| Tensor semantics     | Contracted tensor network       | Gauge and tensor identities                | Factorization and contraction complexity |                            |                               |
| Rewrite homotopy     | Higher rewrite complex          | Paths and higher homotopies                | Proofs and coherence                     |                            |                               |

The main lesson is that these equivalences should not be conflated.

In particular:

[
\boxed{
\text{same polynomial}
\not\Rightarrow
\text{same geometry},
}
]

[
\boxed{
\text{same geometry}
\not\Rightarrow
\text{same polynomial},
}
]

and

[
\boxed{
\text{same polynomial}
\not\Rightarrow
\text{same factorization, knotting, or proof structure}.
}
]

---

## 23. A practical development sequence

A manageable research program can proceed in stages.

### Stage I — Scalar face theory

Implement:

* the signed monomial signature;
* polynomial evaluation;
* standard monomial realizations;
* zero-port gluing;
* convolution multiplication;
* expanded normal forms;
* automatic verification of local conservation laws.

This stage is fully algebraic and should be comparatively straightforward.

### Stage II — Geometric rewrite theory

Enumerate bounded-size local patches and search for:

* zero moves;
* unit insertion and deletion;
* cancellation moves;
* face fusion and splitting;
* circuit-supported flips;
* ball-preserving normalizations.

Construct the rewrite graph and study connectedness of each polynomial fiber.

### Stage III — Circuit and hypergraph syntax

Introduce explicit:

* addition and multiplication nodes;
* copy and delete nodes;
* input and output interfaces;
* distributive and Frobenius rewrites.

This stage distinguishes compact factorizations from expanded boundary states. Hypergraph-category rewriting offers an established formal language for this kind of diagrammatic rewriting. ([arXiv][16])

### Stage IV — Incidence realizations

Replace formal labels by projective points and study:

* von Staudt arithmetic gadgets;
* incidence ideals;
* oriented-matroid circuits;
* realization spaces;
* geometric monodromy.

### Stage V — Braided and ribbon refinements

Embed the circuit or incidence graph, assign nontrivial crossings, and impose:

* Yang–Baxter equations;
* twists;
* duality;
* skein relations;
* ribbon-category coherence.

### Stage VI — Homological and state-sum refinements

Construct:

* categorified invariants;
* decorated Morse reductions;
* Pachner-invariant local weight systems;
* higher rewrite complexes;
* coherence and syzygy calculations.

---

## 24. Selected foundational connections

The main external mathematical precedents are:

* von Staudt functional arrangements for encoding polynomial arithmetic by point-line incidence; ([arXiv][4])
* Pachner moves for relating PL triangulations; ([ScienceDirect][1])
* geometric bistellar flips and secondary-polytope structures; ([arXiv][6])
* the Orlik–Solomon algebra for incidence-dependent cohomology; ([EuDML][7])
* configuration-space interpretations of braid groups; ([Nick Salter][9])
* braided and ribbon tensor categories and ribbon-graph invariants; ([Macquarie University][12])
* Turaev–Viro and Barrett–Westbury state-sum invariants; ([PDMI][2])
* Khovanov’s categorification of a polynomial link invariant; ([arXiv][10])
* Forman’s discrete Morse theory and Sköldberg’s algebraic Morse theory; ([ScienceDirect][14])
* hypergraph categories and rewriting modulo Frobenius structure; ([arXiv][11])
* higher-dimensional rewriting and identities among relations. ([arXiv][3])

---

# 25. Open questions and research directions

## 25.1 Finite generation of algebraic equivalence

Fix a class of connected (3)-ball arithmetic complexes with sphere boundary.

Does there exist a finite family of bounded local moves such that

[
\Phi(K)=\Phi(L)
]

if and only if (K) and (L) are connected by those moves?

The semantic equality problem is decidable by coefficient comparison, but it is not clear whether its geometric kernel admits a finite local presentation.

---

## 25.2 Ball-preserving completeness

The standard normalization process may temporarily use disjoint unions or large correction gadgets.

Can every equality

[
\Phi(K)=\Phi(L)
]

between (3)-ball complexes be realized by a sequence of local moves for which every intermediate carrier remains a (3)-ball?

A stronger version asks whether the size of intermediate complexes can be bounded polynomially in the input sizes.

---

## 25.3 Classification of subdivision-invariant enrichments

Classify all local weight systems extending

[
m(F)=\prod_{v\in V(F)}\ell(v)
]

that are invariant under:

* stellar subdivision;
* barycentric subdivision;
* boundary bistellar moves;
* all (3)-dimensional Pachner moves.

One approach is to solve the associated local polynomial or tensor equations. Another is to characterize the relevant categorical structures, perhaps as special cases of spherical or fusion-category state sums.

---

## 25.4 Minimal geometry

The minimum number of active faces is already determined by the coefficient (\ell^1)-norm. The harder optimization problems remain:

* minimum total number of faces;
* minimum number of vertices;
* minimum zero-valued scaffolding;
* minimum maximum face valence;
* minimum number of (3)-cells;
* minimum genus among allowed carriers;
* minimum embedded crossing number.

Which of these admit canonical forms, effective lower bounds, or efficient algorithms?

---

## 25.5 Arithmetic-circuit complexity

Once a circuit layer is added, how is the minimum circuit size related to the minimum geometric size of a polyhedral realization?

Can decorated discrete Morse theory recover:

* common-subexpression elimination;
* polynomial factorization;
* arithmetic-circuit minimization;
* tensor-network contraction optimization?

Does the number of Morse-critical cells provide lower or upper bounds for arithmetic complexity?

---

## 25.6 Incidence-generated moves

For a fixed point configuration, are all geometrically natural value-preserving rules generated by:

[
\text{oriented-matroid circuit flips}
+
\text{zero/unit moves}
+
\text{signed cancellation pairs}?
]

If not, what additional incidence structures are needed?

A related question is whether the (2)-faces of a secondary polytope generate all coherence relations among regular flip sequences relevant to the arithmetic evaluation.

---

## 25.7 Realization-space monodromy

Given an arithmetic incidence configuration with realization space (\mathcal R_K), construct and classify representations

[
\pi_1(\mathcal R_K)
\longrightarrow
\operatorname{Aut}(Z(K)).
]

Can nontrivial braid monodromy occur while the scalar polynomial (\Phi(K)) remains constant?

Can such monodromy distinguish different geometric implementations of the same arithmetic identity?

---

## 25.8 Noncommutative and braided arithmetic

Replace the commutative polynomial ring by:

* a free associative algebra;
* a skew-polynomial ring;
* a quantum plane;
* a braided Hopf algebra;
* a trace algebra of cyclic words.

Which face-ordering conventions and crossing operators yield a coherent extension of the polyhedral encoding?

Which ribbon categories have a decategorification equal to the original commutative (\Phi) while still distinguishing embedded or braided realizations?

---

## 25.9 Categorification

Construct a chain complex or higher object (\mathsf C(K)) satisfying

[
\chi(\mathsf C(K))=\Phi(K)
]

and invariant up to chain homotopy under a chosen complete family of arithmetic moves.

Possible resolution directions include:

* crossings;
* distributive expansions;
* bistellar alternatives;
* factorization choices;
* incidence circuit resolutions.

Can the resulting homology distinguish complexes with equal polynomials but different rewrite, incidence, or knot structures?

---

## 25.10 Coherence of the rewrite system

For a fixed polynomial (p), consider the fiber

[
\mathcal F_p
============

{K:\Phi(K)=p}
]

with edges given by elementary valid moves.

Questions include:

* Is (\mathcal F_p) connected?
* Is it simply connected after adjoining natural (2)-cells?
* Does it have finite derivation type?
* Which critical loops represent missing coherence laws?
* Which loops instead encode genuine braid or realization-space monodromy?

---

## 25.11 Newton polytopes and tropical bounds

Use

[
\operatorname{Newt}(\Phi(K))
]

to study geometric and circuit complexity.

Potential directions include:

* deriving lower bounds on possible factorizations from Minkowski indecomposability;
* relating face valence to lattice width;
* tropicalizing the evaluation to obtain piecewise-linear invariants;
* connecting secondary polytopes of geometric triangulations with Newton polytopes of arithmetic evaluations;
* identifying whether minimal polyhedral realizations correspond to distinguished subdivisions of the Newton polytope.

---

## 25.12 A universal categorical characterization

Find a category (\mathsf{UAPoly}) with the following universal property:

* its generators are labeled vertices, arithmetic cells, copying, units, and zero ports;
* its relations are exactly the universally valid geometric arithmetic moves;
* symmetric monoidal functors
  [
  \mathsf{UAPoly}\to\mathcal C
  ]
  correspond to arithmetic objects in (\mathcal C);
* braided or ribbon functors correspond to knot-sensitive refinements;
* state-sum functors satisfying Pachner relations correspond to topological refinements.

Such a result would place the entire theory on the same footing as free monoidal, hypergraph, and ribbon categories.

---

## 25.13 Formalization and software

A concrete computational system could include:

* a polyhedral-complex data structure with labeled vertices;
* exact computation of (c_K) and (\Phi(K));
* automatic construction of monomial normal forms;
* local patch enumeration;
* polynomial-ideal reduction for incidence-constrained rules;
* search for valid (0,\pm1) placements;
* rewrite-graph and critical-pair construction;
* discrete Morse simplification;
* tensor-network export;
* proof certificates for every claimed equivalence.

A formal proof assistant implementation could separate trusted algebraic verification from heuristic geometric search. This would make experimental discovery of new local rules mathematically reliable.

[1]: https://www.sciencedirect.com/science/article/pii/S0195669813800807/pdf?md5=204dba04ef359a4be96f4c4b18159f2d&pid=1-s2.0-S0195669813800807-main.pdf "https://www.sciencedirect.com/science/article/pii/S0195669813800807/pdf?md5=204dba04ef359a4be96f4c4b18159f2d&pid=1-s2.0-S0195669813800807-main.pdf"
[2]: https://www.pdmi.ras.ru/~olegviro/6j.pdf "https://www.pdmi.ras.ru/~olegviro/6j.pdf"
[3]: https://arxiv.org/abs/0910.4538 "https://arxiv.org/abs/0910.4538"
[4]: https://arxiv.org/pdf/1301.2960 "https://arxiv.org/pdf/1301.2960"
[5]: https://arxiv.org/pdf/2012.07361 "https://arxiv.org/pdf/2012.07361"
[6]: https://arxiv.org/pdf/math/0601746 "https://arxiv.org/pdf/math/0601746"
[7]: https://eudml.org/doc/142694?utm_source=chatgpt.com "Combinatorics and Topology of Complements ..."
[8]: https://dmtcs.episciences.org/13924/pdf "https://dmtcs.episciences.org/13924/pdf"
[9]: https://nsalter.science.nd.edu/teaching/braidsspring2024/foxneuwirth.pdf "https://nsalter.science.nd.edu/teaching/braidsspring2024/foxneuwirth.pdf"
[10]: https://arxiv.org/abs/math/9908171?utm_source=chatgpt.com "A categorification of the Jones polynomial"
[11]: https://arxiv.org/abs/1806.08304 "https://arxiv.org/abs/1806.08304"
[12]: https://researchers.mq.edu.au/en/publications/braided-tensor-categories/?utm_source=chatgpt.com "Braided tensor categories"
[13]: https://arxiv.org/abs/2010.13361 "https://arxiv.org/abs/2010.13361"
[14]: https://www.sciencedirect.com/science/article/pii/S0001870897916509/pdf?md5=9c1ef44df828757a17fed369dcfae815&pid=1-s2.0-S0001870897916509-main.pdf&utm_source=chatgpt.com "Morse Theory for Cell Complexes"
[15]: https://webhomes.maths.ed.ac.uk/~v1ranick/papers/skoldberg.pdf "https://webhomes.maths.ed.ac.uk/~v1ranick/papers/skoldberg.pdf"
[16]: https://arxiv.org/pdf/1712.09495 "https://arxiv.org/pdf/1712.09495"

