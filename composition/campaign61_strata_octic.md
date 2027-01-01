# LXI · Integral periods and actual cycle costs in the octic fourfold

[Overview](campaign61_strata.md) · [Prediction](sixtyone/strata.md) · [Periods](sixtyone/strata_octic.py) · [Archive](../artifacts/campaign61/strata_octic.json) · [Menus](sixtyone/strata_stock.py) · [Archive](../artifacts/campaign61/strata_stock.json)

This is a reconstruction from the equations. The central numerical targets of [Theories 438](file:///home/ogi-agent/poly_complex/poly_complex/theory438-synthesis-v2.md) and [442](file:///home/ogi-agent/poly_complex/poly_complex/theory442-synthesis-v1.md) are historical. The support and retirement questions are new tests. The ambient degree is eight, the dimension **four**. The spinor comparison at $m=4$ concerns a different sixfold.

## Original and permuted equations

Use $X,H,\epsilon,\zeta$ as in [the plane comparison](campaign61_strata_planes.md), $i=\zeta^2$, $\omega=\zeta+\zeta^3=i\sqrt2$ and $a=\zeta\,2^{1/4}$, so $a^2=\omega$. Work first with the marking of [Theory 293 §3](file:///home/ogi-agent/poly_complex/poly_complex/theory293-hodge.md).
$$
 Z\colon x_2^2=a x_0x_3,\quad x_5^2=a x_1x_4,\quad
          x_0^4+x_3^4+i(x_1^4+x_4^4)=0.
$$
Write $b_{rs}$ for the primitive class $[Z]-2H$ pulled back by multiplying $x_3,x_4$ by $\zeta^r,\zeta^s$ respectively. Interchange slots 1 and 3 to recover **unpermuted** groups $(0,1,2),(3,4,5)$. This latter model is used for [the mixed lattice](campaign61_strata_glue.md). Arithmetic commutes with the interchange. The historical marked projector does not. Its rank-24 sector requires equal entries at 3 and 4, while in each unpermuted residual character these entries differ by four. Thus every such unpermuted class projects to zero.

Both quadratics are monic in independent new variables and the quartic is monic in $x_0$ before adjoining them. This is a saturated complete intersection of degree 16 by freeness over the remaining three variables. In plus coordinates $y_2=\epsilon x_2,\ y_5=\epsilon x_5$ put $a_+=\zeta a=i2^{1/4}$. On one block $(x,y,u)$ in slots $(0,3,2)$ or $(1,4,5)$ use
$$
 f=u^2-a_+xy,\quad g=\sum_{j=0}^3 u^{6-2j}(a_+xy)^j,\quad S=x^4+y^4 .
$$
Then $fg+S^2=x^8+y^8+u^8$. Use the factors $S_1\pm iS_2$ for the last product. Reversing the choice of sign negates the primitive class, because the two surfaces together give the complete intersection of the first two quadratics in $X$, of class $4H$.

The signed Jacobian determinant of the three product pairs in the Fermat Jacobian ring is $2iD_1D_2$ with
$$
 D=\det\partial(f,g,S)/\partial(x,y,u)
   =-32a_+u(x^4-y^4)(u^4+a_+xyu^2+a_+^2 x^2 y^2).
$$
There is one odd coordinate permutation and the determinant of the $S_1\pm i S_2$ rows is $-2i$. Thus the primitive characters on each block are the triples
$$
      (k+4,k,8-2k)\quad\text{or}\quad (k,k+4,8-2k),\qquad k=1,2,3,
$$
with respective signs $+,-$. For indices $k,l$ the coefficient $c_\alpha$ at $y^{\alpha-1}$ is $2048 i a_+^{k+l}$ times the two signs. Include $\zeta^{r\alpha_3+s\alpha_4}$ on pullback, using the volume character too. These are precisely the 36 frequencies indexed at slots 3 and 4 by $1,2,3,5,6,7$ independently. Thus the two parity sums per axis vanish. In each parity the fourth member equals minus the preceding three. The 36 pairs $0\le r,s<6$ are an integral basis for the translate lattice.

Use the determinant formula and socle pairing of [Villaflor Loyola, Theorem 1.2 and §8](https://arxiv.org/pdf/1812.03964#page=18). For two primitive classes their product is minus the coefficient of $\prod y_j^6$ in the product of those determinants divided by $8^7$. Opposite characters pair and have constant product of determinant coefficients $-2^{24}$ including the two sign reversals. Hence the Gram is $8K\otimes K$ with $K_{rs}=8[r=s]-2[r\equiv s\bmod2]$. On each retained three-element parity block $8I-2\mathbf1\mathbf1^\top$ has Smith factors $2,8,8$. The full factors are $32^{[4]},128^{[16]},512^{[16]}$ and the determinant is $2^{276}$. Each primitive square is 288.

## Normalization against a plane

Take the real Fermat simplex in the all-plus chart $y_0=1$, $y_j=\epsilon\, t_j^{1/8}$, $t_j\ge0,\ \sum_{j=1}^5 t_j=1$. Apply all five differences $1-\tau_j^{-1}$ as in [Degtyarev–Shimada, §2](https://arxiv.org/pdf/1405.4683#page=5), with $\tau_j$ the positive $\zeta$ rotation. Use their orientation. The coefficient of the Fourier mode $\zeta^{\alpha\cdot\nu}$ in the period under shifts $\nu_0=0$ is
$$
       \frac{c_\alpha}{2^{21} i\pi^3}
       \prod_{j=0}^5\big(1-\zeta^{-\alpha_j}\big)\Gamma(\alpha_j/8).
       \tag{1}
$$
Here $c_\alpha$ refers to the determinant before the common class scalar. For details of the normalization put $A=\sum_{j>0}\alpha_j/8=3-\alpha_0/8$. The coordinate powers and Jacobian give the angular Dirichlet integral $\prod_{j>0}\Gamma(\alpha_j/8)/\Gamma(A)$ and phase $\exp(\pi i A)$. On a tube use radial coordinate $R=\sum t_j$ and scale the translated simplex by $R^{1/8}$. The radial residue of $R^{A-1}$ at pole three at $R=1$ contributes $(A-1)(A-2)/2$ up to the common sign. This scaling gives closed chains on each nearby level since the differences kill the faces. The integrals converge as the exponents are positive. Reflection for $\Gamma(A-2)$ now supplies the missing factor at zero, using
$$
 e^{\pi iA}\sin(\pi\alpha_0/8)=-(1-\zeta^{-\alpha_0})/(2i).
$$

It remains to calibrate a single common constant including the residue convention. For the plane $y_{2j}=\epsilon y_{2j+1}$ the coefficient at $(4,4,4,4,4,4)$ is $(8i)^3=-512i$ by the same determinant formula. Its exact translated intersections at that frequency have Fourier coefficient $-1/64$ by the three adjacent phase differences in the plane rule. The product in (1) is $64\pi^3$ there. This fixes precisely (1).

For a triple of either orientation the Gamma product by duplication and reflection is
$$
          \pi^{3/2}2^{1-k/4}/\sin(\pi k/4)
$$
and the three difference factors multiply to $4\sin^2(\pi k/4)$. Put $d(t)=[t=1]-[t=7]$ mod eight. Including its signed monomials, one triple at phase labels $X,Y,U$ contributes $i(-1)^X d(X+Y-2U+2)$, with the scalar split equally between the triples. Indeed the Fourier coefficients for $k=1,2,3$ with the plus sign become $i^k\sin(\pi k/4)/4$, and swapping $k$ with $k+4$ on the two slots negates the coefficient. Consequently the entire answer is
$$
 -(-1)^{\nu_0+\nu_1}
   d(\nu_0+\nu_3-2\nu_2+2+r)
   d(\nu_1+\nu_4-2\nu_5+2+s).
$$
All 32,768 shifts give 128 patterns each repeated 256 times. A single residual has four positive, four negative, 120 zero values on these distinct patterns. The archival [full calculation](../artifacts/campaign61/strata_glue.json) uses the interchanged slots, hence a global sign reversal from the odd permutation, preserving these counts.

## Actual integral duals, including the affine omission

Set only $\nu_3,\nu_4$ variable in $0,\ldots,5$. The pairing matrix is $-D\otimes D$, $D_{ru}=d(2+r+u)$. Each parity gives consecutive differences on a path of length three after omitting one endpoint. Thus $D$ is unimodular. The archive gives its integer inverse and verifies the product in both dimensions. Integer combinations of these actual charges give all 36 duals. Add the degree-one plane $P_{000}$ from the first partition of [the plane comparison](campaign61_strata_planes.md). It pairs trivially with every primitive residual because the plane requires $\alpha_2+\alpha_3=0\bmod8$, impossible on the displayed triples. For the unpermuted model the same plane works since $\alpha_0+\alpha_1=0$ forces $k=2$ and then $\alpha_2=4$ while $\alpha_3\ne4$.

Thus on this rank-37 rational span any vector is recovered from the 36 charges by the stated inverse and the plane by degree. In coordinates $q_{rs},q_H$ so obtained the **least integral multiplier** is the lcm of all their reduced denominators. For that multiplier $M$ an actual recipe is
$$
                 \sum M q_{rs}[Z_{rs}]
                  +M(q_H-2\sum q_{rs})H .
$$
Each deleted coordinate admits a false half from the dual basis to the retained measurements. In particular $H/2$ fails only the plane and $b_{00}/2$ fails only affine reading 35, numbered from zero in row-major order. The [exact readback implementation](sixtyone/strata_octic.py) takes rational measurements as inputs and checks five examples, including a mixed target with least denominator 56. The class $b_{00}/2$ has even square 72 and integral pairings inside the given residual lattice. The historical $b_{000}$ with three indices is a **different** test, reconstructed next.

### Recovering the rank-eight obstruction

The [saved octic assessment, §§2–3](file:///home/ogi-agent/tmp/octic-feedback.md) reports a residual relation for the primitive component of a degree-128 surface. The actual ideal and its saturation certificate remain unavailable. A choice of the same four residual slots and signs satisfying the reported intersection rows, with [Theory 436](file:///home/ogi-agent/poly_complex/poly_complex/theory436-synthesis-v1.md)'s $4A$ orientation after permutation, is
$$
                 B_{rs}=\sum_{j=0}^3(-1)^j b_{r+2j,s+2j}.
$$
Indeed use the four effective $Z$ variants of primitive parts $-(-1)^j b_{2j,2j}$. Their degrees are 16, their squares are 320, and off the diagonal their intersections are $32+32(-1)^{j-j'}$, giving 64 at opposite roots and zero otherwise. The signed cycle $24H-\sum Z$ has degree 128 and primitive part $B_{00}$. This reconstructs the numerical obstruction and a concrete cycle directly. We do not assume the global Chow linkage of the missing ideal.

The 64 translates give 16 distinct vectors, eight orthogonal generators and their negatives. For $r=0,1$ and $0\le s<4$ the Gram is $1024 I_8$. In these coordinates the eight two-shift Pham probes indexed by $8\nu_3+\nu_4$ in order $11,10,9,8,3,2,1,0$ pair as the identity. Thus our reconstruction of $b_{000}/2=B_{00}/2$ has square 256, pairs integrally with the whole rank-36 lattice and has a true half-period at index 11. The archived [rank-eight check](../artifacts/campaign61/strata_glue.json) includes all internal pairings, plus the order-four effective Galois norm with two nonzero Smith factors 2. It also checks the $4A$ projection by the four inner products with the marked integral basis.

## The marked sublattice and the arithmetic menu

In the permuted coordinates let $e$ be the original projector, $\rho_q,\rho_0$ multiplication of slots 2,0 by $\zeta$ respectively. Define
$$
 A=e b_{00},\quad B=\rho_q^*A,\quad C=\rho_0^* A,\quad D=\rho_q^* C,\qquad
 v_1=A+C-D,\quad v_2=B+C+D.
$$
The Fourier selector on the residual characters retains precisely equal odd labels at slots 3 and 4. Thus
$$
        8e b_{r0}=\tfrac12\sum_{t=0}^7 (b_{r+t,-t}-b_{r+t+4,-t}).
$$
The four marked columns at scale eight correspond to $r=0,-2,1,-1$ with signs $+,+,-,-$ since exponents at slots 0 and 3 differ by four. The expression is integral by the parity relations. Their Gram is $2048 I_4$ and their coefficient rank mod two is four. No odd index can remain by the determinant. The two columns $8v_i$ have Gram $6144 I_2$ and are a direct summand in these four by their first two coordinates. This proves the integral lattice statement inside their rational plane. Of the 36 selected readings, 28 individually see a half on $4v_i$ in each case.

Over $\mathbb Q(\zeta,a)$ write $\zeta\mapsto\zeta^g,\ a\mapsto\zeta^h a$. There are eight choices with $g=1,3,5,7$ and $h$ even, $h\equiv0\bmod4$ for $g=1,3$, $h\equiv2\bmod4$ otherwise. Indeed $a^2=\omega$, and the square root is absent since $2^{1/4}$ does not lie in the abelian extension $\mathbb Q(\zeta)$. Conjugating the equations gives
$$
 b_{rs}\longmapsto (-1)^{(g-1)/2} b_{gr+h,gs+h}.
$$
Direct multiplication in the 36 coordinates verifies the group law and the polarization. The fixed rank is six, the norm has factors $1,1,2,2,8,8$ by the same saturation algorithm as for planes. No proper subgroup fixes the actual seed scheme since any nonidentity change of $a$ or $i$ changes the defining relations. The 128 signs and shifts give distinct classes. Thus the rational orbit sum menu has index 256.

There is a finer difference inside the marked plane. The stabilizers of $8v_1,8v_2$ have order two and four respectively. Though both are primitive integral marked targets, only $8v_1$ belongs to the norm image from this menu over its own fixed field. The fixed ranks there are 20 and 10. The base-two log indices before and after adjoining the respective target are $4\to4$ and $6\to5$. This proves that $8v_2$ needs doubling for that particular transfer. Neither assertion concerns all smaller-field Chow cycles.

## What support is really needed?

One available slot is the primitive translate $b_{rs}$ including its hyperplane correction. The 64 slots have unit prices and admit signed integral coefficients. Initially prescribe either one primitive combination $8(p v_1+q v_2)$ with coprime integers $p,q$, or both generators on a common installed menu. If losses occur they are disclosed before coefficients are chosen. No duplicates are permitted. In the free repair control the unavailable slots are disclosed even before purchase.

| Direction $q/p$ | Installed sizes for 0,1,2,3 losses | Free purchase after 0,1,2,3 losses |
|---|---|---|
| $0,\infty,\pm1$ |20,36,52,64|20,20,22,22|
| $\pm 2,\pm 3,\pm1/2,\pm1/3$ |30,40,60,64|30,30,31,31|
| Every other direction |32,40,60,64|32,32,32,32|
| Both generators |32,40,60,64|32,32,32,32|

Four adversarial losses can defeat the complete menu in every case. The [archived signed recipes](../artifacts/campaign61/strata_octic.json) give explicit representatives for the two individual 20s and the joint 32, indexed by $8r+s$. This reduces the old 26 and 28 upper bounds for the same central classes. The [motion test](campaign61_strata_motion.md) excludes componentwise transport of all such named translates.

**Proof of optimality.** Split the coefficient table into the four parity blocks. Each is a $4\times4$ table modulo integral row and column additions. This is the entire relation module since one row and one column are eliminated freely. On the bipartite graph of the two axes, forcing an unused edge to zero prescribes the difference of two vertex potentials after changing signs on one side. A set of prescribed zeros is feasible exactly when every cycle in that set has zero alternating sum. Necessity follows around the cycle and sufficiency follows by extending potentials down a spanning forest. This is integral. For two requests the values are pairs.

In a support-minimal recipe the zero edges connect the graph. Otherwise shift the potentials on a component to create another zero. Hence the 4,096 spanning trees of $K_{4,4}$ per block suffice to produce healthy recipes. Independently, for $f$ announced erasures a purchased set must hit **every** failed cycle in at least $f+1$ edges. Otherwise erase its purchased part. Conversely any surviving failed cycle would have required that many losses. For each of the 204 simple unoriented cycles the impossibility can disappear on at most one projective slope unless the cycle already vanishes jointly. The archive enumerates all exceptional slopes exactly and compares all $2^{16}$ masks in each block. It records a winning mask, number of winners and a next-loss obstruction. The installed costs add, because every block separately has to withstand all $f$ losses. Free repair takes the minimum feasible submask cost of each live mask by subset recurrence, then maximizes the sum over distributions of the failure budget.

A direct return to the [conflicting-client study](campaign61_conflicts.md) is that the **same** list of minimal alternating-cycle failures yields sharply different answers by timing. In reverse it was the need to serve two incompatible coefficient requests on one installation that prompted the joint calculation. The coincidence of generic and joint robustness is a theorem for this palette by the failed-cycle criterion. Separate support lower bounds alone do not predict it.
