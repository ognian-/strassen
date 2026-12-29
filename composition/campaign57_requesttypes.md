# An exact dictionary for the five-ray polynomial question

[Contract](fiftyseven/north.md) · [Earlier finite bound](campaign56_returnface.md#which-price-stays-bounded) · [Generator and checks](fiftyseven/requesttypes.py) · [Census and representatives](../artifacts/campaign57/requesttypes.json)

Consider the insertion problem at precision $5^N$. Keep the common centre and allow arbitrary strip lengths and seam sequences. As before a request is $(n,y)$ with $n=1+4r^2+b_i r$, $b_i=(-3,-1,0,1,3)_i+8[i<c_r]$ and $y=x^2y_{\rm spatial}$, zero except for $r^3$ at northwest. Ask whether **one integral polynomial** takes all the requested values modulo $5^N$. A type stores presence. Distinguish two requests if some additional list changes feasibility for one but preserves it for the other. Any finite list of available residue pairs, with copies, is physically realizable on distinct radii by adding multiples of $5^N$ and using the stated cuts. All intervening request bits can stay off.

At precision 625 the earlier bound of 6,250 types drops to **exactly 368**. At arbitrary precision put
\[
 c=\lceil N/3\rceil,\quad R=5^{N-1}-5^{N-c},\quad
 C=\sum_{1\le s<c}4·5^{N-2s-1},\quad
 U=\sum_{\substack{1\le s<c\\2s\ge c}}2·5^{N-2s-1}.
\]
The number of necessary nontrivial types is
\[
 \begin{cases}
  11+5^{N-1}, &N\le3,\\
  10+5^{N-1}+(R+C)+(R+U)+(5^{N-c}-U)/5, &N\ge4 .
 \end{cases}
\]
This is the minimum for a dictionary of interchangeable individual requests. A transition system storing a joint state has a different minimization problem. Deletion of a copy may additionally require multiplicities.

## Separate the residue balls

Different label residues modulo five interpolate independently. For instance a unit raised to $4·5^{N-1}$ is one modulo $5^N$ and a five-divisible difference raised to that power is zero, giving polynomial selectors. Every label supports a zero request. For label residues $0,1,2,3,4$ take respectively $(b,r\bmod5)=(5,1),(3,0),(5,2),(3,1),(-1,1)$. The derivative $8r+5$ is a unit modulo five in all five cases. Thus each required next digit has a unique lift for the selected branch. None needs an unlisted fifth cut. Only residue four has no nonzero target and is discarded.

For unit targets the following pairs are (label, target) modulo five, in order $r=1,2,3,4\bmod5$.

| Northwest slope | First | Second | Third | Fourth |
|---|---|---|---|---|
|0|(0,1)|(2,3)|(2,2)|(0,4)|
|8|(3,1)|(3,3)|(1,2)|(2,4)|

Any two different target residues over one label residue are incompatible. Seven entries have unit derivative in the label. Each such whole entry is compatible by a polynomial inverse on its ball. Starting at the residue of $r$, add the label error times an inverse of the derivative modulo five repeatedly. Every step gains a digit and is polynomial. Cube the result. The eighth entry $(2,4)$ has derivative zero in the label but a unit derivative in $r^3$. Two distinct lifts of $r$ differ to strictly greater order in label than in target, which precludes a common polynomial. Hence there are seven regular types and $5^{N-1}$ critical types. Zeros at each of residues 0,2,3 are interchangeable. Different active balls are distinguished by a conflicting target within just one of them.

## The small nonzero targets in residue one

Write $z=n-1$ and use the truncated five-adic valuation $v$. Besides zeros and the regular unit entry in this ball, the possibilities are
\[
       z=4r^2+8r\quad\text{or}\quad z=4r^2,\qquad
       y=r^3,\quad 1\le s=v(r)<c.
\]
At $N\le3$ there are none. Otherwise the first branch has $R$ different pairs, since the label is regular. The second has $C$. At fixed $s$ equality of labels forces congruence up to sign modulo $5^{N-s}$. The target excludes the negative choice and is fixed by the positive one. Label valuations $s,2s$ separate the branches when target orders agree.

**Every distinct small pair is necessary.** A zero at $w$ is incompatible with $(z,y)$ exactly when $v(w-z)>d=v(y)$, by the two-point linear polynomial. Different forbidden balls are distinguished immediately. If the balls coincide then the orders $d$ agree. Distinct targets on the same label already conflict. For distinct labels assume the pair is compatible. Add the first request again together with a zero at $w=z+u5^d$, $u=1,2,3,4$. A solution would have to match both the pair's divided difference and $y/(z-w)$ modulo five, since divided differences at distinct points of one ball equal the derivative modulo five whenever determined there. These four slopes are distinct. Some $u$ therefore separates the requests. A zero and a small nonzero request are separated by a zero at the latter label.

## Which zero labels really matter?

Call $w$ pinned if there is a small nonzero request with $v(z-w)=v(y)$. The two requests impose a unit derivative throughout the ball. A solution cannot vanish at any other label there. Thus adding this pair separates $w$ from every distinct zero. The first branch pins precisely $1\le v(w)<c$. Indeed the label may be set to $w+5^{3s}$. The second pins all $w$ with $v(w)=2s$ and square unit part, $1\le s<c$, by the same shift and the two simple square roots of a square unit modulo five. These exhaust the choices by the valuations. Beyond the first set this contributes $U$ labels. There are $R+U$ pinned zeros.

For other zeros any compatible interpolation containing a small nonzero request must have derivative zero modulo five throughout the ball. A unit derivative would preserve all valuations of differences, forcing a pin. It follows that changing $w$ by a multiple of $5^{N-1}$ preserves the answer. When there is no small request, all zeros together are compatible and a unit target in this ball conflicts with any zero.

Conversely, two unpinned labels $w,w'$ distinct modulo $5^{N-1}$ can be separated. Both are divisible by 25 since $N\ge4$. Use the shifted corner $z=140$, $y=125$ at radius five, and zeros at $w$ and $t=z+25$. They are compatible since $(z-w)(z-t)$ has valuation three, so a scalar multiple of $(X-w)(X-t)$ fits. Write any solution as $(X-w)Q(X)$ modulo $5^N$. Then $Q(t)$ vanishes modulo $5^{N-1}$ while $Q(z)$ has valuation two. Since $z-t$ has valuation two, $Q$ has unit derivative. Thus $Q(w')$ has valuation one and the polynomial cannot vanish at $w'$. This proves the last term of the formula. The unpinned labels form whole classes modulo $5^{N-1}$, since pinning only uses valuations and the first unit digit strictly below that precision.

Finally, each equivalence is stable with any other requests present. Replace members one by one and remove repeated representatives to obtain sufficiency of the presence bits. The proof uses the actual ordered spiral to realize all contexts. It does not impose the larger all-seam dictionary as a requirement on a shorter fixed strip.
