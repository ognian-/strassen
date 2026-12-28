# Campaign LVI · One global jump joins the two Pascal coincidences

[Prediction](fiftysix/front_predictions.md) · [LV local ties](campaign55_trianglejoint.md) · [LIV geometric proof](campaign54_metric.md) · [Interval checker](fiftysix/jumplens.py) · [Certificate](../artifacts/campaign56/jumplens.json)

The two triangles previously isolated in tiny boxes continue along one strictly increasing jump graph $(n(m),w(m))$ from
\[
 (10.200184883221,\ 21.788740803129,\ 3.698885519397)
 \quad\text{to}\quad
 (17.649818947352,\ 26.602852844697,\ 4.677544229523).
\]
Throughout the open interval **exactly two** triangles maximize the enclosure width on that graph. The A triangle uses the endpoint E, the B triangle uses J. At fixed $m$, A wins just below the jump and B just above. At the two ends retain the [separate contact transitions](campaign55_trianglejoint.md). In particular $m=16$ still jumps at $n=25.62584830$ while the other two switches occur off the jump.

## A stable equality test and a stable exclusion

Use the LIV notation $F_U(x,y)=(x-\alpha_U)(y-\alpha_U)+\rho_U$ and $f_U$ for the other root. The two candidates share the witness $S=W(m+w,n)$. Set $g=F_S(t_A,c_A)$ and
\[
 \Delta=\frac{\rho_R(c_A-\alpha_S)}{(\alpha_R-x_A)(\alpha_R-x_B)}
       +\frac{\rho_P(t_B-\alpha_S)}{(\alpha_P-x_A)(\alpha_P-x_B)}.
\]
Then $g_B=g+(x_B-x_A)\Delta$. Solve $g=\Delta=0$, keeping $x_A>x_B$. For the reverse test a direct evaluation of the old midpoint slack can lose its sign badly on continuation slabs. Here there is an exact factorization. Set $r=\alpha_R,\ s=\alpha_S$. At the tie the two roots of the cleared middle test are known, so
\[
  (t-r)(s-t) F_P(f_R(t),f_S(t))
       = F_P(r,s)(t-t_B)(t_A-t).
\]
The right side is strictly positive in the middle interval. The certified midpoint lower bound uses
\[
 t_A-t_B=\frac{\rho_R(x_A-x_B)}{(r-x_A)(r-x_B)}.
\]
This change removes the small difference of two uncertain quantities. Every midpoint is separated by at least $17915\cdot10^{-14}$ in the **cleared** inequality, including the two ends.

The [LIV lens](campaign54_metric.md#global-exclusion-without-bins) restricts every enlarged triangle to $r<t<s$. The two outer intervals use J,P and R,Z respectively, strictly concave tests with positive outer endpoint and zero at the respective candidate. The [ten-arc](campaign54_metric.md#why-these-triangles-enclose-the-entire-family) enclosure checks remain strict except at the prescribed tangencies. Every remaining middle choice fails. Equality forces both outer vertices, and the supporting contacts lie inside the respective sides, precluding strict shrinkage. Increasing the width immediately loses the P witness at either triangle, and nesting excludes larger widths. All these conditions are checked throughout the strip by the same strict guards as in LV, with E's endpoint and J's opposite contact treated separately.

At either width root the width derivative is negative. The determinant $\det \partial(g,\Delta)/\partial(n,w)$ is negative, hence the derivative of $\Delta$ in $n$ on the A width curve is negative. Since $x_B-x_A<0$, B has the larger width derivative in $n$ at the tie. For fixed interior $m$ the strict guards persist on an open neighborhood. At the larger of the two slightly separated widths the losing candidate has negative slack. Thus the same three interval tests still exclude every other triangle by concavity, replacing the zero at the loser by a positive endpoint value. This gives the local winner on either side of the global tie. The result does not classify disconnected sheets elsewhere on the two-origin plane.

## Continuation and endpoint identity

The proof follows 1,537 adjoining slabs in $m$, keeping an additional short extension at each end. Use a proposed rational center $p$ for $(n,w)$ and a numerical inverse $U$ enclosed by rational intervals. For $G=(g,\Delta)$ and slab half-width $d$ verify
\[
 \frac{|UG(m,p)|+d\sup |UG_m|}{d}
     +\sup|I-U G_{n,w}|\,\mathbf1 <\mathbf1
\]
componentwise on the full product with the radius-$d$ box. This contracts in $(n,w)$ for every parameter in the slab. The largest certified row bound is below .924. Each slab also verifies the same test at the center and both ends, with the smaller radius $10^{-7}$ and no parameter variation. The smaller boxes lie inside and the adjacent endpoints use identical centers. The LV event isolations lie strictly inside two of the large boxes. Since their distinct candidates imply $\Delta=0$, uniqueness identifies those roots with the continuation. The archive's extra integer sections use the same smaller radius and a separate enclosing slab.

The slopes $dn/dm,dw/dm$ are positive throughout by implicit differentiation. For A the slack $v_*-n$ is negative beyond its event. For J the H slack stays positive up to its event. To verify either statement, every slab either certifies the strict sign directly or proves the slack has strictly negative derivative along the graph. The identified zeros therefore cannot recur, and the endpoint witness for B is strict throughout. The slabs beyond the two zeros are used only to join the isolations. The [certificate](../artifacts/campaign56/jumplens.json) gives scaled bounds with 10 decimal places for contraction and contact rates, 14 for strict guards and 7 for slopes. It reproduces both old contact proofs and all three $m=16$ brackets. The [independent checks](../test_composition56_jumplens.py) evaluate the middle identity on quarter-grid sections.
