# Two prescribed places and the shape of the fixed-chain readings

[Chapter 6](monomials.md) · [Volume proof](flat.md) · [Set union](incidence.md) · [All mixed numbers](place_fan.md) · [Use in the proof](two_routes.md)

The [monomial construction](https://hexagonmath.org/pdf/2612.11294v1#page=16) admits a genuine arithmetic experiment. Mark an ordered pair of finite places. In the ambient real exponent space, fixed chains with these prescribed legs can test **every open cone of ratios** in a suitable transverse frame. Distinct places give proper chains, even if they lie over the same rational prime. If we pass to numerical intersection classes first, a whole grid of individual place labels can collapse to one number. We can retain that grid by building a joint Newton polytope before intersecting.

The following deduction uses the original setting and the negative evaluations in the covers construction. It neither assumes a point-counting equidistribution theorem nor gives a procedure for finding the chain.

## 1. Precise hypotheses and signs

Use the hypotheses on `𝓖 : Setting L n` in [Volume.Main](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/FormsAsCovers/ShtukaSquare/Volume/Main.lean#L1-L37), in particular the ambient arithmetic structure, field and nonzero dimension. Write $h=[F:\mathbb Q]$, $r=\mathrm{frank}(n)\ge1$, $d=2r$ and $I$ for the top number of this setting. A [place](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Foundations/Ideles/Basic.lean#L21-L24) here is a nonzero prime ideal of the ring of integers. For each of two finite nonempty lists $A,B$ of places, assume no repetitions within that list. Overlap between the lists is allowed.

For each place choose a [parameter](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/FormsAsCovers/ShtukaSquare/Periods/ChainHypotheses.lean#L44-L64). Put $k_v=-\log\|a_v\|_v>0$ and $p_v=\varpi_v/k_v$. For the second list let $q_w=p_w^\#$, where the symbol means **field mirror**. On a fixed chain $c$ set $G=-c.\mathrm{val}$. Then
\[
        x_v=G(p_v)=c.z/h-c.zFin(v),\qquad
        y_w=G(q_w)=c^\#.z/h-c^\#.zFin(w).                    \tag{1}
\]
The evaluation identity and the preservation of fixedness are [here](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Chain/Fixed.lean#L40-L44) and [here](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Chain/Fixed.lean#L86). Using only the ordinary mirror at this step would leave a gap in the marking of the prime ideal.

The [single-prime rule](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Chain/Field/Prime.lean#L48-L80) says that all finite weights are nonnegative, at most one is positive, and $c.z>0$ makes all of them zero. The same holds for $c^\#$. With $a=|A|$, $b=|B|$, write
\[
 \Lambda_a=\mathbb R_{\ge0}{\bf1}\ \cup\
               \bigcup_{i=1}^{a}\mathbb R_{\ge0}(-e_i).
\]
Thus $x\in\Lambda_a$ and $y\in\Lambda_b$. The positive ray is important. Discarding it would remove the balancing relation $\mathbf1+\sum_i(-e_i)=0$. Only the axes before division by $k_v$ depend on the chosen parameter scales.

## 2. Transfer a positive frame

[CubeEdges](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/FormsAsCovers/ShtukaGraph/JointVariety/CubeEdges.lean#L55-L69) and the [distinctness argument](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/FormsAsCovers/ShtukaSquare/Volume/Main.lean#L89-L99) supply a frame
\[
 (\zeta,\zeta^\#,u_1,\ldots,u_{d-2}),\qquad
 N_0=I(s_\zeta s_{\zeta^\#} Z)>0,\qquad Z=\prod_j s_{u_j}.
\]
Here $\zeta$ is the anomaly for 2, $s_a(G)=\max(Ga,0)$ and we suppress the brackets on Chow classes. [The anomaly calculation](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/FormsAsCovers/ShtukaSquare/Volume/Main.lean#L39-L53) gives $s_\zeta(G)=c.z\log2$. By (1), $s_{p_v}(G)=c.z/h$ for every $v$. The mirror gives the corresponding second equality.

In this setting [`Volume.sees`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/FormsAsCovers/ShtukaSquare/Volume/Main.lean#L14-L37) says that a toric difference vanishing on the negative fixed evaluations pairs to zero with every complementary class. See also [the congruence rule](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/FormsAsCovers/ShtukaSquare/Volume/IntersectionNumbers.lean#L18-L26). It gives the order principle used in [the flat proof](flat.md) by replacing a difference nonnegative there with its positive part and using `Numbers.nonneg`. Therefore rational squeezing gives real numerical homogeneity. We may choose $p_v$ or $q_w$ as actual exponents even though a general additive valuation is only rational-linear. Every replacement frame has the same positive top number
\[
            I(s_{p_v}s_{q_w}Z)=\frac{N_0}{(h\log2)^2}=C.       \tag{2}
\]
In fact all $s_{p_v}$ are numerically equal, likewise all $s_{q_w}$. Opposite segments give the same class since they differ by a principal function.

## 3. No missing cone

The closure of positive rescalings of the joint readings $(x,y,G(u_1),\ldots,G(u_{d-2}))$ is exactly
\[
             \Sigma=\Lambda_a\times\Lambda_b\times\mathbb R^{d-2}.        \tag{3}
\]
Containment follows from (1). For density on a replacement frame fix an arbitrary unit direction $t$ in its $d$ coordinates and perpendicular orthonormal directions $v_j$. Test the function
\[
                  D_k(u)=(t\cdot u-k\max_j |v_j\cdot u|)_+
\]
against the segments $s_{v_j}$, using the corresponding exponent combinations. [Extrusion on that frame](flat.md#4-every-open-cone-is-visited) gives $I(D_k\prod s_{v_j})=C>0$. If all negative fixed evaluations missed its open cone this would contradict `sees`. Hence their directions are dense. No summability constant is needed in this version.

In each list choose the desired label when the target lies on a negative ray, and any label for a positive diagonal ray. Approximate the chosen directions and the transverse coordinates together. Strict signs and (1) then force all the other entries of the two lists. Take limits for zero blocks. This proves (3). In particular all these exponents are linearly independent modulo the common real kernel of the fixed evaluations, since (3) spans the coordinate space.

For any distinct $v,w$, among fixed chains with $c.zFin(v),c^\#.zFin(w)>0$ the vectors
\[
 \left(\frac{c^\#.zFin(w)}{c.zFin(v)},\
                \frac{(c.\mathrm{val}(u_j))_{j=1}^{d-2}}{c.zFin(v)}\right)
\]
are dense in $(0,\infty)\times\mathbb R^{d-2}$. The change of sign on the last coordinates does not change this target. These chains are [proper](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/FormsAsCovers/ShtukaSquare/HodgeClass/Legs.lean#L33-L45) by the [two distinct labels](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/FormsAsCovers/ShtukaSquare/Periods/ChainHypotheses.lean#L156-L160). This conclusion includes two distinct prime ideals over one rational prime. For $v=w$ the same fixed-chain density follows, with the properness assertion left open here.

The result concerns the ambient real space, arbitrary positive rescaling and limits. It does not assert that a specified equality wall is attained or that the real normalized exponents belong to the rational space used for generating sections. The [period argument](two_routes.md) has further group, support and denominator requirements.

## 4. A metric of addition and cancellation

For a vector $t\in\mathbb R^a$, let $p(t)=\sum t_i p_i$. On $\Lambda_a$ its segment support equals the sum of $(\sum_i t_i)_+$ times the positive-ray tent and $(-t_i)_+$ times the individual negative-ray tents. All these tents have the same numerical segment class by §2. Thus for **any** complementary second label
\[
 \frac{I(s_{p(t)}s_{q_w} Z)}{C}
     =\Big(\sum_i t_i\Big)_++\sum_i(-t_i)_+
     =\frac{\|t\|_1+|\sum_i t_i|}{2}.                       \tag{4}
\]
This is a norm. Differences of probability lists give total variation exactly. On nonnegative lists it gives total mass and loses the locations. The choice to compare before summing is observable. For finite sets of places $S,T$ the distance is $\max(|S\setminus T|,|T\setminus S|)$. Subtracting this distance from $\max(|S|,|T|)$ gives $|S\cap T|$.

For an arbitrary polytope $P$ on the first list the analogous number is
\[
      h_P(\mathbf1)+\sum_i h_P(-e_i)
                  =\max_{x\in P}\sum_i x_i-\sum_i\min_{x\in P}x_i .
\]
Indeed the values on the rays specify the piecewise-linear function there. Negative coefficients are allowed numerically, with real multiples obtained by scaling the exponent of each tent. Equivalently this number is the least size of a translated standard simplex containing $P$, since moving all coordinate minima to zero is optimal. The hull of $0$ and the negatives of the incidence vectors of any family of sets reads the **cardinality of their union**. The hull of the incidence vectors without zero reads the largest size minus the common intersection size. These are geometric identities for the labelled arithmetic readings.

The [two-list formula](incidence.md) keeps the entire table of higher-order information instead of just its two marginals.
