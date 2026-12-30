# How conjugation reduces the number of choices after a first reading

[Global Gaussian comparison](conjugate.md) · [Finite sample](global_sample.md) · [Group constructions](socle.md) · [Independent arithmetic](menus.py) · [Data](../../../artifacts/campaign57_pilot/gln_menus.json)

**At ranks two and two, the local price of a disjoint second reading is seven choices. With global characters over a quadratic extension it is five.** A list and its conjugate use the same two global entries, while at a finite sample four unrelated local entries really can occur. The argument for the global price uses the generator obstruction in [the Theory 150 wire work](../../campaign14_wires.md). Here the diagonal it bounds is built from failed Hecke measurements.

## Statement

Let $K/k$ be Galois of degree $d>1$, with group $G$. Use $r\ge1$ independent lists $X_j$ of $a_j\ge1$ unitary Hecke characters of $K$. Write $S=\sum_j a_j$. The input and probe characters come from the same conjugation-stable subgroup containing all finite-order characters. In particular one may take just the finite-order group, the group in [the Gaussian experiment](conjugate.md), or all unitary characters. A row is a tuple of probes $\xi=(\xi_j)$. The row supplies the multiset
\[
 P(\xi)=\prod_j\sum_{g\in G} g(\xi_j X_j)
       =\sum_{\mathbf g\in G^r} c_{\mathbf g} D_{\mathbf g},
 \qquad
 c_{\mathbf g}=\prod_j g_j\xi_j,\qquad
 D_{\mathbf g}=\prod_j g_j X_j.
\]
Addition and product are multiset sum and product, retaining repeated entries. The first reading $U=P(1)$ is unmarked. Install a menu of second rows in advance. After learning $U$, select **one** row. The disjointness rule asks that the marked translates $c_{\mathbf g}U$ of its support be pairwise disjoint. Dividing by the unique matching mark then recovers every $D_{\mathbf g}$, with multiplicities. For one requested cell one can weaken the rule to disjointness of its translate from every rival.

The following counts are exact for this rule. They count **options for the second row**, with two readings actually made. They are not lower bounds against a decoder exploiting overlaps.

| Information supplied by each row | Sharp menu size |
|---|---:|
| One split fibre, freely variable local lists, finite-order marks | $1+dS-r$ |
| $s$ given split fibres, one choice for the whole finite sample | $1+s(dS-r)$ |
| Global lists, for every cyclic $G$ | $1+S$ |
| Global lists, one slot and every finite $G$ | $1+S$ |
| Global lists, several slots and any $G$ admitting the ring representation below | $1+S$ |

All these prices are the same for one requested cell and for all cells. For the finite version assume a requested cell on each counted fibre. The global upper bounds use only finite-order probes. The lower bound $1+S$ holds for every $G$, including those without a known matching construction. For a general group of order $d$, if $p_0$ is the smallest prime divisor of $d$, there is an upper bound
\[
      1+\left\lfloor \frac{(d-1)S}{d(1-1/p_0)}\right\rfloor\le 2S.
\]

The [constructed groups](socle.md) include abelian groups with at most one noncyclic Sylow subgroup, all groups of order eight, odd prime-power groups of class at most two, and finite groups obtained from nilpotent Lie algebras over $\mathbb F_p$ of class less than $p$. The [two-prime calculation](norms.md) gives a different answer. For $C_2^2\times C_3^2$ at ranks three and three the price is eight, and at ranks two and four it is seven. As always the statement concerns an extension with the indicated Galois group. The proof does not need to realize a proposed group over a given field.

## Why these really are data from Hecke observations

For the global model it suffices to be told the Euler polynomials of each assembly at one place above each of cofinitely many completely split $k$-places. In fact the sums of roots suffice. The original assembly is invariant under $G$.

