# LXIII · Two surviving positions need no labels

[Prediction](campaign63_pivotforecast.md) · [First-jet setting and notation](campaign63_pivotpre.md) · [Exterior coordinates](sixtythree/pivotspan.py) · [Span dimensions](../artifacts/campaign63/pivotspan.json) · [Zero and negative controls](../test_composition63_pivot.py)

After the marked first jet at $u$ prepare operator probes before the distinct second null line $h$ is named. We can forget even the positions of the surviving probes. For $p\in C$, let
\[
        S_c(h,p)=L_h^{(c)}\langle v,p\rangle .
\]
This measured subspace can have dimension two, one or zero. It determines the product for **every** $h$ exactly when
\[
        p\ne0 \quad\text{and}\quad
        \big(\langle p,p\rangle\ne0\ \text{or}\ Up=0\big).
\]
Thus one can prepare any number of distinct input lines in this one plane. Any two survivors suffice, even if neither line is named at delivery. They can come with unrelated nonzero gains.

## Determination from the span

Write $h=\rho u+\tau v+\alpha w+\xi$ as before. The projection to $H$ of the answer at $v$ is
\[
           a=\rho(-2-2iw)+\alpha i v.
\]
At $p$ it is $b_c=F_s(\xi p)$, $c=is$. Compare two different products, using the first as reference. No nonzero $a$ spans a fixed line of their relative shear, since the fixed space in $H$ is $\langle1,u\rangle$. Also when $\xi\ne0$ the projective $v$ answer alone, with zero allowed, distinguishes the products. Its $C$ component is $-L_v^{(c)}\xi$. The argument in [the first calculation](campaign63_pivotpre.md#what-survives-unknown-speed-and-gain) works here for **any** $\tau$.

If $b_c\ne0$, then $\xi\ne0$. At $a=0$ the intersection of $S_c$ with $C$ gives the $v$ reading, including its possible vanishing. If $a,b_c$ are independent the inverse image of the line of $a$ inside $S_c$ gives that same reading. The last possibility is a common projected line with $a\ne0$. Equality of measured spaces would then force $b_c$ and $b_{c'}$ both proportional to $a$. This would make $a$ a fixed line of the relative unipotent shear, impossible.

If $\xi=0$, then $\tau\ne0$ by nullity and independence. The projection of $S_c$ to $C$ is exactly the line or zero supplied by the $p$ reading there. For non-null $p$ this determines $c$ by the two-coordinate ratio already proved. For $p\in P$ nonzero it is the line of $-4\tau A_c p+i\alpha p$, also enough.

Suppose now $\xi\ne0$ but $b_c=0$. A non-null $p$ is invertible, so we are in the case $p\in P$. Likewise $\xi$ is null. At $a\ne0$ and $\tau\ne0$, $S_c\cap C$ gives the same $p$ reading just used. At $a\ne0$ and $\tau=0$, nullity forces $\alpha=0$, the $p$ answer vanishes, and $S_c$ gives the $v$ answer. Finally if $a=0$ then $\rho=\alpha=0$ and the whole measured space is contained in $A_cP$. A nonzero part identifies that plane. Even a **zero** space implies $L_v^{(c)}\xi=0$, placing the known nonzero $\xi$ in $A_cP$. Thus the zero carries the missing parameter too.

## A precise failure for an alternative null input

Taking $p=0$ fails already at $h=v$. Otherwise suppose $p$ is null and $z=Up\ne0$. Then $z\in P$ and $zp=(up)p=0$ by alternativity. For $h=u+z$ we have
\[
             L_h^{(c)}p=z,\qquad
             L_h^{(c)}v=Uv+4Az+4cz .
\]
Their span is constant throughout the whole fibre. This failure concerns the span observer. Keeping the separate named vectors is stronger. In the opposite direction take a good $z\in P$ and $h=Az$. Then $L_h^{(0)}v=L_h^{(0)}z=0$, since $Az=-vz/4$. An early check that assumed nonzero output on the null installation failed on exactly this kind of position.

The [computation](../artifacts/campaign63/pivotspan.json) compares all ten product pairs at 47 second labels on each installation. It keeps exterior coordinates for the two-planes, projective points for the lines and a separate zero flag. In the reference product the null installation gives 33 two-planes, 13 lines and one zero. The non-null installation gives 44 two-planes and three lines. The test substitutes pairs of input slopes $(-3,4)$ and $(1,i)$ without changing the observation. The [unit check](../test_composition63_pivot.py) evaluates both the zero example and the bad null input on actual transported products.

## Exact price under arbitrary punctures

Pay once per prepared and evaluated input, with $e$ lost answers and up to $t$ arbitrary substitutions. Retain the **multiset** of vector answers, forgetting order and input labels. With the new line eventually named, the sharp number of inputs for a fixed installation is
\[
                              e+2t+2.
\]
Indeed use the good plane and distinct input lines. Each product can be tested for agreement with at least $n-e-t$ reports, using an injective assignment to its $n$ probes and allowing independent nonzero gains. The true answer passes. Two passing products must share at least $n-e-2t\ge2$ report occurrences, with distinct source lines in each assignment. Those two vectors determine the same $S_c$, forcing equal products. This includes coinciding returned directions, repeated values and zero answers. One can try two-element submultisets first, recover a candidate from the span and then check the remaining assignments.

Conversely, even with labelled inputs and calibrated gains, any one preinstalled query has two competing products and a second label giving equal answers, by the [one-query lower bound](campaign63_pivotpre.md#what-survives-unknown-speed-and-gain). At length at most $e+2t+1$ erase up to $e$ disagreements and split the remaining disagreements into two sets of size at most $t$. A common corrupted word results. The zero-length case is immediate. Thus six prepared probes can tolerate any two missing answers together with one substitution, with every position vulnerable. This is a linear operator experiment. A new combination of Walsh addresses would require a separately priced physical purchase on [the sign board](campaign63_pivotpaired.md).
