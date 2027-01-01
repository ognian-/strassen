# Exactly six new purchases for the thirteenth answer

[Forecast](campaign62_calibrations.md) · [Installed products and prices](campaign61_displaced49.md) · [Inner product directions](campaign59_filters.md#the-two-lists) · [Controls](../test_composition62_calibrations.py)

Keep each of the five installed 49+21 lists and also the **changed** second list of LXI. Demand all 28 earlier answers plus the specified thirteenth inserted reading there, with loss of any one old or new product. The price is **exactly six additions on every list**, over the reals and over the rationals. For the lower bound the extra demand modulo the 70 can be any ordinary outer weight whose seven coefficients are all nonzero times any inner direction outside the installed hyperplane. This includes LXI's $O$ with coefficients $(3,-1,4,2,1,2,1)$. The upper bound and the bills below concern LXI's actual demands.

## Two combinations forced on the very same purchases

Use the notation of [LXI's six-cycle](campaign61_displaced49.md#the-six-cycle-in-the-actual-seven), with $H$ the installed inner ten-space and $K$ the inner eleven-space. Suppose five new products suffice. Fewer can be extended by duplicating a product. Delete any purchase never needed under any allowed loss before doing this. Every remaining old and new position participates in a linear relation. Indeed subtract a representation using it from a representation after losing it. A generic relation then uses every position. Thus the five rank-one matrices have a linear combination $A$ in $M\otimes H$ with **all** its 70 old and five new coefficients nonzero. They also give a combination $B$ congruent modulo the old span to the additional answer. These combinations are independent.

Write the matrix of the pencil $\lambda A+\mu B$ in LXI's outer bases, suppressing the argument on its seven inner blocks.
$$
\begin{pmatrix}
 p-f&0&c-f&-e\\
 0&a&0&e\\
 -b&0&-c&b\\
 d+f&-d&f&0
\end{pmatrix}.
$$
Each block is in $K$, and at every projective parameter other than $A$ each is outside $H$. Call a cycle edge $a,b,c,d,e,f$ bad if its block has rank one. At any such parameter all six blocks are nonzero.

**An edge can be bad at most once away from $A$.** Otherwise two inner products outside $H$ combine to give its value at $A$. Project to the four weights modulo the old inner seven. By [the four conics](campaign59_filters.md#the-two-lists), for banks 1 through 5 the available exterior directions come respectively from

1. the plane of $I,J$,
2. the single line $D$,
3. the lines $B,C$ of that classification,
4. the plane and one off-diagonal line,
5. the plane and one off-diagonal line.

For the second bank, changed or unchanged, the combination in $H$ has zero projected weight. For 1, 3, 4 and 5 it has equal diagonal entries and cannot use the installed $D$ coefficient since the other two installed directions have equal diagonals and $D$ has opposite nonzero diagonals. Both outcomes contradict full support. This argument permits a rank-one edge **at** $A$ in the changed bank.

## Counting the exceptional parameters

Each new term has a real linear coefficient nonzero at $A$, hence vanishes once, away from $A$. If $k$ terms vanish at the same parameter, the matrix has rank at most $5-k$. Any two disjoint cycle edges give a triangular corner, so their ranks add as a lower bound. Thus $k\le3$. For $k=3$ all six are bad. For $k=2$ at most two edges are good since all good edges must meet.

For $k=1$ the only additional issue is whether just **one** edge could be bad. Restrict to the bottom right three by three cycle. The other five ranks would all be two by the corner bounds. Rotate rows and columns around this cycle so the bad edge is $b$. The rows containing $a,e$ and $d,f$ already span four dimensions. In fact each of these block rows has rank two, since the other has rank two even on the column it alone meets. To generate the row with $c,b$, projection on the $f$ column must use both dimensions of the $d,f$ row, hence also produces rank two on the $d$ column. Cancelling there requires both dimensions of the $a,e$ row, forcing rank two on the $e$ column, a contradiction.

Thus every parameter with any bad edge consumes at least $2k$ distinct bad incidences out of six. At least two of the five vanishing terms lie at **different**, entirely good parameters. Each such matrix has rank four with all cycle ranks two.

## Rank four forces an ordinary outer matrix

At a good parameter the first and second cycle block rows (those with $a,e$ and $c,b$) span the full row space. Each has rank two by projection on its private column, so the two blocks in each share column space. Write the last row as their combination by left multipliers $L,R$, and the top row by $X,Y$. Then
$$
 d+f=-Rb=Le,\quad -d=La,\quad f=-Rc,\quad
 p-f=-Yb,\quad Xa=0,\quad c-f=-Yc,\quad -e=Xe+Yb.
$$
Since $Xe=0$, $p=e+f$. Also $Yc=-(1+R)c$ implies $Yb=-(1+R)b$, whence $b-d=p$. Finally $(1+L)Yb=-b$ implies $(1+L)Yc=-c$ and $L(c-f)=f=L(e+a)$. The columns of $c-f$ lie in the column space of $e$ since $-Yb=e$. On that space $L$ is injective by $La=-d$. Therefore $c-a=p$ too. These three linear identities are precisely membership in the ordinary outer four-space $W$ with inner coefficients, as checked on the actual seven.

The two parameters imply that the **whole pencil** is ordinary on the outside. In input coordinates it consists of two identical diagonal copies of a matrix pencil. Both the combined column span and combined row span therefore have even dimension, at most five, hence exactly four. Project every purchase onto those supports. At $A$ all five coefficients are nonzero, so its rank is at least $4+4-5=3$ by the product rank inequality. By evenness it is four.

## The last obstruction is a repeated eigenvalue

Identify $A$ with the identity on the common supports, preserving the identical copies. The other matrix has the form $T\oplus T$ for a real two by two matrix $T$. Five real dyads imply that it differs from a real diagonalizable matrix by rank at most one. Indeed choose four whose left and right columns are both bases by expanding the determinant of $A$. On these four alone the corresponding pair $A',B'$ has $B'(A')^{-1}$ real diagonalizable. Subtract its product with $A$ from the second matrix. Only the fifth left column remains.

A nonreal eigenvalue of $T$ would have geometric multiplicity two over $\mathbb C$ and would survive this perturbation. For a single defective real eigenvalue subtract its scalar, leaving $N^2=0$, $\operatorname{im}N=\ker N$ of dimension two. Every $D=N+u v^T$ of rank at most three has a nonzero intersection of image and kernel in this case. If $v^T$ annihilates $\ker N$, use the nonzero image of $N$ on $\ker v^T$. Otherwise some nonzero element of $\ker N\cap\ker v^T$ has a preimage by $N$ in $\ker v^T$, by adding a vector of $\ker N$ to a preimage. This also excludes diagonalizability. A scalar $T$ contradicts independence. Two distinct real eigenvalues would give two parameters away from $A$ with rank two, making every edge bad twice. This closes the lower bound.

## Physical control

The [six-purchase witnesses](campaign61_displaced49.md#protecting-the-thirteenth-too) already pay for every old and new erasure. In bank order including changed 2 last, their mixed peaks are $290,294,320,3126,2988,655$ with least multipliers $96,96,96,576,2880,288$. Separated peaks are $296,300,326,3162,3024,664$ with multipliers $48,48,24,288,1440,72$. These are exact under the archived scales, with no minimization of heights. The answer count matters. Changing representatives saves two for protecting twelve and saves **nothing** for the specified thirteenth. The new obstruction needs both the deleted-position experiment and the ordinary outer representation. It gives no lower bound of six if a sparse thirteenth weight may be selected freely. Try a weight with one vanishing cycle coefficient first.
