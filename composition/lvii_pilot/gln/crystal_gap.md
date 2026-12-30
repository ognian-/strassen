# How much of the hidden interaction can Frobenius carry?

[The crystalline family](crystal.md#3-use-exactly-the-old-interaction) · [The old matching signal](../../campaign54_bridge.md#the-smallest-decision-experiment-here)

Use $m\ge3$ pairs and write $z$ for their signed transversal vector. The uniform valuation $1/(m+1)$ has the same total as the dimension of $K=\ker D$. Change the valuation at coordinate $T$ to
\[
  a_T=\frac{1+t z_T}{m+1}.
\]
Let $h(S)=\dim(K\cap E^S)$ for vectors supported on $S$. The following formula is over all nonempty proper sets of eigenlines.
\[
 \boxed{\quad\min_{\varnothing\ne S\subsetneq X}\{a(S)-h(S)\}
       =\frac{1-|t|}{m+1}\qquad (|t|\le1).\quad}
\]
A singleton on the low side attains this. At either endpoint there is equality on a proper line. Beyond the interval a singleton already has a negative valuation. For $t=\pm c/L$ with $0<c<L$ the [construction](crystal.md) thus has the exact strict margin $(L-c)/((m+1)L)$ for either parity of $m$. In the six-label experiment it is $1/16$.

The proof below reduces the entire family of subset tests to a recurrence on layers. Walsh components reveal which cancellations can be attained on only one parity of a matching. This is a second use of the harmonic decomposition, independent of the recovery of the labels.

## Reduce to one exceptional orbit

The [projection bound](crystal.md#2-a-filtered-module-for-every-middle-slice) gives gap at least $1/(m+1)$ at $t=0$ on all the indicated sets. The inequalities interpolate linearly. This is a statement about coordinate bounds, without assuming that any particular tagged spectrum stays simple at $t=0$. A pair flip interchanges the signs, so it remains to verify the closed inequalities for $t=1$.

Write $Q$ for the transversals, with halves $Q_-$ and $Q_+$ carrying valuations zero and $2/(m+1)$. The function $h$ is supermodular. In fact the two supported subspaces intersect in the one supported on the intersection and their sum lies in the one supported on the union. Thus the maximizers of $h(S)-a(S)$ are closed under union and have a unique largest member.

This member is invariant under pair permutations and even numbers of pair flips. Outside $Q$ the orbits are the layers of $j$ double pairs and $j$ empty pairs, $1\le j\le\lfloor m/2\rfloor$. A flip on an empty pair corrects the parity of any proposed flips there. Inside $Q$ the two halves are the orbits. A positive maximum requires more low entries than high entries by the uniform bound. Consequently we need only consider
\[
 S=C\cup Q_-,
\]
where $C$ is a union of nontransversal layers. We must prove $h(S)\le |C|/(m+1)$.

## Exactly which Walsh characters can be extended?

Restrict the space $K\cap E^{C\cup Q}$ to $Q$ and denote the image by $W$. Write $d=\dim W$. All pair flips act on $W$. Diagonalize by the Walsh characters $\chi_I$ on $Q$, one for each subset $I$ of the $m$ pairs. A flip in $I$ changes the sign, a flip outside $I$ preserves it. Put $r=m-|I|$.

**A character occurs in $W$ exactly when $r$ is even and $C$ contains each layer $1,\ldots,r/2$.** Lift a character and project the lift onto its flip character by signed averaging. Averaging is legal in the characteristic-zero coefficient field, including above two. A pair in $I$ must be single wherever the lift is nonzero, since a flip fixes a double or empty pair. Average also over permutations of the residual $r$ pairs. The restriction on $Q$ is unchanged. On the surviving sets the coefficients are now $\chi_I$ times scalars $b_j$ according to the number $j$ of doubled residual pairs, with $b_0=1$.

At a face where the required pairs are single and the residual pairs have $j$ doubles, $j+1$ empties and $r-2j-1$ singles, the equation is
\[
 2(j+1)b_j+(r-2j-1)b_{j+1}=0,\qquad
 0\le j\le\lfloor(r-1)/2\rfloor.
\]
At the last step for odd $r$, the second term is absent and the first coefficient cannot vanish. For even $r$ the recurrence gives nonzero values through $r/2$. They define a lift on the indicated layers. A face missing one required pair has two opposite contributions if it can be extended, and a face already doubling one or missing more than one has no contribution. The case $r=0$ is the original product of differences. This proves the criterion.

## The cost of restricting to a parity half

Let $b$ count unordered pairs of characters $\chi_I,\chi_{I^c}$ both present. Restricting to $Q_+$ identifies the two up to sign, and different pairs are independent by character orthogonality on the parity subgroup. The subspace of $W$ vanishing on $Q_+$ therefore has dimension $b$. Lifting gives
\[
 h(S)=h(C)+b=h(C\cup Q)-d+b.
\]
If $b=0$ the uniform bound on $C$ suffices. Otherwise $m$ is even. For some complementary pair both residual sizes occur, one at least $m/2$. The recurrence then gives every even residual size at most $m/2$. Hence every complementary pair of even subsets has at least one member present. No odd subset occurs. It follows that $d-b=2^{m-2}$ and
\[
 h(S)\le\frac{|C|+2^m}{m+1}-2^{m-2}
       \le\frac{|C|}{m+1}.
\]
This proves the endpoint and the sharp margin. The argument says why the easy complementary-pair calculation for odd $m$ can be replaced by a harmonic calculation for all $m$.
