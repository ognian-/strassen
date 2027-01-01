# The exact second replacement and eleven hidden fibres

[Prediction](campaign65_observations_forecast.md) · [Code](sixtyfive/observations_path.py) · [Certificates](../artifacts/campaign65/observations_path.json) · [Previous gap](campaign64_observations_path.md)

## A second disjoint replacement costs exactly twice as much

On the binary linear Hamming board $C$ of length $n=2^m-1\ge15$, put $r=(n-1)/2$ and $t=2^r$. In a fresh disjoint radius-one replacement of size below $2t$, the **only** possibility is one switch on a translate of the usual $t$-point cube. The second price is attained even with two different labels. At length fifteen the first two prices are **128 and 256**.

Let $A$ be the retired centres and $F$ the fresh, $u=|A|=|F|$. The binary indicator of $S=A\cup F$ has degree at most $r$ by the [ball convolution argument](campaign64_observations_path.md#what-three-simultaneous-direction-observations-imply). The syndrome $\sigma$ pairs each new point with the old centre in $A$ reached by flipping position $i=\sigma(x)$. Set $F_i=F\cap\{\sigma=i\}$ for $i\ne0$. Let $Q$ be the span of the used labels, $q=\dim Q$. A common label $i$ forces all triples through $i$ at each retired centre, so $A$ is a union of cosets of their $r$-space $R_i$. This gives the theorem for $q=1$.

Suppose $q\ge2$. For each nonzero linear functional $\ell$ on $Q$, extend it to the full label space and restrict $1_S$ to the affine hyperplane $\ell\sigma=1$. The restriction consists of fresh points alone and is nonzero. Its weight $v_\ell$ is at least $t$. If it is larger, it is at least $3t/2$ by the [binary weight gap](campaign64_observations_path.md#a-short-binary-weight-argument). But
$$
 \sum_{\ell\ne0}(v_\ell-t)=2^{q-1}u-(2^q-1)t<t.
$$
So at most one slice has excess. Write $d$ for this excess at $\lambda$, or zero with arbitrary nonzero $\lambda$. Walsh inversion on $Q$ gives
$$
 |F_i|= -2^{1-q}\sum_{\ell\ne0}(-1)^{\ell(i)}v_\ell
       =2^{1-q}(t-d(-1)^{\lambda(i)}),\qquad i\ne0.
$$
Every nonzero label occurs. Take $\ell\ne0,\lambda$. Its slice is a minimum-weight affine $r$-flat. Its nonempty syndrome fibres have equal sizes but $\lambda$ varies there. Thus $d=0$.

Any two distinct nonzero labels occur on a common slice. Hence their fibres are parallel affine $(r-q+1)$-flats, with one common direction $P$. They complete to a **single affine $(r+1)$-flat $L$**. To see this write $f(i)$ for their common value modulo $P$. Any four distinct nonzero labels summing to zero lie on a common slice, since the first three are independent. There their four values also sum to zero. Thus $f(i)+f(j)+f(i+j)$ for distinct nonzero $i,j$ is unchanged on varying $j$ at fixed $i$, and by symmetry is constant. This works also at $q=2$. Use that constant for $f(0)$ to get an affine extension. Taking the inverse image modulo $P$ gives $L$, including one new zero-syndrome fibre.

For each used label $i$, the unit vector $e_i$ cannot be a direction of $L$, since it would join fresh centres of distinct nonzero syndromes $j,j+i$. Therefore $A$ lies outside $L$. Now $1_S+1_L$ over the binary field still has degree at most $r$. Its support is exactly $A\cup(L\cap C)$, of size $2t$ since $|L|=2t$ and $L\setminus C=F$. Another minimum-weight equality says this support is itself an affine $(r+1)$-flat. At a retired centre assigned $i$, all $r$ triples through $i$ lead to retired centres by intersection with the new ball. The direction of this last flat must therefore contain every $R_i$. Yet for $i\ne j$ the [pair calculation](campaign64_observations_path.md#what-three-simultaneous-direction-observations-imply) gives
$$
 \dim(R_i+R_j)=(3r-1)/2>r+1 .
$$
This contradiction closes the interval left by the derivative gap.

Conversely $\dim C-\dim(R_i+R_j)=(r+3)/2-m>0$, so one can separate two such cubes by a translation inside $C$. Flip each along its own direction. Each preserves the union of its balls, by closure under triples and disjointness. The archive constructs all 105 pairs of different directions at length fifteen and checks equality of both actual unions of 4,096 points. This proves an attained second price, with no classification assertion at equality.

## Even the weaker matching cannot use eleven fibres

In the [incidence-only problem](campaign62_observations_boards.md#ten-occupied-fibres-cannot-lift-along-an-unused-direction), each retired centre needs its seven line neighbours in the chosen direction. Assume label 8 unused. Write $x$ for the seven pair parities at positions $j,j+8$, and $w$ for the seven upper bits. The bit at 8 is the parity of $w$. If exactly eleven fibres occur, their occupied $x$ values form one of the two orbits of [LXIV](campaign64_observations_path.md#a-weaker-matching-still-needs-the-old-geometry) at cost at most 128. The checker enumerates both, of sizes 308 and 231 after translating to contain zero.

Using $r$ or $r+8$ forces the flip of $w_r$ at the same $x$. So **both** parities occur in every occupied fibre. Use the parity with at most 64 points. For each of the three quotient neighbours $y$ differing at $r,j,k$, the two displacements of $w$ are
$$
 \{0,e_j+e_k\}\quad\text{or}\quad\{e_r+e_j,e_r+e_k\},
$$
preserving parity. The code checks all seven actual moves of every permitted choice in both parities.

Retain only $z=(w_1,w_2,w_3)$ and a Boolean occupancy for each of the 88 cells $(x,z)$. Require a cell in every fibre. Every occupied cell must select at least one of its possible $(r,\text{orientation})$ and each selection forces all projected companions in this parity. Fix the first singleton-menu fibre at $z=0$ with lower orientation, available by shearing the high label bit by a linear form of the three low bits then translating $w$. The shear preserves $x$ and parity since $x$ has zero syndrome. Translating $w$ merely renames the parity being tested.

The crucial price is **per destination**. Charge one per occupied cell. If $j,k$ are both hidden, the projected companions agree but their physical lifts differ by $e_j+e_k$. Charge a second point at this cell. If two different differences are demanded there, charge a third, since two points have only one difference. Allow all further demands at no cost. This rule makes no assumption that the other unknown coordinates can be fitted consistently.

The program imposes these implications and a cardinality totalizer on all charged bits. Both representative problems are unsatisfiable at 64. Thus every unused direction of any new example at cost at most 128 must project to **at least twelve** fibres. In reverse, guessing the degree bound from the matching fails on the 128-point complementary control, where only 1,152 points are served, versus 2,048 on the covering cube. Both are replayed. A pilot at twelve fibres, with 1,500 conflicts per projected test, has no exclusion claimed. Nor does this address a matching using every direction.
