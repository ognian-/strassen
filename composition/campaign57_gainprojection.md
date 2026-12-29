# The first power that sees the delay of a four-input carry

[Forecast](fiftyseven/phasegraphs.md) · [Earlier wave law](campaign56_gainlaw.md) · [Literal readings and polynomial costs](fiftyseven/gainprojection.py) · [Examples](../artifacts/campaign57/gainprojection.json) · [Full graph](campaign57_gainbox.md)

Put $F_\beta(x)=\sum_{j\ge0}\beta^j x_j$ on the ordinary binary digits of $x$. Keep $v_2(2-\beta)=2$ while $u=v_2(2+\beta)\ge3$ varies. These are the normalized integer chart and the two orders from the LVI marked wave. The family with $m=1+2^{u-2}$, $b=2m$, $a=-(3m+2)$ and $\cos\theta=a/(2b)$ realizes every finite case, with $\beta$ the contracting root of $b(1+\beta^2)=a\beta$. The code returns to both physical mark origins. The limiting **digit chart** $\beta=-2$ is a comparison map. It is not asserted to be an admissible complex phase.

The two-input carry appears at order two, the first product at three, and four incoming ones at $u+2$. Each graph has exactly the same labelled isometric intersections. For an explicit polynomial direction at finite precision take
\[
             Z=X-Y,\qquad H=Z(Z-4).
\]
On start 2 the value of $H$ is $\beta^2-4$, so the single observation reads the four-input order using just one point. When $u=3$ this is nonzero modulo 64. When $u\ge4$ the whole column is zero there. Indeed $Z/4$ equals $x_1$ modulo four in this latter case. This is a fixed common coordinate, independent of the phase. The [full three by three Smith profiles](campaign57_gainbox.md) agree despite that loss of a specified direction.

## A projected Smith threshold for every delay

Take the projected variable $B=Z/(2-\beta)$. This requires two low bits of divisibility and a known unit scaling. Write
\[
       r=\lfloor u/2\rfloor+1,\qquad N=2^r .
\]
On all integer starts the valuations for columns $1,B,\ldots,B^j$ first differ from the limiting profile at **$j=N$**. In the limit the successive orders are $2v_2(j!)$. At finite $u$ the first changed one is
\[
                             2(N-1)-1 .
\]
This moves the five-column threshold from six to five when $u$ decreases from four to three, as predicted. Using the literal coordinate $Z$ without division adds $2j$ to the corresponding orders, preserving the first changed power.

To prove this, the weight of $x_i$ in $B$ for $i>0$ is
\[
       c_i=(2^i-\beta^i)/(2-\beta).
\]
An odd $i$ has $v_2(c_i)=i-1$ and $c_i\equiv2^{i-1}\pmod{2^u}$. For the congruence, use the integral polynomial $\sum_{l=0}^{i-1}2^{i-1-l}\beta^l$ at $\beta=-2$. The lower bound on the order of its change for $i\ge3$ is $u+i-2$. In particular the valuation assertion also follows immediately from the odd number of odd summands after division by $2^{i-1}$. Even $i$ has $v_2(c_i)\ge u+i-2$ with equality at two by pairing neighboring summands.

At the limit the image is $\sum 4^j x_{2j+1}$. At precision $2r-1$ both images have exactly the same $N$ classes. For $u$ odd the extra coefficient $c_2$ enters one bit later, giving $2N$ classes at precision $2r$. For $u$ even it enters at the last previously used bit, alongside $c_{u+1}$. Those two weights each have odd quotient at that bit. Modulo four the subset sums of any two odd elements give three distinct values. The finite chart therefore has $3N/2$ classes at precision $2r$. Lower odd inputs just translate these three values in each lower class. All other even inputs start later. In either case at least one of the classes splits one bit earlier than in the limiting chart.

As the first $N$ nodes take the odd-index inputs in binary order, with all even-index inputs zero. Call their projected values $z_i$. Then $v_2(z_i-z_j)=2v_2(i-j)$ for distinct nodes. The successive monic Newton columns $\prod_{i<j}(B-z_i)$ are divisible everywhere by $2^{2v_2(j!)}$ for $j<N$. Indeed any start has an address congruent to some $z_l$ modulo $2^{2r-1}$. For each $1\le t\le r-1$ at least $\lfloor j/2^t\rfloor$ of the earlier nodes agree with $l$ modulo $2^t$, giving two levels for each such agreement. This minimum is achieved at $z_j$ by the difference formula. For $j=N$ the same count gives $2(N-2)$ plus one from agreement with the single nearest node. The extra splitting above attains precisely this lower bound. On the limiting chart the untruncated difference formula holds for all binary addresses, giving the ordinary doubled factorial orders.

The divided columns form a triangular evaluation submatrix with unit diagonal entries up to units. They hence give the exact Smith list by a monic basis change and a primitive evaluation matrix. For the unscaled $Z$, multiply the roots as well by $2-\beta$, preserving monicity and charging two extra powers per degree. This proof determines the first lost direction and its price without inferring the whole later profile from one witness.
