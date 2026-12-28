# Reading binary overlaps through the closed wave

[Arithmetic comparison](campaign56_cohomology.md) · [Try the shared starts](campaign56_contacts.html) · [LV calibration](campaign55_returndigits.md) · [Checker](lvi_pilot/calibration.py) · [Independent tests](../test_lvi_calibration.py)

**The normalized LV return preserves every dyadic distance. Composing its readings reveals the earliest overlap between a digit string and each of its translates.** On the six LV prime records every lag individually loses the distinction, even at unlimited precision. Keeping two lags on the same record recovers all four independent directions at eleven bits.

## One chart for every length

Write $x=\sum_{j\ge0}2^j x_j$ with binary digits. At precision $n$, put digit $x_j$ in chronological switch $n-1-j$. Use the consecutive marks, compass and all-minus reference of LV. Multiply the fractional base-two log by $2^n$ to get a grid integer. Normalize it by dividing modulo $2^n$ by the odd reading for $x=1$.

With $u_t=2^{t+1}\cos(t\arccos(1/4))$, set $a_t=2u_{t-1}-u_t$ for $t\ge1$. Thus $a_1=3$, $a_2=9$ and $a_t=a_{t-1}-4a_{t-2}$ for $t\ge3$. The [cyclic determinant](campaign56_cohomology.md#one-polynomial-in-three-places) gives another realization of these coefficients. The LV formula gives the equality on the left, and the new equality on the right makes all precisions compatible.
\[
 F_n(x)=\sum_{j<n}2^j\frac{a_{n-j}}{a_n}x_j
       \equiv F(x)=\sum_{j\ge0}\beta^j x_j\pmod{2^n}.
\]
Here $\beta=2r$, where $r=1+4r^2$ is the unique fixed point in $\mathbb Z_2$ by contraction. Thus $2\beta^2-\beta+2=0$, the same equation as for the complex phase $\exp(i\arccos(1/4))$. We use the contracting root at two.

Indeed $a_{t-1}/a_t$ starts at $1/3$ for $t=2$ and iterates $h(y)=1/(1-4y)$. The fixed point $r$ is 5 modulo 8, and $v_2(r-1/3)=1$. Applying $h$ raises the valuation of a difference by two. Multiplying $j$ consecutive ratios gives $a_{n-j}/a_n\equiv r^j\bmod 2^{2(n-j)-1}$ for $1\le j<n$. The extra $2^j$ suffices. The series converges and the first differing bit determines the valuation of the difference. Consequently $F$ is isometric and its reductions are bijective. It is nowhere differentiable over $\mathbb Q_2$. Toggle digit $j$ alone. The difference quotient is $r^j$, alternating between 1 and 5 modulo 8.

## Two coordinates and a composition

On $R=\mathbb Z/2^n$ measure the length $\log_2|S|$ of a subgroup $S\subset R^2$. The labelled rays $G_a=\{(u,v):v=au\}$ have length $n$. An intersection of any nonempty family has length $\min_{a,b}\min(n,v_2(a-b))$ by solving $(a-b)u=0$, with $v_2(0)=\infty$. Substituting $F(a)$ for every slope preserves **all** those lengths.

Allow one further cut $bv=cu$ on $G_a$. The length becomes $\min(n,v_2(ab-c))$. Even with abstract slope names the unique $c$ giving length $n$ reads the product if the corresponding linear maps and this cut are supplied. Likewise $v+bu=cu$ tests addition. These operations require a common coordinate system. They are extra structure in this ordinary model. The number of coordinates alone says nothing about what can be reconstructed.

Test the original answers $c=a+b,ab$ after the simultaneous substitution. For the sum let $C_j$ be the outgoing binary carry at bit $j$, with $C_{-1}=0$. Then
\[
 F(a+b)-F(a)-F(b)=(\beta-2)\sum_{j\ge0} C_j\beta^j.
\]
This follows by summing $C_{j-1}-2C_j$ against $\beta^j$. The first carry occurs at the first shared one. Since $v_2(\beta-2)=3$, the first possible failure is $1+1$ at precision four. For the product replace the sum of input digits by the ordinary convolution, using integer carries that can exceed one. The same formula gives $F(ab)-F(a)F(b)$. The carry at zero is always zero. The carry at one is 1 exactly when both residues are 3 modulo 4. Thus the product passes through four bits and fails on exactly **64 of 1,024 ordered pairs** at five. For $3\cdot3$, $F(9)=9$ and $F(3)^2=25$ modulo 32. The substituted length stays at four as precision increases.

## Recovering a support

For $s>0$ take $b=1+2^s$. Then $F(b)=1+\beta^s$ and $F(2^s x)=\beta^s F(x)$. The product test reduces to adding $x$ and its shift. Its length is
\[
 L_{s,n}(x)=\min\bigl(n,3+\min\{j\ge s:x_j=x_{j-s}=1\}\bigr)
\]
with empty minimum infinite. Given a $k$-bit word, query all $1\le s<k$ at $n=k+3$. For each answer below $n$, mark $j=L_{s,n}-3$ and $j-s$. These are genuine positions. If there are at least two marks, every position $j$ above the least mark $m$ is found at $s=j-m$, since no earlier pair can have that lag. This recovers the support, with zero and singletons forming one exception class. For $k\ge2$ the cap is sharp because $\{0,k-1\}$ cannot be distinguished from an empty support one bit earlier.

For example, $\{0,1,4,10,12,17\}$ and $\{0,1,8,11,13,17\}$ have the same positive differences with multiplicity. Lag four gives lengths 7 and 20 at precision 21. This observation uses a marked start. It comes from supplying the gain readings of the word, the multiplier and the product, and comparing them by the indicated cut. The result gives no cost advantage over reading the word itself.

## Sharing the start on actual prime records

Use the [LV ten-site populations and basis](campaign55_ulamodd.md#classifying-the-odd-lattice). Direct sampling gives masks $714,331,211$ against $678,361,601$. Include all ten rotations on each side.

**Every single lag fails on every reflection-odd comparison.** On the circle mark starts of ordered pairs at lag $s$. Reflection sends this set to a reflected translate. The distance from a uniform start to the next marked start has a distribution determined by the multiset of circular gaps. Add $s$ for the second member and discard any pair running outside the word. The law is unchanged. This argument also covers an empty set and any precision cap.

**Ten bits fail even for joint lag readings on these populations.** The two sides have identical histograms of the low seven bits. The formula through precision ten uses only those bits. This lower bound even allows all fixed scalar addition and product defects at that precision. Indeed $F(x+2^h z)\equiv F(x)+\beta^h z\pmod{2^{h+3}}$ for $h\ge0$ by splitting at bit $h$ and using $F(z)\equiv z\pmod 8$. In a product defect the change cancels because the other argument also agrees with its image modulo eight.

**Eleven bits suffice for the entire four-dimensional lattice.** Record lags one and three on the same start. The counts in bins $(4,8),(5,8),(6,9),(10,7)$ act on the four LV basis columns by
\[
 \begin{pmatrix}
 0&-1&0&0\\
 0&0&0&-1\\
 0&0&1&-2\\
 -1&0&0&-1
 \end{pmatrix}.
\]
The determinant is a unit. The six records give the first column. For lags one and two at eleven bits every row annihilates $(1,0,1,1)$ modulo two and a minor has absolute determinant two. At twelve bits a unit minor returns. This index measures the integral span of the tests. The missing parity at eleven does not prevent rational inversion.

The [enumeration](lvi_pilot/calibration.py) rotates all twenty signed orbit representatives and sums the four basis weights by bin. It also checks the physical gain on all 16,382 paths through thirteen switches and support recovery on 8,188 inputs of lengths two through twelve. Run the independent point counts with `python -B -m unittest test_lvi_calibration`.

## What this adds to LVI

At larger even sizes, predict the minimum precision from the shortest contiguous window detecting every primitive direction. Test when pairs of shifted products attain that bound integrally. In reverse let the first missing residue prescribe an extra lag or extra digit. Price a continuous legal journey that obtains all required answers while retaining their common start. Charge the substituted paths separately. A coefficient test on already observed masks does not establish a physical route.
