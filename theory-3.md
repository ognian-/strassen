# The Cancellation Budget on a Word: Signed Incidence, Flatness, and the Clean Locus

> **Scope and tags.** Unless noted otherwise, the chart is $n=2$, cap 2,
> over the 1,000-column universe $U_2$ of `gadget_universe.py`; words are
> subsets of columns. **[Exact]** denotes a complete finite recomputation in
> `sign_budget.py`, `theory3_extend_check.py`, `theory2_exact.py`, or the
> other named verifier. **[Comp]** denotes a bounded deterministic census.
> **[T]** denotes a proof given here. **[Open]** marks a missing theorem,
> map, or computation. Sampling uses `random.Random(0)`.

`theory.md` builds the model, and `theory-2.md` develops its box geometry,
automata, atom complex, symmetry, and inverse-representation questions. This
document puts the sign layer at their common center. Its organizing object is
the factorization

$$
\text{entry signs}\xrightarrow{\ B_W\ }
\text{signed gadget occurrences}\xrightarrow{\ Q_W\ }
\text{cell demands}.
$$

It separates term gauge from cancellation data; identifies local signability
with rectangle flatness on sub-Segre boxes; derives the leader wheel from a
goal cube; explains all 17 leader kernel directions as gauge or sandwich
symmetry; and places the budget, compiler, realization torus, transition
problem, and grounded Laplacian in one construction.

---

## 1. Executive summary

A word is **clean** when every touched goal cell occurs once and every
touched junk cell occurs twice. On this locus, cancellation is exactly a
GF(2)-linear problem. If $M_W$ is its sign matrix and $b_W$ is zero on goals
and one on junk cells, then

$$
M_Wx=b_W.
$$

Any rational realization projects to such a sign solution, while any sign
solution itself gives a unit-magnitude $\{\pm1\}$ realization. Consequently

$$
\boxed{\text{clean rational liftability}\iff\text{signability},}
$$

and sign-infeasibility is a polynomial-time certificate that the fixed
support has no rational lift **[T]**. Dirty words retain nonlinear
multi-occurrence equations and go to the general lift solver; dirtiness is a
routing condition, not a rejection certificate.

The matrix $M_W$ is composite. Entry signs first produce an occurrence sign
on every point of every gadget box, and occurrences are then summed at tensor
cells:

$$
M_W=Q_WB_W.
$$

The kernel of $B_W$ consists of two ordinary rank-one term gauges per gadget.
Its image consists exactly of the occurrence patterns whose mixed rectangle
parities vanish. On a clean word, the equation $Q_Ws=b_W$ leaves one raw
orientation bit per junk cell; signability asks whether an orientation can be
chosen that is rectangle-flat at every box. This is the general obstruction:
flatness holonomy on glued boxes. Odd interface cycles are one special case,
not the universal form.

For each of the four chart leaders, the eight target products form a cube
$Q_3$. The seed covers a body diagonal, the other six gadgets cover the six
equatorial vertices, and the 12 junk cells are the cube edges. Identifying
the seed's antipodal endpoints gives

$$
Q_3/(v\sim\bar v)=W_7.
$$

Adding the three antipodal rim chords turns the rim hexagon into $K_{3,3}$;
retaining the hub gives apex$+K_{3,3}$. The order-48 chart group acts
faithfully as the full cube group
$C_2^3\rtimes S_3\cong C_2\times S_4$; the order-two kernel of its action on
the four body diagonals is central inversion, which fixes a leader setwise
and swaps its three rim mirror pairs **[Exact]**.

The leader sign system has 36 entry variables, 32 occurrences, and 20 cell
equations. Its ranks are

$$
\operatorname{rank}B_W=22,
\quad \dim\ker B_W=14,
\quad \operatorname{rank}M_W=19,
\quad \dim\ker M_W=17.
$$

The 14-dimensional local gauge space together with diagonal sandwich signs
spans the entire 17-dimensional sign kernel. Modulo term gauge there are only
eight occurrence-signing classes: two begin at entry weight 6, with one
minimum representative each, and six begin at weight 8, with eight minimum
representatives each **[Exact]**. Thus the 17-dimensional kernel is not a
framing moduli space.

The subtraction budget

$$
\beta_\sigma(W)=\min\{\operatorname{wt}(x):M_Wx=b_W\}
$$

is 6 at every leader and has exactly two minimizers. The seed has no negative
entries and every rim gadget has one. The two minimizers are the two coherent
orientations of the rim $C_6$, and they reproduce the $14{+}/6{-}$ corner
split **[Exact]**. For a general clean word, the correct extension is a
local-energy minimization over all flat pin-compatible states, not a bound
based only on individual pin-free slices.

No clean-but-unsignable word was found among 4,555 distinct clean words in
the bounded shift census (4,561 clean observations across its three samples)
**[Comp]**. Whether every clean $U_2$ presentation is signable remains
**[Open]**. The right certificates are charged row dependencies
$y\in\ker M_W^{\mathsf T}$ with $y\cdot b_W=1$, not $F_7$ minors. The
global $F_7$ in theory-2 and the word-local affine sign problem live on
different ground modules, and no map between them has been constructed.

The actual magnitude character matrix is oriented across every junk pair.
At a leader its Smith form is $1^{19}$, so the support-fixed realization
space is a connected split 17-dimensional torus, exactly the continuous
term-gauge plus relative diagonal-sandwich torus **[Exact+T]**. This is the
correct compatibility with $T^1=0$: all support-preserving tangent motions
are declared equivalences. It is not true that first-order motion is absent
because the $\{\pm1\}$ points are discrete.

Finally, every clean signable word has a canonical signed support-Gram form

$$
L^\pm(W)=\Delta(\Gamma_W)+P,
$$

where $\Gamma_W$ is the weighted junk multigraph and $P$ records goal pins.
This yields a grounded-forest interpretation and an exact essentiality test.
It is not yet a Goeritz or Fox-coloring theorem; those require a separately
verified diagram and rotation system.

---

## 2. Incidence branch and clean scope

### 2.1 Cell multiplicities and the clean locus

Fix a cap-2 word $W$. For a tensor cell $p$, let
$\operatorname{cov}_W(p)$ be its multiset of gadget occurrences. A signed
rank-one term contributes the product of one entry sign from each of its
three legs. Cell equations have four qualitatively different forms:

- a 1-fold goal cell must have coefficient $+1$;
- a 2-fold junk cell must have two opposite coefficients;
- a goal cell of multiplicity at least three must have a signed sum equal to
  1;
- a junk cell of multiplicity at least three must have a signed sum equal to
  0.

The first two are equations in log-signs over $\mathbb F_2$; the latter two
are not in general.

