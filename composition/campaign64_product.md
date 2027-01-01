# A single damaged coordinate and rational detection from degree twenty

[Prediction](campaign64_product_forecast.md) · [LXIII starting point](campaign63_product.md) · [Finite proof steps](sixtyfour/product.py) · [Receipt](../artifacts/campaign64/product.json) · [Tests](../test_composition64_product.py)

On the fixed degree-33 Fermat fourfold a **rational-coefficient equation** detecting the marked exceptional summand, allowing a rational primitive Hodge witness mixed with arbitrary other components, must have degree **at least twenty**. This concerns the field of the equation. It gives no lower bound of twenty for complex equations. At nineteen the surviving first-order equations are precisely the rational linear multiples of
\[
             h_6(x^3)=\sum_{|u|=6}x^{3u}.
\]
They really work at order one. None can work at order two.

## Which part of the tensor is changed?

Keep [the coefficient grades](lxii_hodge/grades.md) and [the tube equations](campaign62_scroll_tube.md). At each order they are linear in the marked coefficients and rational in the equation coefficients. Since the latter are rational, the sixth-root action over $K(\theta)$ separates $P_+,P_-$ and $M$. Thus each sign must pass independently, with **the same** marked coefficients through both orders. At first order distinct ordinary residue vectors of the equation modulo three can now be tested separately.

