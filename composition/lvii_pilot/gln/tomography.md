# How many mixed intersections recover a Newton polytope?

[Chapter 6](monomials.md) · [Volume on a frame](flat.md) · [Coefficients](fisher.md) · [Integer prices](cubic.md)

Fix a normalized $d$-frame, $d\ge2$. The unknown is a compact convex polytope $P$, up to translation. A **reading** is the single real number $I(PQ_2\cdots Q_d)$ for known polytope factors. For a Laurent polynomial this model keeps the support hull and ignores coefficients. All statements below are new deductions for the review. The flat volume theorem, including its fixed-chain hypothesis for real data, is used throughout.

## What boxes miss

Use $d-1$ segment factors. Repeated extrusion as in [§4](flat.md#4-every-open-cone-is-visited) gives the width in the perpendicular direction times the perpendicular box volume. Arbitrary box factors expand into sums of such readings. Equivalently these probes recover $P-P$. They cannot distinguish $P$ and $-P$ in general.

Choose independent covectors $u,v$ and complete them to rows of an invertible matrix $A$. In the new coordinates take the triangle $\operatorname{conv}(0,-e_1,-e_2)$ and the segments along $e_3,\ldots,e_d$. Transport the probes back by $A^{-1}$ and multiply the number by $|\det A|$. The reading becomes
\[
 h_P(u)+h_P(v)+h_P(-u-v).
\]
Indeed extrusion leaves the linear area coefficient of the triangle plus $t$ times the projected polygon. The three edges sweep strips of the displayed areas to first order. Translating the polygon to contain zero changes no total. Vertex effects are $O(t^2)$.

Subtract the width at $u+v$. This gives the defect
\[
             F_P(u,v)=h_P(u)+h_P(v)-h_P(u+v).
\]
Continuity supplies parallel pairs. Identical defects mean that the difference of the support functions is continuous additive, hence linear. This gives recovery up to translation. For $\operatorname{conv}(0,e_1,e_2)$ and its negative the defects at the two positive coordinate covectors are 1 and 0. Adding the same full-dimensional box to both preserves this separation. Here a single triangular probe beyond the widths suffices to tell the two apart.

## A sharp finite count

Suppose the distinct possible outer normal rays $u_1,\ldots,u_N$ are known and positively span $\mathbb R^d$. Allow all full-dimensional polytopes whose facets have normals in this list, including chambers with different face incidences. Then **exactly $N-d$ fixed readings are needed and sufficient**. The lower bound even allows adaptive choices if each next probe uses only the prior answers.

For the upper bound write $U=(u_1,\ldots,u_N)$ with the vectors as columns. A support list $h=(h_P(u_i))$ determines the polytope by its half-spaces. Translation adds $U^\top b$. Thus we need a basis of $\ker U$. This kernel has a strictly positive vector, by summing nonnegative relations expressing each $-u_i$ as a nonnegative combination of the rays. The nonnegative kernel spans it, since a large multiple of that strictly positive vector absorbs any negative entries. Every nonnegative relation decomposes into positive relations of minimal support by successive subtraction. Each minimal support of size $k+1$ has rank $k$ and a unique positive dependence up to scale. Otherwise perturb within the kernel to a first vanishing coordinate.

Each such dependence $\lambda$ costs **one** reading. Project along the common annihilator of its normals, identified as a $k$-dimensional quotient. In that quotient the inequalities $u_i\cdot x\le1$ on the support cut out a simplex $Q$. For example, the slacks $1-u_i\cdot x$ identify it with a positive orthant section of fixed $\lambda$-weighted sum. Use $k-1$ copies of a lift of $Q$ and $d-k$ segments spanning the directions of projection. After extrusion, the reading is a known positive multiple of
\[
 \left.\frac{d}{dt}\operatorname{vol}_k(Q+t\,\operatorname{pr} P)\right|_{t=0^+}
       =\sum_i \frac{\operatorname{area}_{k-1}(Q_i)}{\|u_i\|} h_P(u_i).
\]
The extrusion factor includes $(k-1)!$ and the volume of the complementary parallelotope. The derivative follows from the facet strips, whose overlaps near the codimension-two faces cost $O(t^2)$. The case $k=1$ is just a width. Translation invariance places the positive weight vector in $\ker U$, so it is proportional to $\lambda$ on that support. One can calibrate the scalar on the simplex. Take $N-d$ independent minimal relations.

For the lower bound normalize all normals to unit length and first set the support bounds to one. Each tangent point of the sphere witnesses a nonredundant facet. A generic small perturbation keeps all facets and gives a simple polytope, since a further incidence of supporting hyperplanes imposes a linear equation. In a neighborhood the normal fan stays fixed. On each cone the support is read from the same vertex, linear in the support list. Hence each reading is linear in that list there, by Minkowski additivity. Follow any alleged shorter strategy on one point in this neighborhood. Its actual list of linear forms has a common kernel containing a nontranslation direction. A small motion along this direction preserves every answer and thus every subsequent choice. This proves sharpness and rules out any fixed finite count without a bound on the number of possible normals.

The same count applies to rational polytopes with rational normals and rational probes. Use an open rational chamber and a rational perturbation. If one allows infinite-precision irrational probes while restricting the inputs to a countable class, the linear dimension lower bound needs a separate argument.

## An unbounded integral price, already in a plane

Now demand an integer linear postprocessing of the calibrated primitive positive dependences. For $m\ge3$ use
\[
 (1,0),\quad (1,m),\quad (-1,-1),\quad (-1,1-m).
\]
The nonnegative relations form a two-dimensional cone. Its primitive extremal vectors are
\[
 c_1=(m-1,1,m,0),\qquad c_2=(1,m-1,0,m).
\]
Writing a relation in terms of its last two entries $x_3,x_4$ gives $m x_2=x_3+(m-1)x_4$ and $x_1+x_2=x_3+x_4$. The relation lattice thus projects to $x_3\equiv x_4\pmod m$. The two primitive rays project to $m\mathbb Z^2$. The quotient is cyclic of order $m$. In particular the balanced quadrilateral observation $b=(1,1,1,1)$ needs **exact multiplier $m$**, since $mb=c_1+c_2$ and no smaller positive multiple lies in their integer span.

Every displayed nonnegative relation is realized without a calibration denominator by an actual lattice polygon. Rotate each primitive outward normal by a quarter turn, multiply by its weight, and join in cyclic order. The edges close by the relation and sweep exactly those coefficients. Thus two triangles suffice over the reals, and changing one of them to the quadrilateral gives an integral basis $(c_1,b)$ at the same reading count. To transfer the example to any higher dimension, use the same planar probes and $d-2$ unit segments. Test on products with a fixed complementary box. For lower bounds restricted to integer support numbers, take a large integral interior point of a rational chamber and perturb each coordinate by one. This forces the same linear identities on coefficients.

This is a loss in the **choice of measurements**. If arbitrary nonlinear postprocessing on actual answers is allowed, division by $m$ recovers $b$ exactly. No ambiguity of the polytope is claimed.

## Robustness and an entropy obstruction

Let $f=h_P-h_Q$. For two tests define
\[
 t=\sup_{u,v}\frac{|f(u)+f(v)-f(u+v)|}{\|u\|_1+\|v\|_1},
 \qquad
 b=\inf_{\ell\ \mathrm{linear}}\sup_{\|u\|_1=1}|f(u)-\ell(u)|.
\]
Exclude denominator zero. The second number is the Hausdorff distance for the maximum norm, modulo translation, by support containment. We have
\[
                 t/2\le b\le(1+\lceil\log_2 d\rceil)t .
\]
The lower bound is the triangle inequality. For the upper take $\ell(e_i)=(f(e_i)-f(-e_i))/2$. Testing opposite axes gives error at most $t$ on the signed axes. Sum the signed coordinate components in a balanced binary tree. Every level costs at most $t\|u\|_1$ because children have disjoint support.

**The logarithmic dependence is necessary, even for reflected lattice polytopes.** Here is an explicit limiting construction. Use base-two logarithms, set $0\log 0=0$ and take the odd positively homogeneous function
\[
            f_0(x)=\sum_i x_i\log_2(\|x\|_1/|x_i|).
\]
Its distance to linear functions is at least $(\log_2 d)/2$ by testing the axes and their average. Its defect norm is at most 3. Indeed normalize $\|x\|_1+\|y\|_1=1$. The pointwise defect of $s\mapsto s\log_2 |s|$ is bounded by $|s|+|t|$ by binary entropy. For opposite signs, apply the same bound after expressing the larger magnitude as the sum of the two others. Thus these defects sum in absolute value to at most one. For the normalization terms the two input contributions together cost at most one by binary entropy, and the output costs at most $\max_{0\le z\le1}(-z\log_2 z)<1$.

Approximate $f_0$ uniformly on the cross-polytope boundary by rational piecewise-linear interpolation on arbitrarily fine antipodally symmetric subdivisions. Extend homogeneously and keep opposite values negative. Each such function $g$ is a difference of rational polytope supports. To see this, refine the fan by all its facet hyperplanes and add a large rational multiple of the sum of absolute defining forms. This makes the slope jump across each wall nonnegative, hence the sum convex by restricting to transverse lines. A convex homogeneous piecewise-linear function is the maximum of its linear pieces. If $g=h_A-h_B$, oddness gives
\[
           2g=h_{A+(-B)}-h_{-(A+(-B))}.
\]
Clear denominators by one dilation. An approximation within $\eta$ changes $b$ by at most $\eta$ and $t$ by at most $2\eta$. The ratio therefore approaches at least $(\log_2 d)/6$ along reflected lattice examples. This is a norm estimate for all directions. It does not bound the condition number of an arbitrary finite selection of probes.