**Definition.** A word is clean if every goal cell it touches is 1-fold and
every junk cell it touches is 2-fold. Parity is already enforced by the
syndrome; cleanliness removes the higher multiplicities.

**Clean-lift theorem [T].** On a clean word:

1. signability is a GF(2)-linear system;
2. every rational realization projects under
   $\operatorname{sgn}:\mathbb Q^*\to\{\pm1\}$ to a sign solution;
3. every sign solution is itself an exact $\{\pm1\}$ realization.

For item 2, a 1-fold goal coefficient equals 1 and a 2-fold junk pair sums
to zero, so their signs are respectively positive and opposite. For item 3,
put magnitude one on every nonzero form entry. Goal occurrences are then
$+1$, and each junk pair cancels. Thus rational liftability on the clean
locus is decided by the sign system alone.

This does not trivialize the global lift problem. Dirty cells retain genuine
signed-sum and magnitude coupling, and border degenerations retain the
$R[\varepsilon]$/Schreyer phenomena of theory-2. The clean solver is a
special exact branch.

### 2.2 Exact placement in the $U_3$ arithmetic

The cap-2 $U_3$ dictionary has goal-incidence buckets

$$
(N_0,N_1,N_2)=(72{,}441,17{,}685,999),
$$

where $N_i$ counts columns meeting $i$ goal cells. These are the existing
incidence counts from `theory2_exact.py`; the sign layer refines their branch
arithmetic rather than replacing it.

Let $z,u,s$ be the numbers of chosen columns meeting respectively zero, one,
and two goal cells, let $r=z+u+s$ be the word weight, and let $q_{\rm goal}$
count extra goal-cover pairs. Goal incidence gives

$$
s-z=27-r+2q_{\rm goal}. \tag{1}
$$

Goal-side cleanliness is equivalent to $q_{\rm goal}=0$. Junk cleanliness
is an additional condition: every touched non-goal cell must have
multiplicity two. Hence the linear sign theory lives inside the
$q_{\rm goal}=0$ branch, but not on all of it.

At weight 23, a clean candidate obeys

$$
s=z+4,
\qquad
u=19-2z. \tag{2}
$$

The usual tight stratum $z=0,s=4,u=19$ is only the first clean possibility;
clean $z>0$ strata also belong to L3. Conversely, $q_{\rm goal}>0$ is dirty
on the goal side and goes directly to the general solver. The 23,023,000
tight histograms are $q_{\rm goal}=z=0$ descriptors; only completed words
that also pass junk cleanliness enter the sign-linear branch.

---

## 3. The signed-incidence factorization

For a gadget $g$, write

$$
B_g=S_A(g)\times S_B(g)\times S_C(g)
$$

for its box. Associate three finite $\mathbb F_2$-spaces to a word $W$:

$$
E_W=\bigoplus_{g\in W}
\mathbb F_2^{S_A(g)\sqcup S_B(g)\sqcup S_C(g)},
$$

$$
O_W=\bigoplus_{g\in W}\mathbb F_2^{B_g},
\qquad
C_W=\mathbb F_2^{\{p:p\text{ is touched by }W\}}.
$$

$E_W$ records form-entry signs, $O_W$ records occurrence signs, and $C_W$
records their cellwise sums. Define

$$
(B_Wx)_{g,(a,b,c)}
=x_{g,A,a}+x_{g,B,b}+x_{g,C,c}, \tag{3}
$$

and let $Q_W$ sum all occurrences above the same cell. The word sign matrix
is exactly

$$
\boxed{M_W=Q_WB_W.} \tag{4}
$$

For a clean target, $b_W$ is zero on goal rows and one on junk rows, and
signability is $M_Wx=b_W$.

### 3.1 Term gauge is $\ker B_W$

For a nonempty rank-one box, changing the signs of any two whole factors
does not change an occurrence coefficient. These are two independent gauge
directions per term, and

$$
\ker B_W\cong\mathbb F_2^{2|W|}. \tag{5}
$$

The cancellation-relevant occurrence space is therefore
$\operatorname{im}B_W\cong E_W/\ker B_W$. A raw entry-kernel dimension must
not be read as a physical framing dimension before this quotient.

### 3.2 Local separability is rectangle flatness

A function $t$ on $I\times J\times K$ belongs to the local image of $B_g$
exactly when it is additively separable:

$$
t(i,j,k)=a_i+b_j+c_k. \tag{6}
$$

Equivalently, every mixed rectangle has parity zero; for example,

$$
t(i,j,k)+t(i',j,k)+t(i,j',k)+t(i',j',k)=0, \tag{7}
$$

with the analogous equations for the other coordinate pairs. For a profile
$(a,b,c)$, the local occurrence space has dimension $a+b+c-2$, so its
curvature codimension is

$$
abc-(a+b+c-2). \tag{8}
$$

In cap 2:

| profile | 111 | 112 | 121 | 122 | 211 | 212 | 221 | 222 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| curvature codimension | 0 | 0 | 0 | 1 | 0 | 1 | 1 | 4 |

These conditions are complete, not heuristic column annotations. They are
also the degree-two binomials of the local Segre torus. Thus theory-2's
sub-Segre boxes and the present sign equations meet in the same rectangle
relations: over $\mathbb F_2$ for occurrence signs and over $\mathbb G_m$
for magnitudes.

### 3.3 Clean incidence is a pinned weighted multigraph

On a clean word, suppress each degree-two junk cell node and make it an edge
between its two gadget occurrences. Keep goal cells as pins. The resulting
loopless weighted multigraph $\Gamma_W$ has:

- one vertex per gadget;
- one edge per junk cell;
- parallel-edge multiplicity $|B_g\cap B_h|$ between $g$ and $h$;
- $p_g=|B_g\cap\Phi|$ goal pins at vertex $g$.

Cleanliness controls cell multiplicity, not pairwise meet size. The
partial-linear locus is the special case in which $\Gamma_W$ is simple.
It is strictly smaller than the clean locus.

**Counterexample [Exact].** The clean GF(2) presentation

$$
\{8,38,55,68,388,424,542,677,891,919\}
$$

is a one-atom shift of a leader, and boxes 38 and 68 meet in two cells.
`theory3_extend_check.py` prints the cells. Any compiler rule equating clean
with partial linearity would therefore delete a valid clean state.

### 3.4 Reduced feasibility and affine certificates

Before local flatness is imposed, $Q_Wt=b_W$ fixes every goal occurrence to
zero and leaves one orientation bit per junk edge. If
$e(W)=|E(\Gamma_W)|$, this affine occurrence space has dimension $e(W)$.
Signability asks whether one of those orientations satisfies (7) at every
gadget. A reduced L3 solver can therefore use:

