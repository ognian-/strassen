# The 162 bipartite alternatives fail to lift

[Forecast](campaign66_observations_forecast.md) · [Signs and earlier restriction](campaign64_observations_sensors.md#six-pairs-pin-the-model-within-a-true-singleton-list) · [Lifts](sixtysix/observations_boundary.py) · [Witnesses](../artifacts/campaign66/observations_boundary.json)

On six sensors keep the unknown scale $L$, one singleton error, one four-set error, the nonnegative gauge and the four-edge precision forest of $C$. Read $T_S=L\det D_S$ for $D=I+C$. Omit $K_{3,3}$ at the reliable pair stage, so the two measured triangles are disconnected. **Even here at most one explanation survives per true singleton list.** This closes the 162 formal extensions left by the log-minor test. It also improves the eight-edge cases.

Suppose two explanations have the same true singleton list. At a smaller scale the pair formula $L T_{ij}\le T_iT_j$ is strict on both measured triangles. Each triangle lies within a component, and the two components must be separate. For $ij$ in one triangle and $kl$ in the other this gives
$$
 T_{ijkl}=T_{ij}T_{kl}/L .
$$
The larger scale gives strictly less by the determinant inequality for positive block matrices. Among nine such sets at least seven must agree. Hence the scales coincide. For any connected measured graph the smaller scale is already impossible by connectivity. With fixed scale and singletons, normalize $D$ to a correlation matrix in each model.

## A local obstruction on four conditional readings

On $D$ every conditional off-diagonal is nonnegative, and strictly positive inside one component. Indeed after conditioning on observed sensors the precision of the latent variable is $C^{-1}$ plus diagonal observation precision on those sensors. The inverse of this positive definite matrix is positive within each connected block by diagonal scaling and the Neumann series. Added independent noise on the unconditioned sensors leaves off-diagonals unchanged. Positive scaling to unit variance preserves these facts.

Suppose a common triple $i,j,k$ has unchanged covariance in both models, but the pair $xi$ changes. It is impossible to have all three determinants on
$$
                    xij,\quad xik,\quad xijk
$$
unchanged. Condition on $i$ and standardize $j,k$ after conditioning. Let $\rho$ be their resulting common correlation, $P$ the conditional variance of $x$ and $a,b$ its two covariances. Nonnegativity after conditioning further gives $a\ge\rho b$, $b\ge\rho a$, strictly when the corresponding pair is connected. Order the two models by increasing $P$, which changes by $\delta>0$ since $xi$ changed. Equality on both triples forces $a^2,b^2$ each to increase by $\delta$. Joint conditioning subtracts
$$
           (a^2+b^2-2\rho ab)/(1-\rho^2)
$$
from $P$. For $\rho=0$ the subtraction increases by $2\delta$. Otherwise along $(a^2+t,b^2+t)$ the ratio of square roots lies strictly between $\rho$ and $1/\rho$ for $t>0$. Hence the derivative of their product is strictly below $(1+\rho^2)/(2\rho)$. Integrating shows the subtraction increases by **more** than $\delta$. The four-set determinant therefore changes. This is valid even if both initial covariances vanish. In the actual instrument an isolated common site $z$ promotes the two needed triples to reliable four-sets just by adjoining $z$.

## The other obstruction closes a strict cycle

Up to relabelling take blocks $xy,ijkl$ in one instrument and $xij,ykl$ in the other. Denote by $R_J(d)$ the conditional variance in the second. Assume agreement on $xijk,yijk,xikl,yikl$. In each pair of sets the first model sees identical determinants, as $x$ or $y$ contributes an isolated unit on that restriction. The second model therefore gives
$$
           R_{ij}(x)=R_k(y)>R_{kl}(y)=R_i(x)>R_{ij}(x).
$$
The strict inequalities follow from the positive conditional covariances. None of the four agreements alone tests this obstruction.

The checker consumes the [full LXIV signed archive](../artifacts/campaign64/observations_scale.json). A record chooses both component partitions, signs of all changes and the two possibly differing four-set positions. Unchanged pairs on the common triple certify unchanged covariance by the nonnegative gauge. For every remaining record test permutations for the two patterns above. The first removes both shapes with an isolated sensor, the second removes the four against three block shape. In the original order of omission graphs the survivors drop from
$$
             (0,162,8,0,0,0,12)\quad\text{to}\quad(0,0,2,0,0,0,0).
$$
Thus the two six-edge measuring graphs both give uniqueness at fixed truth. The two remaining cases here are **formal alternatives**, without a physical realization claimed.

The [LXV physical family](campaign65_observations_sensors.md) goes the other way. Relabel the center 0 onto one side of the omitted bipartite graph. Its three missing neighbours can all carry the hidden defect, because each candidate's only changed pair is that individual edge. With the common reported singletons, the damaged four-sets and the two true error sites of each model retained, two further questions are necessary. The within-list theorem stops applying precisely when a different true singleton is admitted. No universal three-list or two-question upper follows.

This is a finite counterpart of the support question. In the earlier test a signed discrepancy had to lift through a **single linear map** taking block log minors to all measured set values. Surviving that map only gives formal coordinates. Here conditioning tests realization of those coordinates in a positive model and eliminates every such candidate on the disconnected measurement graph. In reverse the three real instruments make the change of normalization an indispensable parameter in any analogous obstruction test. No cohomological realization theorem is being used.
