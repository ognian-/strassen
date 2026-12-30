# An integer inverse on each orbit, and its Smith factors

[Split-fibre theorem](siblings.md) · [Earlier clocks](global_twists.md) · [Program](clock_ring.py) · [Data](../../../artifacts/campaign57_pilot/gln_clock_ring.json)

We can dispense with the large prime order in the upper bound. In fact the inverse can be implemented using shifts, addition, subtraction and exact integer division. This also exposes an arithmetic cost hidden by the number of characters. The formula below is for the inverse-pair row scheme of the [upper bound](siblings.md#2-interpolation-gives-the-matching-upper-bounds). Different optimal panels need not have the same lattice.

## 1. One orbit at a time

Let $q\ge3$ be **odd**. On a $q$-cycle of roots, $T$ multiplies a label by a primitive $q$th root. The orbit table is in $R=\mathbb Z[T]/(T^q-1)$. The entries of every local packet are nonzero, so there are no short orbits. A choice of the first label fixes coordinates. Changing the choice just translates all the calculations. Observing a positive packet displays every contributing orbit. For an orbit with no observed mass, the positive inputs vanish there.

For a general $d\times d$ array of lists on this orbit write $S$ for the grand total, $C_i$ for row plus column $i$, and $D_i$ for its diagonal list. In particular $\sum C_i=2S$. The two readings marking $i$ alone are
\[
 P_i^\pm=S+(T^{\pm1}-1)C_i+(T^{\pm1}-1)^2D_i.
\]
Write $L=T-T^{-1}$ and $H=2-T-T^{-1}$. Then
\[
 A_i=T P_i^- -T^{-1}P_i^+=L(S-C_i),\qquad
 B_i=P_i^+-P_i^-=L(C_i-H D_i).
\]
With all pairs and $d\ge3$, get $LS=\sum_i A_i/(d-2)$. With a shared identity reading use it directly. Thus
\[
 LS-A_i-B_i=LHD_i=T^{-2}(1-T^2)(1-T)^2D_i.              \tag{1}
\]
In degree two one marked index and the identity suffice for both. Since $A_i=L(D_j-D_i)$, add $H A_i$ to the right side for $i$ to obtain the side for $j$.

Undo the shift. Integrate first in steps of two, then twice in steps of one. Each step visits the entire cycle. Successive differences give a primitive up to an additive constant. In the first two integrations fix that constant by imposing zero total, since at least one difference remains. In the last impose **minimum zero**. This returns the true list whenever it has a gap on this orbit. Each integrality test and the final minimum are explicit in [integrate](clock_ring.py). A failure of exact division is an inconsistency certificate for putative packet data. Passing those divisions alone does not establish feasibility of the full array.

For $d\ge2$ the exact universal quotient for arbitrary signed arrays is the class modulo constants on each orbit, represented by $D_i-(\min D_i)\mathbf1$. Any constant added to the target can be balanced by the opposite constant in an off-diagonal cell since no shift changes a constant. For a particular nonnegative input, known lengths or absence of slack can reveal additional constants. For $d=1$ the identity observation already gives everything.

* Arbitrary large off-diagonal lists cause no problem.
* If every desired list has length below $q$, the decoder works without knowing the competitors' lengths. To rule out an added complete orbit in a competing list, impose the gap or size promise on both sides. A total size below $q$ suffices for every side with the same observations.
* Without a gap, whole orbits can sometimes be exchanged even in a tensor product and even with fixed ranks. Put two distinct $q$-cycles in two left slots and exchange them. Keep every right slot the singleton one. Each probe with phases in the same cyclic group sees identical packets. The desired lists change. This gives a boundary failure at ranks $(q,1)$.

## 2. Cokernel of the actual integral incidence matrix

On one orbit allow signed integer inputs at all $d^2 q$ ordered positions. Form the matrix taking these counts to all observed packets. The rows for probe $l$ and cell $(i,j)$ use the permutation block $T^{a_{li}+a_{lj}}$. Write $C_m=\mathbb Z/m\mathbb Z$, including $C_1=0$.

| Panel | Free rank of the cokernel | Finite part |
|---|---:|---|
| Shared identity and $k$ marked pairs for $k<d$ | $2k$ | $C_q^k$ |
| Both targets for $d=2$ | 2 | $C_q$ |
| All $d\ge3$ targets, no shared identity | $2d-1$ | $C_q^{d-1}\oplus C_{d-2}^{q-3}\oplus C_{q(d-2)}^2$ |

These are cyclic summands. To write Smith factors in divisibility order, sort their valuations separately at every prime and align the largest valuations. The free rank determines the number of nonzero pivots after subtracting it from the output dimension. All remaining nonzero pivots are one.

**Proof.** Put $u=T-1$. The augmentation ideal $I=uR$ consists of the tables of total zero. The endomorphism $1+T$ on $I$ has determinant one, by taking the product over nontrivial $q$th roots of unity. Thus it can be undone by an integer change of basis on $I$ extending to $R$ since the augmentation splits over $\mathbb Z$. We only use this on rows known to have total zero.

In the identity panel $S,C_i,D_i$ for the selected indices are independent input coordinates over $R$. Given arbitrary choices, realize the remaining incident mass at one omitted index and use its diagonal for the unassigned total. This gives an integral section. Subtract $S$ from both marked rows. The difference of the first and $T^2$ times the second then gives $(1+T)u C_i$. Undo $1+T$, eliminate $u C_i$ from the first and retain $u^2 D_i$. The nontrivial blocks are therefore $u,u^2$ per target. The two-target panel in degree two has exactly the same matrix as the single-target panel.

In the complete panel the only constraint on $S,C_i,D_i$ is $\sum_i C_i=2S$. Indeed the unordered off-diagonal edge columns $e_i+e_j$ generate all vectors with even total. One obtains $e_i-e_j$ using a third index, and $2e_i$ from a triangle. This gives an integral lift coefficientwise, placing every edge value in just one orientation. Put $E_i=C_i-S$. Now $\sum E_i=(2-d)S$. Replace the second member of each observed pair by $P_i^+-T^2 P_i^-=(1+T)u E_i$. Undo $1+T$, subtract $u E_i$ from the first and shift by $T^{-1}$. Absorb a unit shift in $D_i$. This yields
\[
       S+u^2 D_i,\qquad u E_i.
\]
Replace the last second row by the sum of those rows and use $E_1,\ldots,E_{d-1}$ freely. Take differences against the last first row and change the corresponding diagonal variables to differences. Pivot on $S$ in the last first row. The second-row sum now leaves a block $\pm(d-2)u^3$. Thus up to zero columns the blocks are
\[
             1,\quad u^{[d-1]},\quad (u^2)^{[d-1]},\quad (d-2)u^3 ,
\]
where brackets denote repetitions.

Finally $R/uR=\mathbb Z$. In $R/u^2R$ the only additional relation is $qu=0$. In $R/u^3R$ one has $qu+\binom q2 u^2=0$ and $qu^2=0$. Since $q$ is odd, this gives two independent cyclic factors of order $q$. Multiplying the last matrix by $d-2$ multiplies all its nonzero Smith entries. This proves the table.

## 3. What enters the arithmetic comparison

At $d=5,q=3$ the 30-row matrix has free cokernel rank nine and torsion order $3^8$. Its six nonunit pivots are $3$ four times and $9$ twice. At $d=4,q=5$ two different primes occur in the torsion, with total order $2^4 5^5$. The prime two enters through $d-2$ even though all shifts have odd order. The extra prime comes from recovering the total after saving the shared reading.

This calculation concerns the **full signed observation lattice**. Positivity on that lattice, the gap on a desired orbit, and existence of a globally compatible family of automorphic representations are additional conditions. In particular the cokernel order is not the price of constructing a global Hecke character. This gives [the affine Smith comparison](affine.md) and [the twist argument](separation.md) a common concrete question. Which integer factors are costs of the observations themselves, and which disappear once the output is known to obey a stronger incidence condition?