1. one bit per junk cell;
2. local rectangle-flatness rows;
3. local recovery of form signs, with two gauge bits per term.

Equivalently, in entry coordinates,

$$
M_Wx=b_W
\quad\Longleftrightarrow\quad
y\cdot b_W=0\quad
\text{for every }y\in\ker M_W^{\mathsf T}. \tag{9}
$$

A support-minimal $y$ with $y\cdot b_W=1$ is an exact frustration
certificate. The generic obstruction is pointed affine flatness holonomy;
an odd interface cycle is one recognizable special case.

---

## 4. The leader cube and its symmetries

### 4.1 The goal-cube quotient theorem

Identify the eight goal monomials with vertices of a cube:

$$
(i,j,k)\longleftrightarrow A_{ij}B_{jk}C_{ik},
\qquad i,j,k\in\{0,1\}. \tag{10}
$$

For each of the four leaders, with seed covering an antipodal pair
$\{v,\bar v\}$, direct incidence computation gives **[Exact]**:

1. the seed is the contracted class $v\sim\bar v$;
2. each rim gadget contains one of the other six goal vertices;
3. the 12 junk cells are exactly the 12 Hamming-one edges of $Q_3$;
4. each rim box is the closed star of its goal vertex: that vertex and its
   three incident edge-cells;
5. the seed box is the union of the closed stars of the two diagonal
   endpoints;
6. the six equatorial vertices form a rim $C_6$;
7. the three rim mirror pairs are its antipodal pairs.

Consequently

$$
\boxed{Q_3/(v\sim\bar v)=W_7.} \tag{11}
$$

This one statement explains the 8 goal cells, 12 junk cells, six spokes,
six rim edges, 2-fold junk coverage, and the seed/rim degree sequence.
Equivalently, the box meet nerve has 12 nonempty pairwise meets, all
singletons and all junk; its degree sequence is $(6,3^6)$. The exact meet
walk is one $C_6$, not $C_3\sqcup C_3$, on all four leaders. The profiles
$122,212,221$ each occur twice and alternate around it. Theory-2's
three-rim theorem classifies this hexagon as one of its canonical
trichromatic Hamiltonian cycles; the existence of the hexagon itself is
already forced by the leader's computed meet table.

### 4.2 The chart group is the cube group

The order-48 chart group $K$ acts faithfully on the eight goal singleton
gadgets and preserves cube adjacency. Hence **[Exact plus the standard cube
group identification]**

$$
K\cong\operatorname{Aut}(Q_3)
\cong C_2^3\rtimes S_3
\cong C_2\times S_4. \tag{12}
$$

Its action on the four body diagonals is the full $S_4$. The kernel is the
central inversion

$$
(i,j,k)\longmapsto(1-i,1-j,1-k).
$$

This involution fixes every leader setwise and fixes its seed, but it does
not fix the leader pointwise: it swaps the three rim mirror pairs and the
corresponding goal antipodes. The verified element-order histogram is

$$
\{1{:}1,2{:}19,3{:}8,4{:}12,6{:}8\}.
$$

The body-diagonal stabilizer is

$$
H_{\rm ch}\cong C_2\times S_3\cong\operatorname{Dih}(C_6), \tag{13}
$$

the full symmetry group of the equatorial rim.

**Scope guard.** This is a GF(2) support-chart action. A nonmonomial
sandwich can change signed entry supports, so the full $K$ action alone does
not make $M_W$ or entry Hamming weight equivariant over $\mathbb Q$. Signed
invariance requires the monomial subgroup or a direct check. The equality of
the four leader budgets and sign enumerators was checked directly.

### 4.3 The forced $K_{3,3}$ overlay

The equatorial hexagon is bipartite $3+3$. Each antipodal mirror pair crosses
the bipartition, and adding the three mirror chords makes $K_{3,3}$. Keeping
the contracted seed class as a hub adjacent to all six rim vertices gives

$$
\boxed{
Q_3/(v\sim\bar v)=W_7,
\qquad
W_7+\text{mirror matching}=\operatorname{apex}+K_{3,3}.} \tag{14}
$$

This is the exact graph-theoretic bridge among seeds, the wheel, mirror
pairs, factor colors, and genus one.

### 4.4 Do not identify the two cubes

`theory.md` also contains an operand/wiring cube whose vertices are $A$- and
$B$-entries. The cube in (10) is the **goal-incidence cube**. Its vertices
are naive products, which are edges rather than vertices of the operand
cube. Their canonical relation is:

- changing $k$ shares an $A$ entry;
- changing $i$ shares a $B$ entry;
- changing $j$ joins the two summands feeding the same $C$ output.

This explains the three edge directions without identifying the two cell
structures. Surface constructions must specify which cube and which
rotation system they use.

---

## 5. The leader sign theorem

Every numerical statement in §§5.1–5.2 was checked independently and is
identical on all four chart leaders **[Exact]**.

### 5.1 Ranks and the complete symmetry kernel

For a leader, the two-stage factorization has **[Exact]**

$$
\dim E_W=36,
\qquad
\dim O_W=32,
\qquad
\operatorname{rank}B_W=22,
\qquad
\dim\ker B_W=14,
$$

$$
\operatorname{rank}M_W=19,
\qquad
\dim\ker M_W=17. \tag{15}
$$

Thus

$$
\dim(\ker M_W/\ker B_W)=3. \tag{16}
$$

The local curvature codimensions are 4 for the $222$ seed and 1 for each of
the six rim gadgets, totaling 10. Restricted to the 12 raw junk-edge
orientation bits, those rows have rank 9 and again leave three dimensions.

Let $G_{\rm term}\cong\mathbb F_2^{14}$ be the term-gauge subspace. Diagonal
sandwich signs have six coordinate signs with a common scalar kernel, hence
an image $D$ of dimension 5. Their intersection with $G_{\rm term}$ has
dimension 2. Direct evaluation gives

$$
G_{\rm term}+D\subseteq\ker M_W,
\qquad
\dim(G_{\rm term}+D)=14+5-2=17.
$$

Comparison with (15) proves

$$
\boxed{\ker M_W=G_{\rm term}+D.} \tag{17}
$$

The three quotient directions are precisely relative diagonal sandwich
signs. Every leader signing is obtained from any one signing by term gauge
and diagonal sandwich signs; there is no residual 17-dimensional framing
space.

### 5.2 Eight essential occurrence signings

The affine solution space has $2^{17}=131{,}072$ entry signings. Quotient by
the $2^{14}$ term-gauge fibers and exactly eight occurrence-signing classes
remain **[Exact]**:

| occurrence classes | least entry weight | minimum representatives in each gauge fiber |
|---:|---:|---:|
| 2 | 6 | 1 |
| 6 | 8 | 8 |

