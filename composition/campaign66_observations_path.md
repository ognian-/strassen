# The second-price replacements are exactly pairs of switches

[Forecast](campaign66_observations_forecast.md) · [First two prices and notation](campaign65_observations_path.md) · [Matching test](sixtysix/observations_path.py) · [Physical checks](../artifacts/campaign66/observations_path.json)

On the linear binary Hamming board of length $n=2^m-1\ge15$, **every** fresh disjoint radius-one replacement of size $2t$, $t=2^r$, $r=(n-1)/2$, is a pair of full switches with disjoint old cubes. This includes the case of two different directions. The assertion needs equality of the old and new ball unions.

Let $A,F$ be the old and fresh centres and $S=A\cup F$. Use [the binary degree bound and minimum-weight gap](campaign64_observations_path.md). A fresh centre of syndrome $i$ has a unique old neighbour obtained by flipping $e_i$. This is a bijection. Thus $A$ is partitioned into $A_i=F_i+e_i$. For every $a\in A_i$ all $r$ directions of weight three through coordinate $i$ lead to points of $A$, since the fresh ball reaches their old balls. In particular the direction of the affine span of $A$ contains $R_i$ for each used $i$. With only one direction we are done by closure. With two or more this forces
$$
 \dim\operatorname{aff} A\ge (3r-1)/2>r+2 .
$$
Here and below $r\ge7$. Let $Q$ be the span of the used labels, $q=\dim Q$. On its nonzero linear forms the fresh counts $v_\ell$ on $\ell\sigma=1$ are at least $t$, each positive excess at least $t/2$, and the total excess is exactly $t$. Equality at $t$ gives an affine $r$-flat on this slice.

## One exceptional form

If $v_\lambda=2t$, Walsh inversion as in LXV gives all $2^{q-1}$ labels with $\lambda(i)=1$, each with $2^{r-q+2}$ points. For $q=2$ each of the two individual fibres is an affine $r$-flat by a nonexceptional restriction. If some triple through $i$ lies outside its direction $P_i$, the translate of the whole $A_i$ by that triple lies in the other $A_j$ and fills it. The two flats are then parallel and the span has dimension $r+1$, impossible. Thus $P_i=R_i$ for both labels.

For $q\ge3$ each pair of labels lies together on a nonexceptional slice. Hence the fibres are parallel affine flats of direction $P$ of dimension $r-q+2$. If $q=3$, four cosets of this direction contain $A$, giving dimension at most $r+2$. For $q\ge4$ every parallelogram of distinct used labels lies on a nonexceptional slice. The equations making the form one on those labels have rank at most three and already admit $\lambda$. Thus the four fresh offsets modulo $P$ sum to zero. Fixing an origin on the label hyperplane shows that the offsets depend affinely on the label. It follows that $F$ itself is an affine $(r+1)$-flat. Now $1_A=1_S+1_F$ has Boolean degree at most $r$ since the codimension of that flat is $r$. Its weight $2t$ forces another affine $(r+1)$-flat, again impossible.

## Two exceptional forms

If $v_\lambda=v_\mu=3t/2$, the size of the fibre at $i\ne0$ is
$$
 2^{1-q}t\left(1-\tfrac12(-1)^{\lambda(i)}-\tfrac12(-1)^{\mu(i)}\right).
$$
For $q\ge3$ restrict by a third independent form. The nonempty fibres on that minimum slice have two sizes, impossible. At $q=2$ the labels have sizes $t/2,t/2,t$. The two smaller fresh fibres share a minimum slice, hence their two old counterparts are cosets of the same $(r-1)$-space $P$. They form an affine $r$-flat $B$. Some triple at one of these two labels must leave $B$, else $B$ contains both direction spaces. Therefore the remaining old fibre $A_k$ contains a full $P$-coset.

For any $p\in P$, the Boolean derivative of $1_S$ along $p$ has support only in the symmetric differences of $A_k,F_k$ with their respective translates. These fibres are translates of one another. Each meets its translate in at least $t/2$ points, so the support has size at most $2t$. But a nonzero polynomial of degree at most $r-1$ needs at least $4t$. Hence $A_k$ is $P$-invariant too. Four cosets span dimension at most $r+2$, the last contradiction.

Conversely disjoint old cubes give disjoint unions of balls. Switching within them preserves each union, so there is no further compatibility test. The [105 different-direction controls](../artifacts/campaign65/observations_path.json) at length fifteen check both unions. The lift through the missing fibre is essential here. Incidence alone does not provide the degree bound.

## A twelve-fibre exclusion

For the unused-direction incidence relaxation keep the [two-parity reduction](campaign65_observations_path.md#even-the-weaker-matching-cannot-use-eleven-fibres). At twelve occupied quotient fibres containing zero, requiring a legal direction everywhere gives five translation and linear orbits of sizes $63,252,84,252,21$ after retaining zero. Choose a minimum-menu anchor. It need not be forced. Try **each** allowed label there separately, sending one physical use to lower orientation at zero projected word by the same shear and translation. Test masks $7,11,13,14,19$ in order with the one, two and three point charges per destination, stopping at an exclusion. The second 252 orbit, anchored at 25 with choices 3 and 4, fails both choices at mask 11. Thus this orbit cannot support a matching of cost 128. The other four reach the 2,800-conflict budget on all 35 tests. These are solver results. Every projected direction was also checked at every physical lift in both parities, including the double contribution, and the old 2,048 versus 1,152 coverage comparison survives. The matching question on the remaining orbits is open.
