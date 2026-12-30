# Can three Hecke measurements fail after imposing conjugation at every place?

[The Langlands comparison](langlands.md) · [Local ranks](global_twists.md) · [One thin input](thin.md) · [Program](conjugate.py) · [Checks](../../../artifacts/campaign57_pilot/gln_conjugate.json)

A local ambiguity need not survive the compatibility required of characters across places. This is a test of that implication using **actual multisets of Hecke characters**. It also lets us quantify a search with a much stronger observer. Each measurement now reads the whole family of Euler polynomials at split places, up to a finite exceptional set. Both the choice of the next measurement and the output have to be global.

## The question and the range settled here

Use $K=\mathbb Q(i)$, with involution $\sigma$. Write $\mathcal H$ for the group of all products of a finite-order Hecke character of $K$ with an integral power of the unitary angular character $\chi((z))=(z/\bar z)^2$. It is closed under conjugation on the argument. Let $A,B$ be finite multisets in $\mathcal H$ of prescribed sizes $a,b\ge1$. Addition denotes multiset sum and multiplication takes all pairwise products. The four labels, **in order**, are
\[
           AB,\quad A^\sigma B,\quad AB^\sigma,\quad A^\sigma B^\sigma.
\]
We want these four multisets, with multiplicities. An observation chooses $\xi,\eta\in\mathcal H$ and supplies the Euler polynomials of
\[
   (\xi A+\xi^\sigma A^\sigma)(\eta B+\eta^\sigma B^\sigma).
\]
Divide by the known $\xi\eta$ on the roots. This gives
\[
          (A+s A^\sigma)(B+t B^\sigma),\qquad
          s=\xi^\sigma/\xi,\qquad t=\eta^\sigma/\eta.                   \tag{1}
\]
The problem is motivated by [the two-character argument](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/HeckeCharacterAction.lean#L360-L404) used in the published terms. The new measurement model already assumes the assemblies exist. There is no restriction on the conductor of a chosen character. Finite exception sets, all split primes and arbitrary irreducible automorphic inputs are three different issues.

**Results.** Two adaptive measurements are necessary and sufficient for all ranks. For a fixed panel the following table gives **minima**. Interchange the inputs so $a\le b$.

| Smaller rank $a$ | Larger ranks $b$ requiring exactly three fixed tests | All other $b\ge a$ |
|---:|---|---:|
| 1 | $b\le11$, every prime, and $15,21,25,35,49$ | 4 |
| 2 | $2,3,4,5,6,7,9,11$ | 4 |
| 3 | $4,5,7$ | 4 |
| 4 | $5,7$ | 4 |
| $\ge5$ | None | 4 |

Every upper bound permits finite-order probes. The group allowed for the *unknowns and the tests* matters. [Allow a fourth root of a particular angular ratio only to the observer](probe_space.md) and two fixed tests suffice. Give the same freedom to the inputs and the two-test obstruction returns.

### Proof map

* [The uniform upper bounds](#finite-order-tests-suffice-for-this-global-contract) give two with feedback, four fixed, and the original three-test cases $(2,2)$ and $(1,b)$ for $b\le11$ or prime via [local results](thin.md). Two fixed tests always fail by the [argument below](#reading-characters-and-choosing-the-probes).
* At rank one, the positive constructions below cost four when $b$ is even and at least twelve, or has an odd divisor $d\ge3$ with $b/d\ge8$. Any remaining composite above eleven has smallest prime divisor $d$ with $d^2\le b<8d$. The [cyclic layer proof](probe_thin.md) gives three at exactly the five additional ranks displayed. Each of the five needs four under [unrelated local labels](thin.md).
* For the other three-test cases use [the lift preserving the involution](probe_lift.md). The [geometry of two projected minors](probe_geometry.md) covers $(2,b)$ through $b=7$, including the shared-factor case $b=6$. [Six projections and one derivative](probe_primary.md) give primary agreement at $(2,9),(2,11),(3,4),(3,5),(3,7),(4,5),(4,7)$. [The joint argument](probe_mixed.md) resolves how the different primes pair up. This proves equality of full labelled lists.
* For four-test lower bounds with $a\ge2$ the uniform constructions below cover $\gcd(a,b)\ge3$, $a,b\ge6$, $b\ge12$ and $a=3,b\ge10$. [Five positive list constructions](positive_probes.md) complete the table by padding with pairs. The seeds $(2,8),(3,6),(4,4),(4,9),(5,5)$ cover respectively the remaining even second ranks at two, the odd first ranks against even ranks from six, even-even ranks from four, rank four against nine and eleven, and the odd-odd ranks from five.

In the 29 pairs left after the uniform bounds, 17 require three and 12 require four. These are mathematical proofs with finite checks. No global query complexity claim for arbitrary cuspidal representations follows.

## Reading characters and choosing the probes

The cofinite split Euler polynomials determine a finite multiset in $\mathcal H$. At a split prime the value of $\chi$ has infinite order, by unique factorization of ideals. Thus equality of individual roots forces equal angular powers. For each such power, divide it out and take a common finite ray class quotient for the two possible lists of finite parts. Every element occurs at infinitely many degree-one primes by [class field theory and Chebotarev](https://math.mit.edu/classes/18.785/2019fa/LectureNotes28.pdf#page=5). Degree-two primes of $K$ have density zero by comparison with $\sum_p p^{-2}$. Equality of the sums of values on the quotient determines all multiplicities by character orthogonality. This proves uniqueness and shows that any distinct multisets in our constructions differ on infinitely many split places. The full polynomials are used to separate angular exponents first. Either place above each rational split prime suffices for the assemblies since they are conjugation invariant before the known division.

Four fixed readings and both rows of the table with three as upper bound now follow from [the pointwise results](global_twists.md) and [the thin case](thin.md). Recover at each split place and apply the preceding argument to each label. For the adaptive upper bound take the untwisted assembly and let $U$ be the set of its characters. Choose an integer $k$ so that the four translates $\chi^{2jk}U$, $0\le j<4$, are pairwise disjoint. Only finitely many $k$ are forbidden. The second test $\xi=\chi^{-k},\eta=\chi^{-2k}$ reads exactly these translates with multiplicities. This is a single choice working across places, made from the first global observation. No bound on how many prime samples recover an unknown conductor is implied.

Here are two useful supplies of finite characters. One can choose them independent of any finite list of given characters. Take a new rational prime $\ell\equiv1\bmod 4d$ away from their conductors. A character of order $d$ of $\mathbb F_\ell^\times$ is trivial on the Gaussian units. Applied to a generator modulo one of the primes of $K$ above $\ell$, it defines a ray character $\alpha$. Its conjugate uses the other prime. The two residues vary independently by the Chinese remainder theorem. In particular $h=\alpha^\sigma/\alpha$ has exact order $d$, $h^\sigma=h^{-1}$. A character of order $d$ applied to the ideal norm instead gives a $\sigma$-fixed character of exact order $d$. This follows also by varying the two residues. Distinct new rational primes can be used throughout. Independence from the old characters follows by restricting to the new local units. We use $d=2$ in particular to write $e=\delta^\sigma/\delta$ for a nontrivial quadratic character with $e^\sigma=e$. The character $e$ and the coefficient $-1$ have different meanings.

**No two fixed tests suffice.** Take $A$ constant with entry $\delta/\xi_1$ and $B$ constant with entry $\delta/\eta_2$. Replace $B$ by $eB$. For test one the first twisted pair is invariant under multiplication by $e$. For test two the second pair is. The observations agree but $AB$ changes. This also handles a triple with two equal $s$ ratios or two equal $t$ ratios as characters. Use one axis to cover the two tests with the repeat and the other to cover the third.

## A degeneracy that matters if the twists are arbitrary

It would be insufficient to exhibit a bad triple only for distinct powers of $\chi$. Here is a reduction for **every** triple in $\mathcal H$. Absorb $\xi_0,\eta_0$ into the inputs so the pairs in (1) are
\[
             (1,1),\qquad (X,Y),\qquad (Z,W).
\]
At the end undo the absorption. All label multipliers used in this change are known and the same for the two candidates. Suppose both triples of ratios are separately distinct as characters.

Evaluate these group elements by a homomorphism to the circle. We need some evaluation at which the three numerical pairs are distinct and neither axis is constant. This is precisely when the three rows $(1,s,t,st)$ have rank three. Indeed a line through two different rank-one matrices with independent factors on both sides contains no third projectively distinct rank-one point, by the two-by-two determinant. If every pair shares a factor then an entire axis is constant.

**Lemma.** Such an evaluation exists unless $X=Y,\ Z=W$ and $X,Z$ generate a group of order four of exponent two.

*Proof.* The ratio group is finitely generated. Pass to a finite quotient keeping every nonidentity difference among $1,X,Y,Z,W$ and every nonidentity square of these elements nontrivial. This is possible by reducing the free summand modulo a sufficiently large integer. Work in its finite dual $G$. For the three edges between rows let $S_i,T_i$ be the subgroups where the corresponding first or second coordinates agree. Put $K_S=\bigcap_i S_i$, and similarly $K_T$.

Suppose no evaluation works. At any element where both axes are nonconstant, the same pair must repeat on both. Thus $S_i\subseteq K_S\cup T_i$. A group cannot be a union of two proper subgroups. The case $S_i=K_S$ is impossible. It would make $G/K_S$ cyclic because one circle character has this kernel. On a generating coset the first triple is pairwise distinct, forcing the second triple to be constant everywhere on that coset and hence on $G$. Thus $S_i\subseteq T_i$. Reversing the argument gives equality. Now the three proper subgroups $S_i$ cover $G$, with pairwise intersection $K_S$. Each has index two. For instance, for $u\in S_1\setminus K_S$ and $v\in S_2\setminus K_S$ the sum lies in $S_3$, so varying $u$ shows $S_1\setminus K_S$ is a single coset of $K_S$. The same holds for the other two. Thus $G/K_S$ is the four group and the corresponding order-two characters agree. The finite quotient preserved the required distinctions. This proves the lemma.

In the exception both ratios are the same in every row. Use $a$ copies of $1$ on one side and $b$ copies of $\chi$ on the other. Exchange the two scalar characters keeping the ranks fixed. The product in (1) is unchanged and the two middle labels change. Hence we may assume an evaluation of rank three for the rest of the lower bounds. We use it only to witness a difference of character multisets. Simultaneous realizability of the chosen circle values at any particular prime is unnecessary. The auxiliary ray characters can be evaluated independently.

## Unequal ranks from three groups of characters

On the first side put $s_0=1,s_1=X,s_2=Z$, $S=XZ$ and choose $L$ with $L^\sigma/L=S$, the product of the three normalized first twists. Choose $\sigma$-fixed multisets $C_i,C'_i$ and use
\[
            A=L\sum_i(S/s_i) C_i,\qquad A^\sigma=L\sum_i s_i C_i.
\]
Use the primed multisets for $A'$. Use the analogous construction on the second side with $t_i$, the product $R$ of its three base twists, and coefficients specified below.

Here is a sufficient condition in any numerical evaluation of the coefficient group. Let $c_i,c'_i$ be the evaluated sums of the corresponding blocks. If
\[
        \sum c_i=\sum c'_i=0,\qquad c'_i=w_i c_i,
\]
the first assembly $A+s_i A^\sigma$ is multiplied by $w_i$. Its two contributions from index $i$ have that multiplier. The other contributions pair with equal scalars and have coefficient $c_j+c_k=-c_i$, so have the same multiplier. Use the inverse coefficients as characters on the second side so that the multipliers are reciprocal. Agreement follows in the group ring if this works in every character of the auxiliary finite group, allowing also the case when primed and original arrays are equal. This uses finite Fourier inversion coefficient by coefficient in the old variables.

For a **common divisor $d\ge3$** use the [three arcs](global_twists.md#the-obstruction-in-every-equal-rank-at-least-three) in a new norm character of order $d$. Take $C_i$ from $w_{i+1}$ inclusive to $w_{i+2}$ exclusive in the cyclic list of characters, with $w_j$ the $j$th power of the generator for $0\le j<3$, subscripts cyclic modulo three. Set $C'_i=w_i C_i$. The arcs partition the group. Their primed sum is the same group sum by the telescoping identity there. Repeat by the respective rank multiples on the two sides. At a primitive evaluation all $w_i$ are distinct and all block sums are nonzero.

For **every pair of ranks at least six**, including coprime ones, let $u$ be a new cubic norm character and $e$ an independent quadratic norm character. Here is the full six-entry prescription on the first side. Braces denote multisets.

| $i$ | $C_i$ | $C'_i$ |
|---:|---|---|
| 0 | $\{u^2\}$ | $\{u^2\}$ |
| 1 | $\{u,e\}$ | $\{eu,1\}$ |
| 2 | $\{1,eu,eu^2\}$ | $\{u,e,eu^2\}$ |

At $u=1$ or $e=1$ nothing changes. Otherwise the arrays evaluate to $(u^2,u-1,2)$ and $(u^2,1-u,2u)$, with sums zero and multipliers $(1,-1,u)$. For an odd rank replace $u^2$ in both first blocks by $\{e,eu\}$. Add copies of $\{1,e\}$ there to reach any larger rank of that parity. These changes do not affect the decisive component. Use the inverse characters and the desired rank on the second side.

**Why the labels change even for degenerate triples.** Evaluate the old ratios as in the lemma and take the decisive auxiliary evaluation. If all $s_i$ are distinct, the vector of block sums in the plane $\sum c_i=0$ maps injectively to the two sums of $A,A^\sigma$. This follows from the Vandermonde matrix with rows $1,s_i,s_i^{-1}$. The primed and unprimed vectors are nonproportional because the three multipliers are distinct. If exactly two $s_i$ agree, the output vector is nonzero and multiplied by the multiplier at the singleton index. The same applies on the second side. When both sides have a repeat, the singletons differ by the rank-three condition. In every case the outer product of the two vectors changes. The desired evaluations extend from the ratio subgroup to the finitely generated group of characters in use, by taking roots in the circle one generator at a time.

## Thin global constructions, including ranks two and thirteen

The remaining lower bounds use signed cofactors with a particular symmetry. Let $v$ be the vector of the four alternating maximal minors of the three rows $(1,s,t,st)$. Write $V=XYZW$ and $M=LR$. Reversing the four columns is even, so
\[
               V v_i^\sigma=v_{3-i},\qquad M^\sigma=VM.
\]
Each $v_i$ has six signed terms before specialization. In the formal variables the two common monomials of $v_0,v_1$ are $YZW,XYW$ and their signs are opposite in the two minors. Equivalently this follows by expanding the minors. There are ten distinct positions in their union.

Take a new $\alpha$ with $h=\alpha^\sigma/\alpha$ of order $d$ as above. Write $u=h$ for the first candidate and $u'=h^2$ for the second. Introduce the signed expressions
\[
   P=h^{-1}v_1-hv_0,\qquad P'=h^{-1}v_1-v_0,\qquad
   Q=h^{-1}v_3-hv_2,\qquad Q'=h^{-1}v_3-v_2 .
\]
Then the two four-tuples $(P,uP,Q,uQ)$ and $(P',u'P',Q',u'Q')$ differ by $(1-h)v$, killed by all three readings. Further,
\[
   VP^\sigma=-Q,\qquad V(P')^\sigma=-hQ'.
\]
For a factor $J$ satisfying $J^\sigma=-hJ$, the assignments
\[
      A=\alpha,\quad B=MJ P/\alpha,\qquad
      A'=\alpha^2,\quad B'=MJ P'/\alpha^2                           \tag{2}
\]
therefore give precisely those tuples multiplied by $MJ$, **with both conjugations forced**. These signed expressions are intermediate calculations. What follows constructs positive character multisets and checks all other components of the character group. In any component with $h\ne1$, $J\ne0$ and the rank-three evaluation of the old ratios, the difference is nonzero. We may choose these values independently as above.

### Rank one and even $b\ge12$

Take $d=2$. In the component $h=-1$ take $J=1$. In $P,P'$ simply replace each minus sign on a formal term by a factor $h$, making twelve positive entries in each. At $h=1$ the two arrays agree, since their unsigned supports with multiplicity agree. The factors $\alpha,\alpha^2$ cancel on the base labels and their ratios are both one in this component. For each additional pair of entries add $\{1,h\}$ to each lifted array. At $h=-1$ this changes neither its value nor its conjugate. Repetition of the first input covers every $a$.

### Every even $a$ and odd $b\ge13$

Continue with $d=2$ and let $o$ be a new cubic norm character. Multiply both first inputs by the two-entry multiset $F=\{1,ho\}$. At $h=-1,o=1$ this kills the whole assembly on the first side, including its conjugate. At $h=-1,o\ne1$, $F$ has nonzero value $1-o$. Start with the twelve-entry prescription, choose one term $m$ in the second array coming from a position of $v_1$ absent from $v_0$ and replace that same term in both arrays by $\{mho,mho^2\}$. At $h=-1,o\ne1$ the replacement has the original value since $o+o^2=-1$. At $h=1$ it is identical in the two candidates. This argument also applies after conjugation. Pad by $\{1,h\}$ and repeat the first input. In particular **rank one against thirteen can be recovered with three fixed probes, whereas two against thirteen requires four**, even globally.

### Rank one and odd $b$ with $b/d\ge10$

For a divisor $d\ge3$ take $J=1-h^{-1}$, so $J^\sigma=-hJ$. At each of the ten positions add the full orbit $1+h+\cdots+h^{d-1}$ to both $JP$ and $JP'$. All coefficients are nonnegative. At a single-term position the negative coefficient has magnitude one. At a shared position the two terms in $P$ have equal signs and distinct $h$ powers, and likewise in $P'$. Taking successive differences around the cycle again gives coefficients at least $-1$. There are now $10d$ entries. Add the remaining full orbits to each. In the nontrivial components this is still (2). In the trivial component the lifted lists agree by position. This supplies the first bound of ten orbits.

### Eight orbits suffice in the odd case

A change of the first characters cuts two more orbits from the preceding construction. It settles the pair $(1,27)$. Order the two noninitial tests so $X$ is nontrivial at the selected evaluation, possible since the first axis is nonconstant. With $\xi_1,\xi_2$ the normalized twists of ratios $X,Z$, take
\[
      D=X^{-1},\qquad \beta=\xi_1^{-1},\qquad J=\beta(1-D),\qquad
      A=\alpha/\xi_2,\qquad A'=\alpha^{-1}/\xi_2.
\]
Then $J^\sigma=-J$ and the two ratios are $U=h/Z$ and $U'=h^{-1}/Z$. Start directly from signed **base products**
\[
       B_0=MJ(Zv_1-h^{-1}v_0),\qquad B'_0=MJ(Zv_1-hv_0).
\]
Here $B_0$ denotes $AB$ during the construction. The label $AB^\sigma$ equals $B_0^\sigma/U=MJ(Zv_3-h^{-1}v_2)$, with the analogous formula for the primed data. Thus the four differences form $MJ(h-h^{-1})v$.

Set $x=(1-D)v_0$ and $y=Z(1-D)v_1$. Expanding, the positive positions of $x$ and the negative positions of $y$ are respectively
\[
\begin{gathered}
  YZW,\ XYZ,\ XW,\ YW,\ ZW,\ X^{-1}YZ,\\
  YZ^2W,\ XYZ,\ ZW,\ YZW,\ X^{-1}Z^2W,\ X^{-1}YZ .
\end{gathered}
\]
Each has magnitude one. For each of the **eight** positions $m$ in the union add $M\beta m \sum_{j=0}^{d-1}h^j$ to both base products. This gives nonnegative coefficients because $y$ and $-h^{\pm1}x$ occupy separate $h$ layers. Adding common complete orbits preserves the differences of all four labels, since the orbits and their conjugates are $h$-invariant. The two signed products had total coefficient zero. We now have $8d$ elements on each side before any extra orbits. Divide by $A,A'$ to get the second inputs. A primitive evaluation of $h$ witnesses the difference. This calculation was found during the independent check of the first construction.

### Ranks three and five against all sufficiently large ranks

Use $d=3$ or $5$. Choose an independent character $\delta$ with $e=\delta^\sigma/\delta$ of order two and let $J=\delta\alpha$. Multiply each first input by the $d$ entries
\[
                         F=\{e,h,h^2,\ldots,h^{d-1}\}.
\]
In each of $P,P'$ replace an individual negative sign by a factor $e$ to obtain twelve positive entries. At $e=-1$ the equation $J^\sigma=-hJ$ holds on evaluation, including the value of the conjugate of $J$. At $h\ne1$ the factor $F$ and its conjugate evaluate to $-2$ there. At $e=1,h\ne1$ both are zero. At $h=1$ the two lifted lists agree term by term after specializing, and again the ratios on the first side are equal. These statements also hold for the conjugated lists.

To change parity use a shared position. At this position both terms have the same sign and occupy two different $h$ powers. Replace them by the other $d-2$ powers with the opposite sign, realized with $e$. At $e=-1,h\ne1$ the evaluated sum is unchanged. At $h=1$ the two lists still agree. For $d=3$ use this on zero, one or two shared positions to start at twelve, eleven or ten. For $d=5$ use it on zero or one position to start at twelve or thirteen. Pad by $\{1,e\}$ to reach the desired rank. At $e=1,h\ne1$ the first input still kills the change. Every indicated case has a nonzero difference on labelled products, witnessed by choosing $h$ primitive and $e=-1$.

## Finite-order tests suffice for this global contract

This is where the global problem differs most sharply from its place-by-place version. For **every upper bound above**, the testing characters can themselves have finite order. A preselected finite family of finite-order probes fails at infinitely many individual split places by [the completely split control](global_twists.md#phases-place-and-label-conventions). Joint reading at all split places recovers a different object.

**Feedback.** After one reading choose a fresh split conductor away from the finite parts of $U$. Choose $\alpha$ with $T=\alpha^\sigma/\alpha$ of order four. The four translates $T^j U$ are disjoint by restriction to the new local units. Use $\alpha,\alpha^2$ for the second probe.

**Four fixed.** Take $T$ of prime order $d>\max(8,ab)$. Use the four powers, starting at zero, of the pair $(\alpha,\alpha^3)$. The label exponents are $E=\{0,1,3,4\}$. In the character group ring write $D_i$ for the signed difference on label $i$. Equality of the data gives $\sum_{i\in E} T^{ik}D_i=0$ for $0\le k\le3$. For label $i$, apply the polynomial
\[
           T^{-3i}\prod_{j\ne i}(x-T^j)
\]
to the four rows in increasing powers of $x$. This is precisely the [alternating subset sum](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/GroupRingCancellation.lean#L413-L426) in the source after normalizing the common twist. The result is $\prod_{j\ne i}(1-T^{j-i})D_i=0$. On a $T$-cycle only constants survive, by finite Fourier inversion since the three gaps are nonzero modulo $d$. A nonzero integer constant needs at least $d$ entries of one sign, whereas either list has just $ab$ entries. Thus $D_i=0$. Moreover no nonempty subset of the gaps from any one $i$ sums to zero over the integers and their absolute sums are at most eight. Restricting to the fresh local units gives the [source ramification test](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/GroupRingCancellation.lean#L254-L259) for all labels at once. Fresh conductors can avoid any prescribed finite set. This one probe does not supply unbounded local orders at every other place.

**Three fixed.** Take the three exponent pairs from the local upper bound, all nonnegative. Let $H$ be the largest sum in a pair and $N=4(a+b)$. Choose the generator ratio $T$ of order $d>(N+1)2^N H$. Suppose equality of all three assemblies. In each row match equal individual characters with multiplicities. Denote by $z_j$ all the input slots of both candidates, including their conjugates. Every match gives
\[
             \prod_j z_j^{R_{ij}} T^{h_i}=1
\]
with $|h_i|\le H$ and Euclidean row norm two. The system $Rq=-h$ has a rational solution. Otherwise a minimally dependent subset of rows witnesses the inconsistency. Indeed one can express a row outside a maximal independent family in that basis. A minimal relation has at most $N+1$ rows and by taking maximal minors has integer coefficients of magnitude at most $2^N$. Multiplication of the corresponding matches shows $d$ divides the corresponding combination of $h_i$. The bound on $d$ makes that combination zero, a contradiction.

Clear denominators so $Rq=-kh$ with $k>0$ integral and $q$ signed integral. If some label differed, take a split place detecting it. Replace the evaluated slots by $z_j(\pi)\lambda^{q_j}$ and $T(\pi)$ by $T(\pi)\lambda^k$, with $\lambda$ on the unit circle near one. All matches persist, and the difference of the labelled multisets persists in a neighborhood by continuity of a differing polynomial coefficient. The new phase can have infinite order. This contradicts the local uniqueness result, which allows independent slots and only needs infinite order in this step. No globality of the deformed data was used. This is a sufficient bound on order, with no claim of optimal conductor.

The [separate proof using the first power sums](separation.md) goes further into the formalization. It quantifies local order for the source cancellation argument and separates that argument from the existence of a single positive decomposition.

## Checks and transfer back to the search

The [program](conjugate.py) takes the two **base** lists, generates the other labels only by the specified involution, multiplies the four products and compares all three assemblies as exact multisets. It tests 24 instances of the basic constructions and five of the eight-orbit variant. It also checks the exceptional-case classification on all separately distinct normalized triples in $C_n^2$ for $2\le n\le6$. For $n=6$ this means 1,416,100 ordered choices with six exceptions. The [unit tests](../../../test_composition57_gln_conjugate.py) include a corrupted input. These finite checks complement the arguments for arbitrary ranks and ratios.

At the split prime $\pi=5+4i$ of norm 41 take the angular twists with powers $(0,0),(-1,-2),(-3,-1)$ of $\chi$. For the six-by-seven construction take a character of the norm modulo 13 sending $2$ to a primitive sixth root. Its cube gives $e$ and its square gives $u$. This works since $41\equiv2\bmod13$ and $2$ has order twelve. Here the two auxiliary characters are already independent because their orders are coprime. The [archive](../../../artifacts/campaign57_pilot/gln_conjugate.json) records the full polynomial comparison after clearing a common power of 41 on the roots. Arithmetic uses the integral basis $1,i,\omega,i\omega$, $\omega^2+\omega+1=0$. All three measured degree-168 polynomials agree. On **each** degree-42 labelled factor, 41 coefficients differ. The coefficient digests are for replay, with equality checked directly before recording them.

The operational lesson for [search and acquisition](acquisition.md) is that requiring one global object changes the certificate for a lower bound. Four independent rows of local numbers would miss that obligation. The involution, the equality of multisets of entire characters and the common split-prime test are all checkable. In the opposite direction the earlier question of when to select a measurement gives an exact saving for these global examples. A single second twist chosen after the first observation suffices even where three fixed tests fail. Finding analogues for genuinely cuspidal data would require new information about their compatible twists and a substitute for the character-multiset decoder.

Additional checks for the completed table are [positive inputs with their actual involutions](../../../artifacts/campaign57_pilot/gln_positive_probes.json), [the cofactor projections, triangle matchings, box and grids](../../../artifacts/campaign57_pilot/gln_probe_checks.json) and [the odd cycles](../../../artifacts/campaign57_pilot/gln_probe_cycles.json). [The cycle program](probe_cycles.py) tests 1,065 support and offset combinations by rational elimination and 1,050 nonconstant binary words with their clock offsets. It minimizes the coefficient mass needed for a common signed baseline, trying all overlapping relative translations and the disjoint case. This checks the small bounds independently of the case arguments.
