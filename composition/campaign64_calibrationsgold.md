# LXIV · An arithmetic cost hidden by every finite resolution

[Before testing](campaign64_calibrations.md) · [Initial binary lift](campaign62_calibrationsgold.md) · [Finite congruences](campaign63_calibrationsgold.md#fixed-multiplier-on-proper-integral-requests) · [Example and orders](sixtyfour/calibrationsorders.py) · [Receipts](../artifacts/campaign64/calibrationsorders.json)

## Prescribed positive multiplier with controlled height

Write multiplication of four golden inputs in the $1,\varphi$ basis as $A+\varphi B$. On $\ker B\cap\ker C$ require $hA$ as a sum of five integral simple tensors or fewer. Here the two normals are integral, independent and saturated (their integral span contains all integral points of their rational span). Hold **any** positive odd multiplier $h$ fixed. Even multipliers already cost at most four on the whole space. The full $\ker B$ costs six at every odd multiplier.

**Quantitative approximation theorem.** Prescribe simultaneously

* a modulus $m$ and a residue $C_0$ with $B,C_0$ independent modulo every prime dividing $m$,
* an arbitrary real normal $D$ outside $\mathbb R B$, and $\epsilon>0$.

For every sufficiently large integer $L$ there is a saturated pair $B,C_L$ with
$$
 C_L\equiv C_0\bmod m,\qquad
 C_L=L^4D+O_\epsilon(L^{3+\epsilon}).
$$
Five terms suffice at one, hence at the prescribed multiplier. At fixed $m,C_0,D,h,\epsilon$ the optimal maximum absolute factor entry among solutions with at most five terms has order **$L$**, for $0<\epsilon<1$. Moreover one may impose $C_0\equiv e_{0000}\bmod 2$ to make the price exactly five for **every** odd multiplier in this construction. These conclusions hold in every real direction, including real directions for which an exceptional unit request could still exist. Exact representations on **every** prescribed proper request remain open.

The emphasis on saturation matters. Choosing artificially large multiples of a fixed normal would give the wrong lower bound on factor height. Also Zariski density alone would not ensure even one success in a specified small angular region.

### First arrange all residues, including the odd ones

Augment $m$ to include 2, choosing any independent residue there if necessary. Write $m=2^a m_o$ with $m_o$ odd. We will arrange integral factors with
$$
 S=\sum_{\ell=1}^5 u_\ell\otimes v_\ell\otimes w_\ell\otimes z_\ell
 = A+xB+y C_0 \pmod {ym}
$$
for fixed integers $x,y$ with $y>0$ odd. The [odd lift](campaign62_calibrationsgold.md) supplies a solution modulo $2^a$ after dividing through by its odd multiplier there. The expression with two normal coefficients follows over $\mathbb Z_{(2)}$ since a minor is odd. Its $y$ must be odd or the full binary obstruction would apply. Retain the residues of $x,y$ there. Additionally choose $y$ divisible by $m_o$ and $x=-1\bmod ym_o$.

At any odd prime of $ym_o$, start with the [four-term identity](campaign59_gocstep.md#upper-and-lower-prices) for $A-B$, writing $a_0=(1,0),b_0=(0,1)$, $p=a_0+b_0,n=a_0-b_0$,
$$
 A-B=a_0^{\otimes4}-b_0^{\otimes4}-\tfrac12 p^{\otimes4}+\tfrac12 n^{\otimes4}.
$$
Add a fifth term with factors $a_0,b_0,p,0$ in order. Though its current reading is zero it supplies **two missing derivatives**.

Indeed variations of the first two powers span the ten words of weights $0,1,3,4$. On the six weight-two words, labelled by edges of the complete graph on four sites, variations of $p^{\otimes4}$ give the incidence rows at the four vertices. These have rank four at every odd prime, since opposite labels on every edge force zero around a triangle. Two independent annihilators of these rows are given by
$$
 e_{12}+e_{34}-e_{14}-e_{23},\qquad e_{13}+e_{24}-e_{14}-e_{23}.
$$
The fourth power $n^{\otimes4}$ supplies only combinations of the same four rows there. Varying the last factor of the fifth term gives $e_{23},e_{24}$ at weight two, independent in the quotient. Thus the differential surjects at every odd prime. Given a solution modulo $p_0^k$, add $p_0^k$ times a solution to the residual linear system modulo $p_0$ to reach the next power. The desired target reduces to $A-B$ at each such prime, as all divide $y$. Combine all factor residues by the Chinese remainder theorem.

In [the explicit calculation](../artifacts/campaign64/calibrationsorders.json) $x=-1$, $y=9$, $m=18$, $C_0=e_{0000}$. It uses the two actual lifts $9\to27\to81$ and a five-term binary answer. The resulting $C=(S-A+B)/9$ is saturated with $B$, and its first entries are $271,-51120,648,-52110$. The lower price check matches two pairs of the 81 nonzero binary terms, with padding, at both $A+e_{0000}$ and $A+B+e_{0000}$. Neither admits four. On a saturated pair these and the two full answers exhaust the possibilities modulo two. This yields the stated exact price when this residue is prescribed.

### Approximate a direction and enforce the primitive lattice

Every real four-leg binary tensor admits five real terms. To see the required upper bound, take its two three-leg slices. Choose bases in the last three legs so each nonzero slice has nonzero $111$ entry, possible on the intersection of two dense open sets. In each nonzero slice subtract a sufficiently large multiple of $e_{000}$. The determinant of the pencil of its two matrix slices has discriminant with positive quadratic leading coefficient in the multiple, the square of the $111$ entry. Hence there are two distinct real singular matrices spanning the pencil, both rank one. Indeed proportional slices would give a repeated root or identically zero determinant. They give a two-term decomposition. The subtracted multiples together cost one term. A zero slice requires none.

Apply this to $yD$. Multiply every factor by $L$ and round within the fixed residue classes already obtained. The tensor sum now differs from $yL^4D$ by $O(L^3)$. We allow $O_\epsilon(L^\epsilon)$ further movement in each factor entry in the same congruence classes. Then $C_L=(S-A-xB)/y$ has the required estimate. We must still make it primitive modulo $B$.

Here is the small avoidance estimate used twice. Given one forbidden residue per prime divisor of a nonzero integer $q=O(L^d)$ for fixed $d$, every interval of length $L^\epsilon$ contains a legal integer for large $L$. Inclusion and exclusion count at least the interval length times $2^{-\omega(q)}$ minus $O(2^{\omega(q)})$ survivors, where $\omega$ counts distinct prime divisors. Their product is at least $\omega(q)!$, so $4^{\omega(q)}=L^{o(1)}$. This is an existence estimate, including repeated prime powers.

Make each of the first three factors of the fifth term primitive away from $ym$. In each pair, arrange a nonzero first entry by at most one progression step and vary the other entry by steps of $ym$, avoiding zero at primes outside $ym$ dividing that first entry. Now vary one entry in the fourth factor of that term by the same steps. In the quotient by $B$, $C_L$ changes by a vector $W_1$ that is nonzero modulo every prime outside $ym$. It is a product times $m$, and $B$ has flattening rank at least two at every prime by its entries of weights zero through two. The other entry gives a second direction $W_2$ independent over $\mathbb Q$ modulo $B$, since every nonzero linear combination is a product before projection.

Use the second entry to ensure $C_L,W_1$ independent modulo the rational line of $B$ (at most one step). Use integral quotient coordinates by subtracting the coefficient of a weight-one word times $B$. Fix one nonzero two-minor of this pair. It is $O(L^7)$ for $0<\epsilon<1$. Only primes dividing that minor can cause a common divisor in $C_L+tW_1$. Outside $ym$ each such prime forbids at most one residue of $t$. At primes dividing $m$ independence is automatic. At other primes dividing $y$ we can, from the start, enlarge the prescribed modulus to include their first powers and prescribe independent residues there. More explicitly, after fixing $y$ replace $m_o$ by its least common multiple with the product of those primes, before choosing $x$ and lifting. This still divides $y$ and leaves the binary part unchanged. Applying the same avoidance estimate gives a primitive quotient vector, proving saturation. Larger $\epsilon$ follows by decreasing it.

Finally any five-term solution has integral form $hA+x'B+y'C_L$ by saturation. At odd $h$ it needs $y'\ne0$ by the full binary obstruction. Projecting away from $B$ there is therefore a coordinate of order at least $L^4$, since $D$ is outside its line. Five products with factor bound $F$ give coordinates $O(F^4)$ after the same fixed projection. Thus $F=\Omega(L)$, matching the construction. This returns the full-space obstruction to a varying-normal cost even on requests that succeed at one.


## The first ordered difference survives a lost register

Keep the [signed diagonal test](campaign63_calibrationsgold.md#the-two-return-groups-with-signs-allowed) and its placements before any new probe. The labels $i,j$ are visible but their physical placements are hidden. The thirty signed operands and both Walsh lists stay fixed across probes. The five exterior addresses per side still have unrestricted signs. Start after all 25 diagonal tests pass at grade zero. Opposite embeddings cannot enter this pool by the parity test of LXIII. The two simultaneous embeddings give conjugate answers.

**Intervention.** Give the first of the two left addresses of diagonal $i$ a formal gain $1+t$ in the diagonal reading against $j$. Transport the mark with its label. Pay for that one linear coefficient. Divide by the common constant $5h$, where $h$ is the fixed positive multiplier. Thus even a hidden common multiplier has no effect after calibrating grade zero. Marking both addresses equally would instead give a constant response. Erasing one mark disables that question. In the stronger experiment a physical register supporting either label can fail, erasing a **whole row or column** of the new questions. The loss is fixed before questioning and detected on attempted use by a missing answer. We do not give its other incident addresses for free. Each question costs one even on failure. Grade-zero receipts are kept from before the loss.

On the ordinary and star families the first coefficient has only three values, denoted here by letters,
$$ A=-\varphi,\qquad B=2-\varphi,\qquad C=\varphi.$$
They follow by summing the first row of the signed two-by-two Walsh block times $(1-\varphi,1)$, as in LXIII. The three conjugates are disjoint from these, so one successful reading also identifies the embedding. With either convention fixed the entire response matrix is
$$
          X_{ij}=w(j\pm2i+t_0),\qquad t_0\in\mathbb Z/5,
$$
where $w=ABACC$ on the ordinary family and $w=BCACB$ on the star family, indexed cyclically from zero. Multiply out the two canonical placements and their signed products to get the two words. Rotation of either list translates the argument, reflection can change its sign, and reversal of either displayed word is a cyclic shift. The [calculation](sixtyfour/calibrationsorders.py) independently evaluates all 200 surviving ordered placements and obtains exactly twenty distinct matrices, ten placements per matrix. Right-side marks swap $A,B$ and retain $C$. Thus scalar grade zero suppresses order, while a first variation restores an order on a quotient. Even all these linear readings cannot select the physical lift within its ten placements. They do not read exterior signs.

| Decision | No loss | One lost question | One lost register |
|---|---:|---:|---:|
| Ordinary or star, fixed panel |3|4|5|
| Full first-order matrix, fixed panel |4|5|5|
| Either task, adaptive |3|4|4|

For fixed panels each pair of histories requiring different decisions gives its difference set. Remove the possible failed questions from the set. A panel must hit each remaining set. Translations of either index preserve the problem, so one position can be fixed at $00$. The [receipts](../artifacts/campaign64/calibrationsorders.json) store a minimum panel after exhausting all smaller sizes, as indices $5i+j$. The first three entries of row zero settle ordinary versus star without loss, and four initial row entries tolerate one lost question. The five positions $ii$ recover the full matrix even after a lost register. Any four preselected positions can fail even on the coarser decision with such a loss. Thus choosing a diagonal through the **probe addresses** is useful although the original 25 scalar diagonals were insufficient.

For adaptive service start from the pairs of candidate matrix and possible loss (none, one position, or one of ten register lines in the respective tests). A question partitions this state by $A,B,C,$ or missing. A decision is feasible with $d$ purchases iff it is constant, or some question leaves all four residual decisions feasible with $d-1$. The receipt gives the actual trees in that child order, each internal node beginning with the question index, each leaf a singleton class or empty for an impossible reply. Depth three is necessary to distinguish twenty matrices. For the coarser decision after $X_{00}=C$, every second address permits the same response from the two families. This gives the same lower bound by translation. A lost first question raises either adaptive lower bound by one, since that loss can be fixed independently of the placement. In particular either erasure contract costs four adaptively. Buying the marked address after the preceding reply thus removes the additional fixed-panel charge of a lost register.

**Return.** The [quartic swap test](campaign64_ruler.md) likewise saves a purchase by choosing a new address from earlier observations. Here the reverse prediction can be checked with the same erasure count and twenty full histories at both depths. The extra charge disappears under adaptive sampling even if one erasure deletes several available readings. Under a fixed panel the full matrix loses no further purchase when replacing one failed question by one failed register, but the coarser decision does. Consequently the arithmetic cost on the previous normal family and the number of ordered questions each depend on what survives the change in representation. Neither the integer height bound nor the count of placements prices the other's operation.
