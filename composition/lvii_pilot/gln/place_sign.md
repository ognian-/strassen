# A uniform sign estimate for the two-place geometry

[Chapter 6](monomials.md) · [The profile space](place_metric.md) · [The completed gauge](completed_box.md)

The estimate on boxes extends to a two-place polytope with **arbitrarily many labelled slopes** times a transverse box. The two-place part may have an asymmetric triangular summand. The coefficient in front of squared presentation cost is still $r(r+1)/2$. The sharp gauge tolerance is $M^{-1/2}$ even for examples whose scalar residual coefficients are all zero.

This is a deduction in a specified sector of [the model used for the sign limit](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Limit/ToricClasses/HodgeSignLimit.lean#L73-L96). The test functions must admit the indicated decomposition. No replacement of the general theorem is asserted.

## 1. Which class relations are available?

Use $r\ge2$ and $m=2r-2$. Reflect the input exponents as in [the sign control](incidence.md#4-a-sign-control-and-real-weights) when using [`Place.numbers`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/ModeratePlaces/ShtukaField.lean#L44-L49). The [model places](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Limit/ToricClasses/Places.lean#L24-L28) in [the construction](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Limit/Main.lean#L36-L51) are fixed-chain evaluations. The labels of [the panel](places.md) therefore have the stated ray restriction. Only containment in the fan is needed for the identities.

In the actual class ring the first tents have one common class $a$, since opposite parts differ by a principal coordinate and the positive parts agree pointwise. Similarly obtain $b$. For $E_\lambda=\min(a_i,\lambda b_j)$, the opposite first and second tents vanish on its positive set. Thus $aE_\lambda=bE_\lambda=0$. Distinct ray pairs give zero products. At the same pair and $\lambda\le\nu$, apply disjointness to $(a_i-E_\nu),(\lambda b_j-E_\lambda)$ to obtain $E_\lambda E_\nu=-\lambda ab$. These are actual class equalities here by [the embedding and its operations](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Limit/ToricClasses/ToricLimits.lean#L155-L202) and [the apart rule](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Limit/Defs.lean#L69-L80). Together with [the piecewise expansion](place_metric.md#2-a-complete-formula), they prove
\[
               uv=B(u,v)ab,\qquad a^2=b^2=0,\qquad uvw=0
\]
for the real two-place space $V$ spanned by finite polytopes. Its form $B$ has one positive direction. The identities concern the evaluated classes. They need not hold in universal Chow.

For the estimates alone it suffices to have numerical equality in **all** complementary tests, including tests outside this subspace. This follows by multilinearity and continuity when verified on dense finite polytopes. The [atom estimate](completed_box.md#1-which-norm) works with numerical convex representatives since it replaces them only in pairings. Always measure the gauge norm of the **original** residual. Small norm of an alternative numerical representative does not establish a bound on a specified lift.

## 2. A Boolean block plus a negative block

Use the [same hypotheses and notation for $X,R,S,N,M,\gamma$](completed_box.md#2-a-moving-polarization). Require
\[
 H=h+\sum_{i=1}^{m} b_i,\qquad h\in V,\qquad
      Z=\prod b_i,\qquad C=I(ab Z)>0 .
\]
Here $h$ is convex, the $b_i$ are positive transverse segment classes, and each individual divisor used on either side belongs to $V+\operatorname{span}(b_i)$. These assumptions are allowed in classes or with the numerical qualification above. Write $Q=B(h,h)$, $\mu=I(h^2 Z)=CQ$. If $Q=0$ then $I(H^{2r})=0$ and the ordinary sign average forces all dominated top intersections to vanish. Assume $Q>0$.

Set $W=h^\perp\subset V$ with $\langle w,w'\rangle=-B(w,w')/Q$. Thus $hw=0$ and $ww'=-\langle w,w'\rangle h^2$. At degree $j$ write the coefficients as $A_T$ on $b_T$, $(c_T,w_T)$ on $(c_T h+w_T)b_T$ and $E_T$ on $h^2 b_T$ with $|T|=j,j-1,j-2$ respectively. Terms with impossible sizes are omitted. These coordinates are unique by complementary pairings. Use squared energy
\[
       |Y|_*^2=\mu\left(\tfrac12\sum A_T^2+
                 \sum(c_T^2+\|w_T\|^2)+2\sum E_T^2\right).
\]
In the scalar block formally put $h=x+y$ with $x^2=y^2=0$, so $h^2=2xy$ and the formal box weight is $\mu/2$. This identifies its energy, raising operator and middle pairing with a subspace of the Boolean algebra on $2r$ letters. On the other block multiplication by $H$ is raising on $m$ letters tensored with $W$. Its signed complement has sign $(-1)^{r-1}$ because $W$ is negative. The two blocks are orthogonal. Apply [the gap calculation](box.md#2-a-sharp-remainder-for-the-primitive-sign) to each to obtain
\[
                   (-1)^r I(X^2)\ge-\tfrac12 |HX|_*^2 .           \tag{1}
\]
The formal $x,y$ need not be positive class representatives. We do not test against them individually.

## 3. Bounds on one factor

For $U=c h+w+\sum z_i b_i$ such that $H\pm U$ are convex, pair with $hZ$ and $h^2 b_{\{i\}^c}$ to get $|c|,|z_i|\le1$. Pair $(H\pm U)^2$ with $Z$ to get the stronger $|c|+\|w\|\le1$. Both $2H\pm w$ have convex representatives by adding $(1\mp c)h+\sum(1\mp z_i)b_i$ to $H\pm U$.

For an effective $D=(c,v,z)$ we also have $c,z_i\ge0$. Put $b_0=\|v\|$. Positivity of $D(H+D)Z$ gives $b_0^2\le c(1+c)$, hence
\[
 b_0^2\le\min(c(1+c),(1-c)^2)\le\tfrac43 c,\qquad
                              c^2+b_0^2\le\tfrac53c .
\]
The first ratio is sharp. For one place per block let $a=x_+$, $b=y_+$ and $D=(a+b-\max(x,y))/2$, $h=a+b-D$. Then $D\ge0$, $h+D=a+b$, $h-D=\max(x,y)$, and $B(h,h),B(D,h),B(D,D)$ are $3/2,1/2,-1/2$. Indeed $D$ is half the sum of two disjoint opposite quadrant minima. This gives $c=1/3,b_0^2=4/9$.

## 4. Why the number of slopes does not enter

Take $P=D\prod_{j=1}^r U_j$ with the above bounds. The scalar tests against $h^2 b_{T^c}, b_{T^c}$ give by sign averaging
\[
 |A_T|\le r!\sum_{i\in T}z_i,\qquad
                  |2E_T|\le r!(2c+\sum_{i\in T}z_i).
\]
For $|T|=r$ the joint estimate is
\[
            c_T^2+\|w_T\|^2\le(r!)^2(r+1)(c+\sum_{i\in T}z_i).       \tag{2}
\]
Let $t=\sum_{i\in T} z_i$. Exactly one factor in a contributing word supplies the place component. If this is $D$, the joint coefficient divided by $r!$ contributes $\lambda(c,v)$, $|\lambda|\le1$. Otherwise $D$ supplies some $z_i$, leaving at most $r!$ terms for each $i$. Thus the remaining contribution is $t$ times a convex combination of signed $(a',u)$ from the other factors and zero. These satisfy $|a'|+\|u\|\le1$ and $|ca'-\langle v,u\rangle|\le c$ by $D(H\pm U)Z\ge0$.

Let $L$ bound $|ca'+\langle v,u\rangle|$. The resulting squared length is at most $c^2+b_0^2+2Lt+t^2$. Compare with $(r+1)(c+t)$ at $0,r$ by convexity. At zero use the $5c/3$ bound. At $r$ it suffices that $c^2+b_0^2-c\le r(1+c-2L)$. If $b_0\le c$, take $L=c$ and $c^2+b_0^2\le c$ since $b_0\le\min(c,1-c)$. If $b_0>c$, maximize
\[
                 c|a'|+\min\{b_0(1-|a'|),c(1+|a'|)\}
\]
at the crossing. Thus $L=c(3b_0-c)/(b_0+c)\le c(3-4c)$. Now $1-5c+8c^2>0$ and $2(1-5c+8c^2)-(c^2+(1-c)^2-c)=1-7c+14c^2>0$. This proves the endpoint bound for $r\ge2$.

Count scalar entries once and joint entries twice in the formal Boolean sum, with the duplicated list $(c,c,z_1,\ldots,z_m)$ of numbers in $[0,1]$. Each subset sum of length $r+1$ has square at most $r+1$ times the sum. Together with (2) and the energy normalization this yields
\[
 |P|_*^2\le r(r+1)\deg_H D,\qquad
                 \deg_H D=(2r-1)!\,\tfrac\mu2(2c+\sum z_i).
\]

## 5. Residual and sharpness

Use $e=2r+2$, $L_0=2(r+1)!NM$ and $F=2^{r+1}C_{\rm num}M^{r-1}\|R\|^e$, where $C_{\rm num}$ is the fixed model bound of [the gauge argument](completed_box.md). Each scalar coefficient of $R$ satisfies $|A_T|,|c_T|,2|E_T|\le L_0$ by sign averaging. Testing the original residual by $h^2 b_{T^c},h b_{T^c}, b_{T^c}$ respectively gives $\mu|A_T|,\mu|c_T|,\mu|E_T|\le F$ by the product bound with $r-1$ factors, each bounded by $H$.

Each $w_T$ is a linear combination of individual $w_U$ of total coefficient mass at most $L_0$ by the same permutation expansion. Thus $w_T$ is bounded by $2L_0 H$ in convex numerical order. Test $R$ against $w_T b_{T^c}$, using $r-1$ factors again, to get
\[
             \mu\|w_T\|^2=|I(R w_T b_{T^c})|\le 2L_0F .
\]
Hence
\[
 \begin{split}
 |R|_*^2&\le L_0F\left(\tfrac12\binom m{r+1}+3\binom mr+\binom m{r-1}\right),\\
 (-1)^r I(X^2)&\ge-\tfrac12
                     \left(\sqrt{r(r+1)}\,S+|R|_*\right)^2 .
 \end{split}
\]
There is no dependence on the number of slopes, the dimension of $W$ or a reciprocal lower bound for $\mu$ or $Q$. This gives the same $M^{-1/2}$ threshold and $O_{r,C_{\rm num}}(N^2\gamma)$ loss. For $R=0$ it keeps the box constant $r(r+1)/2$ on the squared cost.

**An example with all scalar residual coefficients zero.** For one place per list use $a=x_+, b=y_+, P=\max(0,x,y)$, $h=a+b+P$, $w=a-b$. Then $Q=7$, $B(w,w)=-2$, $hw=0$ in the actual completion and $h\pm w=P+2a$ or $P+2b$. The triangle summand is asymmetric, so this marked plane body is not a zonotope up to translation. Fix sufficiently small $\eta>0$ for the majorant. Take
\[
 H=\eta M(h+\epsilon b_1+\sum_{i>1}b_i),\quad
 X=M(\eta M)^r w(\epsilon b_1+b_2)
     \prod_{i=2}^{r-1}(b_{2i-1}-b_{2i}).
\]
Here $b_i$ are the unscaled transverse segment classes. Each factor scaled by $\eta M$ is dominated by $H$. For empty right side the loss is $2^r C\eta^{2r}M^{2r+2}\epsilon$. The residual is
\[
              2\epsilon M(\eta M)^{r+1}w b_1 b_2
                   \prod_{i=2}^{r-1}(b_{2i-1}-b_{2i}),
\]
nonzero by complementary testing, with only a $W$ component. Its norm to the $e$th power is a fixed positive multiple of $\epsilon M^{r+2}$. Taking $\epsilon=c_0M^{-r-2-e\theta}$ for small fixed $c_0>0$ defeats any tolerance exponent $0\le\theta<1/2$ at $N=2,\gamma=1/M$. This example includes $r=2$ with the empty product.

At a fixed frame $\mu\|w\|_W^2=|I(w^2Z)|\le C_{\rm num}\|w\|_{\rm gauge}^{2e}\|Z\|_{\rm gauge}^e$. Gauge convergence therefore implies Hilbert convergence on this negative space. We have used neither a reverse embedding nor the assertion that arbitrary Hilbert limits are realized. The conclusion for the zero classes of [§6.2](https://hexagonmath.org/pdf/2612.11294v1#page=21) would need an approximation in the indicated subspace, a separate hypothesis.
