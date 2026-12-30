# How many twists recover a complete split fibre?

[The one-label proof](diagonal.md) · [Global witnesses and feedback](global_sample.md) · [Integral inverse](clock_ring.md) · [One character](sumsets.md) · [Global characters in degree two](conjugate.md) · [Program](siblings.py) · [Data](../../../artifacts/campaign57_pilot/gln_siblings.json)

At a split place the [number-field argument](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/HeckeCharacterAction.lean#L360-L405) sees two sets of conjugates. Its local question, after the existence of the global packets is settled, asks for a diagonal product. How much does it cost to get all the diagonals at once? The answer connects the character prescription to our original problem of bilinear algorithms, and also to the question of when nonlinear recovery can help.

## 1. The local observation and the answer

Use $d$ positions, indexed compatibly in both slots. Write $+$ for multiset sum and $\otimes$ for the multiset of products with all multiplicities. A row is a pair of full vectors $u,v$ of roots of unity. It reads
\[
  \left(\sum_i u_i X_i\right)\otimes
  \left(\sum_i v_i Y_i\right).
\]
Here $u_iX_i$ scales every element. The lists contain complex nonzero numbers. Each $X_i$ has known length $a$ and each $Y_i$ length $b$. We want the $k$ lists $X_i\otimes Y_i$ for a specified set of $k$ positions, $1\le k\le d$. Positions can be permuted so those come first. The queries are fixed before the data arrive. A decoder may use the entire resulting multisets in any way.

There are two versions. In the scalar version a row reads $(u\cdot x)(v\cdot y)$ on arbitrary complex vectors, and we ask for $(x_i y_i)_{i\le k}$. In the list version each power moment gives a scalar problem. A lower bound in the scalar problem by itself would leave open what could be done with the **whole** multiset. Section 5 closes that gap for sufficiently large ranks.

| Requested products | Minimum fixed rows, scalar | Minimum fixed rows, lists of sufficiently large lengths |
|---|---:|---:|
| $k<d$ | $2k+1$ | $2k+1$ |
| $k=d=1$ | 1 | 1 |
| $k=d=2$ | 3 | 3 |
| $k=d\ge3$ | $2d$ | $2d$ |

Every upper bound works for **all positive** $a,b$. It even allows comparison with independent cells of the same total mass, without requiring the competing array to factor as an outer product of lists. One can use $u=v$ in every row. The lower bounds allow $u,v$ to differ. They apply to arbitrary decoding. In the list result it suffices, very conservatively, that both lengths be at least
\[
  B_h=2^{1+\pi(\max(3,h!))}(h-1)!(h!)^2+2,\quad h=\min(d,k+1),
\]
where $\pi(n)$ counts primes up to $n$. The threshold is independent of the orders of the chosen characters. It is not proposed as the true threshold. For one requested diagonal with $d\ge2$, the [cyclic obstruction](global_sample.md) proves the lower bound for **all** positive lengths. It extends [the degree-two example](diagonal.md). At small ranks the case of several requested products remains open in general.

This is a mathematical result of the review with exact finite controls. [Axis.lean](group_ring/Axis.lean) treats the one-target upper bound in the abstract gluing problem. The general cost theorem here is a written proof.

## 2. Interpolation gives the matching upper bounds

For the scalar input put $D_i=x_i y_i$, $S=(\sum x_i)(\sum y_i)$ and $T_i=x_i\sum y_j+y_i\sum x_j$. Mark only position $i$ with the same phase $t$ in each slot. This reads
\[
  P_i(t)=S+(t-1)T_i+(t-1)^2 D_i .
\]
When $k<d$ share the value at one and use two other points for each requested index. In degree two this one quadratic also has constant coefficient $D_j$ at the other index.

When $k=d\ge3$ omit the shared reading. Take $t=z,z^{-1}$ for one nonreal root of unity $z$. With $h_z=2-z-z^{-1}$ one has $(t-1)^2=-h_z t$. The two readings interpolate
\[
  A_i+t C_i,\qquad A_i=S-T_i,\quad C_i=T_i-h_z D_i .
\]
Since $\sum_i A_i=(d-2)S$, recover $S$ and then $D_i=(S-A_i-C_i)/h_z$. For an arbitrary array of products, replace $S$ by the grand sum and $T_i$ by the sum of row and column $i$, counting the diagonal twice. The identities remain true. If an identity query is desired, divide the columns of the two measurement matrices by their respective entries in the first measurement. This rescales unknowns and outputs by known phases and turns the first row into the identity.

For lists, choose $z$ of odd prime order larger than the total size bound $R=d^2ab$. For power moment $j=1,\ldots,R$, use the formula at $z^j$. Each is nonreal, and $h_{z^j}\ne0$. Newton identities on the desired list, padded by zeros if necessary, recover every entry. This identifies the list including multiplicities because its actual entries are nonzero. No input moments or labelled ranks of a competitor need to be supplied for this upper bound. The common bound on its total size follows from even one reading.

## 3. Why nonlinear scalar decoding also needs this many rows

The main issue is a panel with dependent rows. The following reduction works over any subfield of $\mathbb C$ containing the phases. In this section nonzero coefficients suffice, even when their magnitudes vary.

If $k<d$ restrict both inputs to the $k$ targets and one other index. Write $n=k+1$ in this case and $n=d$ when all are requested. Denote the two $m$-row matrices by $U,V$. For the restricted problem both must have rank $n$. Indeed a kernel vector must vanish on all targets by testing against coordinate vectors. A vector supported on the single omitted position cannot be in the kernel of a nonempty full-support panel. An empty panel plainly fails.

Suppose $m\le2n-1$, with the stronger $m\le2n-2$ when one index is omitted. For a row set $J$ write $r_U(J),r_V(J)$ for its two ranks. Choose an inclusion-maximal $F$ with
\[
           |F|\ge r_U(F)+r_V(F).
\]
The empty set is allowed. Set $X=\ker U_F,\ Y=\ker V_F$ of dimensions $s,t$ and exchange slots so $s\ge t$. Then $s>0$. On the remaining rows restrict the forms to $X,Y$, respectively. Every nonempty subset of those rows has cardinality **strictly below** the sum of its restricted ranks. Otherwise adjoining it to $F$ would violate maximality.

**Partition step.** For any nonzero functional $c$ on $X$, adjoin a row $(c,0)$. Every subset of this enlarged system has cardinality at most the sum of its ranks. It can therefore be partitioned into two sets independent in the respective slots. The new row must be in the first set. This is the linear case of the [matroid union theorem](https://www.sciencedirect.com/science/article/pii/S0195669818301690).

Here is a short proof of the required form. To each row attach the subspace spanned by its two separate vectors in $X^*\oplus Y^*$. Every subfamily spans at least its cardinality. Choose independent representatives by induction. If a nonempty proper subfamily attains equality, settle it first and pass to the quotient by its span for the rest. The inequalities in the quotient follow by adjoining that subfamily. Otherwise take a nonzero representative in one subspace and quotient by its line. Each remaining nonempty subfamily had one dimension to spare. The empty and singleton cases are direct. Expand the nonzero exterior product of the chosen representatives. Some term choosing just one slot in each row is nonzero. It gives the partition.

Write $A$ for the first part with the new row deleted and $P$ for the second. There exists $x\in X$ annihilating the first-slot rows of $A$ with $c(x)\ne0$. Such $x$ span $X$ because $c$ was arbitrary. Its active rows lie in $P$. The second-slot rows there are independent, even upon restriction to $Y$.

Now fix such an $x$ and allow the second input $y$ to be arbitrary in the **whole** space. The attainable readings fill exactly the coordinate subspace supported on the active rows. If the requested output is well-defined, it is linear on this subspace. Both the reading and the answer are linear in $y$, and any ambiguity in $y$ with zero readings must have zero answer. On overlaps the values on individual coordinate axes agree. Thus one linear map of the remaining readings works for all these $x$, and hence, by bilinearity, for $X$ times the whole second space.

There are $m'=m-|F|$ remaining coordinates. Testing $y=e_i$ shows that this linear map needs at least as many independent output directions as there are requested coordinates nonzero somewhere on $X$. Taking any one coordinate $i$ and restricting to $x_i=0,\ y=e_i$ gives at least $s-1$ dimensions of kernel. Indeed the remaining reading map on such $x$ is injective by full column rank of $U$ and nonzero entries of column $i$ of $V$.

* With one omitted position, at least $s-1$ targets are active. Taking $y$ at the omitted index gives **$s$** independent kernel directions. This would require $m'\ge2s-1$, while $m'\le s+t-2$.
* With all positions requested and $F$ nonempty, at least $s+1$ coordinates are active. Otherwise $X$ would be a coordinate subspace of positive dimension annihilated by a full-support row. Thus $m'\ge2s$ contradicts $m'\le s+t-1$.

It follows that with all positions requested, $F$ must be empty and the decoder linear on the whole set of observations. It needs at least $2n-1$ rows. The argument allows exceptional or repeated measurements. There is no general position assumption.

## 4. Unit magnitude rules out equality from degree three onward

Assume a linear decoder with $2n-1$ rows, $n\ge3$. Normalize each row in each slot by its first entry. This just multiplies a reading by a known nonzero number. Write the columns as $x_i,y_i$ with $x_1=y_1=\mathbf1$ and use componentwise multiplication. Let $L$ be the span of $x_i y_j$ for $i\ne j$. The diagonal products must be independent modulo $L$. Hence $\dim L\le n-1$. Both $(x_i)_{i>1}$ and $(y_i)_{i>1}$ are independent families in $L$, so each is a basis.

Write $x_j=\sum_{i>1} b_{ij}y_i$ for $j>1$. For $j\ne k$ both greater than one,
\[
  x_jx_k\equiv b_{jk}x_jy_j\equiv b_{kj}x_ky_k\pmod L.
\]
Independence gives $b_{jk}=b_{kj}=0$. Thus $x_i$ is proportional to $y_i$, the squares $x_i^2$ are independent modulo $L$, and $x_jx_k\in L$ for distinct $j,k>1$.

Expand $x_j x_k$ in the $x$ basis of $L$. Every coefficient at $l\notin\{j,k\}$ vanishes. Multiply by $x_l$ and compare $(x_j x_k)x_l=x_j(x_k x_l)$ modulo $L$. The two sides are multiples of independent squares. Therefore
\[
             x_j x_k=a x_j+b x_k .
\]
Divide componentwise by $x_jx_k$ and conjugate. As each entry has unit magnitude this says $\mathbf 1=\bar a x_k+\bar b x_j\in L$, contradicting the independence of the first diagonal. The unit condition enters precisely here.

For unrestricted nonzero scalar coefficients, $2n-1$ rows actually suffice. Interpolate the inputs at $n$ distinct points by polynomials of degree at most $n-1$, evaluate them at $2n-1$ new points, multiply there, interpolate the product and reevaluate at the old points. Lagrange basis evaluations at the new points have no zeros. This shows how the unit requirement changes the cost of the same bilinear task by one.

## 5. From a scalar collision to identical full multisets

An arbitrary scalar pair with the same first moment need not have the same second one. We need an exact equality in a group ring. Here are the details giving a **uniform** bound even if the order of the rows is chosen after seeing the two input lengths.

**Small determinant witnesses.** Take a panel below the claimed cost. Use the restriction to $n=h$ positions above. Put $N$ equal to a common multiple of six and every phase order, and work over $\mathbb Q(\zeta)$ for $\zeta$ a primitive $N$th root. We can choose a failing pair of scalar inputs with entries signed sums of at most
\[
                            C=(n-1)!(n!)^2
\]
powers of $\zeta$. Moreover the equalities of the measured products use only formal identities of polynomials in the phases and the vanishing of individual determinants of size at most $n$.

* For a deficient matrix of rank $r<n$ choose a nonzero kernel vector from signed $r$-minors on $r+1$ columns. It must hit some requested coordinate as in section 3. Use a coordinate vector there in the other slot and compare with the zero input.
* In the partition step extend the rows in $F\cup A$ to $n-1$ independent first-slot constraints, discarding repetitions and keeping $c$ independent of them. This is possible by adjoining rows from the spanning first matrix to a basis of those constraints together with a lift of $c$. The cofactor vector $x$ for those $n-1$ rows works. Its zero readings are vanishing determinants. These $x$ still span $X$.
* For each such $x$, extend the independent active second-slot rows to a basis of second-slot rows. Use its unnormalized dual basis vectors $y$, also made of $(n-1)$-minors. Each pair reads either zero or just one coordinate. In the latter case the nonzero scalar is a product of two determinants of size at most $n$, hence has at most $(n!)^2$ terms.
* If all zero readings have zero target and every two pairs on the same single axis have proportional targets with the correct ratio, there is one linear decoder on all these pairs. The spanning argument and sections 3–4 ruled that out. Therefore we have either a failure against zero or two failures of agreement on one axis. In the latter case multiply the first input in each pair by the **other** pair's nonzero scalar. The readings agree by commutativity on the common axis and by vanishing determinants elsewhere. A target differs. This gives the claimed term bound without dividing. Pad the unexamined positions by zero in both candidates.

**Short relations.** Put $L=\max(3,n!)$. A signed sum of at most $L$ powers of $\zeta$ which vanishes also vanishes at $\zeta^a$ whenever $a$ is prime to every prime divisor of $N$ at most $L$. This is the part of [Mann's argument on roots of unity](https://arxiv.org/pdf/1608.06868#page=17) needed here. To see it, split off $p^e\parallel N$ with $p>L$. Group the terms by their powers of a primitive $p^e$th root. Over the field of the other roots its minimal polynomial is $\Phi_{p^e}$ by the cyclotomic degree formula. A vanishing polynomial of degree less than $p^e$ must have equal coefficients in the $p$ positions of each residue class modulo $p^{e-1}$. Fewer than $p$ terms occur, so every grouped coefficient vanishes. Repeat on the remaining large primes. On the small prime factors the replacement is a Galois automorphism. This proves persistence of every required zero determinant. Formal product identities persist automatically.

**Make positive lists.** Interpret the expressions as signed counts in $\mathbb Z[C_N]=\mathbb Z[T]/(T^N-1)$. Multiply every input in both candidates by
\[
   Q(T)=\prod_{\substack{p\mid N,\ p\text{ prime}\\p\le L}}(1-T^{N/p}).
\]
Each coordinate now has augmentation zero and total absolute mass at most $B=2^{\pi(L)}C$. At every frequency where $Q$ is nonzero the scalar measurement identities survive. The differing diagonal remains different at $\zeta$. At all other frequencies the two inputs agree.

For each coordinate in each slot add the same positive correction to both candidates. For every negative occurrence at $j$ in either candidate use a copy of $T^j(1+T^{N/2})$. At most $B$ such copies are needed across the pair by zero augmentation. These additions vanish wherever $Q$ survives and agree elsewhere. The new lists are nonnegative, with equal lengths at most $2B$. Supplement identically to any desired common length at least $2B+2$ on that side. Use lengths two and three from $1+T^{N/2}$ and $1+T^{N/3}+T^{2N/3}$. They also vanish wherever $Q$ survives. Thus all row observations agree in the group ring by finite Fourier inversion, while one requested diagonal differs. Reading $T^j$ as the label $\zeta^j$ gives equality of the **entire multisets**. All labels have absolute value one.

The [archived examples](../../../artifacts/campaign57_pilot/gln_siblings.json) include two different length-112 by length-16 tensor inputs for five measurements on three siblings. Every measured multiset of 16,128 entries agrees while **all three diagonal lists differ**. The mixed pair of measurement matrices has all maximal minors nonzero in this example. Another example has a dense dependent subsystem and input lengths four and four. The four-row control with sixth roots shows why primitive evaluation alone would be insufficient. A determinant vanishes there and becomes nonzero after squaring.

This step uses large ranks only to make nonnegative inputs and to impose common prescribed lengths. [The finite-sample realization](global_sample.md) lifts these particular witnesses to global sums of rank-one constituents. It also handles unitary marks of infinite order.

## 6. The number-field interpretation

For each completely split $k$-place of $K/k$ there are $d$ siblings. In the local problem order them as actual $K$-places. The source transports conjugate values by [the inverse place equivalence](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/HeckeCharacterAction.lean#L87-L110). At any sibling the labels run through the same list up to permutation. In the actual client the extension is cyclic of prime degree. The local calculation also covers composite $d$. An ordered tensor comparison at that place uses a full $d\times d$ array. To identify the identity-conjugate products throughout that fibre, apply the construction to the corresponding diagonal positions. The local upper bound works even if the other side of a comparison is an arbitrary array. In the actual application **only one** diagonal of that other array is required at each sibling.

On any finite collection of split good places, assign the same row scheme within each fibre. Mark exactly the selected $K$-places with the specified phases. Use unramified characters with those uniformizer values. Assign the trivial character at every other place throughout the union of the underlying $F$-fibres, where $F\le k\le K$. This last protection is required by [the definition of goodness](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/HeckeCharacterAction.lean#L178-L184). The [component prescription](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/GroupRingCancellation.lean#L821-L822), [unramified local construction](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/GroupRingCancellation.lean#L1429-L1447) and [globalization proof](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/GaloisRepresentations/SolubleArtin/PrescribedCharacters.lean#L24-L38) give one finite-order Hecke character per row, used in both slots. Different $k$-fibres can share the same rows, padding by identity queries as needed. For the $2d$ construction use the inverse of the first mark for its paired row. The count is of **packets**, not the number of characters whose powers may be used.

For comparison, the literal prescription in [AxisOrder](group_ring/Axis.lean) asks for a high value at the designated sibling and value one at all its rivals. With positive rank it needs exactly as many marking characters as the largest number of selected siblings above a common $k$-place. They must be distinct in a fibre, and colours can be reused across fibres by the same component prescription. This count is for the derived hypothesis `AxisOrder`. The original `Mark` requires triviality at all other places over the same $F$-place, including other $k$-fibres there. The [single-character construction](sumsets.md) changes the allowable local patterns. It can cost more powers.

Three limits matter in using the table.

1. The lower bound is for identification from local readings on a finite sample, even with global inputs. Coherence across conjugates or across places and advance knowledge of a packet can shrink a search. The [degree-two global study](conjugate.md) has a different information model.
2. The constructed finite observations compare packets **after** the [all-twist decomposition](separation.md). They do not construct cyclic base change or replace the global determination hypothesis.
3. No fixed finite family of finite-order probes can meet the literal positive-rank marking requirement on all split good fibres. In a common normal splitting extension there are infinitely many completely split primes away from the finite exceptional sets. All the marks there are one. This is why a finite sample and the cofinite global question have separate answers.
