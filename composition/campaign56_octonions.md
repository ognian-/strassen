# Can a change of parentheses change a Julia decision?

[Proposed LVI experiments](campaign56_plan.md) · [Arithmetic observations](campaign56_cohomology.md) · [Critical orbit proof checker](lvi_pilot/triples.py) · [Evidence](../artifacts/campaign56_pilot/triples.json) · [Tests](../test_lvi_triples.py)

**Yes. On the LV prime populations two overlapping octonion triples change the number of disconnected complex return Julia sets from 10 to 12 out of 30.** Every record has the same five-vector Gram matrix. Each triple separately has the same distribution in both populations. A nonzero spiral displacement can be included throughout. The result uses one fixed assignment from the five given bits to five directions. A [single rational rotation](#a-rigid-rotation-removes-the-factor-two) then gives a full integral basis while leaving every Gram entry fixed. The primes are not assumed to carry a preferred octonion frame.

## The proposed example and an essential control

In the [Theory 315 convention](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory315-rdic.md) set $\varphi(a,b,c)=\langle ab,c\rangle$, $[a,b,c]=(ab)c-a(bc)$ and $\alpha=\|[a,b,c]\|^2/4$. For imaginary inputs the [Harvey–Lawson identity, IV, Theorem 1.6](https://archive.ymsc.tsinghua.edu.cn/pacm_download/117/6313-11511_2006_Article_BF02392726.pdf#page=68) is
\[
             \varphi^2+\alpha=\det\operatorname{Gram}(a,b,c).
\]
Our $\varphi$ is a real three-form, distinct from the graded reassociation sign in Theory 315. At fixed Gram, $\alpha$ and $|\varphi|$ determine one another. Only the signed form carries the additional orientation. Neither scalar stores the direction of the associator vector.

The suggested triples give $(\varphi,[a,b,c])=(1,0)$ and $(0,2e_7)$. The coupled quadratic maps are $z^2$ and $z^2+1$. The first critical point stays fixed and the second escapes through $0,1,2,5,26$. They have connected and disconnected Julia sets respectively by the [polynomial criterion in DeMarco, Theorem 5.4](https://people.math.harvard.edu/~demarco/Math295/Math295_updated.pdf#page=28). In fact with the parameter $\alpha$ on any orthonormal imaginary triple, the connected range is precisely $|\varphi|\ge\sqrt3/2$. For $0\le\alpha\le1/4$ the smaller nonnegative fixed point bounds the critical orbit. Above $1/4$ the increasing orbit cannot have a finite limit.

There is an important limitation even with arbitrarily many moving centres. For $r\in\mathbb R$ and $u$ imaginary,
\[
                 (r+u)^2=r^2-\|u\|^2+2ru.
\]
Thus $x\mapsto x^2+c_j$ commutes with **every simultaneous orthogonal change of the imaginary inputs** and corresponding change of output. This remains true for a whole list of parameters which generates the full algebra. The [transport calculation](campaign56_transport.md) shows exactly how far this extends with moving frames. A literal square sees no associator. We keep complex dynamics with a triple-dependent parameter, transport followed by a marked observation, and genuinely bracketed updates as three separate experiments.

## An integer experiment with constant pair geometry

Use the [six physical prime records](campaign55_ulamodd.md#a-physical-witness), including all ten rotations of each. On one record take slots $0,1,3,5,7$ in that order. Convert their bits $x_i$ into signs $s_i=2x_i-1$ with $i=1,\ldots,5$ numbering the selected slots. Form five independent local assignments
\[
\begin{aligned}
 u_1&=e_4-e_5+s_1 e_1, & u_2&=e_3+s_2(e_6+e_2),\\
 u_3&=e_3+s_3(e_6-e_2), & u_4&=e_4-e_5+s_4 e_7,\\
 u_5&=e_3+s_5(e_4+e_5).
\end{aligned}
\]
The word determines the marks. Each vector uses only its own bit. For every one of the 32 assignments the full Gram matrix is
\[
 \begin{pmatrix}
 3&0&0&2&0\\0&3&1&0&1\\0&1&3&0&1\\2&0&0&3&0\\0&1&1&0&3
 \end{pmatrix}.
\]
It has determinant 100. Both triples $(u_1,u_2,u_3)$ and $(u_3,u_4,u_5)$ have Gram determinant 24. Evaluating the signed forms in lexicographic bit order $000$ through $111$ gives respectively
\[
 (0,0,4,-4,-4,0,4,0),\qquad (-1,3,3,-1,-1,-1,-1,-1).
\]
Consequently the first $\alpha$ is 24 or 8, the second is 23 or 15. We refer to the larger value in each phase as high. Direct expansion of both bracketings in the [checker](lvi_pilot/triples.py) verifies the signed and unsigned tables.

| Population | Both high | Only first high | Only second high | Neither high |
|---|---:|---:|---:|---:|
| First three records |10|2|12|6|
| Last three records |12|0|10|8|

The separate counts are 12 and 22 in each population. Every observation of up to four fixed occupancy bits has identical distribution, by the four-site marginals and inclusion–exclusion. The two populations are reflected copies after cyclic pooling. Hence the multiset of ordinary cyclic power spectra of the masks agrees as well. Choose the **same** physical spiral for each record, so winding, displacement spectra and ordered crossings of that unmarked spiral agree identically. The new input is the prescribed lift of the prime marks. This experiment makes no claim of distinguishing paths with every possible marked observable already supplied.

## The moving critical orbit

Repeat the two readings in alternation. Let $v_j$ be the periodic complex displacement of any closed spiral path in [the LV catalogue](campaign55_holonomy.md). In centred coordinates choose
\[
         z_{j+1}=z_j^2+\frac{\alpha_j}{80}-\lambda v_j,\qquad
                   |\lambda|\max_j|v_j|\le 1/1024.
\]
Thus the coefficient on the squared associator is $1/320$. On the 33-step LV pair the maximum displacement has length 32, so $\lambda=1/32768$ works. Take the return over the common period, here 66. The two triple windows are fixed marked queries reused over the lap. This is a choice of sampling schedule, distinct from reading the last three displacements at every step. The relevant Julia set is the ordinary complex Julia set of the return polynomial.

**The return Julia set is disconnected exactly when both triples are high.** For a composition of quadratics, every finite critical point hits zero at the input of some step, by the chain rule. If zero stays bounded from every phase then all these critical points are bounded. Conversely zero itself is critical at the starting phase. We give bounds uniform over arbitrary complex perturbations of each parameter of modulus at most $\varepsilon=1/1024$.

* If a phase is low, regard it as the first step of a pair. It sends the closed disc of radius $1/2$ inside radius $11/25$, since $1/4+15/80+\varepsilon<11/25$. The other phase takes that disc inside radius $1/2$, since $(11/25)^2+24/80+\varepsilon<1/2$. Both discs contain zero. This also handles two low phases.
* If both are high, start the real reference orbit at $t_0=0$ and use $t_{j+1}=t_j^2+h_j$, alternating $h_j=24/80,23/80$ in either order. The complex orbit remains within $d_j$ of $t_j$ for $d_0=0$ and $d_{j+1}=2t_jd_j+d_j^2+\varepsilon$. The [rational certificate](../artifacts/campaign56_pilot/triples.json) gives $t_{13}-d_{13}>2.025$ starting with 24, and $t_{14}-d_{14}>4.116$ starting with 23. Beyond radius two the norm grows without bound by $|z^2+c|\ge|z|^2-1$. The [independent check](../test_lvi_triples.py) uses the exact unrounded reference and upper envelope.

Thus the Julia event is a joint decision on two distinguishable triples. Its frequency is 10 versus 12. This is an existence result for a designed coupling. The constants and assignments were selected while exploring the same six examples. It does not prove connectedness for an octonionic Julia theory or preserve the previous prescribed Collatz jets.

## Which arity did topology just detect?

For five ordered bits the indicator of the disconnected case is the product of two Boolean functions. The first is true when $x_1=x_2=0$ or $x_1=x_3=1$. The second is true when $x_3=1$ or $x_4=x_5$. Its joint degree-five coefficient is $-2$, either by the alternating sum on the cube or by expanding the two functions with $x_i^2=x_i$.

On the [LV lattice](campaign55_ulamodd.md#classifying-the-odd-lattice), all terms of degree below five disappear. Hence for **every** five-slot support $S$ the difference in disconnected counts equals $-2$ times the signed number of records occupying exactly $S$. This explains the two-record gap. It also gives an integral price. The readings on $01357,01246,01235,01236$ have determinant of magnitude 16 in the LV basis. Their halves form an integral basis, so the raw readings generate exactly twice the whole dual lattice. Modulo two every such difference disappears, while modulo four the four selected readings recover the parities after exact division by two.

This separates three notions of arity. The multiplication is binary, the local residual is ternary, and the decision has a nonzero fifth difference. In this fixed-site model one triple or any joint test on at most four input slots fails. Two triples sharing one slot attain the minimum of five. If the measured vectors can already depend on a whole word this lower bound need not apply.

## A rigid rotation removes the factor two

Is this parity loss forced by constant Gram data and the two overlapping triples? **No.** Apply one orthogonal rotation to every $u_i$. On the coordinate pair $(1,3)$ it is
\[
             \frac1{29}\begin{pmatrix}20&-21\\21&20\end{pmatrix}.
\]
Fix every other coordinate. Keep the octonion multiplication, slot choices, polynomial and displacement bound fixed. This is a physical change of marks relative to multiplication. Rotating the multiplication as well would cancel it. The Gram matrix remains exactly the same, including every cross term.

The two $\alpha$ tables, multiplied by 841 and with the same ordering as before, become
\[
\begin{aligned}
 &(20184,19860,10580,6728,6728,19860,10580,20184),\\
 &(19028,17880,12084,11720,20084,11720,19028,19160).
\end{aligned}
\]
For each of the 32 patterns divide those entries by $841\cdot80$. With $x_1$ as most significant bit the disconnected inputs are precisely
\[
        0,1,4,6,7,20,22,23,28,30,31.
\]
For these eleven, both starting phases escape beyond radius two within sixteen steps by the same error recurrence. For each of the other 21 the checker supplies radii $r,s$ in hundredths with $r^2+h_1+\varepsilon<s$ and $s^2+h_2+\varepsilon<r$. The [complete certificate](../artifacts/campaign56_pilot/triples.json) stores either both escape times or the two integer hundredths. The [tests](../test_lvi_triples.py) recheck the inequalities with rational disc arithmetic and separate upper and lower orbit bounds. No sampled Julia pictures enter the decision.

Taking the alternating sum on these eleven words gives **$+1$**. Thus every five-slot query now gives exactly the signed occupancy difference at its support. The same four queries have determinant of magnitude one. Applied to the six prime records the disconnected counts are **9 and 8**. We found this rotation by trying rational coordinate rotations and testing the critical orbits. It is an existence witness with a uniform displacement bound. Its optimal angle is open.

Before the rotation the first observation of each difference loses one binary digit. After it the four responses already form a basis modulo two. In the terminology of the [quotient experiment](campaign56_quotients.md), the first row lattice has quotient $(\mathbb Z/2)^4$ with binary lengths $0,4,4,\ldots$, the second the zero group. This supplies a direct connection between the proposed octonion geometry, local precision and the global Julia decision. The effect comes from applying the decision to both triples on the same input. A sum of separate ternary readings cancels for every rotation.


## The other parts of the octonion proposal

* [The moving-frame experiment](campaign56_transport.md) assigns one pair of $G_2$ transports to physical cuts on the cylinder. Across all eight power-matched LV pairs the returns have fixed spaces of dimensions eight and four. A marked quadratic continuation gives squared norms $89/8$ and $57/8$. Reassociating just one triple gives $89/8$ for both. Moving all marks with the frame erases the difference. Absolute winding at a specified visit could already distinguish those paths.
* [The pentagon experiment](campaign56_pentagon.md) recovers a hidden homogeneous grade by sign changes on reassociation edges. The traversal price from the left-associated tree is four exact, five with a known erasure and seven with one false sign. Returning home changes those prices to five, five and eight. The pentagon product itself always agrees. This uses the graded coboundary and a deliberately restricted readout.
* [Folds and dimensions](campaign56_octfold.md) separate an arbitrary independent input from an isometrically inserted one. Intrinsic quadratic dynamics forces a single block on the inserted copy but leaves $O(7)$ freedom. The squared associator leaves $\pm G_2$ on the imaginary part and the signed form selects $G_2$. With the stated parallel attachments the per-vertex trace dimension $8t$, guarded Hausdorff dimension $D$ and low-spectrum dimension $s$ can be prescribed independently. Replacing the return by total transport over three or more laps gives $\min(s,1)$ for the last exponent.
* [Theory 317](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory317-charts.md) distinguishes a common multiplication from transporting the multiplication law itself. [Theory 318](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory318-rdic.md) distinguishes a closed cochain from one having a square-integrable primitive. [Theory 319](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory319-fold.md) retains the parallel-edge differences alongside a weighted mean. Dropping the differences would change the comparison. A weighted mean over real scalars requires additional care over $\mathbb Z_p$ when the total weight is not a unit.

For LVI, vary the angle from zero to the displayed rotation. Find the first change of the index and bound its stability interval. Hold the two overlapping triples, common positive coupling, equal lengths of the five vectors and the critical-orbit decision fixed. Predict the effect on fresh physical records. Also ask how many ternary visits, and how much memory across their common slots, are needed to see the sixth or seventh difference. Compare a true sliding window with the two repeated queries used here.
