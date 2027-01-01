# LXIII · An odd price specified in advance and a hidden star polygon

[Prediction](campaign63_calibrations.md#predictions-before-the-fresh-tests) · [Unsigned comparison](campaign62_calibrationsgold.md) · [Signed calculation](sixtythree/calibrationsdihedral.py) · [Accepted signs and rejected subpanels](../artifacts/campaign63/calibrationsdihedral.json)

## The two return groups with signs allowed

Keep both 16-address lists, the physical Walsh middle and all five diagonal and four exterior pairings on either side. Move each pentagon freely, transporting its ten pair slots by the induced action. Now permit an independent sign on the **product** at every used address on either list. This includes arbitrary changes of sign of one entire operand at a slot. Simultaneous negation on both lists is a symmetry and the unused addresses at zero carry no information.

**The 25 diagonal tests alone allow two groups of placements.** For equal embeddings the compatible orders are exactly the pairs
$$
 i\mapsto k\pm i,\quad j\mapsto l\pm j
 \qquad\text{or}\qquad
 i\mapsto k\pm 2i,\quad j\mapsto l\pm 2j
$$
on the two cyclic label sets. Each sign of orientation is independent. Modulo the common negation the first family needs all positive pair products. The second walks **both star pentagons** and negates precisely the second address of each diagonal pair on both sides. Either family prescribes the signs uniquely there. Thus many local orders have the same diagonal measurements, while changing just one list still fails. Allowing all 81 tests removes the stars and forces all remaining exterior product signs positive as well, modulo the common negation. There are exactly $10^2$ placements times two common signs per equal choice of embeddings. Opposite embeddings never pass even one diagonal test.

**Exact comparison.** Use the [original formulas](fiftynine/pentagon.py). On a diagonal pair of slots factor out the common 5. For equal embeddings the four coefficients before Walsh and sign factors are $1-\varphi,1,-1,\varphi$. For opposite embeddings up to conjugation they are $-\varphi,-1,-1-\varphi,-\varphi$. In the latter the coefficient of $\varphi$ is odd for any signs. In the former, store the allowed pairs of two-sign words producing one for each pair of labels. Fix the first left sign positive. Choose the companion sign and enumerate all five right words compatible with this first pair. Every remaining left word is then allowed independently by intersection with the five right words. This is exhaustive.

It suffices for the diagonal count to keep twelve orders per list by rotating and reversing the input labels. A reflection preserves first versus second address in each pair and just permutes the five pairs. For all exterior tests together the quotient still applies. The exterior matrix is a scalar times
$$
 M(u,v)=I+u\begin{pmatrix}0&1\\1&0\end{pmatrix}
       +v\begin{pmatrix}1&\varphi-1\\0&-1\end{pmatrix}.
$$
The five vectors $(u,v)$ progress by the linear step $(u,v)\mapsto(-v,u+(\varphi-1)v)$ starting from $(1,0)$. A reflection through the start sends the second basis vector to $(\varphi-1,-1)$ and fixes the first, reversing the progression. Both operations preserve the identity part and transform the two remaining components invertibly. Thus they preserve the full target, including the exterior sign patterns transported with their addresses. Test the $2^5$ exterior signs per side against all diagonal partners, then both surviving lists together. Out of 144 representatives, 142 fail on the diagonals. The others have indices $(0,0)$ and $(9,9)$ in the receipt. Only the former passes the mixed tests, with unique exterior signs, and it passes the final sixteen tests.

## Exact price before order disclosure

After the 25 diagonal tests the job is **only to decide ordinary versus star**. Use one fixed exterior entry $(0,0)$ on one side and pay for selected pairings with individual diagonal labels of the other side. Before order disclosure, **two distinct labels suffice and one does not**, on either side. For one announced erasure among these added readings the price is three.

For ordinary placements the compatible all-positive realization passes every entry. The test here is whether the partial panel certifies failure of every star realization when the observed readings match the stated targets. It need not classify corrupted ordinary signs that produce other values. For stars, retain all ten possible orders of the exterior side and all 32 signs. The receipt `stars` lists exactly which diagonal labels can pass together. The opposite order only permutes them. At most one passes and every singleton can pass for some physical order. Hence the lower and upper prices including the erasure. With orders normalized, e.g. $i\mapsto2i$ on both sides, the first exterior entry can instead pass only labels 2 or 4 in one direction and only 2 in the other. Ordering information thus predicts a *specific* decisive label. The reverse experiment recovers a missing traversal type from two mixed scalar tests, although matching both entire diagonal histories did not.

## Fixed multiplier on proper integral requests

Use the [golden tensors](campaign62_calibrationsgold.md) $A,B$ of the two product coefficients over the integers and simple tensors over all four binary legs. On the full request $\ker B$ the price is six at each odd multiplier. On a proper request fix the multiplier **before** choosing the lift. The following three results narrow what a global obstruction at one could be.

1. **Every finite congruence test, even simultaneous, passes at one with at most five terms.** On the given rational subspace use its integral lattice. The [odd lift](campaign62_calibrationsgold.md) works after dividing through modulo any power of two. At any odd modulus use the even four-term answer at two on the full space and divide there. Pad to five terms and combine the individual factor entries by the Chinese remainder theorem. One scalar factor per term absorbs all scalar multipliers. This is an existence result for modular readout on the integral requests. It does not give bounded common coefficients over the integers.
2. **Exact unit price at most five occurs on a Zariski dense set even with any prescribed finite binary precision on an extra normal.** More precisely take an integral $C$ independent of $B$ modulo two. For every $m\ge1$ a Zariski dense set of integral $C'\equiv C\bmod 2^m$ admits five terms at one on $\ker B\cap\ker C'$. In particular these successes occur in every binary neighborhood of a saturated codimension-two request. They then work at any prescribed odd multiplier by ordinary scaling.
3. **An entire eight-parameter family of these requests admits a direct integral solution.** Take any extension $X=A+C$ such that at one first-leg input the remaining three-leg tensor is the sum of two integral products. Here the input must be primitive so it can begin an integral basis. The other slice is completely free. For a concrete family fix $C(1,\cdot,\cdot,\cdot)=-e_1^{\otimes3}$ in zero-based slice numbering. The two matrices of the changed slice are
$$
 Q=\begin{pmatrix}0&1\\1&1\end{pmatrix},\qquad
 D=\begin{pmatrix}1&1\\1&1\end{pmatrix}.
$$
Both $D$ and $Q-D$ are dyads. The other slice uses at most three terms as proved below. The exceptional $I(a,i)=ai^t$ from LXII with added normal $I-A$ even has four at one by expanding its four monomials. Its multiplier 15 measured a particular method of lifting.

**Proof of density.** The odd-lift proof gives a five-term sum over $\mathbb Z_{(2)}$ of the form $A+xB+yC$. Here $x,y$ belong to that ring because the two normals have an odd minor. Necessarily $y$ is odd, since otherwise reduction would give a binary five-term answer on all of $\ker B$, ruled out by the [binary census](campaign61_calibrationswords.md#when-six-returns). Choose integer representatives of all factors and $x,y$ modulo $2^m$, with $y$ odd and nonzero. Allow all integer changes of factors preserving these residues. To ensure integral
$$
 C'=(\text{sum of five products}-A-xB)/y
$$
also impose a congruence modulo $|y|$ on all factors. Set $x\equiv0$ there and require the even four-term answer divided by two, padded to five, on the full tensor $A$ modulo the coefficient of $B$. If that even extension is $2A+zB$, instead set $x\equiv z/2\bmod |y|$. The two moduli are coprime. This gives independent arithmetic progressions in all forty factor coordinates, with $x,y$ now fixed. Thus $C'$ is integral and has the prescribed residue.

The sum map has surjective differential somewhere in characteristic zero. Four of the five summands can be coordinate products at corners $0000,0001,1110,1111$. Varying one leg covers each corner and all its distance-one neighbors. These cover every binary word since its first three digits have a majority. Hence the sum map is dominant. A rectangular grid of infinite arithmetic progressions is Zariski dense by induction on coordinates. Its images are dense too, and subtracting a fixed tensor and dividing by $y$ preserves density.

**Proof for the free slice.** For any pair of integer two-by-two matrices pick a primitive common normal in the four entries. Use unimodular left and right changes to reduce the normal to $\operatorname{diag}(1,d)$ in the dual action by Smith reduction. Its integral kernel has a dyad basis
$$
 E_{12},\quad E_{21},\quad
 \begin{pmatrix}-d&1\\-d&1\end{pmatrix}.
$$
The last coefficient is the bottom right entry. Thus the two matrices use the same three dyads with integral coefficients.

These tests leave the fixed-unit question for **every** prescribed proper request open. Congruence agreement can mask arbitrarily large global coefficients, and density is compatible with exceptional infinite families. In contrast the signed star test knows a finite exact stopping rule because the complete signed histories form a finite list.
