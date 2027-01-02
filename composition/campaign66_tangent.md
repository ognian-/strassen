# The dependent 45 force exactly four partners

[LXV choice and upper certificate](campaign65_mirror.md#dependent-sets-before-jets) · [Symmetric arc](sixtysix/tangent.py) · [Arc values](../artifacts/campaign66/tangent.json) · [Full slice](sixtysix/germ.py) · [Directions and sign pairs](../artifacts/campaign66/germ.json)

The eight additional first-order zeros split into two kinds. Labels 35, 36, 71 and 76 can all be smoothed. Labels **5, 12, 43 and 58 are compulsory**, even without requiring an identification of the two surfaces. The selected dependent 45 therefore give an exact moving **49**, never exactly 45 near this point. These statements concern this labelled choice. The [action obstruction](campaign66_fiftyfour.md#a-stronger-reason-to-leave-this-neighbourhood) applies to both branches below.

## From the observed jets to an exact condition

Use the contact numbering, affine coordinates, nondegenerate four-variable critical points and residue place of [LXIV](sixtyfour/motion.py). The LXV symmetric family has 23 independent equations on one sextic. Solve at each order, following all 78 critical points with their individual four-coordinate inverse matrices. For the other four possible extras the quadratic coefficients reduce to 226 at 457. The remaining four appear to stay zero. A finite jet cannot prove persistence.

Fix a transverse slice for simultaneous contragredient plane changes and the two scalings. Freeze the nine monomials with maximum exponent at least five in the first sextic and the pure first coefficient of the second. These ten derivatives are independent at the Fermat point, leaving 46 parameters. The involution changing the last coordinate's sign on both planes preserves the slice. Of the 45 chosen labels, 40 occur in exchanged pairs and one is fixed. The remaining four, 2, 9, 40, 61, have their mates outside.

Choose compatible local critical value equations at the two members of each pair by transporting one by the sign. Subtract them. The 20 differences vanish when the 20 odd coefficients are zero, for **every** even perturbation. Their derivative on the odd coefficients is invertible. Indeed the evaluated differences on the indicated 20 pairs have 20 pivots modulo 457 in the [certificate](../artifacts/campaign66/germ.json). All coordinates are algebraic with good reduction and the affine normalizations use the unchanged first coordinates. Thus the determinant is nonzero in characteristic zero. The implicit function theorem forces all odd parameters to be zero. In particular the 41 paired and fixed labels alone enforce the symmetry. Restoring the four unpaired constraints restores their four missing mates exactly.

## Two smooth branches through a transverse intersection

In the slice the 45 equations have differential rank 44, by the LXV upper certificate and the displayed pivots. Solve 44 of them, dropping label 74. Write $s,t$ for the remaining coefficient changes (indices 52 and 53, zero based). The dropped equation has no constant or linear term. Its quadratic part, in the critical-value convention used in the code, reduces to
\[
                    236s^2+154st+271t^2\pmod{457}.
\]
It has distinct simple slopes $t/s=29,419$ there, hence also two simple directions over the complex numbers. Substituting $t=su$ and dividing by $s^2$ gives one implicit solution in $u$ at each direction, exhausting the germ.

To test all unused equations, choose the two lifts at the given place and follow both solutions. At step $i$ solve for the pivot coefficients using the critical residual after eliminating the four position changes per point. In these coordinates the elimination multiplies the critical value by $-6$. For $i\ge3$ first correct the previous free coefficient by the outstanding error divided by six times the simple slope derivative. The code reevaluates all four position equations and the 45 contact equations through order seven before retaining unused values through order six. All corrections divide by units at the specified place.

| Label outside the 45 | First nonzero residue, slope 29 | First nonzero residue, slope 419 |
|---|---:|---:|
| 5, 12, 43, 58 | forced zero | forced zero |
| 35, 36, 71, 76 | 2 | 1 |
| 70 | 1 | 2 |
| Other 24 | 1 | 1 |

A first nonzero residue at order two gives an **upper bound** two on the complex vanishing order. This suffices. Every unwanted value is a nonzero analytic function on each branch. Shrinking away from the origin makes all of them nonzero at once. Compactness away from the original node balls excludes new contacts. Together with the exact sign argument this resolves the isolation question in the full slice.
