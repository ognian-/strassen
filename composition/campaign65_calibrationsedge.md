# LXV · Two mixed purchases on one operand side still need ten

[Prediction](campaign65_calibrations.md) · [Physical banks](campaign61_displaced49.md) · [Original list and losses](campaign63_calibrationsedge.md#two-sparse-answers-on-one-list) · [One mixed purchase](campaign64_calibrationsedge.md#one-genuinely-mixed-operand-still-needs-ten-purchases) · [Controls](../test_composition65_calibrations.py)

Keep all 70 old purchases in each of the six installations, and every old reading. Lose any old or new product after purchase. Allow arbitrary real linear operands. A separated purchase has one outer and one inner factor on each side. Now permit **two** left operands anywhere in the new list to mix levels freely, all right operands separated, or vice versa. The exact number of new products remains **ten** for either of the rank-four commands $4O-V,O-V$ and for both at once.

This result does not assume frozen factors, bounded gain or just one direction of movement in either output. It tests a different permission from releasing **both** operands of the same purchase. We keep the original gain-100 comparison as a control. Six separated purchases are impossible there by the [second contraction](campaign64_calibrationsedge.md#why-freeing-both-directions-still-fails-on-six-separated-products). The two mixed operands proved insufficient here are tested on the rank-four commands, not on that rank-two gain problem.

## A common displacement

Use the [conventions of LXIV](campaign64_calibrationsedge.md#two-contractions-of-the-protection-relation). The old space is $M\otimes H$, with $H$ a hyperplane of $K$. Write $g\in K\setminus H$, and $C$ for either rank-four outer command. Take an irredundant service of at most nine new purchases. The protection argument gives a relation with every new coefficient absorbed into its term, whose new sum $P\in M\otimes H$ has all seventy old coordinates nonzero. A second combination $Q$ with coefficients $d_i$ equals $C\otimes g$ modulo $M\otimes H$. A functional $\lambda$ annihilates the space $E$ spanned by *all* rank-one matrices in $K\setminus H$, with $\lambda P$ of rank at least two. At equality it is ordinary, hence its column and row supports $U,V$ satisfy
$$
          (U\otimes V)\cap M=\mathbb R(\lambda P).
$$
Here ordinary means duplication of the same output weight over the middle index. At rank two and full support this intersection follows from the [installed coordinates](campaign64_calibrationsedge.md#why-freeing-both-directions-still-fails-on-six-separated-products). Indeed the three independent middle factors modulo identity there have exceptional outer weights, each missing some old coefficient, so none can be proportional to this full weight.

It suffices to treat the two mixed left operands. Transposition swaps the two lists of factors, and the conic determinants used below change only by sign. By LXIV both mix genuinely. For an inner functional $\theta$ write the outer contractions of the protection and command as $X_\theta Y^t$ and $X_\theta\Delta Y^t$, where $Y$ has the fixed right outer columns $y_i$ and $\Delta=\operatorname{diag}(d_i)$. For every $\omega(H)=0,\ \omega(g)=1$ these contractions are zero and $C$. Both stacks
$$
       [Y^t,\Delta Y^t],\qquad [X_\omega^t,\Delta X_\omega^t]
$$
have rank eight. Multiply a dependence by $X_\omega$ or $Y$, respectively. In particular no such choice can kill two positions. A genuinely mixed operand has an inner slice outside $K$ because the [four conics](campaign59_filters.md#the-two-lists) contain no rank-one line. Restricting to the positions active for some $H$-annihilator, $X_\nu$ for $\nu(K)=0$ has every row in the common left kernel of the first stack. Thus there are nine active positions, the kernel is one-dimensional, and $X_\nu=x(\nu)z^t$.

Let $Z$ be the support of $z$. It contains both mixed positions. Outside it the separated factors are all exterior dyads, hence lie in $E$. If only the two mixed positions occurred then $Yz=0$ would make their right factors proportional, contradicting $\operatorname{rank}\lambda P\ge2$. A separated position in $Z$ forces $x(\nu)$ along a fixed line $u$. Absorb $z_i$ into $y_i$ there. Thus on $Z$ each position is
$$
         (u y_i^t)\otimes B_i+(w_i y_i^t)\otimes B_i^0,
              \qquad B_i\equiv B_j\bmod K,\quad B_i\notin K,             \tag{1}
$$
where the second term is absent for separated positions. In a mixed position $B_i,B_i^0$ are inner dyads with the same right factor, $0\ne B_i^0\in K$, and $u,w_i$ are independent. Indeed the slices project to a line modulo $K$, and at most one independent slice can be in $K$ by the same no-line test. Also
$$
                    \sum_{i\in Z}y_i=\sum_{i\in Z}d_i y_i=0.            \tag{2}
$$

If both $B_i^0$ are exterior, $\lambda P$ has only one column direction. If both are in $H$, omit their summands in every $H$-annihilating contraction. Now all positions have fixed left and right directions in these contractions. Transposing the first stack argument forces all $y_i$ on $Z$ proportional. Restoring the omitted terms still gives just one row direction of $\lambda P$. Thus call the two mixed positions $h,m$ with $B_h^0\in H$ and $B_m^0\in E\setminus H$.

## Reduction to three dyad classes

Subtract $d_m P$ from the command to make $d_m=0$. Write $N=Z\setminus\{m\}$ and $t_i=\omega(B_i)$ on $N$. The $t_i$ are pairwise distinct, since adding a suitable $\nu$ to $\omega$ shifts all by the same arbitrary scalar and two positions cannot vanish. On these positions the second stack has rank at most two, hence $|N|\le3$. The $y_i$ there span all of $Y_Z$ by (2), of dimension at least two. In fact it is **exactly two**. If three were independent then (2) forces all $d_i=0$ on $Z$. The remaining five positions have both factor ranks four by the command. Their unweighted product has rank at least three, but its negative is the contribution of $Z$ of rank at most two in the $\omega$ protection.

It follows that $\lambda P$ has rank exactly two with supports $U=\langle u,w_h\rangle$ and $V=\langle y_i:i\in Z\rangle$. For every $\theta$ killing $E$, both $\theta P,\theta Q$ lie in $M$ with these supports, thus on the same line. Comparing the $w_h$ component proves
$$
 \theta Q=d_h\theta P,\qquad
 \theta P=(u v^t+w_h y_h^t)\theta(B_h^0)
$$
for some $v$ independent of $y_h$. Consequently, modulo $E$,
$$
 \sum_{i\in Z}y_i\otimes B_i=v\otimes B_h^0,\qquad
 \sum_{i\in Z}(d_i-d_h)y_i\otimes B_i=0 .                              \tag{3}
$$

If $N=\{h,l\}$, equations (2),(3) imply
$$
 B_h-B_m\equiv \alpha B_h^0,\qquad B_l-B_m\equiv \beta B_h^0
                 \pmod E,\qquad\beta\ne0.                             \tag{4}
$$
The same conclusion holds for some separated $l$ when $|N|=3$. Here is the additional argument. Let $X_0,Y_0$ denote the five outside columns in the $\omega$ contraction. Restricting $X_\omega Y^t=0$ to $V^\perp$ gives a two-dimensional kernel for $X_0$, since $Y^t$ is injective there and all other coordinates vanish. Thus $\operatorname{rank}X_0\le3$. The command forces equality and $u$ outside this column space, since position $m$ has coefficient zero. Projecting the protection modulo this column space gives
$$
            \sum_{i\in N}(t_i-c)y_i=0
$$
for some scalar $c$ using (2). The three columns have nullity one, so $d_i=L(t_i-c)$ for $i\in N$ with $L\ne0$ by the command. In particular these three coefficients are distinct.

The three $y_i$ on $Z\setminus\{h\}$ likewise have rank two by (2). If $d_h\ne0$, their relation with coefficients $d_i-d_h$ has no zero. By (3) and uniqueness of that relation all three $B_i$ there agree modulo $E$. Then (3) has left side supported on $y_h$, impossible. If $d_h=0$, the two separated $y_i$ are proportional and their $B_i$ agree modulo $E$. The sum of those two $y_i$ cannot be zero by the same support argument. Combine them in (3) to obtain (4).

## The phase conics force the forbidden simultaneous deletion

Equation (3) already excludes banks 1, 2 and 3. Modulo $E$, $P$ has only the one inner direction $B_h^0$. By the [return table](campaign62_displaced49.md#what-two-independent-corrections-can-cover) on 1 and 3 it must project along $D$ and then the second installed extra is missed. On 2 any return from $E$ has zero projected weight and one dyad in $H$ cannot cover all three extras.

In 4 and 5, $B_h^0$ is on phase conic 5 in zero-based numbering. $E$ is contained in the sum of the conic planes at 0 and either 1 or 2. In changed 2, $E$ is on conic 5 and $B_h^0$ has to come from conic 2 to cover the three extra coordinates. Adjoin conic 0 for a relaxation. In each case call the two exterior conics $A,B$, interchanging them so $B_m^0$ is on $A$.

Use the [actual phase factors](fiftynine/polar.py), in order first the old factors and then their quarter turns. The left bases of $A,B$ concatenate to a basis of four, and so do the right bases. In these coordinates the two conic planes span the block-diagonal space $E'$ of two symmetric two-by-two blocks. It contains $E$. For the factors of $B_h^0$ write their two blocks as $(x,y)$ and $(p,q)$, respectively. If the phase parameter is $(s,t)$, direct substitution gives
$$
  (\det[x,p],\det[y,q])/(s^2+t^2)=
   \begin{cases}
    (1,1)& (0,1,5),\\
    (-1,1)& (0,2,5),\\
    (-1/2,1/2)& (5,0,2).
   \end{cases}
$$
The triples indicate the two bases before interchange and the tested conic. Thus both pairs are independent over the reals. Apply common left and right basis changes on each block to make $p=q=e=(1,0)^t$, retaining this independence and symmetric blocks.

By (4), $B_h-\alpha B_h^0$ is a nonzero dyad with right factor $(e,e)$. Its difference from $B_m$ is in $E'$, and $B_m$ has right factor in the first block. The upper right block therefore forces the left factor of the difference-adjusted $h$ dyad to be $(0,z)$, and symmetry of its lower right block gives $z=k e$ with $k\ne0$. Thus $B_m$ modulo $E'$ is represented by the single lower left block $k ee^t$.

Write $B_l=(X,Y)(U,V)^t$ in block notation. The off-diagonal equations from (4) are
$$
 XV^t=\beta x e^t,\qquad YU^t=(k e+\beta y)e^t.
$$
Both right sides are nonzero. Hence $U=u'e,V=v'e$ with nonzero scalars. Symmetry of $XU^t-\beta x e^t$ now forces $u'=v'$ because $x,e$ are independent. Therefore $B_l$ shares the right factor of $B_h$. In fact the two displayed equations determine $B_l$ exactly as
$$
             B_l=(B_h-\alpha B_h^0)+\beta B_h^0 .
$$
This returns from the relaxed $E'$ to the actual $H$ without a relaxation gap. In every $\omega$ test, $t_l=t_h$. The forbidden double deletion proves the theorem.

The key transfer is a restriction on *differences* of admissible purchases. A single-plane rank calculation leaves a free displacement. Two independent phase planes test the same displacement on both factors, and the common right factor then forces an actual equality of the old readings. The converse experiment is to mix both sides at the very same purchase, where that final equality has no given common factor.


## Both operands mixed in a single purchase

For the second intervention the interval narrows to **nine or ten**, with stringent necessary conditions at nine. In particular a pair of completely unrestricted operands in that purchase must **both** have level rank exactly two. Rank three or four on either side cannot achieve nine. At the surviving rank the old answer recovered away from the exterior space must have one ordinary outer direction. There is also a dichotomy between the off-diagonal entries of a two-by-two table and a **whole physical conic**.

Here is the bound. Let the mixed operands be four-by-four matrices $L,R$ with outer coordinates indexing rows, and level ranks $p,q\ge2$. The remaining $N$ purchases have outer dyads $x_i y_i^t$ and inner dyads $B_i$. Normalize $P$ as before, and subtract a multiple of it so the mixed coefficient of $Q$ is zero. Write $X,Y$ for the arrays of separated outer columns, $D=\operatorname{diag}(d_i)$ for their command coefficients, and $T_\theta=\operatorname{diag}(\theta(B_i))$. In the convention $\theta(l r^t)=l^t\theta r$, for every $\theta$ killing $H$ we have
$$
          X T_\theta Y^t=-L\theta R^t,\qquad
          X D T_\theta Y^t=\theta(g)C.                                \tag{5}
$$
In particular $X,Y$ have rank four. In a row dependence $u^tX+v^tXD=0$ substitute $\nu(K)=0$ into (5). Then $u^t L\nu R^t=0$ for every such $\nu$. If $u^tL\ne0$, its products with the whole row space of $R$ would constitute a rank-one line in $K$. Thus $u^tL=0$. Now take $\omega(g)=1$ in (5), forcing $v=0$ and hence $u=0$. This proves $N\ge8$, with the transposed assertion as well. Unlike omitting the mixed product before testing protection, the argument counts it once while permitting both of its directions to move.

At nine invert the stack:
$$
 \begin{bmatrix}X\\XD\end{bmatrix}^{-1}=[F,G],\qquad
 T_\theta Y^t=-F L\theta R^t+\theta(g)GC.
$$
Here the inverse notation refers to the vertical stack, of size eight by eight. On $Z=\{i:B_i\notin K\}$ use $\nu$ to see that $y_i$ belongs to the column space of $R$, and $l_i$, the transpose of row $i$ of $FL$, is nonzero. Off $Z$ the row is zero again by the no-line test. No $B_i$ is in $H$, as then row $i$ of $G$ would vanish too. The set $Z$ is nonempty since $F$ is injective. For $i\in Z$,
$$
          l_i\otimes R^t(y_i^\perp)\subset K .
$$
The second factor has dimension $q-1$. The no-line test gives $q=2$, and the transpose gives $p=2$ and $x_i\in\operatorname{im}L$ on $Z$. Thus $\lambda P$ again has rank exactly two with the full supports $U=\operatorname{im}L,\ V=\operatorname{im}R$. All contractions of $P,Q$ killing $E$ lie on this same ordinary line.

In the inner rectangle $S=\operatorname{im} L^t\otimes\operatorname{im} R^t$, the space $K\cap S$ contains at least two dyads with independent left and right directions. Indeed the $l_i$ span the two-plane since $F$ is injective, and two independent left factors cannot use proportional right factors. Hence either

* $K\cap S$ is exactly a diagonal plane in corresponding bases, or
* it has dimension three and its rank-one locus is an entire one of the four physical conics. The [real plane argument](campaign62_displaced49.md#a-rank-bound-from-the-doubled-representation) gives the latter since a rank-one line is excluded.

There are only two to four positions in $Z$. The lower bound follows from the rank of $FL$, the upper from the independence of the stacked columns $(x_i,d_i x_i)$ on the two-dimensional outer support $U$. In the diagonal case, call the two inner basis dyads $h_1,h_2$. Choose dual outer columns so the mixed product has these on the diagonal and the two inner crosses off it. The restrictions of $\nu(K)=0$ to $S$ are precisely the two independent off-diagonal functionals. Every $i\in Z$ has just one of these two directions modulo $K$. Indeed the corresponding row of $FL\nu R^t$ must always be proportional to $y_i^t$, forcing its left contraction to have only one component. The transposed argument forces the corresponding $x_i$. Thus each non-$K$ position has exactly the outer direction of one off-diagonal entry. Each occurs once or twice by (5) and the stack bound. A singleton has $d_i=0$. In particular two singletons require a rank-four command carried entirely by the six exterior purchases.

### A further test when an inner diagonal is visible

Suppose, still in the diagonal case, that an $h_i$ is outside $E$. Each such $h_i$ is a dyad in $H$. Since every projection of $P$ killing $E$ is on one outer line and the two crosses contribute nothing to its diagonal entries, the entire inner part of $P$ modulo $E$ is proportional to that dyad. This already rules out 1, 2 and 3 by the return table. On 4, 5 and changed 2 that dyad must again come from the distinguished conic $h$ of the preceding determinant test. If both are outside $E$, they are on that same conic and the rectangle contains its whole plane, contrary to the diagonal case.

Suppose $h_1$ is outside and $h_2$ inside $E$. **Both crosses cannot be singletons.** In that situation project the protection on $\omega$ as in (5). The six exterior purchases span four outer factors on either side by the command, hence their unweighted contracted sum has rank at least two. The two diagonal entries of the remaining two-by-two contribution are $0,\omega(h_2)$. Consequently *both* off-diagonal entries must be nonzero. For the other projection, modulo $E$, the two-by-two matrix of coefficients of $h_1$ has rank two with bottom right entry zero. Thus both off-diagonal entries must be nonzero there as well.

Use the same two symmetric blocks as in the determinant test. A dyad in $E$ must be on one of its conics, since it is block diagonal, so take $h_1=(x,y)(e,e)^t$ and $h_2=(p,0)(p,0)^t$ after scaling and choosing the first block. Independent left and right scaling of the second factor pair is harmless (it merely rescales the dual outer directions). Both $x,e$ and $y,e$ are independent. In position 12, the one correcting dyad must be congruent modulo $E$ to
$$
            (x,y)(\alpha e-p,\alpha e)^t,\qquad \alpha\ne0 .
$$
If $\alpha e\ne p$ the congruence determines the dyad exactly. Its two off-diagonal blocks are prescribed and nonzero. After fixing the first left factor block to $x$ and the second right block to $\alpha e$, the other left block is a multiple of $y$. Symmetry of the lower right difference forces that multiple to be one. The other right block is then forced too. This would leave just $\alpha h_1$ in position 12, invisible to $\omega$. Hence $p$ must be proportional to $e$. In position 21 the same argument with left and right exchanged forces $p$ proportional to $x$, a contradiction.

Thus even in the surviving diagonal case a visible inner diagonal requires a doubled cross. This leaves real questions at nine. In particular the conic plane case, two invisible diagonals, and repeated cross directions with potentially different command coefficients require further analysis. We do not infer from the same-side theorem that mixed permissions on opposite sides have the same price.
