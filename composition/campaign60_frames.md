# LX · Five ternary readings without a tree

[Forecast](sixty/periods.md) · [Graph and parameter calculations](sixty/frames.py) · [Two certificates](../artifacts/campaign60/frames.json) · [Triality comparison](lvii_pilot/gln/triality.md)

The five missing ternary periods in the [pilot graph](context/irreducibility_proofs.md#6-triality-loses-five-ternary-periods) can be measured by a signed flux at **any five of the six fixed roots**. A spanning tree can help reconstruct a cycle, but the readings themselves need no tree. If the receiver can buy every difference between fluxes, it still needs one absolute reference. The same issue arises for the six marked records of LVII with a twist in how reflection acts on what is lost.

## Three frames and their common midpoints

Let $s$ reverse the fourth coordinate, $u=(1,-1,-1,-1)$ and $z=(I-uu^\top/2)s$. Label by $i=0,1,2$ the translates by $z^i$ of the eight doubled axial vertices $\{\pm 2 e_j\}$. Their union comprises those vertices and sixteen sign vectors. Join a vertex $v$ to each of the 24 roots $r=\pm e_j\pm e_k$ with $v\cdot r=2$, oriented toward the root. Within each frame the two neighbours of $r$ sum to $2r$. Thus the frames are three cross-polytopes with their edges subdivided at exactly the same 24 midpoints. There are 48 vertices, 144 directed incidences and 97 independent integral cycles. The actions of $s$ and $z$ fix the orientation of incidence and satisfy $szs=z^{-1}$.

Send an integral cycle to the signed flux $u_i(r)$ into the root $r$ from frame $i$. The sum at each root is zero. So is the sum over roots for each frame. Conversely any such integral array lifts to a cycle by routing the requested inflows inside each connected subdivided frame. The kernel consists of three full internal cycle lattices of rank 17. The remaining rank 46 is the cycle rank of the complete bipartite graph on three frames and 24 roots. It is the relative movement between frames.


### An integral decomposition

Let $P$ be the permutation lattice on the three frames and $J$ its augmentation sublattice of triples with sum zero. The six roots fixed by $z$ are fixed by the whole diagram group. I obtain
$$
 H_1=\mathbb Z[S_3]^{11}\oplus P^7\oplus J^5.
$$
This is an integral isomorphism, with choices in the splitting. Here are two checks on its origin.

* **Direct cycle basis.** Contract an equivariant forest to the six fixed roots. At each step attach a vertex orbit to previously reached vertices by an edge whose stabilizer agrees with the child's. The two opposite priority orders in the checker finish with 42 edges each. The 102 remaining edges form eleven free orbits and twelve orbits of size three. Among the latter take five connecting the fixed roots as a tree. In each choose the $s$-fixed edge. Now close every other edge on the resulting ordinary spanning tree. The two unused translates on each of the five orbits give their augmentation basis. For every other orbit close one representative and take the translates of its cycle. The possible stabilizer $s$ fixes the chosen tree. The resulting 97 columns on the chords are triangular with diagonal one. The verifier checks the boundary, every chord and both generators on each augmentation block.
* **Location of the summands.** On the axial frame the $s$-fixed graph is a subdivided octahedron. Choose a tree on that graph and attach the remaining vertices in reflection pairs by paths of decreasing distance. The chord basis gives seven fixed cycles and five exchanged pairs. Transporting over three frames gives $P^7$ and five regular summands. The same trees route the fluxes equivariantly. With a fixed reference root the augmentation lattice on roots splits as $\mathbb Z^5\oplus P^6$. The flux lattice is its tensor with $J$. Restricting $J$ to a frame stabilizer gives a swapped pair of differences against the fixed frame. Thus $J\otimes P$ is regular, accounting for the six other copies. The five remaining $J$ terms record transport between the fixed roots.

On restriction to the cyclic action this becomes $\mathbb Z[C_3]^{29}\oplus J^5$. Thus $1-z$ has Smith factors $1^{[63]},3^{[5]},0^{[29]}$. Its trace calculation uses $\operatorname{tr}(z)=-5$. Full diagram coinvariants are free of rank 18, since reflection negates each of the five remaining torsion coordinates. The checker verifies both ranks modulo three.


## Direct recovery

For each fixed root read
$$
 h_r=\sum_{i=0}^2 i\,u_i(r)\pmod 3 .
$$
A rotation changes this by the total inflow, hence by zero. A reflection negates it. This formula applies directly to the **original edges**. It is valid even when a representative contains additional internal cycles. The orbit graph has rank 29, and the natural map onto its cycles is surjective by lifting chords using the contracted forest above. The five ternary directions are its entire kernel on coinvariants.

To see the torsion geometrically, choose two fixed roots $a,b$. Use frame zero to carry a unit from $a$ to $b$ and subtract the rotated path in frame one. This is a cycle, its orbit sum is zero, and $h$ is a signed difference of the two unit root vectors. Reversing the paths reverses the signs. These tests span
$$
 \ker\big(\mathbb F_3^6\xrightarrow{\sum}\mathbb F_3\big).
$$
They identify the torsion isomorphically with this subspace. Given an orbit record one may subtract **any** lift and recover the remaining five ternary coordinates from any five root readings. Equivalently a candidate pair with the same orbit record is separated by these readings. The sum-zero assertion concerns differences over a fixed orbit record. On a general cycle the fluxes on the eighteen other roots also contribute. Five measurements are necessary even with adaptive choice since the fibre has $3^5$ elements and a measurement returns one trit.

**Losing the origin.** All differences $h_r-h_{r'}$ together have rank four on that fibre. The constant vector lies in the displayed kernel because $6=0$ at three. The two forests give two distinct matrices in the [archive](../artifacts/campaign60/frames.json) and in both the five-row minors have rank five, the difference matrix rank four. One further absolute reading suffices. Any attempt to average away the unknown origin in the base field therefore fails.

### The projected geometry

The fixed plane has $x_4=0$, $x_1=x_2+x_3$. In the basis $A=e_1+e_2,B=e_1+e_3$ of the fixed root lattice the Gram has diagonal two and off-diagonal one. Projection by $(1+z+z^2)/3$ gives


* Six long roots $\pm A,\pm B,\pm(A-B)$ once each.
* Six short roots $\pm(A+B)/3,\pm(2A-B)/3,\pm(2B-A)/3$ each three times.

The two-row minors of the numerators have gcd three, giving an enlargement of index three over the fixed lattice. The reflection in $e_2-e_3$ and the product of the three mutually orthogonal reflections in the orbit of $e_1-e_2$ commute with $s,z$ on all graph vertices. They preserve each frame and generate the twelve-element Weyl group of the projected $G_2$ system. It acts transitively on the six long roots. Thus the fixed-root flux construction respects this actual action. There is no Weyl-invariant choice of a single one of the six origins. Even a Weyl-invariant linear functional on the torsion vanishes. The group contains a reflection interchanging the ends of an adjacent pair on the hexagon, forcing its value on that difference to be its negative. Adjacent differences span.

## Returning a graph observation to LVII

In a free chord orbit pick a base chord over frame zero. Its six translates are a regular basis, so $z^k s^e$ identifies them equivariantly with the six **marked labels** $z^k s^e\rho$ in the [LVII experiment](lvii_pilot/gln/triality.md#1-six-parameters-and-three-local-systems-of-classes). Translate the base if needed. Pull the actual observations back in that order. On a frame, $A_i=8-c_{-i}$ is four times its indicator. The row $A_1+2A_2$ is the frame number modulo three. It supplies the preceding residue measurement on the incoming edges, without requiring the mixed Pfaffian. The assignment to the three class labels extends to every incidence by its frame number. It cannot extend to an equivariant choice of one of the six marked records on an edge with a nontrivial stabilizer, much less on a fixed root. This is a label transfer. There is no arithmetic parameter or global sheaf assigned to a graph cycle by this argument.

### An extra price for aggregating before multiplication

For signed counts of marked records, take the constant, all three $A_i$ and the three actual mixed coefficients $E_i$. The [checker](sixty/frames.py) computes the Smith factors of these linear observations and again after allowing products $A_i E_j$ on the **same record**.


| Family | Smith list | Rank at three |
|---|---|---:|
| Linear readings | $1,4,4,16,48,0$ | 4 |
| With same-record products | $1,4,4,16,16,64$ | 6 |

Indeed after fixing the three frame totals, a difference of populations has the form $(v_0,-v_0,v_1,-v_1,v_2,-v_2)$. Dividing the remaining coefficients by 16 gives
$$
 M=\begin{pmatrix}2&-1&-1\\-1&-1&2\\-1&2&-1\end{pmatrix}
$$
with Smith factors $1,3,0$. Over the rationals its kernel is constant, and any one of the nine products detects it. Over $\mathbb F_3$ its kernel is the full plane $\sum v_i=0$. One more scalar cannot suffice. Two of the nine products suffice exactly when attached to **different frames**, 27 of 36 pairs. Each measures one $v_i$ up to a unit. This is a minimum on the specified linear population test, distinct from separating six individual records. Multiplying aggregates after summation cannot distinguish equal linear inputs.

The extra kernel class at three is generated modulo constants by $(0,1,-1)$. Rotation adds a constant. Reflection swaps the last two components and **negates every lift difference**, so this class is fixed. The graph torsion changes sign. Thus the apparent common ternary defect cannot be transferred equivariantly with reflection retained. After choosing an orientation the shared calculation is the first moment on three labels. Equivalently a twist by the sign representation matches the actions. This explicit obstruction is part of the transfer.

Replay with `python -B -m composition.sixty.frames --out /tmp/frames.json`. The action and matrix tests are exact, with the original LVII evaluation in the quadratic integer ring. The reflection obstruction and the absolute-origin price use the marked records and this graph, with no assertion of an equivalence of their unmarked objects.
