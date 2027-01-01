# LXIV · An extra inner direction forces a second obstruction

[Commitments](campaign64_calibrations.md) · [Ten installed purchases and all losses](campaign63_calibrationsedge.md#two-sparse-answers-on-one-list) · [Original six](campaign61_displaced49.md#protecting-the-thirteenth-too) · [Small controls](../test_composition64_calibrations.py)

Keep 49+21 products and every old reading. Lose any one old or new product after purchase. Use all six installations of LXI. Call a new product **separated** when its matrix is $A_i\otimes\beta_i$ with $A_i,\beta_i$ arbitrary real four-by-four dyads. Neither is required to belong to the installed spaces. In particular both outer output directions are free and every purchase may be replaced.

1. For the two sparse outputs of LXIII the exact number of new separated purchases is **ten**. There is no need to freeze the first four terms of the construction.
2. For the original LXI thirteenth answer, **six separated purchases cannot attain gain 100**. In the first through fifth and changed second installations the bounds below give at least $122,136,136,392,392,120$. They already hold on the old answers, even with arbitrarily large scales on the new ones.

The prices are for purchases before a single announced loss. They use no integrality. The upper construction for ten is rational. We leave nine with at least two mixed operands, and gain 100 with six mixed operands changing both outer directions, unresolved.

## Two contractions of the protection relation

Use the [seven physical coefficients](campaign61_displaced49.md#the-six-cycle-in-the-actual-seven) in $M$, with ordinary output space $W\subset M$. An ordinary weight $uv^t$ gives an outer matrix of rank two with column space $u\otimes\mathbb R^2$ and row space $\mathbb R^2\otimes v$. In general ordinary multiplication duplicates the weight. The old span is $M\otimes H$, with $H$ a hyperplane of $K=M+J$ of dimensions ten and eleven respectively. The new targets modulo that span have the form $C\otimes g$, $g\in K\setminus H$. For the single service $C=O$ at weight $(1,1)^t(1,2)$. For the double service take $C=4O-V,O-V$ with $V$ at weight $(1,2)^t(1,3)$. Either of these two has rank four.

Take an irredundant service. A generic relation uses every old and new position, by subtracting answers before and after the corresponding loss as in [LXI](campaign61_displaced49.md#a-rank-rule-for-protecting-an-installed-basis). Absorb the new nonzero coefficients into the $A_i$. Thus
$$
 P=\sum_i A_i\otimes\beta_i\in M\otimes H,\qquad
 \sum_i d_i A_i\otimes\beta_i=C\otimes g\bmod M\otimes H,
$$
where $P$ has all seventy coefficients nonzero.

* Call a position active if $\beta_i\notin H$. Contract with a functional $\omega$ killing $H$, nonzero on $g$ and all active positions. The active dyads $D_i=\omega(\beta_i)A_i$ sum to zero. Their span contains $C$. The two factor ranks $p,q$ (dimensions of their combined column and row spaces) are therefore at least $R=\operatorname{rank}C$. Their sum is at most the number $N$ of active dyads by orthogonality of the factor rows. Even when $\omega$ is special, provided it still sees $g$, at least $2R$ positions must survive.
* There is also a functional $\lambda$ killing **every rank-one matrix in $K\setminus H$** but returning an outer matrix of rank at least two on $P$. Indeed use [the exterior classification](campaign62_calibrations49.md#two-combinations-forced-on-the-very-same-purchases). On banks 1,3,4,5 take diagonal difference in the four weights modulo the old inner seven. On $H$ this selects just the installed $D$ direction, with a nonzero scale. On both second banks all exterior dyads project onto $D$, complementary to the three installed directions. Take an installed coordinate extended by zero on $D$. Extend linearly to the full inner space. Every outer coefficient of $\lambda P$ is nonzero. Its triangular corner gives rank at least two. At equality it is ordinary by the [rank-two calculation](campaign61_displaced49.md#the-six-cycle-in-the-actual-seven) or by eliminating on that corner.

Thus active dyads in $K$ cost positions in the first test but contribute nothing to the second. Write $I$ for the active positions outside $K$, $n=|I|$ and $k=N-n$. Write $r,s$ for the factor ranks on $I$ alone.

## One position beyond twice the rank

Here is the key claim independent of the installed matrices. If $N=2R+1$, $p=q=R$ and $I$ is nonempty then **$r,s\le1$**. In particular even a high-dimensional block returning with zero net contribution cannot be used freely for protection.

Any two active $\beta_i$ must span $g$ modulo $H$. Otherwise a contraction seeing $g$ could lose both. Thus all classes modulo $H$ lie in a two-plane containing the class of $g$. Take $\nu$ on this plane vanishing precisely on the line of $g$ and set $t_i=\nu(\beta_i)/\omega(\beta_i)$. These are zero off $I$ and distinct nonzero numbers on $I$. In addition to $\sum D_i=0$ we have
$$
 \sum t_iD_i=0,\qquad
 \sum d_it_iD_i=0,\qquad
 \sum d_iD_i=\omega(g) C.
$$
Write $D_i=x_iy_i^t$, and let $U,V$ be the row spaces of the two arrays of columns $x_i,y_i$ on all $N$ positions. Restrict to $I$, obtaining $U',V'$ of dimensions $r,s$. On the other $k$ positions the ranks $p_0,q_0$ satisfy
$$
 R-r\le p_0\le k-(R-s),\qquad R-s\le q_0\le k-(R-r).
$$
For example the part of $V$ supported on those $k$ positions has dimension $R-s$ and is orthogonal to the projection of $U$. On $I$, $T=\operatorname{diag}(t_i)$ is invertible and $TU'\perp V'$. Hence
$$ n-1\le r+s\le n.$$
The pairing of $U',V'$ has rank at most $p_0-(R-r)\le r+s-(n-1)$, since it is the negative of the pairing on the $k$ positions, where the part of $U$ supported there contributes zero. As $TU'$ is orthogonal to $V'$, this gives $\dim(U'+TU')\le r+1$. The same holds for $V'$.

**Why polynomial evaluation appears.** Neither space contains a coordinate vector, by the orthogonality with the other multiplied by $T$, and every coordinate occurs. Thus neither contains a nonzero invariant subspace of the simple diagonal $T$, by interpolation. For $E=U'$ put $E_j=\{x:T^i x\in E,\ 0\le i\le j\}$. The first drop is one. Each subsequent drop is at most the previous one, by the injection $T:E_j/E_{j+1}\to E_{j-1}/E_j$. Equality of consecutive nonzero spaces would give invariance. A nonzero $w\in E_{r-1}$ therefore generates a basis $w,Tw,\ldots,T^{r-1}w$ (earlier dependence would also give invariance). All entries of $w$ are nonzero. Similarly for $V'$. Hence in suitable factor bases the matrices $D_i$ on $I$ are nonzero weights times
$$ (1,t_i,\ldots,t_i^{r-1})^t(1,t_i,\ldots,t_i^{s-1}).$$
They span dimension $r+s-1$ by the Vandermonde determinant.

If $r+s=n$, the relation on $I$ has nullity one, so $d_i$ is constant there by the two $t$ relations. Subtract that constant times the protection relation. The command now uses only the other $k$ positions, so $p_0,q_0\ge R$, forcing $r,s\le1$.

If $r+s=n-1$, the ordinary sum of the $D_i$ on $I$ is zero by the pairing bound. Hence $1,t$ form a basis of the two relations there. On $I$, $d_i=a+b/t_i$. Its contribution has rank at most one. Every entry of positive total degree in the evaluation formula sums to zero even after division by $t_i$, by the lower moments of the ordinary sum. Since $p_0=R-r$, $q_0=R-s$, adding back the other positions gives $R\le1+p_0,1+q_0$. This proves the claim.

The equality case $N=p+q$ has a simpler rule, even without the two-plane condition. Choose any $\nu$ annihilating $K$ but nonzero on $I$. On all active positions $TU\perp V$ for the corresponding ratios, so $TU\subset U$ and similarly for $V$. Projection onto the zero positions is a polynomial in $T$. To infer where the command lives one must also use the other contractions. The splitting alone does **not** make its $I$ part vanish. Use the chosen $\nu$. Both factor spaces split over these level sets. Hence their column and row supports are direct sums over the sets. On each nonzero set, $\sum d_it_iD_i=0$ holds separately, giving $\sum d_iD_i=0$ there. Consequently $k\ge2R$ and $n\ge r+s$ by the split zero sums.

## Consequences for two sparse outputs

With at most nine purchases $N\ge8$, so at most one is passive. The second test needs some contribution outside $K$. With eight active positions the equality case gives $k\ge8$, impossible. With nine active positions $p=q=4$, and the claim gives $r,s\le1$, impossible as $\lambda P$ has rank at least two. The [ten separated purchases](campaign63_calibrationsedge.md#two-sparse-answers-on-one-list) meet the bound, including protection of the new purchases.

The lower proof actually needs only one command of ordinary rank four, and any $g$ outside the installed hyperplane in $K$. Either sparse output by itself therefore has the same exact separated price ten on these lists. This differs from the original single command $O$ whose ordinary rank is two.

## Why freeing both directions still fails on six separated products

Return to $C=O$ and exactly six purchases, necessary even with mixing by [LXII](campaign62_calibrations49.md). If every dyad shares the prescribed combined output row or every dyad shares the prescribed combined output column, the [one-sided proof](campaign63_calibrationsedge.md#keep-either-combined-direction-and-free-the-other-one) gives the quoted bounds (168 instead of 120 on changed 2). We show what can evade that proof. There are $j=6-N\le2$ passive positions.

* At equality $p+q=N$ we have $k\ge4$. For $j=0,1$ the second test forces $r,s\ge2-j$, so $n\ge4-2j$ and $N\ge8-2j$, impossible. At $j=2$ all four active dyads belong to $K$ on the inside.
* If $j=0$ and $p+q<6$, at least one of $p,q$ is two. That support must be exactly the corresponding one for $O$, and the one-sided proof applies.
* If $j=1$ and $p+q<5$, $p=q=2$ so both supports on the active positions are those of $O$. The $2R+1$ claim bounds $r,s$ by one (or $I$ is empty). On $\lambda P$ the contribution from $I$ and the single passive contribution must each have rank one, with sum of rank two. This sum is ordinary at a rank-one weight $u'v'^t$. Its column and row supports contain those of the contribution from $I$, which lie in the two supports of $O$. Two spaces of the form $u\otimes\mathbb R^2$ intersect nontrivially only when equal, likewise for the other factor. Thus even the passive position lies on both prescribed supports.

It remains to examine $j=2$. The four active positions have both supports of $O$. The two passive positions alone give $\lambda P$ of rank two, ordinary at a weight $u'v'^t$ with all seven coefficients nonzero. Call that outer matrix $O'$. The two passive dyads have the corresponding supports. Either common output side suffices as before. Suppose then that $u',v'$ each differ projectively from their counterpart in $O$.

**Splitting in the real Strassen coordinates.** Inside $M$ the sum of the two allowed four-dimensional support spaces intersects in exactly $\langle O,O'\rangle$. To see this, rearrange an outer matrix as an output weight tensored with a middle two-by-two matrix. Modulo scalar identity on that middle matrix the ordinary space disappears. The installed slots 1,2,5 numbered from zero have independent middle factors modulo identity,
$$
 \begin{pmatrix}1&0\\1&0\end{pmatrix},
 \quad\begin{pmatrix}1&-1\\0&0\end{pmatrix},
 \quad\begin{pmatrix}1&0\\0&0\end{pmatrix}.
$$
Their output factors are $E_{21},E_{12},(-1,1)^t(1,1)$. None belongs to the span of the two allowed weights. Indeed the only dyad directions in that span are the weights themselves by the two independent pairs, and each of the three displayed output factors has some vanishing installed coefficient. As $\dim M-\dim W=3$, this proves the intersection.

Thus in every correction and in the new command the active terms together have form $O\otimes X$, the passive terms $O'\otimes Y$. At full protection, $Y$ is a dyad in $H$. Indeed in the basis of the two independent passive outer terms $O'$ has two nonzero coefficients, so their two inner dyads are proportional. In every correction $Y$ lies on this same line. By contrast $X$ in every correction comes from a combination of exterior dyads returning to $H$. In the command the active terms must supply $X$ outside $H$.

All active corrections together also use at most one inner direction. Let $T_0$ consist of inner matrices $Z\in K$ for which $O\otimes Z$ is in the span of the four active purchases. Duplication forces both combined factor dimensions of $T_0$ to be at most two. If both are at most one then $\dim T_0\le1$. If either is two, the corresponding four physical factors are independent and span the doubled two-space. Apply their dual basis, restricting the resulting rows to the first block of $Z\oplus Z$. Each is on a fixed line because each purchase has rank one. The restrictions of the covectors to the first input block span its dual two-space, so two suffice to recover $Z$. Thus $\dim T_0\le2$, with one dimension used by the exterior command.

Apply the [return table](campaign62_displaced49.md#what-two-independent-corrections-can-cover).

* In banks 1 and 3, $X$ projects only onto the first extra direction. The unequal diagonal for full protection requires $Y$ of type $D$, thus missing the second extra direction. In bank 2 the returning part projects to zero, while a single dyad in $H$ misses at least one extra coordinate. These cases are impossible.
* On banks 4 and 5, $Y$ must be of type $D$, confined to positions 5,6,9 of the inner list. After dropping these the old corrections lie on a line with outer factor $O$. The [old loss estimate](campaign63_calibrationsedge.md#keep-either-combined-direction-and-free-the-other-one) gives $14(65-9-9-1)-4\cdot63=392$.
* On changed 2 it is $X$ that is confined to positions 5,6. On the other positions only the $O'$ line remains. Its absolute coefficient sum is at least **eleven** times its smallest absolute coefficient. Indeed normalize the weight to $(1,u)^t(1,v)$. The last six absolute coefficients are all pair products of the triples $(1,|u|,|1+u|)$ and $(1,|v|,|1-v|)$ except a matching. Normalize each triple by its smallest entry and sort, obtaining $(1,s,1+s)$ and $(1,t,1+t)$. The sum remaining is at least $3s+3t+2+2st$ by deleting matched sorted entries, which maximize the deleted sum by pairwise swaps. The smallest remaining entry is at most $\min(s,t)$ since at least one of the first two in the first row and likewise first column remains. Thus the six sum to at least ten times their minimum by $2+2st\ge4\sqrt{st}$. The first coefficient adds at least the overall minimum. The same loss test now gives $11(18-1-1)-4\cdot14=120$.

In these bounds erase each required old position and request the old answer using it most. The normalized correction on the retained positions must have that coordinate at least $v_j/(G+4B)$ in absolute value, with $v_j$ the largest inner demand there, $B$ the largest inner absolute bill, $G$ worst loss gain. This follows by subtraction and the triangle inequality. Summing with the line multipliers proves the estimates even if different decoders are used at different losses.

The reverse test is physical. A six-purchase service achieving gain 100 would have to mix levels on at least one operand, **and** use extra outer coordinates on each side somewhere on the list. The old mixed constructions pass the first test but fail the second. Conversely a separated change of both supports can defeat the previous one-sided hypothesis. The independent contractions above still rule it out at that price.


## One genuinely mixed operand still needs ten purchases

There is a shorter dual argument on one side at a time. It strengthens the sparse result. Across the entire new list, permit **one** operand on **one** purchase to mix levels arbitrarily. Its partner remains separated. The exact price of either rank-four command and of the two together is **still ten**. Here and above this is a permission, so the separated list remains a legal upper bound.

Transpose if necessary so that all right operands remain separated. Retain the full-support relation and the coefficients $d_i$ of a rank-four command $C$. Write $\Delta=\operatorname{diag}(d_i)$ and let $Y$ have as columns the right outer vectors. For **each** inner functional $\theta$ the contracted matrices are $X_\theta Y^t$ and $X_\theta\Delta Y^t$ for the relation and command respectively. The left columns are allowed to depend linearly on $\theta$. Restrict to the positions active for some $\theta$ vanishing on $H$. For $\omega(g)=1,\ \omega(H)=0$ we have
$$
 X_\omega Y^t=0,\qquad X_\omega\Delta Y^t=C.
$$
Thus the eight columns of $[Y^t,\Delta Y^t]$ are independent. Otherwise multiply their dependence by $X_\omega$ to kill the second coefficient vector by invertibility, then the first by full row rank of $Y$. Every $\nu$ vanishing on $K$ kills the two answers, so every row of every $X_\nu$ lies in the same complementary nullspace.

Suppose at most nine positions suffice. The mixed purchase, if present, must have an inner slice outside $K$. Its slices share a fixed right factor and span at least a two-plane of dyads, while $K$ has no rank-one line by [the four conics](campaign62_displaced49.md#a-rank-bound-from-the-doubled-representation). Thus the nullspace has dimension one, there are nine active positions, and $X_\nu=x(\nu)z^t$ for one fixed nonzero $z$. Its support includes the mixed position and at least one separated position since $Yz=0$ and all columns are nonzero. A separated position with $z_i\ne0$ forces $x(\nu)$ into its fixed left line $\mathbb R u$. All separated positions outside $K$ have that same left line. Equivalently, on the separated problem alone this eight-column argument and its transpose give the rank-one conclusion of the earlier claim directly, after restricting both sides to their rank-$R$ supports.

In the mixed term, the inner slices indexed by left outer coordinates therefore span a space whose image modulo $K$ is one-dimensional. Its intersection with $K$ has dimension at most one by the same no-line test. Consequently that purchase has the form
$$
 (u v^t)\otimes\beta_1+(w v^t)\otimes\beta_0,
 \qquad \beta_1\notin K,\quad 0\ne\beta_0\in K
$$
with both inner factors dyads sharing the right factor. If $\beta_0\notin H$, then $\lambda$ kills it. As every separated position is active, $\lambda P$ would have column space in $\mathbb R u$. If $\beta_0\in H$, drop its summand for **all** the $H$-annihilating contractions, including the $\nu$ tests. Now every term is separated in these contractions. Transposing the eight-column argument shows all right outer vectors of terms outside $K$ lie on a common line, including $v$. Restoring $\beta_0$ does not change that right line. In this case $\lambda P$ has row rank at most one. Both cases contradict its full old protection.

This return changes the next intervention. A list of nine would need at least two mixed operands, possibly both in a single purchase. In the case of two left operands and no right mixing the same $z$ remains compulsory. Requiring only that each new operand help one erased answer would miss this restriction, since the argument uses the same $d_i$ and the same protection relation against **every** $K$-annihilator.
