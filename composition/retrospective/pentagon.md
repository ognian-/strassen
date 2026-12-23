# R4 · A pentagon can lose a bit

[Campaign R](../campaignR.md) · [Interactive example](pentagon.html) · [Typed gluing](cuts.md) · [Finite join and pentagon implementation](coherence.py) · [All census counts and first witness](../../artifacts/campaignR/coherence.json)

[Work 1783](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/hyperaddition-associativity-span-theorem.md) keeps common triples above quotient histories. What happens when one tries to compose the projected relations themselves around an associahedron? Here is a deduction for sign orbits in any nontrivial finite abelian group of odd order.

## Statement

Write $q(x)=\{x,-x\}$ in a group of order $2s+1$. Capital letters are the four input orbits. Fix a realizable boundary $(A,B,C,D,Z)$ with $Z=q(a+b+c+d)$. Abbreviate
$$u=q(a+b),\ v=q(b+c),\ w=q(c+d),\ p=q(a+b+c),\ r=q(b+c+d).$$

Each actual source quadruple simultaneously labels the five vertices in cyclic order
$$
(u,p)\;\longrightarrow\;(v,p)\;\longrightarrow\;(v,r)\;\longrightarrow\;(w,r)
\;\longleftarrow\;(u,w)\;\longleftarrow\;(u,p).
$$
An edge relates two labels when **some** quadruple at this fixed boundary realizes them together. Compose relations by existentially joining intermediate labels. The benchmark relates endpoints realized by **one** quadruple. The input and output orbits stay fixed throughout.

**Theorem.** The short path always gives the benchmark. The long path is strictly larger at exactly $2s^3$ boundaries, namely
$$B=C\ne0,\quad A,D\ne0,\quad Z\in\{q(a+d),q(a-d)\}.$$
One bit chosen relative to the input orbits and retained at both intermediate vertices repairs every case. Any fixed code that is a function of $u$ alone and works on every boundary must distinguish all $s+1$ possible values of $u$.

## Proof

If $x,y$ are nonzero then $q(x+y)\ne q(x-y)$ because equality would force $2x=0$ or $2y=0$. Consequently the sum orbit of two prescribed orbits determines their relative sign. If one orbit is zero there is just one possible value. Thus any pair of actual representatives with a given sum orbit is unique up to simultaneous sign.

On the short path, the two edges agree on $(u,w)$. The pair of **actual** sums $(a+b,c+d)$ is determined up to simultaneous sign by $u,w,Z$. Align the sums. Use the split of $c+d$ from the left edge, which determines $p$, and the split of $a+b$ from the right edge, which determines $r$. Their concatenation realizes both endpoints.

On the long path fix the common $v$. When $v\ne0$, choose the same representative $b+c$ on all three edges. This fixes $b,c$ uniquely by the pair property. Then $p$ determines $a$ and $r$ determines $d$. The middle edge guarantees the total. The endpoints therefore have a common witness.

When $v=0$, we have $b=-c$, $p=A$, $r=D$ and $Z=q(a+d)$. If any of $a,b,d$ is zero, one of the two outer sums is fixed and one can realize the other freely. Otherwise the relative sign of $a,d$ is fixed. The sign of $b$ gives exactly two possible pairs $(u,w)$, forming a matching of two values on each side. The long path takes the Cartesian product instead. Could a different quadruple with $v\ne0$ supply a missing cross pair? The same $p=A,r=D$ would require $b+c=-2a=-2d$, hence $a=d$. Since $B=C$ and $v\ne0$, we also have $b=c=-a$, giving $u=w=0$ and $Z=0$. This pair already belongs to the matching by taking $(a,-a,a,-a)$. Thus both cross pairs are spurious. There are $s$ choices each for $A,B,D$ and exactly two choices for $Z$. This proves the count.

With $A,B$ known, $u$ has at most two values. Use one publicly ordered choice bit and carry it through the middle vertices, conditioning every edge on it. This fixes the matching at $v=0$. At an exceptional boundary zero bits failed, so one is necessary in the worst case for this mark model.

For the converse take any two distinct orbits with representatives $U,U'$. Halving is available in an odd group. Put $a=(U+U')/2$ and $b=(U-U')/2$, both nonzero. Use $(a,b,-b,-a)$ and $(a,-b,b,-a)$. These share the outer boundary and have $u=w$ equal to the two chosen orbits, with $v=0$. If their marks coincide the long join admits a cross pair with $u\ne w$, impossible at total zero. Thus a context-free mark of $u$ must be injective. This conclusion is restricted to that class of marks.

## Return to the register

The projected long paths fail on 2, 16, 54, 128 and 250 boundaries for cyclic orders 3, 5, 7, 9 and 11. At order seven the long path fails on 54 of 766 realizable boundaries. At $(1,1,1,1,0)$ both endpoints have possibilities $(0,1)$ and $(2,1)$. Only the diagonal is true. Every nonconstant binary partition of the four $u$ labels was tried up to complement. The best leaves 18 failures. The boundary-dependent bit leaves zero.

This is a transfer from an old triple ambiguity to a four-input coherence law and then to a communication bound. The [compiler](cuts.md#a-theorem-for-the-compiler) supplies the reverse test. A mark of the correct local price can still permit two different residual computation sets. Its repair requires checking the joint continuation, just as agreement on the middle orbit alone failed here.