Here is the analytic justification for arbitrary unitary lists. The [meromorphic continuation of Hecke $L$-functions](https://math.mit.edu/~poonen/786/notes.pdf#page=38) gives holomorphy at one for every nontrivial unitary character. The omitted archimedean factors are finite and nonzero there. There is also no zero at one. If $\chi^2\ne1$, apply the Euler logarithm for real $s>1$ to
\[
    \zeta_K(s)^3 |L(s,\chi)|^4 |L(s,\chi^2)|.
\]
Dropping finitely many local factors from all three gives a quantity at least one, since $3+4\cos u+\cos(2u)=2(1+\cos u)^2$. A zero would force the expression to tend to zero. For a nontrivial quadratic character use the quotient of the Dedekind zeta functions of the corresponding quadratic extension and $K$, each with a simple pole. For finite-order lists alone one can instead use character orthogonality and Chebotarev directly.

For a signed difference of lists with distinct characters $\chi_i$ and multiplicity differences $n_i$, put $a(P)=\sum n_i\chi_i(P)$ outside the exceptional set. Euler logarithms, bounded prime powers of exponent at least two and the preceding nonvanishing give
\[
  \sum_P |a(P)|^2 (NP)^{-s}
   =\left(\sum_i n_i^2\right)\log\frac1{s-1}+O(1).
\]
Outside finitely many ramified places, $K$-places over nonsplit primes have relative residue degree at least two and hence contribute a bounded amount. Equality on the cofinite split set forces every $n_i=0$. This is an identification argument. It does not give an effective bound on prime samples.

## Finite local data in any number of slots

For $r=2$ see the [detailed construction and global lift](global_sample.md). Here is the full argument in any arity.

**One requested cell.** With fixed rows, even allowing arbitrary decoding, the cost is exactly $r+1$ on a finite sample. Apply the same phase to each of the $r$ selected positions in their respective slots. Each power moment of the reading is polynomial of degree at most $r$ in the phase raised to that power. Its leading coefficient is the moment of the desired cell. Interpolate at powers $0,\ldots,r$ of a primitive prime-order phase with prime larger than $r$ and the total size, then use Newton identities. For the converse assign each of at most $r$ fixed rows its own slot. In that slot cancel that row's probe by its inverse and prescribe a complete $d$-cycle of roots at the siblings, repeating at each position to give the rank. Use identical entries within each remaining position. Rotate one entire slot by a primitive $d$th root on this fibre alone. Every row sees a complete orbit in some factor, so all rows agree and every cell changes. The [finite character construction](global_sample.md#from-root-of-unity-lists-to-global-packets) supplies genuine global inputs for this obstruction, with data disclosed only on the sample.

**Full ordered recovery with feedback.** Use base-$d$ codes $\sum_{j=1}^r i_j d^{j-1}$ for positions $0\le i_j<d$. The first support on a fibre is the product of $r$ lists of lengths $da_j$. Every ratio of two elements is a monomial in $m=\sum_j(da_j-1)$ variables, after fixing one reference entry per slot. Each block of its exponent row is a difference of two coordinate vectors with the reference column omitted. The argument in [the two-slot proof](global_sample.md#the-sharp-disjointness-menu) applies. Replace the binomial bound on minors by the multinomial bound $C=m!/\prod_j(da_j-1)!$ via Laplace expansion across the $r$ blocks. Either choose distinct sufficiently large prime orders or use the following common order.

Let $W=d^r-1$, $H=CW$, $L=sm+1$, $b_l=(H+1)^l$ for $0\le l<L$. Use row exponents $b_l$ times the codes and order $q=(H+1)^L$. It can be composite. A dependence among $m+1$ failures on one fibre would give $\sum_l n_l\Delta_l b_l=0\bmod q$, with $|n_l|\le C$, at least one nonzero, and $1\le|\Delta_l|\le W$. The largest nonzero term dominates the others and the sum has absolute value below $q$. Thus each fibre rejects at most $m$ choices. This menu uses powers of **one** preinstalled character. For the converse put one reference at one in each slot. Set each of the other $m$ individual entries on that fibre to a ratio of a desired mark and a rival mark for a different assigned row. This forces an overlap for each row and gives the asserted lower bound.

## The global argument

**The converse.** In any menu of at most $S$ rows assign a distinct individual input entry to each row. Give it the probe character of that row in that slot. Vary only the corresponding group coordinate of a desired cell. Either the two marks agree, or the ratio of these marks is a ratio of elements in $U$, using just the assigned entry. Either defeats disjointness. This is why the allowed class of inputs matters.

**Independent tests inside the character group.** Choose a rational prime $p$. For each row and each slot choose a separate auxiliary orbit of split places and a local unit $u$ of exact order $p$ at its representative, viewed as an idele supported there. Rational primes splitting completely in a normal closure of $K(\zeta_p)$ supply arbitrarily many such orbits away from $p$. The cyclic residue multiplicative group has a character taking the prescribed primitive value on the reduction of $u$. Its order can exceed $p$. Inflate and extend by one on a uniformizer. The [finite prescription in the clone](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/GaloisRepresentations/SolubleArtin/PrescribedCharacters.lean#L24-L38) gives a global character for each row and slot with this local component at its own representative and trivial components at all other tagged places, including siblings. The tags may be ramified. They are auxiliary tests on **characters**, outside the cofinite set at which Euler readings are used.

Use the left action $(g\chi)(x)=\chi(g^{-1}x)$. With $\ell:\mu_p\to\mathbb F_p$ the additive exponent in the chosen root, define
\[
     E_u(\chi)=\sum_{g\in G}\ell(\chi(gu))\,g \ \in\mathbb F_p[G].
\]
Then $E_u(g\chi)=g E_u(\chi)$, products go to sums, and the prescribed probes have values one in the group algebra on their own tests and zero on all the others. Several choices of $p$ can be used at once by prescribing all their orbits simultaneously.

**From failures to a diagonal.** A failure in row $l$ exhibits two different tuples with intersecting translates. Take one equality of characters witnessing that intersection. Use additive notation for characters in this paragraph. Its left side is a difference of two choices of an entry and a conjugating element in every slot. Thus
\[
  \sum_{j=1}^{S} D_{lj}x_j=\sum_i(g_{li}-h_{li})\xi_{li},\qquad D_{lj}\in\mathbb Z[G].
\]
Here $x_j$ enumerates all independent input entries, $g_l,h_l$ are the two tuples of marks, and $\xi_{li}$ are the probes. The two sides can be ordered to give the displayed signs. Choose one coordinate $i_l$ with $g_{li_l}\ne h_{li_l}$. Apply the corresponding tagged test as column $l$ to **every** failed equality. For $b$ failed rows we get
\[
    D Z = \operatorname{diag}(g_{li_l}-h_{li_l})_{l=1}^b
            \quad\text{over }\mathbb F_p[G],
\]
where $D$ has $S$ columns. The zeros off the diagonal come from the tags. They impose no restrictions on the inputs. Arbitrary future use of repeated entries or coincidences among conjugates is allowed.

**The wire bound.** Take a representation of $G$ by $n\times n$ matrices over $R=\mathbb F_q[t]/(t^N)$, where $q$ is a power of $p$. Assume for each $g\ne h$ that the image of $\rho(g)-\rho(h)$ contains $t^{N-1}R^n$. This is the socle, the vectors killed by $t$. Apply the representation to the matrix identity. The image of the right side contains a socle of dimension $nb$. But the image of the left side lies inside the image of $D$, which is generated by at most $nS$ elements over $R$. For this finite-dimensional image $M$, rank-nullity for multiplication by $t$ gives $\dim\ker(t|_M)=\dim M/tM\le nS$. Hence $b\le S$. This is exactly the generator argument from integral wire recovery, with values in a new ring. It makes no division by a nonunit.

Every cyclic group has such a representation. Choose $p$ prime to $d$ and a finite field containing a primitive $d$th root. The scalar faithful representation works with $N=1$. The [other constructions](socle.md) explain why passing to a ring makes a difference. For arbitrary $G$ use instead a field of characteristic prime to $d$ and the augmentation summand of the regular representation. A difference of group elements acts there with rank $d(1-1/o)$ where $o$ is the order of their ratio. Count the cycles on the regular basis and discard the invariant line. Summing these ranks over the failed rows proves the general bound.

## A graph proof for one slot and every group

For $r=1$ the failure equations have another interpretation. Use the independent tags above. Draw one edge per failed row between the two input entries used in its witness, with loops allowed. The equation on an oriented edge can be written
\[
   x_v = a_e x_u + (g_e-h_e)\xi_e
\]
after translation by a group element, with $g_e\ne h_e$. Here $a_e$ is a group element acting on the character. The identity of the desired and competing cells only affects $g_e,h_e$.

If the edge count exceeds $S$, some connected component has at least two edges outside a spanning tree. Evaluate at the tag of one such edge. The tree relations now express every variable by a translate of a single $f\in\mathbb F_p[G]$. The chosen extra edge gives $(a-1)f=\delta_s-\delta_t$ for distinct basis elements. The second gives $(b-1)f=0$. Both $a,b$ are nonidentity. For $b$ this follows by evaluating the same equations at the second tag, where its own right side is nonzero. They cannot be equal.

Consider the orbits of left multiplication by the subgroup generated by $a,b$. The coefficients of $(a-1)f$ sum to zero on each orbit, so $s,t$ lie in one orbit. On this orbit $f$ is invariant under $b$ and changes along exactly two directed $a$ edges. A nontrivial level set of $f$ must have an entering and a leaving $a$ edge and thus exactly one of each. It has no $b$ boundary.

For completeness the directed graph of two distinct nonidentity generators of a finite group admits no such cut. It is strongly connected with equal in- and out-degrees. Choose a shore with one outgoing edge of smallest size, of size at most half by complementation. Right translations preserve the graph. Two intersecting translates must coincide by submodularity of outgoing edge count, since both the intersection and the union are nonempty proper sets. A translate containing the identity is therefore a subgroup. Each generator outside it contributes its entire cardinality in outgoing edges. A cut of size one would require a subgroup of order one with just one generator outside, impossible. This proves $b_{\rm failed}\le S$ for every $G$.

## What transfers back

A single legal choice for all observations costs less here than fitting independent choices to the entries at each place. The gain comes from using the relation between the **input characters** before enumerating bad choices. In return the group-ring factorization gives a wire lower bound on the number of inputs needed to defeat a prescribed list of probes. This differs from a lower bound on how many independent values of the answer can be reconstructed by arbitrary algorithms. The disjointness rule is a testable restriction on the decoder. [Changing the admissible probes](probe_space.md) changes the answer again.

The proof is for products of lists of Hecke characters. Higher-rank cuspidal local components do not have this global decomposition into independent rank-one characters in general. No step derives general automorphic tensor transfer. The [cyclic argument in the source](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/HeckeCharacterAction.lean#L360-L405) motivated the observation model. It uses two slots and broader inputs.
