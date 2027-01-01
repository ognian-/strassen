# After the first perfect replacement

[Forecast](campaign64_observations_forecast.md) · [Code](sixtyfour/observations_path.py) · [Archive](../artifacts/campaign64/observations_path.json)

A genuine disjoint replacement on the linear Hamming board of length $n=2^m-1\ge15$, with $r=(n-1)/2$ and $t=2^r$, either switches a single direction on a translate of its $t$-point cube or retires **strictly more than $3t/2$** old centres. In particular there is no second disjoint geometry between 129 and 193 inclusive on length fifteen. This strengthens the [Walsh equality case](campaign60_observations_balls.md#equality-forces-one-common-direction). It leaves the incidence-only question for 128 open.

## A short binary weight argument

We include the needed Reed–Muller facts. A nonzero binary polynomial of degree at most $d$ on $N$ bits has weight at least $M=2^{N-d}$. At weight below $3M/2$ its support is an affine flat of size $M$. The minimum follows by fixing all variables outside a highest monomial, leaving a nonzero polynomial. For the gap induct on $d$. Constants and linear forms are immediate. For a genuine quadratic make an affine change to $x_1x_2+Q(x_3,\ldots,x_N)$ by absorbing the mixed terms into the first two variables. Its weight is $M+2\operatorname{wt}(Q)$, at least $3M/2$ unless $Q=0$.

For $d\ge3$ let $A$ be the support. Every nonempty binary difference $D_h=A\mathbin\triangle(A+h)$ is an affine flat of size $2M$ by induction, since $|D_h|<3M$. Any two distinct such flats intersect in $M$ points by translating their symmetric difference. Their union over all $h$ is the whole ambient space. Take two and write $L$ for their intersection. Any other flat failing to contain $L$ lies in their affine span since it meets them in distinct hyperplanes. But some flat lies outside this span of size $4M$, so contains $L$ and meets the span exactly in $L$. This forces every flat inside the span to contain $L$ too. For $x\in L$, membership of $x+h$ therefore differs from that of $x$ for every nonperiod $h$. Hence $A$ is a period coset or its complement. The complement of a proper coset is too large, and a power of two in the range gives equality.

## What three simultaneous direction observations imply

Let $A$ denote the retired centres, $u=|A|$. The difference of old and new centre functions annihilates convolution by the unit ball. Multiplying by the all-bit character gives a real function of degree $r$, since the original Walsh support has weight $r+1$. Its values are integral, so the multilinear coefficients in zero-one variables are integral by inclusion–exclusion. Reducing modulo two retains precisely the union of retired and fresh centres. Denote it by $S$. Its size is $2u$. The binary gap and the previous equality result reduce our task to $u=3t/2$. Also $2u$ is divisible by four. In the XOR expansion of the polynomial, a single monomial has weight divisible by four, a product of two has even weight and coefficient $-2$, and the remaining coefficients are multiples of four.

Every retired centre has exactly one fresh neighbour in the new partition, reciprocally for the fresh centres in the old one. Write $A_i$ for those matched by bit $i$. There are no other adjacent pairs in $S$. A used bit therefore has
$$
      |S\mathbin\triangle(S+e_i)|=4u-4|A_i| < 6t.
$$
This polynomial has degree at most $r-1$. Unless empty, it is an affine flat of size $4t$ by the gap. An empty difference requires a constant direction, hence a union of $t$-point cubes by closure under the triples through that direction. This cannot cost $3t/2$. Thus exactly three labels occur, each on $t/2$ centres.

The syndrome-zero slice of the difference for $i$ is **exactly $A\setminus A_i$**. A zero-syndrome old point is shifted into a fresh centre precisely in its own matched direction. So the union of any two of the three classes is an affine $r$-flat. Their intersections give affine $(r-1)$-flats, pairwise parallel because any two are disjoint hyperplanes in their union. Call their common direction space $W$.

Write $R_i$ for the span of the $r$ weight-three words through $i$. For $c\in A_i$ all $c$ plus those generators must lie in $A$, since their old balls meet the new one. In the quotient by $W$ there are only two possible nonzero displacements at $c$, hence $\dim(R_i\cap W)\ge r-2$. For distinct labels $i,j$,
$$
      \dim(R_i\cap R_j)=2^{m-2}=(r+1)/2 .
$$
Indeed words in $R_i$ agree on each pair of labels differing by $i$ away from $0,i$, with the bit at $i$ the sum of those pair values. Imposing both conditions gives the common triple through $i,j$ and one independent constant on each of the other four-element cosets of their label plane. Yet inside $W$ the intersection has dimension at least $r-3$. This is impossible for $r>7$.

At $r=7$ equality forces both intersections with $W$ to have dimension five, spanning all of $W$. Therefore the images of $R_i,R_j$ have dimension two each and combined dimension $7+7-4-6=4$. They are disjoint off zero. But both images must realize **both** available displacements from their respective classes to span two dimensions. In particular they share the nonzero displacement between $A_i$ and $A_j$. This contradiction eliminates the boundary. All 105 pair ranks and sums are checked on actual length-fifteen coordinates.

## A weaker matching still needs the old geometry

On the two 128-point controls of LXIII the union sizes remain 2,048 and 1,152. Direct Boolean interpolation on the retired and fresh centre support gives degrees seven and ten. In the failed matching every coordinate difference has weight 256 or 448, impossible for a nonzero difference in degree six. Thus the same binary interpolation used in [the selector problem](campaign64_observations_dates.md) exhibits the precise step missing from the converse.

For [eleven occupied fibres through an unused label](campaign63_observations_boards.md) without a second short projection, the 539 possibilities form two orbits of 308 and 231 under translation and linear relabelling. The parity of the seven upper bits $w$ is preserved by each of the two lifts to each of the three neighbouring fibres. Every fibre contains both parities by the compulsory local flip. One parity has at most 64 points. Translate it to contain $w=0$ at the first singleton direction menu. By adding a linear function of the three low label bits to the high label bit, choose the lower orientation there. This fixes the zero lift at the anchor after a compensating translation and preserves the parity class by the syndrome constraint. Testing just the six compulsory equal-parity destinations and this budget still hit the 400-conflict exploratory limit on both representatives. The full matching question remains open. The stronger binary test requires disjoint service.
