# Two tests where every pair has a solution

[Arithmetic rows](campaign61_orbit.md) · [Actual controller](campaign61_horizons_integral.md) · [Calculations](sixtyone/orbit_triangles.py) · [Results](../artifacts/campaign61/orbit_triangles.json)

Three bits can name a whole response rule in either of the first experiments. The scalar measurements needed to acquire that rule are different. The difference comes from the legal questions, even when the last step just asks for the compatibility of three individually admissible linear conditions.

## Three rows of an actual collision block

In the displayed degree-29 block keep only
\[
 c_{17}A+c_{10}B=0,\qquad c_{29}A+c_1 C=0,\qquad c_5 B+c_{17}C=0 .
\]
A retained triple must have a nonzero solution. Every two rows admit one with all three entries nonzero. Across the two edges of the tree each coefficient is determined from a nonzero choice at a base vertex. The determinant adds the terms $-c_{17}c_1c_5$ and $-c_{10}c_{29}c_{17}$, of costs two and zero. The [norm test](campaign61_orbit_arithmetic.md#the-valuation-rule) rules out equality to zero for every actual nonzero rational target.

**An overlap calculation with specified maps.** On the graph of three edges orient each from the earlier to the later letter. For the edge $ij$ with row $c_s A_i+c_t A_j=0$ set $g_{ij}=-c_s/c_t$. Take $C^0=\mathbb C^3$ on vertices and $C^1=\mathbb C^3$ on edges, with $(d_0 v)_{ij}=v_j-g_{ij}v_i$. This is the restriction difference for a rank-one local system on the graph. The composite with transport round the boundary is tested by $g_{BC}g_{AB}/g_{AC}$. To add a filled triangle with $C^2=\mathbb C$, use $d_1(w)=w_{BC}+g_{BC}w_{AB}-w_{AC}$. Direct substitution gives
\[
                   d_1d_0(v)=(g_{AC}-g_{BC}g_{AB})v_A .
\]
Thus the face complex exists with these maps precisely for compatible transport. The free coefficient witness has $g_{AB}=-1,\ g_{BC}=-1,\ g_{AC}=1$, giving zero composite. The rational calibration fails the test. For this input only the graph with $C^2=0$ was used. This is a complex of the coefficient equations. A restriction complex on geometric components of a support would need its own maps.

Hide the calibration. Offer five possible questions obtained by simultaneous rotation of the above three edges and allow as inputs the rational family and five rotations of the free witness. Each free witness admits exactly its own matching triple because the sole negative label is the rotated 1, and of the labels in the three rows only 1 belongs to its five-cycle. Thus the six response words are zero and the five coordinate words. Disclosing the request before storage takes one bit. Disclosing it afterwards needs six states or three binary bits. If the receiver must first **learn** the state from the available binary questions, even adaptive probing takes five in the worst case, by the all-negative branch. If told at the start that the input really is Betti rational, the answer needs no memory or probes.

## Return to interpolation and extension by a common vector

Use the [transported edit controller](campaign61_horizons_integral.md#two-different-readings-of-one-moved-octonion-basis) on all 168 invertible binary frames $T$ of three bits. Here $r$ is a nonzero presented word and $f(r)$ is the actual interpolation-failure bit at one installed table, with a specified fourth edit. For the first table with fourth edit one,
\[
                 f(r)=[r=u],\qquad u=T^{-1}7 .
\]
Ask whether a **single** extension $v\in\mathbb F_2^3$ serves the three normal constraints $r\cdot v=f(r)$ for $r$ on one of the seven lines $\{i,j,i+j\}$. This is the normal-plane receiver of the earlier experiment, now requiring a common choice. A pair always has two solutions. A whole line is inconsistent precisely when its three bits sum to one. For the first table this marks the three lines through $u$.

Naming the entire response therefore costs seven states or three bits. A request disclosed early takes only one. Yet the response can now be acquired by just **three** binary readings. A line with normal $n$ answers the complement of the bit $n\cdot u$ if one records inconsistency. Three independent normals determine $u$. For example take $\{1,2,3\},\{1,4,5\},\{2,4,6\}$. The information lower bound is attained here. Applying that lower bound alone back on the weighted rows would incorrectly suggest three queries instead of the required five.

**All six tables.** Keep both values of the last edit and use all six [physical tables](../artifacts/campaign60/observations_controller.json) in the installed order. Let $v'=T^{-1}4$ and let $\ell(r)$ be the top bit of $Tr$. The nonconstant bit functions in the twelve positions reduce to
\[
       [r=u],\qquad \ell(r)+[r=v'],\qquad \ell(r).
\]
This follows immediately from the reported truth masks $32768,57344,61440,61568,61664,65534$. For example, $\{5,6,7\}$ is the top-bit set with 4 removed. The last table is constant at every nonzero word within each fixed last-edit value.

Every linear bit vanishes on summing a line. Conversely if two functions agree after every line sum, their difference on nonzero words extends by zero to an additive function, hence is linear. So the whole line transcript remembers the ordered pair $(u,v')$, with $7\cdot6=42$ possibilities. Each query now yields the twelve line sums at once but only two can vary independently. Three joint probes on the same independent normals are optimal. Six single-bit probes are also optimal since $2^5<42$. The complete frame-dependent edit function has 84 possibilities. For each fixed pair there are exactly two possible $\ell$ with $\ell(u)=\ell(v')=1$. They agree exactly on $\operatorname{span}(u,v')$. One direct bit from a word outside that plane, selected after recovery of the pair, restores the missing distinction. A fixed panel of direct $\ell$ readings chosen earlier would need three independent words to avoid lying in some possible plane.

Here the third observation does not just improve the count. It identifies exactly the linear information erased by asking about extension instead of evaluation. In the orbit calculation the hidden datum was a realizable coefficient law. In the controller it is an actual slope evaluated on a presented word. The graph and the seven lines have different legal continuations and hence different worst-case acquisition costs.
