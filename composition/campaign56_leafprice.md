# LVI · Can leaf pivots and a twisted block share their products?

[LV localization](campaign55_offtarget.md) · [LIII equality](campaign53_pairing.md) · [Scope](campaign56_plan.md)

## Choice before the cross tests

I expect isolated opposite loops to fail at slack three even with arbitrarily many intact blocks and ordinary deletions. Try combining the available tight product prices with the row and column restrictions of the same observations on intact blocks, twist, and every center. A scalar count on separate projected pairs cannot certify the extension. Test the surviving incident cases of slack four and five by the same argument after eliminating their common block.

## Slack three is impossible

For binary or integral $2\times2$ by $2\times m$ multiplication, any list of $R$ products differing on $k$ cells and changing at least one original zero satisfies
$$
                   7R + 6k - 24m \ \ge\ 4 .
$$
[LV](campaign55_offtarget.md) gives an example at six. The improvement here comes from simultaneous constraints on two products in a many-block list, without any bound on $m$.

[Probe and representative generator](fiftysix/leafprice.py) · [Border ranks](fiftysix/_leafprice.cpp) · [Census](../artifacts/campaign56/leafprice.json) · [Physical controls](../test_composition56_leafprice.py)

### A common vector is forced

Suppose slack three occurs. By LV, in a smallest binary counterexample there are $a$ intact blocks, $a$ genuine deletions with distinct blocks, one opposite wrong loop and $6a+3$ products. In the integral case reduction modulo two preserves every change and product at these slacks. Normalize the loop to
$$
 \begin{pmatrix}1+8&2\\4&8\end{pmatrix}
$$
where entries encode binary short vectors as masks and addition denotes XOR. Apply the [two leaf eliminations](campaign53_tradeoff.md#the-single-product-and-block-calculations) simultaneously across all genuine deletions. The remaining matrix has $a$ central rows and columns as well as the intact blocks and loop. At a center of bit index $c$, the row can have free multiples of short unit $2^{c\oplus1}$ and the column multiples of $2^{c\oplus2}$.

In the first [LV weighting](campaign55_offtarget.md#what-survives-at-three) the $4a+3$ surviving products cost at most 40 each, while the demands are $136a+24a+120$. All seven positive observations must be tight on this one list. In particular for each mask $s$ the grouped long matrix $G_s$ has rank equal to its product count. Otherwise refactoring it would shorten this list. Every minimal refactorization is subject to the same tightness, including the same individual image restrictions.

Let $e_0,e_1$ be unit vectors on the loop coordinates and $f=e_0+e_1$, extended by zero. The [observed space test](campaign55_offtarget.md#what-survives-at-three) gives the following input restrictions there.

* Only masks $7,11,12$ can have a nonzero dot product with $f$.
* Of these, 7 has both local long factors in $\langle e_1\rangle$. For 11 the local output is in $\langle f\rangle$. For 12 the local output vanishes and the local input is in $\langle e_1\rangle$.

The contraction of the loop with $f$ on input has short masks $(11,12)$ in output order. Since $7+11=12$ and any two are independent, this forces
$$
 G_7 f=e_1+q,\qquad G_{11}f=f+q,\qquad G_{12}f=q
$$
for **one common exterior vector** $q$. Indeed away from the loop these three coefficients must all agree. Even on a central row the free short unit cannot affect this conclusion because the span of $7,11$ contains no unit.

Choose $G_s f$ as the first output of a minimal factorization of $G_s$ for $s=7,11$. The associated input has dot product one with $f$, so the two distinguished products are
$$
    (7,\ e_1+q,\ e_1+r),\qquad (11,\ f+q,\ e_t+z),\qquad t\in\{0,1\}
$$
in short, output, input order. Here $r,z$ are exterior vectors as well. On centers 1 and 2, $q=r=0$. On center 2 also $z=0$. To verify the center tests, let $L,P,Q$ be a probe. Let $D,V$ quotient and restrict away the two leaf freedoms. Keep the largest observed row and column spaces that descend, written $p=P'D$, $b=VQ'$. At a center whose output factor is nonzero, $\operatorname{im}pL(s)$ must lie in $\operatorname{im}pL(c)V$ with $L(c)$ denoting the central unit image. The dual input condition uses the rows of $L(s)b$ and $D L(c)b$. This follows by taking a minimum completion of each product and descending. Equality of total ranks forces preservation of every component rank and independence on both sides. Restriction to an observed side then gives the inclusions, also when the other factor touches only centers. The panel checks these rules and their transposes on all seven probes.

### Removing both terms

On probe 0 of LV, the [order-twelve map $K$](campaign53_tradeoff.md#the-maps), the two masks cost eight each. Remove both displayed terms after descent. The measured price must drop by **sixteen**, since all remaining terms together cost at most the old total less sixteen, and subadditivity gives the converse. In fact it drops by **at most twelve**.

Here is a finite verification independent of $a$. Treat the intact blocks together, then each type of center separately. Within each family a basis change on the block multiplicity acts inversely and dually on the two long sides. It preserves all target ranks and observations, including the rank after subtraction. Padding by fresh identical blocks where the two terms vanish also preserves the drop. For $n=2$ on the intact family and $n=1$ on centers, the data to retain at a slot are $(q,(r,z))\in F^n\times F^{2n}$. Choose bases $L,R$ of the subspaces spanned on each side, of sizes $b,d$. All possibilities up to padding have representatives given by the rows of
$$
   \begin{pmatrix} L & X R \\ 0 & R \end{pmatrix},
               \qquad X\in F^{b\times d}.
$$
Indeed expand each side in its chosen basis, obtaining full column rank coordinate matrices $U,V$. Put $U$ into the form $(I,0)^\top$. The first $b$ rows of $V$ are then $U^\top V=X$. After padding, additions of these top rows to the lower ones can make the latter span $F^d$, since all rows together already span it. Such additions on $V$ fix $U$ under the dual action. Reduce the bottom rows to an identity and discard joint zero slots. The construction also works for empty spaces.

The numbers of choices for intact, type 0, type 3, type 1 are $2825,16,16,2$, giving $1,446,400$ per $t$. Type 2 is inert. The largest drop is twelve on 1,287,982 and 1,290,782 choices respectively. The archive gives every other count. These include relaxations allowing more blocks than the original list.

The price is $\operatorname{rk}(PT)+\operatorname{rk}(TQ)-\operatorname{rk}(PTQ)$ with the appropriate descended maps. For each of these three ranks the perturbed matrix is a block diagonal $B$ plus $UV$ of inner size 24. Border $B$ by $U,V,I_{24}$ and eliminate the diagonal blocks. If a local block leaves rows $A$, columns $C^\top$ and corner contribution $Z$, stack the rows, concatenate the columns and add the corner contributions to $I_{24}$ across blocks. The rank saving is
$$
 24-\operatorname{rk}
       \begin{pmatrix}I+\sum Z&C^\top\\A&0\end{pmatrix}.
$$
The C++ loop reduces $C$ first and adds the rows of the corner in its annihilator to the span of $A$. The tests rebuild full matrices on actual examples and verify the border formula directly.

For a reverse check, break the equality of the two exterior output vectors. Use two intact blocks. With low-bit-first masks let the two ordered long pairs be $((2,3),(1,2))$ on the first and $((1,1),(0,2))$ on the second, retaining the loop data. Both choices of $t$ now give sixteen. This tests the obstruction in this observation alone. It does not construct an edited multiplication list. Separate probe counts lose exactly the shared information the deletion test needs.
