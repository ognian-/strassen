# Exact ambiguity of one consecutive-mark power

[Physical phases](campaign56_returnphase.md) · [Gain grid](campaign56_switchdegree.md) · [Recurrence](fiftysix/powerfibres.py) · [Counts through 150](../artifacts/campaign56/powerfibres.json) · [Independent check](../test_composition56_powerfibres.py)

Use the [closed switch path](campaign55_ulamsigns.md#the-path-its-marks-and-its-clocks), the exact marks of the fractional log multiplier and the same prescribed angle. **One real log distinguishes every schedule. One power has three collisions at five switches, then 66 at fourteen and 24,271 at nineteen. Its ambiguity is always at most one bit.** This is a different marking from the full progression on all departures that gave the [LV one-angle theorem](campaign55_ulamsigns.md#a-single-prescribed-angle-for-all-schedules).

## Reflection in the complex field

Let $x_j$ be the bit of **chronological** switch $j$, $s_j=2x_j-1$. Put $z=(1+i\sqrt{15})/4$, $H(T)=2T^2-T+2$. Use labels $2^j,2^{j+1}$ on the two middle departures, every other label one, including on the chord. The complex sum before dividing by the common length is
\[
 W_x=A_x+iB,\quad A_x=-2k+2\sum_{j<k}(x_j z^j+(1-x_j)z^{j+1}),\quad B=2(1-z^k).
\]
The terms in $A_x$ include the two unmarked horizontal steps per switch and the final chord. The vertical terms telescope. Here $A_x,B\in\mathbb Q(i\sqrt{15})$, and $B\ne0$ since the primitive irreducible $H$ is nonmonic and $z$ cannot be a root of unity.

In the power $|W_x|^2$ the contribution $|A_x|^2+|B|^2$ is rational and the cross term $2\Im(A_x\bar B)$ is a rational multiple of $\sqrt{15}$. Equality of powers therefore imposes both separately. The two possible values of $A_y/B$ are $A_x/B$ and $-\overline{A_x/B}$. The first identifies $y=x$ because the [calibrated real parts](campaign55_returndigits.md) already separate every word. The second requires
\[
                       A_y=z^k\bar A_x.
\]
After cancelling $1-z$ this is exactly
\[
            H(T)\ \bigm|\ \sum_{j=0}^{k-1}(k-d_j)T^j,\qquad d_j=y_j+x_{k-1-j}-1 .
\]
The divisibility is integral by primitivity. This proves the claimed upper bound and gives an explicit test. At length five the three unordered pairs are $(9,16),(1,18),(27,31)$, with integer label $\sum x_j2^j$. A winding chosen at any differing site now repairs the twofold fibre. With unknown orientation, observing both orthogonal real logarithms without an orientation reference leaves exactly this same ambiguity, since vectors of equal magnitude can be rotated into each other.

## Counting without enumerating the words

Write the quotient coefficients as $c_j$, zero outside $0\le j\le k-3$. Starting at $(u,v)=(0,0)$ and reading from either end, the next coefficient is
\[
             c=(k+v-2u-d_j)/2 .
\]
Move to $(v,c)$ only when integral. The choice $d_j=0$ has multiplicity two, and each sign has multiplicity one. Keep total path counts per pair of coefficients. By symmetry of $H$, after $h=\lfloor k/2\rfloor$ steps the same table works from either end.

* For even $k$, join a state $(u,v)$ to $(v,u)$. Multiply the two counts. On the diagonal $y=x$ the digits $d$ are palindromic, so the two state paths coincide and one copy of the count at each $u=v$ suffices for the diagonal subtraction.
* For odd $k$, join $(u,v)$ to $(w,v)$ when $2u-v+2w=k-d_h$. Weight by the multiplicity of the middle choice. The diagonal requires $w=u$ and $d_h=\pm1$, again counting the first half only.

After subtracting diagonal pairs divide by two. This counts unordered **distinct** pairs. Every complementary digit choice in the first half has a unique forced mirrored assignment on the diagonal, explaining why the counts there are used only once. The recurrence counts fixed points of the displayed reflection for the subtraction, not every trivial equality.

The number of integer states at a given cut is $O(k^2)$. In fact with $z=e^{i\theta}$ each $c_j$ equals
\[
       \sum_{i=0}^j (k-d_i)\frac{\sin((j-i+1)\theta)}{2\sin\theta}.
\]
The constant part uses a bounded geometric sum multiplied by $k$, and the remaining $j+1$ bounded terms also contribute $O(k)$. This gives $O(k^3)$ additions and small-integer transitions for a length-$k$ query before the final joins. Counts have $O(k)$ bits, with ordinary multiplication during the joins.

Among lengths 1 through 150 the panel finds 25 with collisions. Through 16 it independently compares all exact powers in the basis $1,\sqrt{15}$ by integer arithmetic. The next structural question is which lengths admit a meeting of the two integer state sets. The criterion implies $k|1-z^k|\le k|1-z|$ immediately, since $|d_j|\le1$. Replacing that bound by the largest projection of an actual signed sum and checking congruence compatibility would test the relative roles of near return and arithmetic.
