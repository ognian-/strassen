# Actual global inputs, finite observations and the value of feedback

[Fixed costs](siblings.md) · [One mark](sumsets.md) · [The global question in degree two](conjugate.md) · [Program](global_sample.py) · [Data](../../../artifacts/campaign57_pilot/gln_global_sample.json)

A closure under conjugation imposes real constraints on a proposed counterexample in the Langlands comparison. An obstruction on arbitrary scalar arrays has to survive product structure, positivity, all moments and the passage to global inputs. For a finite sample there is a way through all four tests. There is also a sharp change when the observer can adapt.

## What is available to the observer?

Let $K/k$ be Galois of degree $d\ge2$ in a number-field tower $F\le k\le K$. Fix a finite nonempty collection of completely split good $k$-places. The source [cyclic step](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/HeckeCharacterAction.lean#L360-L405) has prime degree. We only need the transitive simultaneous relabelling of both slots by the Galois group. Protect **all** the finite $K$-places above the underlying $F$-places, in accordance with [the twist condition](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/HeckeCharacterAction.lean#L178-L184). Use input and probe characters unramified throughout this set.

For each sampled $k$-place $v$ and each pair of global unitary probes $(u,v')$, the observer receives the multiset
\[
  \left(\sum_{i=0}^{d-1} u_i X_i\right)\otimes
  \left(\sum_{j=0}^{d-1} v'_j Y_j\right).
\]
Here $i,j$ index actual $K$-places over $v$. The scalars are the two local uniformizer values. The lists are Satake multisets of two global unitary isobaric inputs of ranks $a,b>0$. Multiset sum preserves multiplicities and $\otimes$ takes all products. The same row at another sibling permutes both lists by [the inverse place action](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/HeckeCharacterAction.lean#L87-L110). The observer gets no additional labels this way. Assume the lists have the stated lengths and nonzero entries. The objective is to obtain $X_i\otimes Y_i$ for specified positions in the sample. No global class, components at unsampled places or additional single-slot packets are disclosed.

**Results.** For at least one requested position the following hold.

* For one requested position per sampled fibre, even for one arbitrary ordered cell selected by marking the two slots separately, **three fixed rows** are necessary and sufficient at every pair of positive ranks. Failure of two holds even for two sums of rank-one characters, and applies to arbitrary unitary probes. It changes every diagonal on one fibre.
* For $k_0$ positions in a fibre, the [fixed costs](siblings.md#1-the-local-observation-and-the-answer) $2k_0+1$ for $k_0<d$, $2d$ for $k_0=d\ge3$, and three for $k_0=d=2$ remain sharp at sufficiently large ranks **with global inputs**. For several fibres with the same ranks take the maximum required cost. The numbers count packet evaluations.
* **Two adaptive rows** suffice to recover even the entire ordered array at every sampled fibre simultaneously. One always fails. For a decoder that requires all translates of the first observation by distinct marks to be disjoint, the smallest advance menu of finite-order second rows has size
\[
              1+\sum_{v}\bigl(da+db-2\bigr).
\]
Here the sum runs over the requested fibres and the first row is the identity. The same price suffices for full ordered recovery and for diagonal recovery alone.

These are results of the review derived on paper. The finite controls below check the arithmetic. The source gives the character prescription and the rank-one dictionary.

## From root-of-unity lists to global packets

At each $K$-place of the protected set, prescribe two lists of roots of unity of lengths $a,b$. They may be different at each place. Enumerate the lists independently. For the $j$th entry of one slot prescribe the unramified character with that value on a uniformizer, simultaneously at all protected places. Prescribe the trivial tag at the remaining protected places. This specifies nothing outside the finite protected set. The [local construction](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/GroupRingCancellation.lean#L1429-L1447) and [global finite-order prescription](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/GaloisRepresentations/SolubleArtin/PrescribedCharacters.lean#L24-L38) give one finite-order unitary Hecke character per entry.

Take the isobaric sum of the corresponding $\mathrm{GL}_1$ forms. The ingredients are [unitarity](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SystemsOfForms/DimensionOnePowers.lean#L16-L19), [sphericality](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/EllipticCurves/ComplexMultiplication/UnitaryHalfTwist.lean#L152-L153), [the exact singleton including the choice of uniformizer](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/GaloisRepresentations/SolubleArtin/ArtinOverTowers.lean#L68-L70) and [the multiset definitions of rank, unitary, spherical and Satake](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L6018-L6040). Hence these are genuine global isobaric inputs. The row outputs for these examples can themselves be formed by summing all products of the conjugate twisted rank-one characters. This avoids assuming a general tensor transfer for the examples.

The hard [positive lists](siblings.md#5-from-a-scalar-collision-to-identical-full-multisets) for finite-order probes are already of this form. Use them on a single hard fibre and identical values in both candidates on the other fibres. Thus the same lower bound holds with both ranks at least $B_h$ there, for $h=\min(d,k_0+1)$. In particular the five-reading collision at ranks 112 and 16 is realizable by four global input sums for that panel. The more general [one-character obstruction](sumsets.md) for arbitrary independent cells does not assert such a tensor realization.

## Two fixed queries fail at every rank

Work on one requested fibre. Write the two rows as $(u,v')$ and $(s,t)$. Fix a primitive $d$th root $\eta$. At sibling $i$ repeat $u_i^{-1}\eta^i$ exactly $a$ times for the left input and $t_i^{-1}\eta^i$ exactly $b$ times for the right input. In the second candidate multiply the entire right input by $\eta$ on this fibre alone.

The first row sees a complete $\eta$-orbit on the left. The second row sees a complete orbit on the right. Their product lists are therefore unchanged by this modification. Every diagonal is a positive number of copies of one nonzero entry and changes. Even when the original probes have infinite order these prescriptions are realized by the inverse first left and inverse second right characters multiplied by finite-order tags. Prescribe identical tags off this fibre. The [single-target interpolation](diagonal.md) supplies the three-row upper bound.

## Infinite-order marks in the general lower bound

The following two steps keep the threshold uniform over all unitary panels. The second increases the sufficient ranks to $h(B_h-2)+2$ on each side.

**Local labels.** In the hard fibre take the subgroup $\Gamma$ of the circle generated by $\mu_6$ and **all** entries of both slots of every probe, including positions outside the chosen $h$. It is a product $C_N\times\mathbb Z^r$. Embed the free generators by unit complex numbers algebraically independent over $\mathbb Q(\zeta_N)$, keeping the torsion coordinate. Such a choice exists successively by uncountability. Use the scalar proof and the small cofactor construction in [sections 3–5](siblings.md#3-why-nonlinear-scalar-decoding-also-needs-this-many-rows) at this embedding. The linear algebra only needs the field generated by the marks.

Each vanishing determinant splits by free monomial into separate vanishing cyclotomic sums of length at most $h!$. Apply the same short-relation argument, mask $Q$ and positive corrections in the torsion coordinate alone. Fourier inversion on $C_N$ now gives equality coefficient by coefficient in $\mathbb Z[\Gamma]$. The differing target survives the generic evaluation. Read the resulting labels using the **original** inclusion of $\Gamma$ in the circle. Distinct formal multisets remain distinct even if a particular numerical moment happens to agree. This gives the local statement with the original $B_h$.

**Global labels.** To handle compatibility between siblings start again at the masked signed stage, before positivity corrections. Each signed coordinate is anti-invariant under multiplication by $-1$ due to the factor $1-T^{N/2}$ in $Q$. For a given sibling $i$ in one slot and a pair $\{g,-g\}$ let the two candidates have coefficients $(c,-c),(e,-e)$. Write $m=\max(|c|,|e|)$. We will give them counts $(m+c,m-c),(m+e,m-e)$ there.

The label $g$ is a product of local probe values and a torsion tag. A product of conjugates and inverse conjugates of the fixed probes attains that product at $i$ by transitivity. Take $2m$ copies of this one global character and multiply each by an individually prescribed finite-order tag. At $i$ give the desired counts of the two signs with the torsion correction included. At every other protected place use $m$ copies of each sign identically across candidates. On the hard fibre all these base values still lie in $\Gamma$. Every addition to the signed construction is an antipodal pair. These pairs vanish where $Q$ survives and are identical across candidates elsewhere, preserving all the group-ring equalities and the difference. At every other sampled fibre the lists agree directly.

For each sibling the sum of $2m$ is bounded by the two signed absolute masses together, at most $B_h-2$. Only the $h$ active siblings need be used. Pad globally to the requested ranks with common pairs and triples as in the local proof, prescribing the tags throughout the protected set. This works from $h(B_h-2)+2$ onward. This bound is conservative.

## The sharp disjointness menu

The first reading is the unmarked multiset $S_v$ at each fibre, including repeats. For a second row let $c_{ij}$ be the product of its two phase labels. To identify chosen cells by disjointness, require

1. each desired cell has a distinct mark, different also from every rival, and
2. for distinct marks $c,c'$ the supports of $c S_v,c' S_v$ are disjoint.

The decoder can test this using the first reading alone. Every hit of the second reading then has a unique mark. Undo that mark and keep the desired cells with their counts. In the lower bound it suffices to require disjointness of **one** desired mark from all rivals. The menu is fixed before the input arrives. A single item chosen after reading all $S_v$ must work simultaneously.

**Construction.** For full ordered recovery use code $i+dj$ for $(i,j)$, so the two probes are powers of the same character. For equal probes and diagonal recovery one may instead use $(2^i-1)+(2^j-1)$, which separates the unordered pairs by binary expansion. Let $W$ bound the spread of the chosen codes. Set $A=da$, $B=db$, $m=A+B-2$. For $s$ requested fibres take $sm+1$ distinct prime orders $q_l$ greater than $W$ and $\binom{m}{A-1}$. In row $l$ realize these codes as exponents of a primitive $q_l$th root on every fibre. One preinstalled finite-order Hecke character suffices. Prescribe powers of a primitive root of order $\prod_l q_l$ locally, then use powers $\prod_{j\ne l}q_j$ and, for the ordered case, $d$ times those powers in the second slot. The global order need only be compatible with the prescribed values.

On one fibre, a failure of disjointness exhibits two entries of $S_v$ whose ratio is a nonidentity $q_l$th root. Enumerate the left and right labels in this fibre as $x_1,\ldots,x_A$ and $y_1,\ldots,y_B$. Each such ratio is
\[
  \frac{x_i y_j}{x_{i'}y_{j'}}.
\]
Write it as a monomial in $x_i/x_1,\ y_j/y_1$ with $m$ exponent coordinates. Each half of a row is zero or an incidence difference of two coordinate vectors, with the first column omitted. The original enumeration need never be known to the decoder.

Any square minor of the resulting integer matrix has absolute value at most $\binom m{A-1}$. Indeed each incidence half has minors $0,\pm1$ by expansion at a row with at most one nonzero entry, or by the zero row sums when all have two. A minor with $p$ columns from the first half and $q$ from the second has at most $\binom{p+q}p$ terms in its Laplace expansion across the halves. This is bounded by the stated number since $p\le A-1,q\le B-1$.

If more than $m$ rows fail on this fibre, the exponent vectors admit a nonzero integer dependence with coefficients bounded by this minor bound. Take a maximal independent family, a nonsingular column minor on those rows and one further row, then clear by the determinant. Multiplicatively this is a relation among nontrivial roots of **different prime orders**. Each coefficient must be divisible by the corresponding prime, impossible at that bound. Thus at most $m$ choices fail here. Summing gives at most $sm$ bad rows. In the same way, ranks or degrees varying across independent samples give the sum in the statement whenever the per-fibre codes can be prescribed.

**Sharpness for this decoder.** Take any menu of at most $sm$ finite-order rows. Ignore rows with coincident desired and rival marks since they fail automatically. Assign the other rows in batches of at most $m$ per fibre. In each fibre set $x_1=y_1=1$. The entries of $S_v$ include one and every remaining individual $x_i,y_j$. For each assigned row take a desired mark and a rival mark and assign their ratio to an unused individual variable. Thus the two translates of $S_v$ overlap and the test fails. The entire construction uses roots of unity and so has the global lift above. For freely specified local data the same argument works with arbitrary unitary marks.

One row with no previous information cannot recover a diagonal, by the two-fixed-row example. This proves the claimed adaptive count. The sharp menu size refers to the disjointness rule. A decoder using multiplicity constraints to resolve overlaps may manage with fewer choices.

**Example.** Two split triples with $a=b=1$ have 18 products across them. The menu needs nine choices. Four bad rows on each fibre can all be forced, including with product inputs. A ninth row of a new sufficiently large prime order must work. The [finite check](global_sample.py) constructs exactly this boundary, then recovers the 18 ordered cells. It also checks the fixed two-reading obstruction at every degree from two through twelve, with unequal ranks and repeated labels.

## Limits

These arguments establish optimal observation counts under stated disclosure rules. They depend on exact tests on complex labels. No complexity, precision or conductor bound is intended. In particular a finite sample cannot establish equality of global automorphic packets. The [global conjugacy calculation](conjugate.md) uses additional restrictions and observations. The [all-twist argument](separation.md) in the actual proof still has a separate role. No step above produces general base change, automorphic induction or a general automorphic existence theorem from local samples. For many slots, a common prime and the difference with global character observations, see [the exact menus](menus.md).
