# The first decision from an actual fusion tree

[Prediction](sixty/choices.md) · [Current calculation](sixty/choicescurrent.py) · [Four-site prices and seven-site controls](../artifacts/campaign60/choicescurrent.json) · [Three sites](campaign59_jacobichiral.md#actual-collision-maps-and-the-date-of-the-signal)

**On any number $n\ge4$ of these currents, one integer coefficient or exactly two coefficient parities suffice.** This remains true if one unknown internal pole has already lost one order. Two hits on a specific pole can destroy the decision even on the whole section. At the physical activation the difference is 12. The tariff is a coupling of a measured order to an installed service. The fusion law imposes no such tariff.

## Recovering the entire ordered tree

Use the same level-one Heisenberg current and project the product at $n$ ordered sites onto the undifferentiated normal product of $n-2$ currents at zero. Write $g_1=x,g_2=y,g_3=z,\ldots,g_{n-1}$ for successive differences. Exactly one contraction contributes to this component. The earlier Wick proof gives
\[
 F=\sum_{a\le b}(g_a+\cdots+g_b)^{-2}.
\]
In a chamber totally ordering the sizes of the gaps, expand each interval about its largest gap. Equivalently build the binary fusion tree by splitting at the largest gap and recurring on each side. Incomparable orders on disjoint subtrees give the same leading data.

Let $l_i$ be the coefficient at $g_i^{-2}$ with all other exponents zero. It counts the intervals whose largest gap is $i$. If the maximal subtree with this split has $L$ leaves before the split and $R$ after, then $l_i=LR$. Thus we obtain the product coordinates of the associahedron from these actual collision coefficients. There is a direct inverse. On any $k$ consecutive gaps the sum is at least $k(k+1)/2$, by counting the wholly contained intervals. Equality holds precisely when each immediate outside neighbor, if present, is larger than every gap in the string. Necessity follows by including one such neighbor, sufficiency by looking at the first crossed boundary. The tight strings are exactly the recursive subtrees. Their containment gives the ordered tree.

Even if a single hit has multiplied the whole section by an *unknown* sum of consecutive gaps containing $y$, recover $l_i$ by first reading $g_i^{-1}$. A nonzero value is $l_i$, and means that $i$ belongs to the multiplier. Otherwise read $g_i^{-2}y$. Only the multiplier term $y$ contributes in that case. No Laurent cancellation is used to infer the chamber from the common rational function.

## Just the customer, before activation

As in the previous gate test let the AB customer need $x$ smaller than $y$, and the BC customer the reverse. Other leaves need no new labels. Then AB is equivalent to $l_1=1$. At four sites the five vectors with $sum l_i=6$ are

| $l$ | Customer |
|---|---|
| 1,2,3 | AB |
| 1,4,1 | AB |
| 2,1,3 | BC |
| 3,1,2 | BC |
| 3,2,1 | BC |

The middle reading 2 already means different actions on the first and last trees. The first reading 1 merges the two AB trees safely for this decision.

Deliver $d$ hits before reading. Each hit removes one order by multiplying by the difference of two sites spanning $y$. This includes the two internal choices $x+y$ and $y+z$. Give the observer $d$ but hide the sites. Let $k$ be the number of these multipliers containing $x$. Charge the coefficient of $x^{-2}y^d$. For a term containing $x$ with this dominant gap there are two possibilities. The singleton contributes 1. Every longer interval necessarily contains $y$, and contributes
\[
 \sum_{t=0}^{k}(-1)^t(t+1)\binom{k}{t}
 =\begin{cases}1&k=0,\\-1&k=1,\\0&k\ge2.\end{cases}
\]
Indeed only $x$ and $y$ can be used from the multipliers. Thus the possible answers are $l_1,2-l_1,1$ respectively. For any hidden pattern with $k\le1$ it equals 1 precisely for AB. If this integer is reduced modulo $m\ge2$, the same test works for every tree exactly when $m>n-2$. Every count $l_1=1,\ldots,n-1$ occurs. This statement concerns this particular scalar reduction.

For the other direction take one pair of four-site chambers $x<y<z$ and $y<x<z$, where inequalities denote expansion order. The terms involving $z$ expand identically since $z$ is largest. The only other differing expansion is $(x+y)^{-2}$. After two hits by $x+y$ even the **entire** sections agree and demand different actions. Appending larger gaps preserves the example. There is no uniform recovery once those two hits are possible. Other loss sequences with the same $d$ can still work.

## A sharp binary sensor count

Use a parity of a single Laurent coefficient as a sensor. With zero or one hit, the two readings
\[
         [x^{-2}y^d]F_d,\qquad [x^{-4}z^2y^d]F_d
                     \pmod2
\]
on the damaged section $F_d$ return $l_1$ and $3\max(0,l_1-2)$ modulo two. For $d=0$ the second assertion counts the longer intervals also reaching $z$. For $d=1$ the original kernel has only even powers modulo two, since each inverse square is the square of a Laurent expansion with integral coefficients. Only $y$ can supply the odd power. The pair $(1,0)$ characterizes AB.

One coefficient parity cannot serve all chambers. First suppose no hit. A nonzero coefficient has exactly one negative exponent, at a dominant gap. With only that gap specified negatively and no other nonzero exponent the vector table rules out all three possibilities. A coefficient with other positive exponents counts the intervals dominated by the negative gap and containing the whole requested support, multiplied by one multinomial coefficient. With dominant $x$, requiring $z$ misses the BC tree $(2,1,3)$. Requiring $y$ alone makes the BC tree $(3,1,2)$ contribute twice. Both failures agree with AB at zero modulo two. With dominant $y$, requiring $x$ alone makes $(1,4,1)$ contribute twice and $(2,1,3)$ zero. Requiring $z$ alone gives zero on both $(1,2,3)$ and $(2,1,3)$. Requiring both $x,z$ also misses these last two. With dominant $z$ those same two orders are indistinguishable. At higher arity fix every further gap larger than these three, with a fixed relative order. Every term reaching them is identical across this test. Under exactly one hit at any fixed allowed location every coefficient modulo two is either zero or one shifted original coefficient by the even-power argument. This proves necessity even knowing the multiplier. One freely computed decision bit after a complete reading is a different observation contract.

## Paying at the same node

Reprice request 107/60/01, reduction 12, [node 66](campaign58_choices.md#buying-the-supplier-signal-at-an-actual-node). Require the same delivered tree for both customers. Recompute the best single activation or no activation across that tree and all others in the original menu. If the read is late the common bill remains 536. If an early reading cell still contains both customers its branch alone costs at least 536, and a fixed action attains this. If it separates the customers, use the original two actions, achieving 524. On the four-site board the empty word, both single hits and a double hit at $y+z$ all attain **524** with the integer reading. A double at $x+y$ costs **536**. A mixed double still attains 524. A single parity at one hit costs 536 on the full chamber population, two suffice for 524. This prices the gate, with no arbitrary fee folded into a reading.

The checker evaluates every expansion order through seven currents, with 132 different leading vectors there. It takes the exact multinomial coefficient at each target and visits every term of the multiplier, retaining both mixed choices. The two older three-site branches remain $524,524,536$ on early observation at zero, one and two hits. In a follow-up, require the same physical pair of readings to serve both the activation decision and an adjacent rotation chosen later. In the reverse direction, use the tight-interval hierarchy as a candidate directory of physically exchangeable sites and check the full price at an interior checkpoint.
