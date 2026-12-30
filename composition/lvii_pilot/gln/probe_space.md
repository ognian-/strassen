# Can changing just the allowable Hecke probes save a reading?

[Global character experiment](conjugate.md) · [Local sample](global_sample.md) · [Feedback](menus.md) · [Exact finite checks](probe_space.py) · [Data](../../../artifacts/campaign57_pilot/gln_probe_space.json)

**Yes. On the same Gaussian inputs at all positive ranks, exactly two fixed probes suffice if the probes can be arbitrary unitary Hecke characters.** With the original probe group even rank one requires at least three. And if the input group is enlarged at the same time, two fixed tests fail again. This is a distinction between the legal observation and the legal state, central to the [search comparison](connections.md).

## Change of angular index

Use the [cofinite observation and four target multisets](conjugate.md#the-question-and-the-range-settled-here) over $K=\mathbb Q(i)$. Write $P=AB$, $R=A^\sigma B$. In additive multiset notation, after the known division a row reads
\[
                P+sR+tR^\sigma+stP^\sigma,\qquad
          s=\xi^\sigma/\xi,\qquad t=\eta^\sigma/\eta.
\]
Use the original inputs in $\mathcal H$, all products of finite-order characters and integral powers of [the angular character](angles.md) $\chi((z))=(z/\bar z)^2$.

Choose one Gaussian prime above five. The four Gaussian units map bijectively to the four nonzero residues. Let $\tau$ on $\mathbb F_5^\times$ be the inverse of that identification followed by inversion in the units. For ideals prime to the chosen prime define
\[
                  \rho((z))=(z/|z|)\tau(z\bmod\mathfrak p).
\]
Changing generator multiplies the two factors by opposite units. The formula is multiplicative and has the prescribed principal-ideal transformation on elements congruent to one. Hence it gives a unitary Hecke character and $\rho^4=\chi$. With $q=\rho^\sigma/\rho$ we have $q\notin\mathcal H$, $q^2\in\mathcal H$. Its angular index is $-2$, whereas all indices in $\mathcal H$ are multiples of four.

For clarity, any unitary character here is a product of a norm twist, an integral power of $\rho$ and a finite-order character. On $\mathbb C^\times$ a continuous unitary character splits into a radial power $|z|^{iu}$ and an integral circle mode. Remove those by a norm twist and a power of $\rho$, with signs chosen according to the ideal convention. The remaining character has trivial infinite component. On finite units its image is finite since a profinite quotient that is a closed subgroup of the circle is finite. It therefore factors on ideals through a finite ray class group. In this field one sees finiteness directly from principal ideals and residue classes. The norm twist is fixed by $\sigma$ and disappears from every ratio. Each unnormalized assembly is $\sigma$-invariant, so the [cofinite identification](menus.md#why-these-really-are-data-from-hecke-observations) applies before division. Equivalently for the two probes below, powers of $\rho$ can be read by the same angular separation argument as powers of $\chi$.

## Two rows suffice

Choose $(\rho,\rho)$ and $(\rho\chi,\rho)$. Put $h=\chi^{-2}$. The normalized data split by angular class as follows.

| Row | $\mathcal H$ | $q\mathcal H$ |
|---|---|---|
| First | $P+q^2P^\sigma$ | $qR+qR^\sigma$ |
| Second | $P+q^2hP^\sigma$ | $qhR+qR^\sigma$ |

Subtract in each column. Multiplication by $h-1$ is injective on finite signed character lists. Otherwise a nonzero finite list would be invariant along an infinite orbit. Thus the differences recover $P^\sigma$ and $R$ and the remaining labels follow. The cancellation is the [one-direction group-ring argument](separation.md), with the two sectors determined before cancellation.

## No arbitrary single row suffices

Use constant lists, initially of entries $A,B\in\mathcal H$, repeated to the desired ranks. If either probe has even angular index, its ratio belongs to $\mathcal H$. For example, when $t\in\mathcal H$ replace $B$ by $t B^\sigma$. This preserves $B+tB^\sigma$. Pick an angular power avoiding a fixed point so the ordered product changes.

If both indices are odd then either their sum or their difference is divisible by four. In the first case $st=C^\sigma/C$ for some $C\in\mathcal H$, by removing the norm twist of $\xi\eta$. Make the replacement
\[
                  A'=(CB)^{-1},\qquad
                  B'=C^\sigma A^\sigma B B^\sigma .
\]
Then $A'B'=stP^\sigma$ and $(A')^\sigma B'=R$. This exchanges the two terms in the first pair and fixes the second. In the difference case $t/s=C^\sigma/C$ for the quotient of the probes. Apply the same construction to $A^\sigma,B$ and conjugate the new first entry back. This exchanges $R$ and $(t/s)R^\sigma$ and fixes $P$. Again the initial angular power can avoid equality of the exchanged entries.

**Two end controls.** If the inputs are finite-order and arbitrary probes are allowed, $(\chi,\chi^2)$ gives one reading at any ranks. The four products have distinct angular indices after the known division. If instead both the inputs and the probes range over all unitary characters, the [two-row obstruction](conjugate.md#reading-characters-and-choosing-the-probes) applies with the probes themselves used to construct the two constant lists. Thus two fixed rows fail. For this enlarged common group two readings with feedback still work by [the global menu proof](menus.md). There is no conductor or bounded-prime assertion here.
