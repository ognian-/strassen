# LIX · How the geometry of the missing readings constrains a mixed computation

[Forecast](fiftynine/participants.md) · [Earlier experiment](campaign58_exterior.md) · [Two-row price](campaign59_partial.md) · [One shared direction](campaign59_fibre.md) · [Inner tests](campaign59_filters.md) · [Physical polarizations](campaign59_polar.md)

Keep the actual 49 recursive products for a four-by-four square. Ask also for $A(I_2\otimes J)B$ by real linear readout, with $J$ the inner quarter turn. The [overlapping plane test](campaign59_cross.md) sharpens the unrestricted price range to **23 to 28 additional slots**. Here are sharper conditions on *how* a saving could happen.

## From dates to missing output spaces

Let $M$ be the seven-dimensional local Strassen product space and $L$ the four-dimensional local inserted output space. Write $K=M\oplus L$ and $W\subset M$ for ordinary outputs. The old span is $M\otimes M$, the new demand $W\otimes L$. An added slot is any product of two real linear forms, one on the left input and one on the right, and may mix the two levels freely. Its exterior image is modulo **every** outer form tensored with $K$. Write $q$ for the number of added products so far, $\ell$ for the number of nonzero exterior images and $d$ for their span dimension. These prices assume free retention. A separate physical storage or integer rule can cost more.

Choose any linear map on the inner bilinear space killing $M$ and identifying $L$ with $\mathbb R^4$. On combinations of zero exterior image this gives the same answer for all extensions. Keep the two outer input factors and this four-vector in that order. The inserted demand becomes the full 16-dimensional ordinary output space $T$ of a two-by-two times two-by-eight multiplication, grouping the four-vector with the outer right. Equally we can group it with the left and transpose. The [four-point criterion](context/harmonics/recursive.md#what-the-conic-adds) implies each of the $q-\ell$ individually interior slots has **both** factors separated between the two levels. Its projection is a single pure tensor, possibly zero. Let $V$ be the span of these projections alone, $F=T\cap V$ and $r=\dim F$.

The [new bound](campaign59_partial.md#a-sharp-lower-envelope) shows that the number of independent inserted readings available by this date is at most
\[
             \min\{16,\ \lfloor4(q-\ell)/7\rfloor+\ell-d\}.
\]
Indeed $q-\ell\ge\lceil7r/4\rceil$ and every other usable combination must come from the nullspace of the currently present exterior list, of dimension $\ell-d$. This can overestimate real availability since it forgets the difference between the 49 old slots and the full outer space tensored with $M$.

For complete recovery with $q=27$ we therefore need
\[
            r\ge16-\ell+d,\qquad
            3\ell\ge7d+4 .
\]
For any putative shorter solution one can append individually interior slots to reach 27. The [computed restrictions](../artifacts/campaign59/partial.json) list possible support widths at the first qualifying count for every $1\le d\le11$. This already rules out the proposed three participants in one direction and five in two. The earlier threshold $2d+1$ had used the price of independently finishing each missing coordinate. The extra constraint comes from the price of **what is already present**.

## Two forced shapes

Identify $T$ by output weights $X\otimes Y\otimes H$, with $X,Y$ the outer row and column two-spaces and $H$ the four-dimensional inner output space. Let $U\subset Y\otimes H$ be the span of rows of $F$ and $U'\subset X\otimes H$ the corresponding span after swapping $X,Y$. For example, $h=\dim U$ obeys
\[
                \lceil r/2\rceil\le h\le2(q-\ell)-3r .
\]
Use the same inequality for $\dim U'$. We need the following extra consequence of the harmonic proof.

Suppose $q-\ell$ is exactly the lower bound and $2(q-\ell)-3r=h$. In its notation, the dimension $a$ of the complex right support of all the $D$ columns satisfies $a\ge h$ and $2e\ge a+\dim\operatorname{span}_{\mathbb C}D\ge a+r$. Thus $a=h$ and this support is exactly $U_\mathbb C$. Every nonzero projected individual slot has **both real right rows** in $U$, since its $D$ is rank one and the right angular vector combines the two rows by real and imaginary parts. The same holds on the other side under its equality. Here the two real rows are indexed by the outer contraction coordinate. This conclusion concerns all the projected slots, not just the $r$ output weights.

### One direction, four participants

Now $r=13$, $q-\ell=23$, and both support widths are seven. Thus the annihilator of $F$ of dimension three contains $X^*\otimes\langle b\rangle$ and $Y^*\otimes\langle a\rangle$ for nonzero $b\in Y^*\otimes H^*$ and $a\in X^*\otimes H^*$. Their intersection is nonzero. A tensor in it has the form $x\otimes b=y\otimes a$ in the respective orders. This forces $a=x\otimes\tau$ and $b=y\otimes\tau$ up to scale, for a single $\tau\in H^*$. These two subspaces span the whole annihilator.

Choose $x,y$ to pick the second outer row and column. After contracting by $\tau$, only the **first corner** can be occupied by any projected interior product. All three other output cells must be supplied by the exterior combinations. This is stronger than the dimension statement about $F$. It uses the equality test on every projected slot in both orders. The [one-direction proof](campaign59_fibre.md) excludes this case too. At least **five participants** are needed with one exterior direction.

### Two directions, six participants

Now $r=12$, $q-\ell=21$ and both support widths equal six. We have $F=X\otimes U=Y\otimes U'$ in their respective orders by dimension. Hence $F$ is invariant under every matrix on $X$ and every matrix on $Y$. Applying elementary matrices to isolate and transport each coordinate shows that
\[
          F=X\otimes Y\otimes H_0,\qquad \dim H_0=3 .
\]
Every projected interior product is supported on $H_0$. With $\tau$ annihilating this hyperplane, the four available independent exterior combinations have to supply **all** the outer multiplication at that mark. In particular any lift of $\tau$ to an inner functional vanishing on $M$ and of rank one as an input contraction is impossible. Applying it would give at most six ordinary real products for the outer square which needs seven. A rank-one lift with these properties cannot see any of the other products. The next [inner incidence test](campaign59_filters.md) computes all such marks and the possible remaining hyperplanes. This necessary test does not realize the survivors.