The two budget-six solutions are therefore the unique cheapest gauges of two
exceptional occurrence classes. The other six classes begin at weight 8.
This quotient is the physically useful finite sign set; entry Hamming weight
still varies within a gauge fiber.

The low end of the full affine weight enumerator is

$$
\{6{:}2,
7{:}12,
8{:}90,
9{:}304,
10{:}678,
11{:}1428,
12{:}2718\}. \tag{18}
$$

Thus

$$
\boxed{\beta_\sigma=6,\qquad \#\text{minimizers}=2.} \tag{19}
$$

In both minimizers the seed has zero negative entries and each rim gadget has
one. At the 20 input-side corners this yields $14$ plus and $6$ minus signs,
with square profiles $222,221,221$ contributing respectively
$(4{+},0{-})$, $(2{+},2{-})$, and $(2{+},2{-})$, and the triangles
contributing $(6{+},2{-})$. The same corner census is
$20=8$ goal-aligned incidences $+12$ junk incidences.
The two minimizers have disjoint negative-entry supports. Their XOR is a
weight-12 kernel word that moves the negative slice at every rim gadget; it
is not a global tensor negation, which the goal pins forbid.

### 5.3 Minimum normalization and the $K_{3,3}$ bipartition

For the canonical leader, after fixing the first form entries, both budget
minimizers have

$$
\lambda=(1,1,1,-1,-1,-1,1)
$$

in the order $(666,909,88,355,434,543,890)$. Their negative terms
$\{355,434,543\}=\{M4,M5,M6\}$ are one side of the displayed $K_{3,3}$.
This is a genuine minimum-budget normalization fact.

It is not an invariant of every unit realization. For the other six
occurrence classes, the normalized negative-$\lambda$ set is one of
$\{355\}$, $\{434\}$, or $\{543\}$, each occurring twice **[Exact]**.
Any checkerboard or knot use of $\lambda$ must therefore specify the
minimum-budget normalization; the pattern does not descend from support
alone.

---

## 6. Budget as local energy

### 6.1 The general formula

For a gadget $g$ and a locally flat occurrence pattern $t_g$, define its
gauge-minimized entry cost

$$
c_g(t_g)=\min\{\operatorname{wt}(x_g):B_gx_g=t_g\}. \tag{20}
$$

Then every clean signable word satisfies **[T]**

$$
\boxed{
\beta_\sigma(W)=
\min_{\substack{t_g\text{ locally flat}\
t_g(p)+t_h(p)=1\text{ on junk cells}\
t_g(p)=0\text{ on goal cells}}}
\sum_{g\in W}c_g(t_g).} \tag{21}
$$

The same valued constraint system contains four layers at once:

- feasibility is nonemptiness of its state set;
- the budget is its ground-state energy;
- the number of minimizers is its ground-state multiplicity, after restoring
  the minimizing local gauges;
- retaining all local gauge weights gives the complete affine weight
  enumerator.

$\beta_\sigma$ is a statistic of a fixed support in its declared coordinate
chart. It is not invariant under arbitrary algorithm equivalence: a
nonmonomial sandwich can change form-entry supports and hence the Hamming
metric. It also does not count circuit additions, PROP plumbing cost, or the
T1 wire hull; relations to those cost models remain open.

### 6.2 Leader pin anatomy and the two ground states

For each entry slice, record $(j,g)$: its numbers of junk and goal
occurrences. The leader anatomy is identical in all four cases **[Exact]**.

- The $222$ seed has six $(3j+1g)$ slices. Every junk-bearing slice is
  goal-blocked. Its star cover number is $\kappa=2$, but its minimum local
  state is zero: it pays no junk cell and exports all six obligations.
- A rim gadget of profile $122$, $212$, or $221$ has, on each of its two
  longer legs, one $(2j+0g)$ and one $(1j+1g)$ slice; its singleton leg has
  one $(3j+1g)$ slice. The star is one-slice-coverable only through the
  blocked $(3j+1g)$ slice. A ground state instead flips one pure
  $(2j+0g)$ slice, paying its spoke and one adjacent rim edge.

Each rim gadget has exactly two such pure choices:

$$
\{\text{spoke},\text{predecessor rim edge}\},
\qquad
\{\text{spoke},\text{successor rim edge}\}.
$$

Write the choice at rim vertex $i$ as $x_i\in\{+,-\}$. Every spoke is paid
once. Rim edge $(i,i+1)$ is paid by $i$ when $x_i=+$ and by $i+1$ when
$x_{i+1}=-$. Covering each edge exactly once forces
$x_i=x_{i+1}$ for every $i$. Hence there are exactly two ground states,
$+^6$ and $-^6$, the two coherent rim orientations **[Exact]**.

The complete pin-compatible local-state tables establish that no combination
of individually blocked entries is cheaper. The single-slice display above
explains the ground states but, by itself, would not prove global optimality.
This distinction matters away from the leader.

The six selected slices hit each of the legs $A,B,C$ exactly twice. For the
canonical leader their entry values are

$$
\{A_{11},A_{22},B_{12},B_{21},C_{12},C_{21}\}
$$

in either orientation, although the $(g,L,e)$ slots are disjoint. Reversing
orientation changes two entry slots at each rim gadget, producing the
weight-12 XOR from §5.2. The order-4 stabilizer
$\operatorname{Stab}_{G16}(W)$ acts on the rim by identity, half-turn, and
two reflections; a reflection interchanges the two minimizers. They form one
word-stabilizer orbit **[Exact]**.

### 6.3 Sound relaxations and computation

The single-slice quantity “maximum junk mass on a pin-free slice” is a useful
leader visualization, not a general lower-bound theorem. Pin-blocked flips
may occur in pin-preserving combinations. A sound local relaxation must be
derived from the full table (20), for example by maximizing the number of
negative junk occurrences per unit local cost over all pin-compatible flat
states.

Equation (21) is a binary factor graph on $\Gamma_W$, with parallel cells
retained. Gaussian elimination decides feasibility in polynomial time, but
exact $\beta_\sigma$ is a minimum-weight solution, hence a coset-leader
problem and is NP-hard for unrestricted linear systems. It is cheap when the
kernel is small or the factor graph has bounded treewidth. A
tree-decomposition dynamic program can compute
feasibility, the budget, minimizer count, and full enumerator together while
quotienting the two term gauges locally.

At a leader the sign solution is an affine coset of a binary $[36,17]$
kernel code. MacWilliams/Krawtchouk tools apply to its homogeneous kernel,
with the usual affine-coset guard. The more revealing decomposition is the
sum of eight gauge-fiber partition functions from §5.2.

---

## 7. The general clean locus: evidence and obstructions

### 7.1 Seed anatomy does not predict completion

The 64 seeds split under $G16$ as follows **[Exact]**. The signature records
profile, distinct/blocked slices per leg, $\kappa$, and existence of a pure
junk flip.

| orbit size | profile | signature summary | completing? |
|---:|---:|---|---|
| 4 | 222 | $(2,2,2)$ distinct, all blocked, $\kappa=2$, no pure flip | yes |
| 4 | 222 | identical signature | no |
| 8 | 222 | $(2,2,2)$, all blocked | no |
| $4+8+8+8+8$ | 222 | one leg $(2,1)$; pure flip exists | no |
| 8 | 122 | $\kappa=1$, blocked | no |
| 4 | 221 | $\kappa=1$, blocked | no |

The rows now account for all 64 seeds; the completing orbit is
$\{666,677,767,776\}$. It has a non-completing four-orbit twin with the same
local signature. Slice/co-slice data are therefore word-level scoring
features, not safe per-column filters.

### 7.2 Shift census and the $U_2$ conjecture

Weight-three atoms shift a leader to another GF(2)-valid word. The following
bounded census classifies shifted words as clean/dirty and solves the clean
sign systems **[Comp]**:

| sample | distinct words | clean | sign-infeasible | computed budgets |
|---|---:|---:|---:|---:|
| leader $\triangle$ one atom, exhaustive | 12,000 | 2,184 | 0 | $6:96/96$ |
| leader $\triangle$ two atoms, 20k sampled pairs | 79,784 | 2,060 | 0 | — |
| leader 0 $\triangle$ 2–5 atoms, 40k samples | 39,990 | 317 | 0 | — |

The exhaustive one-atom and 40k wide samples overlap in 20 words, six clean;
the 20k double-atom and wide samples overlap in 40 words, none clean; all
other intersections are empty. Thus no infeasible example appeared among
4,555 distinct clean words (4,561 clean observations). The clean fraction
also falls rapidly away from a leader as higher multiplicities accumulate.
This motivates but does not prove:

> **Conjecture [Open].** Every clean GF(2)-presentation word in $U_2$ is
> $\{\pm1\}$-signable.

The proof or counterexample search should classify minimal charged
dependencies (9), preferably in edge-orientation coordinates. A capacity-zero
subsystem in which every gadget exposes one interface bit reduces to the
antiferromagnetic equation on an interface graph. The all-ones demand is a
coboundary exactly when that graph is bipartite, so an odd cycle gives an
explicit charged dependency. This is a useful obstruction family, not a
claim that every obstruction is an odd graph cycle.

At a leader, $\ker M_W^{\mathsf T}$ is one-dimensional and generated modulo
2 by the all-ones vector on its 20 cells. It evaluates on the demand as the
even junk count $12$, so the leader is feasible **[Exact]**. The two rim
orientation covers themselves exist for a cycle of either parity; the
relevant parity lives in row-dependency evaluation, not in the cover equation
$x_i=x_{i+1}$.

### 7.3 Two integer lifts of the sign matrix

The same binary matrix admits two integer lifts with different meanings:

1. $M_W^+$ lifts every incidence as $+1$. It is an auxiliary unsigned lift
   of the GF(2) sign equations.
2. $\widetilde M_W$ gives one junk occurrence coefficient $+1$ and the
   other $-1$. It is the character matrix of the actual magnitude torus.

They agree modulo 2 but need not have the same Smith data. For a leader,
$M_W^+$ has rank 19 over $\mathbb Q$ and modulo $2,3,5,7$, Smith form
$1^{19}$, and left nullity one. Its primitive rational left-kernel vector has
all odd entries (including two entries $-3$), reduces to the all-ones binary
dependency, and has integral dot product zero with the demand **[Exact]**.

In the 143 clean stabilizer classes of the bounded one-atom census, the
comparison is **[Comp]** (each listed class is then computed exactly):

| classes | torsion in $M_W^+$ | torsion in $\widetilde M_W$ |
|---:|---:|---:|
| 120 | none | none |
| 23 | one factor 2 | none |

The 23 Smith 2's are therefore Bockstein data of the auxiliary unsigned
lift, not 2-primary components of the clean realization torus. They do not
define a $\mathbb Z_4$ sign code or Lee-weight theory. Such a theory would
need an explicit $\mathbb Z_4$ lift or Gray map and a closure proof; the map
$x\mapsto2x$ would in any case double Lee weight.

Saturation also has a directional guard. If $\operatorname{im}M_W^+$ is
saturated, then rational consistency of the integer right-hand side implies
integral consistency. Saturation alone does **not** imply that consistency
modulo two forces rational consistency; the fixed right-hand side must still
annihilate every rational left dependency.

### 7.4 Why $F_7$ is not the sign obstruction

Signability is the pointed affine membership problem

$$
b_W\in\operatorname{im}_{\mathbb F_2}M_W. \tag{22}
$$

Its certificates are charged row dependencies (9). Regularity of the
homogeneous column matroid neither guarantees nor prevents membership of a
particular $b_W$. An $F_7/F_7^*$ minor is therefore not a universal
frustration witness.

There is also a ground-set mismatch: columns of $M_W$ are form-entry slices,
not gadget boxes. The certified $F_7$ minor in theory-2 lives in the global
1,000-column gadget matroid $M(\varepsilon)$. No deletion, contraction, or
chain map from that matroid to a word-local entry-slice matrix has been
constructed. Calling seven boxes in a word a Fano configuration would not
address (22).

The recorded global representatives
$\{0,11,44,101,404,441,444\}$ are disjoint from the displayed Strassen word
and from three of the four leaders; the fourth leader
$\{155,288,404,541,767,892,939\}$ contains 404. This is provenance, not a
structural avoidance theorem.

### 7.5 Do not infer maps from equal dimensions or counts

The fixed-section defect $\mathcal H_{G16}\subseteq S^{G16}$ is represented
on gadget words. A frustration class and an integral left-kernel vector are
represented on tensor cells. The $H_{\rm fld}$ invariant is a tangent vector
in coefficient space. Restriction of supports does not define a map among
them; an identification needs explicit differentials and a commuting chain
map. The matching dimension six is currently numerology.

The cohomological coefficient systems also matter. The word-level pair
groupoid in theory-2 §7.2 is contractible, while
$H^1(K(S,1);\mathbb Z)=\operatorname{Hom}(S,\mathbb Z)=0$ for its
2-torsion group $S$. Word frustration instead lives over $\mathbb F_2$ in
the fixed word's cell-incidence complex. The orbit-level fixed-section
defect
$S^{G16}/\partial(A^{G16})\cong\mathbb F_2^6$, with its weight-28
leader-XOR witness, is another $\mathbb F_2$ object one filtration higher,
but it is only an analogy until a chain map connects the modules.

Likewise, the nine weight-three atoms through a gadget and the nine cover-one
choices through a fixed seed port count different incidence relations. The
goal-cube model does not canonically identify them. The exhaustion quotient's
dimension 12 and the leader's 12 junk edges are also only a numerical
coincidence until a map is supplied.

---

## 8. Search and compiler placement

### 8.1 Corrected constraint ladder

| layer | content | compiler placement |
|---|---|---|
| L0 | syndrome parity $Hx=\Phi$ | existing decoder |
| L1 | goal 1-fold and junk 2-fold cleanliness | incremental coverage bookkeeping |
| L2 | pins, slice anatomy, $\kappa$, and relaxations of the local cost table | column/branch annotations and scoring only |
| L3 | flat occurrence feasibility and $\beta_\sigma$ | exact gate for completed clean words; inconsistency emits a charged-dependency certificate |
| L3.5 | magnitude equations | automatic witness exists on clean words; live only on dirty/border branches |
| L4 | realized circuit cost and deformation theory | deferred verification/optimization layer |

Routing is

$$
\text{clean}\longrightarrow\text{L3}\longrightarrow\{\pm1\}\text{ witness},
\qquad
\text{dirty}\longrightarrow\texttt{u3_lift.py}.
$$

L2 must not reject a column, as the seed twin census and combined blocked
flips show. L3 infeasibility is stronger: on a clean support it proves
rational unliftability.

### 8.2 Exact annotations for $U_3$

For a profile histogram $h$, the unreduced number of local rectangle rows is

$$
h_{122}+h_{212}+h_{221}+4h_{222}. \tag{23}
$$

Dependencies among these rows are handled during elimination. The useful E2
record for each column is:

1. goal-incidence type and goal pins;
2. junk-cell incidence list;
3. local rectangle matrix and curvature codimension;
4. full local cost table $c_g$ modulo the two term gauges.

These data feed feasibility, budget, and treewidth optimization in one pass.
For weight-23 search, allocate them only after the branch has
$q_{\rm goal}=0$; activate L3 only once junk cleanliness is known.

### 8.3 Incremental automaton and closure guard

The completion automaton may maintain:

- per-cell counters $0,1,2,\text{dirty}$;
- reduced edge-orientation/flatness state for cells proven closed;
- local cost messages or a sound relaxation for committed gadgets.

A cell is closed only when the compiler proves that no remaining candidate
column can touch it. Merely reaching multiplicity two is insufficient: a
later third cover would make the branch dirty rather than inconsistent.

Once genuinely closed, an inconsistent subsystem remains inconsistent under
completion **[T]**. A partial budget computed on closed factors is an
admissible lower bound because every full solution restricts to a partial
solution. These statements establish soundness, not a width theorem. The
actual performance parameter is the treewidth of the reduced factor graph;
it must be measured under the planned column orderings.

### 8.4 Symmetry reduction in atom censuses

The 3,000 weight-three atoms form 226 $G16$ orbits, with orbit-size strata
$\{4{:}8,8{:}65,16{:}153\}$ **[Exact]**. For a fixed leader, however, 84 of
those 226 orbits mix clean/sign/budget classifications because $G16$ moves
the leader. The correct group is the word stabilizer. Since
$|\operatorname{Stab}_{G16}(W)|=4$, it has 776 atom orbits with strata
$\{1{:}4,2{:}46,4{:}726\}$, and classification is constant on all 776
**[Exact]**.

Thus the one-atom control census reduces from 3,000 to 776 probes per leader.
The 96 computed budget-six shifts are six size-four stabilizer orbits per
leader, hence $24\times4=96$. When both word and atom move, use the full
group on pairs; when the word is fixed, use its stabilizer.

The hinge theorem says every weight-four atom is an XOR of two weight-three
atoms at an external hinge in the unfiltered word complex (the verifier also
spot-checks 400/400). It therefore places every weight-four single-atom
endpoint in the two-atom endpoint census. It does **not** replace a
weight-four transition by two clean signed transitions automatically: the
intermediate word can be dirty.

---

## 9. Realizations, rigidity, and grounded Gram data

### 9.1 The clean realization torus

Although a unit-magnitude witness always exists, magnitudes are not a
zero-dimensional space. After choosing a clean signed realization, let
$\widetilde M_W$ be the oriented integer character matrix: a goal row has
$+1$ on its single occurrence's three entries, while a junk row has $+1$ on
the three entries of one occurrence and $-1$ on the three entries of the
other. The magnitude equations define the kernel torus of this character
map.

At a leader,

$$
\operatorname{SNF}(\widetilde M_W)=1^{19}. \tag{24}
$$

Its support-fixed realization space is therefore a torsor under a connected
split 17-dimensional algebraic torus **[Exact+T]**. Continuous term gauges
provide 14 dimensions. Relative diagonal sandwiches provide three more, and
their sum already has dimension 17; hence they are the entire torus.

This is the precise bridge to the leader calculation $T^1=0$ in theory-2.
The 17 support-preserving tangent directions are all declared equivalences
(14 term gauges and 3 relative diagonal sandwiches), while the other six
directions of the 23-dimensional orbit tangent change the sparse support.
The quotient is tangent-isolated. The earlier explanation that a
first-order deformation cannot move a $\{\pm1\}$ entry was false: the
magnitude torus gives continuous motion through every unit point.

### 9.2 The grounded-Laplacian theorem

Let $A_\Gamma$ and $D_\Gamma$ be the weighted adjacency and degree matrices
of the clean multigraph $\Gamma_W$, and put
$P=\operatorname{diag}(p_g)$ for the goal-pin counts. Every junk cell has
opposite occurrence signs and every goal occurrence has sign $+1$. Therefore
for every clean signable word **[T]**

$$
\boxed{L^\pm(W)=D_\Gamma-A_\Gamma+P
=\Delta(\Gamma_W)+P,} \tag{25}
$$

whereas the unsigned support Gram is

$$
L(W)=D_\Gamma+A_\Gamma+P. \tag{26}
$$

Parallel junk cells simply contribute their multiplicity. Formula (25) is
independent of the chosen sign solution; it is a clean-incidence invariant,
not a framing on the sign coset.

At a leader,

$$
L^\pm=\Delta(W_7)+\operatorname{diag}(2,1,1,1,1,1,1),
$$

with

$$
\det L^\pm=13{,}500,
\qquad
\operatorname{SNF}(L^\pm)=(1,1,1,1,5,15,180),
\qquad
\tau(W_7)=320. \tag{27}
$$

The matrix-forest theorem interprets the determinant as the number of rooted
spanning forests of the weighted meet multigraph, with root choices weighted
by pins. In particular,

$$
\det L^\pm\ne0
\quad\Longleftrightarrow\quad
\text{every component of }\Gamma_W\text{ contains a goal pin}. \tag{28}
$$

An unpinned component realizes zero and can be deleted from a minimal clean
presentation. This connects the Gram determinant directly to essentiality.

The safe cokernel interpretation is the grounded-forest group. A Goeritz or
Fox-coloring interpretation requires an independently verified checkerboard
diagram having (25) as its Goeritz form.

---

## 10. Signed transitions and the two budgets

### 10.1 Atom-lift transport is a correspondence

Theory-2 verifies exact signed integer lifts for all 34,500 atoms. If a clean
word $W$ has a signed realization $x$ and a signed lift of atom $A$
anti-matches $x$ on $W\cap A$, deleting those matched terms and inserting
the terms on $A\setminus W$ gives an exact signed realization of
$W\triangle A$ **[T]**.

Over the graph of clean words, attach to $W$ its gauge-quotiented set of flat
occurrence signings. Each signed atom lift defines a relation between the
fibers at $W$ and $W\triangle A$ when the overlap signs anti-match. This is a
**signed transition correspondence**, not yet a function or cover: an atom
may have several lifts, a word may have several sign classes, and some pairs
may fail to match.

This correspondence is the common home for atom transport, clean-word paths,
fiber energy, and possible holonomy. Only after edge relations are proved
bijective may it be called a local system or covering space.

### 10.2 $\beta_{\rm path}$ and $\beta_\sigma$ are different invariants

| | $\beta_{\rm path}$ (theory-2 §7.3) | $\beta_\sigma$ |
|---|---|---|
| object | atom paths in the word-weight filtration | signings of one fixed support word |
| definition | $\min_p\max_t\operatorname{wt}(p_t)$ | minimum entry Hamming weight in an affine sign coset |
| current values | $8\le\beta_{\rm path}\le15$ | 6 at the leaders |
| ambient object | gadget-word complex with atoms as edges | signed-incidence fiber over one word |

No identity is asserted. A clean-restricted atom path would carry signed
fibers and could relate base barrier to fiber energy, but such paths may not
exist at the same barrier. The junk-buffer profile $(6,2,7)$ is a concrete
place to measure the interaction.

### 10.3 Non-functorial operations

Complementation is an L0 symmetry of $U_2$, but the complement of a clean
word has multiplicity 63 on its former goal cells and 62 or 64 on junk
cells. It is maximally dirty. Thus the clean locus is not complement-stable,
and no palindromy of the $\beta_\sigma$ distribution follows from the global
coset palindromy.

The clean locus is also not closed under Kronecker products: a junk cell
that is 2-fold in each factor becomes 4-fold in the product. The support-Gram
identity $L(W\otimes W')=L(W)\otimes L(W')$ survives, but the clean budget
formula does not yield a cabling law. A monoidal theory must first handle
higher-multiplicity cancellation blocks.

---

## 11. Secondary topology: established scope

The exact algebra supports a sharply bounded topological program.

Established:

- `wiring_diagram.py` constructs a presentation-relative virtual wiring
  object with 12 crossings for Strassen;
- those crossings are the 12 clean junk cells and hence the 12 edges of the
  goal-incidence cube;
- the graph overlay in (14) has orientable genus one;
- the signed support Gram is the grounded Laplacian (25), with the
  determinant and Smith data in (27).

Not established:

- that the six square faces of the abstract goal cube are faces of the
  virtual wiring rotation system;
- that identifying the seed diagonal or adding mirror chords performs a
  topological smoothing rather than only a graph operation;
- that $L^\pm$ is a Goeritz form for the constructed diagram;
- a Reidemeister interpretation of atom moves;
- Fox-coloring, Arf, writhe, unknotting, or cabling invariants descending to
  algorithm equivalence.

The abstract cube surface with antipodal points identified is a pinched
sphere of Euler characteristic one, but (11) proves only the quotient of its
1-skeleton. A surface theorem needs face attachments and a compatible
rotation system exported from the actual wiring diagram.

The immediate finite experiment is therefore to construct the virtual
diagram for each of the eight gauge-quotient occurrence signings, quotient
its data by the three diagonal sandwich signs, and test whether the two
budget-minimal classes remain distinguished under legal diagram
equivalences. This has a defined input and falsification condition; an Arf
form on the raw 17-dimensional kernel does not.

---

## 12. Program

The experiments are ordered so that exact local data are reused rather than
recomputed by separate sign, budget, and topology passes.

1. **E1 — calibration, complete.** Reproduce all four leader systems,
   occurrence ranks, gauge/sandwich decomposition, cube quotient, eight
   essential classes, local cost ground states, oriented Smith form, and
   grounded Gram data with `sign_budget.py` and
   `theory3_extend_check.py`.
2. **E2 — compile $U_3$ signed-incidence statics.** For every relevant
   column, emit pins, junk incidence, rectangle rows/codimension, and the
   gauge-quotiented local cost table (23). Join this with the existing
   $N_0,N_1,N_2$ profiles.
3. **E3 — settle the $U_2$ clean conjecture.** Exhaust clean word classes
   beyond the current shift radius using stabilizer orbits and reduced
   edge-orientation systems. Extract support-minimal charged dependencies
   for every failure. Do not prioritize auxiliary Smith 2's or homogeneous
   $F_7$ minors absent a measured correlation with the affine demand.
4. **E4 — search the correct $U_3$ branch.** Start with
   $q_{\rm goal}=0$, including clean $z>0$ strata, and impose junk
   cleanliness on completed candidates. Search the weight-26
   Strassen-corner/naive-fringe family, atom neighborhoods, and plan-6
   compiler output for the first charged flatness obstruction. Route
   $q_{\rm goal}>0$ and other dirty candidates to `u3_lift.py`.
5. **E5 — measure factor-graph width.** Compare entry-variable elimination
   with the reduced edge-orientation/treewidth dynamic program. Record
   feasibility, $\beta_\sigma$, ground-state count, enumerator, and state
   width together. Only compiler-proven closed cells may emit permanent
   equations.
6. **E6 — replay atom lifts.** Against the 776 stabilizer classes per
   leader, test which of the known signed atom lifts anti-match each of the
   eight occurrence classes. This measures whether the transition relations
   are total, functional, or bijective and identifies any genuine holonomy.
7. **E7 — compare fiber energy with path barrier.** Replay the
   $\beta_{\rm path}$ witnesses while recording cleanliness and
   $\beta_\sigma$. Keep the hinge filtration guard: a two-step replacement
   is usable only if its intermediate word remains in the chosen domain.
8. **E8 — topology only after rotation systems.** Export the actual virtual
   wiring rotations for the eight leader occurrence classes and compare them
   with the quotient-cube rotations. Compute Goeritz or quadratic data only
   if that comparison supplies the missing diagram theorem.

---

## 13. Claim table

| # | statement | status |
|---:|---|---|
| 1 | Clean rational liftability is equivalent to GF(2) signability; a sign solution is an exact $\{\pm1\}$ realization, and sign-infeasibility certifies no rational lift on that support. | [T] |
| 2 | $M_W=Q_WB_W$ and $\ker B_W\cong\mathbb F_2^{2|W|}$. | [T] |
| 3 | Local occurrence signs are exactly additively separable/rectangle-flat; cap-2 curvature codimensions are $0,0,0,1,0,1,1,4$. | [T] |
| 4 | A clean word gives a pinned weighted multigraph; partial linearity is the simple-graph subcase. The word $\{8,38,55,68,388,424,542,677,891,919\}$ is a clean 2-cell-meet counterexample. | [T+Exact] |
| 5 | Reduced clean feasibility uses one orientation bit per junk cell plus local flatness; failure is certified by $y\in\ker M_W^{\mathsf T}$ with $y\cdot b_W=1$. | [T] |
| 6 | For every leader, the goal-incidence structure is $Q_3$ with one body diagonal contracted: eight goals, 12 cube-edge junk cells, and meet graph $W_7$. | [Exact] |
| 7 | $K=\operatorname{Aut}(Q_3)\cong C_2^3\rtimes S_3\cong C_2\times S_4$; its body-diagonal kernel is central inversion, which swaps rim mirror pairs. | [Exact+T] |
| 8 | Adding the three rim mirror chords gives $K_{3,3}$, and retaining the seed gives apex$+K_{3,3}$; the operand cube remains a distinct object. | [T] |
| 9 | Leader ranks are $\operatorname{rank}B=22$, $\dim\ker B=14$, $\operatorname{rank}M=19$, and $\dim\ker M=17$. | [Exact] |
| 10 | The leader sign kernel is exactly term gauges plus diagonal sandwich signs; the gauge quotient has dimension three. | [Exact+T] |
| 11 | There are eight gauge-quotient occurrence classes: two have minimum entry weight 6 with one minimizer per fiber; six have minimum 8 with eight minimizers per fiber. | [Exact] |
| 12 | The full leader sign coset has the low weight enumerator (18); $\beta_\sigma=6$ with two minimizers, seed weight 0 and rim weight 1 each, giving the $14{+}/6{-}$ corner split. | [Exact] |
| 13 | Complete local-state minimization reduces the leader ground states to the two rim orientations; a stabilizer reflection swaps them and their XOR has weight 12. | [Exact] |
| 14 | The normalized $\lambda$ bipartition holds for the two budget minima, not all eight occurrence classes. | [Exact] |
| 15 | General $\beta_\sigma$ is the local-energy problem (21); a bound based only on one pin-free slice is not sound without the full pin-compatible state table. | [T] |
| 16 | Seed-local slice signatures do not distinguish the completing orbit from a non-completing four-orbit. | [Exact, negative] |
| 17 | The bounded shift census contains 4,555 distinct clean words (4,561 observations) and no sign-infeasible example; 96 computed budgets are all 6. Clean $\Rightarrow$ signable in $U_2$ remains conjectural. | [Comp+Open] |
| 18 | In the bounded 143-class census, unsigned Smith torsion is $120\times\varnothing+23\times(2)$ while every oriented magnitude matrix is torsion-free. | [Comp, with exact per-class computation] |
| 19 | The 23 unsigned Smith 2's do not define realization-torus torsion or a $\mathbb Z_4$/Lee code; saturation alone does not turn mod-2 consistency into rational consistency. | [T+Exact countercheck] |
| 20 | Affine sign obstruction is a charged row dependency, not an $F_7$ condition; no map from global $M(\varepsilon)$ to the word-local entry-slice system is known. | [T+Open map] |
| 21 | At a leader the oriented character matrix has Smith form $1^{19}$; its connected 17-torus is exactly 14 term-gauge plus 3 relative sandwich dimensions, compatible with $T^1=0$. | [Exact+T] |
| 22 | For every clean signable word, $L^\pm=\Delta(\Gamma_W)+P$ and $L=D_\Gamma+A_\Gamma+P$; $L^\pm$ is independent of the signing. | [T] |
| 23 | At a leader, $\det L^\pm=13{,}500$, its Smith factors are $(1,1,1,1,5,15,180)$, and $\tau(W_7)=320$. | [Exact] |
| 24 | $\det L^\pm\ne0$ iff every junk-graph component has a goal pin; an unpinned component is a removable null subalgorithm. | [T] |
| 25 | Goal-clean $U_3$ branches have $q_{\rm goal}=0$; at weight 23, clean strata obey $s=z+4$ and $u=19-2z$. | [T] |
| 26 | The completion automaton may soundly eliminate only compiler-proven closed cells; multiplicity two alone is not closure. Feasibility is polynomial, whereas exact budget remains a coset-leader optimization. | [T] |
| 27 | A fixed leader must be reduced by its order-4 stabilizer: 3,000 atoms become 776 classes; full-$G16$ atom orbits mix classifications in 84 of 226 cases. | [Exact] |
| 28 | Signed atom lifts define a correspondence between gauge-quotiented fibers. The hinge factorization does not automatically preserve a clean intermediate word. | [T] |
| 29 | $\beta_{\rm path}$ and $\beta_\sigma$ live on the base word graph and its sign fibers respectively; no equality is asserted. | [T+Open relation] |
| 30 | The clean locus is stable under neither complement nor Kronecker product; no sign-budget palindromy or clean cabling law follows. | [T] |
| 31 | The grounded-forest interpretation is proved. Goeritz/Fox, Arf, smoothing, Reidemeister, unknotting, and cabling claims await explicit diagram/rotation-system constructions. | [T+Open] |

Cross-file anchors: `sign_budget.py` (leader sign coset and minimizers),
`theory3_extend_check.py` (goal cube, occurrence ranks, gauge/sandwich
decomposition, essential classes, local states, signed and unsigned Smith
censuses, multigraph counterexample, chart action, and grounded data),
`explore_cancel.py` and `explore_signsolve.py` (shift bookkeeping),
`theory2_exact.py` and `gadget_isotropy.py` (chart, leaders, atoms, and
orbits), `lift_check.py` (signed atom lifts), `u3_lift.py` (dirty-word
solver), `exact_linalg.py` (rational/integral linear algebra),
`u3_incidence_proof.md` and `plan-6.md` (branch arithmetic and compiler), and
`theory.md` / `theory-2.md` for the operand cube, meet semilattice, atom
complex, rigidity calculation, and global inverse-representation results.