For an exponent $3u+r$, $0\le r_i\le2$, take the compressed label $v=3w+d\mathbf1$ on [the four shapes](campaign63_product.md#the-fifteen-coordinate-lines-must-all-be-filled). Consider all first-order targets $u+w=z$. A row is read when
\[
                   3z_i+d+r_i\le32\quad\text{for all }i.
\]
At nineteen, $|r|=1,4,7,10$. For the last three possibilities every monomial is eliminated by the twenty mandatory labels alone, allowing all 2,880 exceptional labels as partners. For each exponent with each mandatory live row require a distinct remaining exponent at that target. Delete failures until stable. The [receipt](../artifacts/campaign64/product.json) lists the rounds per representative under cyclic shifts of the first five slots, which preserve the marked orbit. The six remaining residue vectors give
\[
                     f=\sum_{a=0}^5 x_a F_a(x^3),\qquad \deg F_a=6 .
\]
For a nonzero $F_a$ the rows of grade one are unchanged from LXIII. The grade-two rows with $z_a=10$ are lost. Common support across the two signs is still necessary by rationality of the Betti witness. The lost coordinate is held fixed across the coefficient test.

## Force an aligned term and repair the missing implication

Call $5e_i+e_j$ aligned with a label orbit if $i$ is its special axis, the one divisible by eleven. We first prove that at least one aligned term occurs. Use the [simultaneous term and orbit test](campaign63_product.md#first-a-finite-support-deduction) under the contrary hypothesis. Here is the full state and transition rule for the modified finite proof.

* Put the current label orbit into the marked order by a permutation of the six slots. Keep the candidate sextic monomial $u$, the set $J$ of **all** special axes of active orbits, and the damaged coordinate $a$. The last slot belongs to $J$. Rotate the first five slots to put $a$ at 0 if it is among them, retaining 5 otherwise. Start with $u_i\ne5$ for each $i\in J$.
* For every mandatory live label $v$ require a distinct monomial $t$ and a label $v'$ with $3t+v'=3u+v$. The state for $t$ in the current order must survive. Also put the orbit of $v'$ into marked order, carrying $J,a,u,t$ by the **same** permutation, then normalizing the damaged slot again. The states for both $u$ and $t$ must survive there.
* Repeat synchronously. An actual solution survives each round in every permitted order, since the nonzero term support and active orbit support occur as their entire product. The counts split by $|J|$ terminate at zero.

Now order an aligned term as $u=(0,0,0,0,1,5)$ by cyclic rotation. Keep the seventeen [binary rows](sixtythree/product.py) in every permutation where they are read. Whenever a term and its orbit are present, force both the other term and its whole orbit. The outcomes are

| Damaged slot | Forced monomials | Forced orbits | Ordered $51$ terms |
|---|---:|---:|---:|
| 0 | 3 | 2 | 2 |
| 1 through 5, individually | 285 | 144 | 30 |

The exception at zero is real for this implication system. Its two forced $51$ terms include $(0,0,0,0,5,1)$. Use that term with the mandatory label $23(19,7,13,10,28,22)\bmod33$. The unshifted target is $(8,29,2,32,32,14)$, still live since only the first entry must absorb the extra unit. There are exactly three possible additional labels
\[
 (8,17,2,29,32,11),\quad (8,17,2,32,29,11),\quad (8,29,2,17,32,11).
\]
Each has special slot five. Reorder **the original aligned term** with whichever label is used, placing that orbit in marked order and the one of the monomial back at slot four by rotation. In each case the damaged slot is now nonzero. This forces all orbits and all ordered $51$ terms, even in the exceptional case. Omitting the last four-entry reading would lose this argument.

## Recover the coefficient law without the damaged grade

Write $T_{ij}$ for the coefficient of $5e_i+e_j$ of $F_a$. We use only the four undamaged $D$ rows in [the earlier proof](campaign63_product.md#then-the-coefficients), in the order displayed there. The first is a swap of compressed entries 1 and 5, the special entry being 7. It forces the label ratio under that directed swap at axes $i,j$ to be
\[
                   r_{ij}=-T_{ij}/T_{ji}.
\]
The second gives $[4e_i+e_j+e_k]F_a=-r_{ij} T_{jk}$, where brackets denote coefficient extraction. Exchange $j,k$ to get $r_{ik}=-r_{ij}r_{jk}$. Thus $r_{ij}=-s_i/s_j$ for nonzero rational $s_i$.

On shape $D$, the units preserving that shape cycle the five ordinary entries regularly. Each directed edge obtained from the swap $(1,5)$ has the same ratio rule, by the [transport of rational ratios](campaign63_product.md#then-the-coefficients). They form a directed five-cycle. Number its values $0,\ldots,4$ in cyclic order for this paragraph only. At a fixed special slot, let $\pi(k)$ be the position of value $k$. On swapping consecutive values along the first four edges the function
\[
                 \operatorname{sgn}(\pi)\prod_{k=0}^4 s_{\pi(k)}^k
\]
changes by $-s_i/s_j$, with $i$ the position of the earlier value and $j$ the later. These four transpositions generate all assignments, so the actual coefficients are proportional to that function. The closing directed edge has ratio $-(s_j/s_i)^4$, also required to equal $-s_i/s_j$. Hence $(s_i/s_j)^5=1$ and rationality forces equality. Every pair of sites is available by choosing a different special slot. This recovers alternation among the five ordinary entries.

Here are the remaining steps to make clear where the field and the common label support enter.

1. The second row now gives $[4e_i+e_j+e_k]F_a=T_{jk}$. The third makes the $3111$ coefficient with triple axis $i$ and singleton axes $j,k,l$ equal to $T_{kl}$. Permuting the singleton axes and varying the spare sites gives one common value $t\ne0$ for all $51,411,3111$.
2. The fourth row moves the special entry to a site $j$. For any fixed ordered pair $i,j$ the ratio $R_{ij}$ on swapping the special entry at $i$ with the ordinary one at $j$ is independent of the remaining entries by ordinary alternation on each side. The row gives $R_{ij}=-t/[3e_k+e_l+2e_j]F_a$ for any distinct $k,l$ outside $i,j$. Thus at fixed $j$ it is independent of $i$, since one can choose $k,l$ avoiding either of two proposed sources simultaneously. Reciprocity makes every $R_{ij}$ the same sign. A three-step circuit of the special entry transposes two ordinary entries, so the sign is minus. All $321$ coefficients equal $t$.
3. Full alternation transports to each other shape by the same unit action. To force the $33$ coefficients use the grade-two target $(0,2,6,8,9,10)$ with the 6 and 8 at the desired pair of sites. Its sole entry 10 can always be placed away from the damaged axis. The other term has type $51$, giving the value $t$. Subtract $t h_6$. The six remaining [one-unknown rows](campaign63_product.md#a-converse-before-the-second-observation) all have grade one and are undamaged. Thus $F_a=t h_6$.

This applies separately for every active axis. Conversely the actual symmetrized rational primitive class from LXIII passes first order for $h_6(x^3)$ and therefore also for every linear multiple.

## The second observation isolates the chosen axis

Write $f=h_6(x^3)\sum_i t_i x_i$. Choose any $t_a\ne0$. At order two retain the all-one grade only and take the [earlier test](campaign63_product.md#the-geometric-obstruction)
\[
                     h=(31,28,16,10,4,1)-2e_a
\]
after permuting its entries so the subtraction is nonnegative. It has degree $60+2(33-19)=88$. Since all labels in the chosen grade agree modulo three, only the square term $t_a^2 x_a^2$ can enter this row. All other terms have a different residue. The same 1,408 contributions give $6t_a^2 c_{v}/99$ up to the common nonzero scale, with $v$ the correspondingly permuted $(1,4,16,22,25,31)$. This is nonzero. In reverse it recovers the impossibility of every extra linear factor even though each first-order marking can be held fixed while that factor changes.

Thus degree twenty is the next question over rational coefficients. The coefficient qualification and the grade splitting are essential. This argument gives no upper bound there.
