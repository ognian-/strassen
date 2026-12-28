# LVI · Two trees for every translate

[Plan](campaign56_plan.md) · [Concealed lists](campaign55_blindsuffix.md) · [Square channel](campaign54_shellbasis.md) · [Four-write model](campaign55_shellcuts.md)

## Predictions and tests chosen before execution

The [LV component obstruction](campaign55_blindsuffix.md#why-the-dimensions-and-reading-prices-are-sharp) predicts that two writes and one erased coordinate on $k+c$ rows require a worst cost at least $\lceil k/c\rceil$ on an integer channel containing a $k$-element list. Test the following two constructions on **all translates** of a square shell for $c=2$. In the return direction predict the same sharpness on the three concealed suffix problems for $c=3$. For that test try simultaneous list balancing and a separate edge placement in each of the three classes. Verify the signed cuts, including both sides of each erasure. No assertion about a particular search heuristic or seed is at stake. As a stricter control try four writes and the single-list optimum on the two banks of the ordered board. The balanced path construction requires fixed endpoints and a path on every saturated bank, a constraint that could obstruct this transfer.

## Exact two-write construction

For a public jump $r\ge1$ put $m=2r$. On the square shell of *any* centre there are $k=4m$ destinations. Keep two sets of $m+1$ coordinates $U_{i,b}$ and two sets of $m$ coordinates $V_{j,b}$, where $b$ is zero or one. At $(x,y)$ let
$$
i=x\bmod(m+1),\qquad j=y\bmod m,\qquad
a=\lfloor x/m\rfloor\bmod 2,\qquad b=\lfloor y/m\rfloor\bmod 2,\qquad c=a\oplus b.
$$
Write **one difference**. Two choices work.
$$
\begin{array}{ll}
\text{fixed banks}& U_{i,c}-V_{j,c},\\
\text{changing components}& U_{i,b}-V_{j,c}.
\end{array}
$$
This takes $k+2$ coordinates. Every translated full boundary gives two trees of $2m$ edges each.

Indeed, list the full top and bottom sides, corners included. The two sides have common $j=j_0$. For each of the $m+1$ consecutive values of $x$ the two values of $b$ are opposite. In the fixed version every $U_{i,c}$ joins $V_{j_0,c}$. In the changing version $U_{i,b}$ joins $V_{j_0,a\oplus b}$, where $a$ is determined by the **representative of $i$ in this interval**. Both versions make two stars on disjoint vertices. For each of the other $m-1$ values of $j$, the left and right side points have opposite $a$. They attach both $V_{j,c}$ as fresh leaves to the appropriate stars. In the changing version the two side values of $x$ are still the representatives of their residues in the horizontal interval. Thus each star gains $m-1$ leaves. Translating the interval one step can change the bank of an existing $U$ vertex. For instance replacing $x=0$ by $x=m+1$ reverses $a$.

Deletion of any subset of destinations keeps a forest. For one coefficient remove its edge, and sum the received entries on the side of its tree avoiding the erasure, with sign chosen by the incidence of the desired edge. This is a true integral inverse with at most $2m=4r$ reads. The lower bound on a full list is immediate by reducing modulo two. Each column has two odd entries since one could disappear. Independence forces a forest with exactly two components, including isolated vertices. A largest tree has at least $2m$ edges. Lose one of its leaf rows. For the incident coefficient a binary inverse must take value one on all remaining vertices of that tree. These give matching bounds for every board containing one full list, including any ordered board of radius at least the jump. At jump four even two writes therefore beat the previous dimension-33 price of 17 when a 34th row becomes available.
