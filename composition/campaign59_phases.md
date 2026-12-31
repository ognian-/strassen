# LIX · Two phase triples pass the missing coordinate and still fail

[Forced shape](campaign59_directions.md#two-directions-six-participants) · [Local directions](campaign59_filters.md) · [Concrete test](campaign59_polar.md) · [Rank replay](../artifacts/campaign59/polar.json)

Here is a further exclusion in the 27-product problem. Keep the 21 individually interior products arbitrary. The six other products form two groups. Within a group start with arbitrary mixed factors on both inputs and take three **opposite changes of inner phase**, keeping the same inner second harmonic. Different groups can use unrelated factors, phases and scalings. Require exterior rank two. This includes the natural construction getting two independent phase differences out of each group. **No such bank completes the 49.** The proof does not cover every six-product circuit with exterior rank two.

## The test that succeeds

For a fixed group write its two local angular factors as matrices $U,V$ of size four by two over $\mathbb C$, one row per outer input coordinate. The real parts of these complex expressions have no reality constraint on the individual entries of $U,V$. The changes are $U\mapsto e^{i\theta}U$, $V\mapsto e^{-i\theta}V$. After independent scaling of slots, the exterior images are constant in the group. With two independent exterior directions, only differences within each group can be used. To contribute four missing coordinates, each pair of differences must span both quadratures of its first harmonic. On contracting the inner projection with a real matrix $f$, these are the real and imaginary parts of
\[
                        M_j(f)=U_j f V_j^*,\qquad j=1,2 .
\]
Indeed the second harmonic cancels, the real first harmonic is old, and the imaginary first harmonic gives the inserted reading up to a common scalar. Use the same inner convention as [the local calculation](context/harmonics/rotations.md#2-a-real-product-contains-two-angular-responses).

At the missing mark $\tau$ the four real readings must span the four-space $W$ of ordinary outer multiplication, with no error outside it. Thus each $M_j(\tau)$ has the form $C_j\otimes I_2$, where $C_j$ is a complex two-by-two matrix in the outer output positions. These two matrices and their conjugates are independent. Since $\operatorname{rank} M_j\le2$, each $C_j=p_j q_j^T$ has rank one. The two factors of $M_j$ have complex column rank two. This is possible. Take $p_1=p_2=(1,i)^T$, $q_1=(1,i)^T$, $q_2=(1,-i)^T$, and use $U_j=p_j\otimes I_2$, $V_j^*=q_j^T\otimes\tau^{-1}$. These give all four outputs on $\tau$ even with both input factors of full real rank at each slot.

## A test on every other coordinate

The displayed form forces the column and row spaces of each factor. Hence for **every** $f$ there are invertible $G_j$ independent of $f$ such that
\[
                 M_j(f)=C_j\otimes (G_j f\tau^{-1} G_j^{-1}).
\]
Use the conjugate formulas too. For any $f$ independent of $\tau$ the four second factors are nonscalar. Modulo $W_\mathbb C$ these give four independent directions, by independence of the first factors.

The projected interior span $V_0$ contains $W\otimes H_0$, $\dim H_0=3$. Here $V_0$ denotes a span of products, distinct from the individual matrices $V_j$. Each of the four exterior differences must be in $T+V_0$, because four are needed and they collectively supply the four missing dimensions of $T$ modulo $V_0$. Consequently contraction by any $f$ nonzero on $H_0$ must already give **at least eight** dimensions in $f(V_0)$. Its image modulo $W$ contains all four new directions just found. Full coefficient recovery implies these conditions even before testing the old 49.

If one isolated projective direction is compulsory, choose $f$ killing the plane of the other directions. At least eight of the 21 slots must be on that isolated direction. Projecting away the isolated direction leaves at most thirteen slots to give two ordinary outer products on independent marks. This contradicts the two-row price fourteen. In the [list of survivors](campaign59_filters.md#six-participants-with-two-exterior-directions) this works at $I$ (isolate $D$), at $E_{12}+E_{21}$ (isolate $D$) and on the two remaining one-parameter families (three independent directions). The diagonal mark $\operatorname{diag}(1,-1)$ requires more work.


## The diagonal exception

Here all usable interior weights lie in $\mathcal A=\langle I,J\rangle$ or on $B=E_{21}, C=E_{12}$. The latter two labels are separate from the numbered $C_j$ above. Call the two families $P$ (plane) and $S$ (singletons).

Take **outer** angular coordinates of the projected interior slots, keeping the inner mark. For any sublist write $d$ for the complex rank on the first harmonic, $e$ for the real rank on the second. The angular argument gives $e\ge\lceil3d/4\rceil$ even on a sublist. Indeed its complex right support has dimension at least $\lceil d/2\rceil$ and the [row-space proof](campaign59_partial.md#a-sharp-lower-envelope) used no ordinary outputs at this step.

On all 21 slots the dimension is 21 by minimality (a dependent list would leave at most 20 products for twelve ordinary outputs). Thus $d\ge12$ and $e\le9$. It follows that $d=12$, $e=9$, and the second harmonic identifies $V_0/(W\otimes H_0)$ faithfully. A contraction annihilating the plane retains four independent dimensions in the quotient by $W$. Therefore $e_P\le5$. Killing the two singletons gives $e_S\le5$ as well. Hence $d_P,d_S\le6$. Together they must achieve twelve, so both equal six and both $e$ values are five.

Within $S$ the two different marks are independent, so the two ranks each add. The only possible split is
\[
                        (d,e)=(4,3),\ (2,2)
\]
in some order. Indeed $d\le4$ on a single mark and the split $3+3$ would require $3+3$ on the second harmonic too. A sublist of ranks $d,e$ spans at most $d+e$ real dimensions. Its kernel on the second harmonic consists of ordinary weights and real independence there implies complex independence. Thus at least $21-(6+5)-(2+2)=6$ independent slots occupy the first singleton.

For this singleton the [four-point argument](context/harmonics/metrics.md#2-why-eleven-products-give-four-exceptional-directions) applies. It uses only complex first rank four and real second rank three to locate the four projective directions. They have distinct left and distinct right points. At one direction normalize the second harmonic to be identical. Every difference must be an ordinary weight because the second harmonic is faithful on the quotient. First harmonics on that direction are complex multiples of one rank-one matrix. They can supply at most one independent real difference, so at most two slots on that direction. There must be **two different repeated directions**. At a repeat the nonzero real difference forces both complex factor lines of the first harmonic to have real projective representatives. Thus the original real left and right coefficient matrices have rank one between their output and contraction indices. The two repeated directions give distinct real output row lines and distinct real output column lines.

Take $f$ killing $\mathcal A$ and nonzero on $B,C$. Now $f(V_0)/W$ has exactly four dimensions, since it is a quotient of the nine-space and kills the five from $P$. Over the complex numbers it is exactly
\[
          \operatorname{span}\{C_j\otimes[R_j]\}_{j=1}^4 ,
\]
where indices 3 and 4 include conjugation, and brackets denote the class modulo scalar matrices. The $R_j$ are the four second factors of the formula for $M_j(f)$. Each repeated direction supplies a simple tensor $Z\otimes[R]$ here with $Z$ real rank one and $R$ real rank one on the contraction indices. In particular $[R]\ne0$.

Expand $Z$ in the basis $C_j$. Its support is a union of conjugate pairs. On that support every $[R_j]$ must be proportional to $[R]$, by reading the four coefficients separately.

1. If all $[R_j]$ are proportional, every active product belongs to the space of arbitrary outer weights tensored with $\langle I,R\rangle$. Each of its two-by-two blocks on contraction indices belongs to this pencil. A product whose left factor has rank two would supply two independent blocks with a common nonzero right vector. They would span the pencil, impossible since it contains $I$. Likewise for the other factor. Thus every product in $S$ has both factors singular. For these products the first harmonic is a complex multiple of the second, so $d_S\le e_S$, a contradiction.
2. Otherwise each $Z$ uses one conjugate pair. The real span of such a pair can contain a nonzero real rank-one matrix only if its complex generators share a projective left or right factor. Indeed both coefficients are nonzero and the sum of two simple matrices with both factors independent has rank two. The two $Z$ matrices must therefore use different pairs, by their distinct row and column lines. Each pair spans an entire ruling, either all matrices with one fixed column line or all with one fixed row line. The two rulings must be of the same kind since opposite kinds intersect, contradicting independence of the four $C_j$.

In the second case choose the output basis on the shared side to isolate the two rulings. These lines have real representatives. In each of the two resulting outer rows, say, the allowed contraction matrices lie in a single pencil $\langle I,R_j\rangle$ because the classes are proportional within each pair. A nonzero real product has some nonzero left row there. Two independent right directions would give two independent blocks sharing this left factor, again impossible. Thus **every** product in $S$ has singular right factor. If columns are isolated, every left factor is singular. In the first case each first harmonic is proportional to the second and in the other to its conjugate, with the same choice for the whole family. Either way $d_S\le e_S$. This finishes the exclusion without assumptions on reality of the output lines of the phase construction, beyond using real products.

The obstruction is returned by the **other** marks to a reconstruction which is exact on the proposed missing mark. It relies on keeping all 21 interior products in the same bank. Independently optimizing their readouts one mark at a time would discard the rank split.
