# The two anonymous histograms determine which line was exposed

[Forecast](campaign65_movement_predictions.md) · [Earlier inversion given the orientation](campaign64_movement_names.md) · [Checks](sixtyfive/movement_line.py) · [Controls](../artifacts/campaign65/movement_line.json)

In the interval model at deficiency three the extra order bit can be removed **at every size**. The first reading is the anonymous histogram of degrees in the triple omission system. The second is taken after installing one extra position at a long line. The recipient has only the separate histograms and the inactive count. They recover the exposed mass, hence by the [previous reconstruction](campaign64_movement_names.md) the complete triple system up to permutation. Recovery of the original intervals and recovery of the system from the first histogram alone are different questions.

## The only possible confusion

Keep the earlier hypothesis of at most two long lines and at most two nonsingleton nonloop classes at every contraction. Write $C(t)=\binom t2$, $J(t)=\binom t3$. On $n$ active jobs record the old deficits $D=C(n-1)-d$ and the new deficits $R=n-$ the omission partner count with the inserted job omitted. Suppose two distinct numbers $a<M$ above one occur in $R$. Otherwise the [old test](campaign64_movement_names.md#one-binary-choice-replaces-the-entire-pairing) already works. Both must be at least three for either to be a line. Let $l=n-M-a$ and $r=M-a$. Call the reading with line mass $M$ the large interpretation and the other the small interpretation. The two thresholds are
$$
 D_0=C(M-1)+C(a),\qquad D_1=C(a-1)+C(M)=D_0+r .
$$
Each must occur because each line has an exclusive light.

Here is notation for the [actual deficit formulas](campaign64_movement_names.md#the-deficit-identities) in either interpretation. Write $m$ for the exposed mass and $q$ for the outside heavy mass, so $(m,q)=(M,a)$ or $(a,M)$. Let $T=q+l$, $E$ the sum of $C(w)$ over exposed-line point weights, $A=C(q)+E$ and $D_*=C(m-1)+C(q)>A$.

* On one line the $l$ exterior lights read $A$, the heavy reads $A+(q-1)(m+l-1)$ and each line job at a point of weight $w$ reads $D_*+(w-1)T$.
* In the **ordinary two-line case** the outside heavy lies on the other line. Write $g$ for exterior lights, $b=l-g$ for other-line exclusive lights, $h$ for shared mass (zero if disjoint), $x$ for the exclusive exposed heavy mass (zero if absent), $p=m-h-x$ for the number of exposed exclusive lights, $P_q(b)=qb+C(b)$. Thus $p,b≥1$, $E=C(h)+C(x)$. The exterior lights read $A$. The remaining jobs read
$$
\begin{array}{c|c}
\text{count}&\text{deficit}\\\hline
p&D_*\\
x&X=D_*+(x-1)T\\
h&H=D_*+(h-1)T+P_q(b)\\
b&Y=A+q(b-1)+C(b-1)+h(q+b-1)\\
q&Z=Y+(q-1)(m-h+g).
\end{array}
$$
* In the **exterior case** the heavy is outside both lines. The two lines are disjoint with only lights. Put $p=m$, $h=x=E=0$. Replace the last two readings by $Y=A+C(b-1)$, $Z=A+(q-1)(m+l-1)$, with $b≥3$.

Ignore zero multiplicities. Use unprimed letters for large and primes for small, so $D_*=D_0$ and $D_*'=D_1$.

## Low deficits force a boundary case

In the small interpretation every job below $D_1$ is an outside light. Indeed even a single exterior heavy of mass $M$ reads at least $C(M)+(M-1)(a+l-1)>D_1$, and the ordinary other-line heavy reads at least as much. For the latter subtract the former to obtain $E'+(b'-1)+C(b'-1)+h'b'≥0$. Thus at most $l$ jobs are below $D_1$.

The large interpretation cannot have one line since its $l$ outside lights and at least one exposed light are below $D_1$. With two lines it needs $Y≥D_1$ and $b≥p$, by the same count. Suppose $g>0$. Then $A$ and $D_0$ both occur below $D_1$. This requires the small interpretation to have two lines too, with
$$
 g'=g,\quad b'=b,\quad A'=A,\quad Y'=D_0 .
$$
Indeed the two light readings exhaust all its possible low bins in increasing order. The large exterior case is already impossible since $A=C(a)<C(M)$.

Compare total dependent triples, one third of the sum of deficits. Besides $J(a)+J(M)$ these totals are
$$
 C(q)(n-q)+TE+J(b)+qC(b)+hP_q(b)
$$
in the ordinary case and omit the last two terms in the exterior case. If both are ordinary, equality of $A$ and $A'$ with $Y>Y'$ gives $h>h'$. Substituting $Y'=D_0$ and subtracting the small total from the large gives
$$
 r(M-1)(b+h')+(h-h')P_a(b)>0.
$$
For an exterior small interpretation $C(a)=M-1+C(b-1)$, so $b≤a$. The same difference becomes $rC(a)+aC(b)+hP_a(b)>0$. Both contradict equality.

Hence **$g=0$**, and $b=l≥p$. In the ordinary case now
$$
 H-Y=C(M-1)-E+h-1>0\qquad (h>0).
$$
In particular the smallest deficit is $D_0$ and only the $p$ exposed lights attain it.

## The opposite heavy fixes the top multiplicity

In the small interpretation, if any exterior lights occur then $A'=D_0$, $g'=p$ and $E'=C(a)-(M-1)$. Otherwise all $l$ other-line lights have $Y'=D_0$, giving $l=p$. Count the one-line case as $g'=l$.

The largest deficit in the small interpretation has **exactly $M$ copies**, except possibly in the exterior case. Indeed the heavy deficit strictly exceeds all small-line readings. For an exclusive weight $w$ use
$$
 Z'-D_1-(w-1)(M+l)≥(a-w)M+(M-w)l-a+1-[C(a-1)-C(w)]>0
$$
for $1≤w≤a-2$, by the preceding exterior-heavy bound and $E'≥C(w)$. For a shared point subtract $H'-Y'=C(a-1)-E'+h'-1+(h'-1)g'$ from $(M-1)(a-h'+g')$. It is smaller since $E'≥C(h')$ and $a-h'≥2$.

In the small exterior case $Y'≥Z'$ would require $C(b'-1)≥(M-1)(a+l-1)$, hence $b'>2M$. In the ordinary large interpretation the maximum has at most $h+x+a<2M$ copies since $Y<Z$. In the exterior large case we would have $p=M=g'$ (the low bin $D_0$ cannot be $Y'$), and
$$
 Y-Y'=C(a)+M(l-M-1)>0 .
$$
This too is impossible.

Exclude the exterior large case entirely. Its $Y=C(a)+C(l-1)≥D_1$ in fact exceeds $D_1$, since $0<r<M-1$. Thus $l>M$, and $Z$ would have to provide $D_1$. The maximum has $l$ copies, impossible.

For the ordinary large case the top must now include $Z$. Only $X,H$ could beat it and together they account for fewer than $M$ jobs. The total mass tying $Z$ among those two must be $r=M-a$.

## Three ties to check

**Only $H$ ties.** Then $h=r$, $x=a-p$ and $Z=H$ gives $ah=C(a+1)+C(x)$, so $h<a$ since $x≤a-1$. But
$$
 Y-D_1=C(x)-C(a)+l(a-1)+h(l-1)+C(l)=(l-p)(a-1)+C(p)+C(l)+h(l-1)>0
$$
using $l≥p$. Indeed $l=1$ would give $x=a-1$ and $h=a-1+1/a$, impossible. And $X>D_1$ when present, as $T>h$. No job provides $D_1$.

**Only $X$ ties.** Then $x=r$, $h=a-p$ and $Y=D_1$ since $H>Y$ when present. Put $v=l-p$. Substituting $X=Z$ and $Y=D_1$ gives
$$
 (x-1)l=a+(a-1)p,\qquad x=a-1+2v+v(v-3)/(2a).
$$
The first forces $x≥a+1$ at $v=0$. Thus $v>0$ and integrality excludes $v=1,2$. Hence $v≥3$, $l≥4$, $a+5≤x≤5a/4$ and $g'=p>0$. Now $E'=C(a)-M+1$ and the number of jobs at $D_1$ is $l$. Unless exterior small lights also read $D_1$, all these jobs are exclusive lights on the small line. Indeed in the ordinary small case $Y'-A'≥M$ while $r<M$. Consequently $l≤a$ and $E'≤C(a-l)$, giving $x≥3a-9$ from $l≥4$, incompatible with the bounds on $x$. If exterior small lights also read $D_1$, then $b'=a$, $l=2a$ and $p=a$, contradicting the same first equation and $x≥a+5$.

**Both tie.** Then $p=a$ and $Y=D_1$. In the small interpretation again $l≤a$ unless exterior other-line lights read $D_1$, when $l=2a$. Thus $l=a$ or $2a$. At $l=a$ direct substitution gives $Y-D_1=(a+h)(a-1-x)$, so $x=a-1$. Now $X=H$ gives $h=(a-3)/4$, whereas $H=Z$ requires $h(2a-1)=C(a+1)$, impossible. At $l=2a$, $X=Z$ gives $2ax=a(a+2)+h$ while $X=H$ gives $x-h=(4a-1)/3$. These are incompatible for $a≥3$.

This eliminates the last orientation ambiguity. The intervention remains real. Losing the correspondence between rows can be harmless after paying for a second reading, while [anonymous address prices](campaign64_movement_names.md#no-1423-costs-exactly-one-additional-address) leave 126 apparently viable multisets and no physical lift. In reverse this is why the lower test uses the multiplicities of actual jobs as well as the total number of dependent triples.

## Finite checks

The [verifier](sixtyfive/movement_line.py) replays the earlier 3,025 exposures and 397 full physical boards, then independently generates threshold and multiplicity formulas through 25 jobs on both orientations. Among 90,430 large and 26,161 small candidates, 3,314 and 1,822 respectively retain both thresholds. The top multiplicity filter retains 1,801 small candidates and **no** large candidate on this finite test. This disparity motivated the final ties calculation. For the unpurchased case the [degree-only check through 57](campaign61_movement_search.md) remains a finite control. No all-size single-histogram inverse is implied here.
