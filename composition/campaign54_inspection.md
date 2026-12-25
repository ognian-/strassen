# Four noisy equality inspections

[Three-read control](campaign53_decisions.md#a-formula-for-three-noisy-inspections) · [Formula, trees and truthful curves](fiftyfour/quotes4.py) · [Physical examples](../artifacts/campaign54/quotes4.json) · [Symbolic comparison](fiftyfour/quotecaps.py) · [Checks](../artifacts/campaign54/quotecaps.json)

An inspection asks equality with one observable class. At most one reply is false. The first inspection is free and the remaining three cost $f$ each. Two ordinary actions charge $x+y$ and $x+r$ on a cell. A third, $y+r+\rho$, is available only if **every** live history has already lied. A class consists of cells with the same $x$. Keep the maximum $y$ in each class. The formula below works for arbitrary triples of class costs too, by using their per-action maxima.

## An exact menu with at most two further truthful questions

For a set $S$ write $A(S)$ for the minimum of the two ordinary action maxima. Write $W(S)$ for the minimum using all three actions. Define the truthful price $W_0=W$ and

$$W_{d+1}(S)=\min\left(W(S),\ f+\min_{i\in S}\max\big(W(i), W_d(S\setminus i)\big)\right)$$

for nonsingletons, leaving singleton prices fixed. A singleton argument denotes its set. Use the same recurrence for a truthful ordinary comparison with $A$ in place of $W$. Every choice on the right is explicit because a truthful yes isolates one class.

Take class set $U$ and distinct $i,j$, with $X=U\setminus i,Y=U\setminus j,K=U\setminus\{i,j\}$. Let $B=f+W_2(U)$ and $D=\max(B,f+A(i))$. The minimum four-read charge is the least of $A(U)$ and the following maxima, minimizing over ordered choices. Letters give the equality markers on the **all negative** branch. Use the rows involving $K$ only when $K$ is nonempty.

| Markers | Take the maximum of these entries |
| --- | --- |
| $ii$ | $D,\ A(X)+f$ |
| $iijj$ | $D,\ A(j)+3f,\ A(K)+3f,\ W(X)+3f$ |
| $ijij$ | $D,\ A(j)+2f,\ A(K)+3f,\ W_1(Y)+2f,\ W(X)+3f$ |
| $ijji$ | $D,\ A(j)+2f,\ A(K)+3f,\ W_1(X)+2f,\ W(Y)+3f$ |

Exactly at four classes include one more row for every ordering $i,j,k,l$.

$$ijkl:\quad
\max\left(W(U)+3f,\ A(i)+f,\ A(j)+2f,\ A(l)+3f,\
\min(A(k)+3f,A(\{k,l\})+2f)\right).$$

Thus truthful tests **on specified subsets** suffice after a conflict. The truthful optimum values on the original instance, even entire fee curves, lose distinctions between the remaining subsets.

## Proof

Fix a winning budget $J<A(U)$. After any first answer every class is possible, some still clean. Both branches must continue. Every ordinary singleton must fit at $J-f$ by following its clean replies. After a first no, either the second question repeats, when disagreement retains all classes as spent, or the second question differs, when two no replies retain all classes. In either case granting the spent status to all can only help on that branch. Thus $B\le J$. Any first yes can consequently be handled by repeating $i$. Agreement isolates $i$, disagreement leaves the truthful problem on $U$ with two questions left.

If one ordinary truthful cut fits at $J-f$, the $ii$ row wins. With at most three classes this always happens because the two ordinary choices of individually feasible actions isolate at most one minority class. Otherwise each ordinary action is forbidden by at least two classes at $J-f$. Consider the all-negative branch. While some class remains clean, at least two classes must have been excluded before stopping. Each exclusion needs two no answers on that class. This forces exactly two different pairs in four reads unless every class has been queried. The latter requires four distinct questions and exactly four classes. A question outside the live set can be omitted by simulating a truthful no, preserving any lie still available.

For two pairs the all-negative leaf needs $A(K)+3f$. With $ii$ first, the third question is $j$ and both replies leave all of $X$ live with a clean history. They cannot stop yet. The clean $j$ path therefore needs $A(j)+3f$. A final yes after a third no makes all of $X$ spent, requiring $W(X)+3f$. Asking $j$ twice realizes precisely these possibilities.

With $ij$ first the no-yes branch has $j$ clean and $K$ spent. It must continue, so $A(j)+2f$ is necessary. A further query on $j$ suffices for a yes. A no leaves $X$ spent with one question left. After two no answers, asking $i$ and hearing yes leaves $Y$ spent with one question left. Asking $j$ last and hearing yes leaves $X$ spent with none. This gives the $ijij$ row, whose $W(X)$ requirement also covers the earlier $X$ branch. Reversing the last two gives $ijji$. This proves both inequalities for the paired cases.

With four distinct markers, all no means every remaining class has lied, so $W(U)+3f$ is necessary. A final yes on $l$ leaves just $l$ clean. A third yes leaves $k$ clean and $l$ spent. Stop with $A(\{k,l\})$ or ask about $k$ again, using the all-spent bound if the answer changes. The first or second yes is handled by repeating its marker as above. These costs also give the corresponding lower bounds by the truthful singleton paths. The symbolic control compares the complete tree recursion with all rows for one through six arbitrary triples. Subtract the proposed budget, then scale any positive fee to one. The twelve systems for zero and unit fee have no disagreement.

## First forced changes and a price-equivalent pair

Keep $f=1,\rho=3$. The [old fixed-marker example](campaign53_decisions.md#a-formula-for-three-noisy-inspections) still costs 13 with a fixed question and 12 with changing questions. Each new nontrivial four-read row is needed.

| $x$ | $y$ | $r$ | Three reads | Four | Only winning row type at that price |
| --- | --- | ---: | ---: | ---: | --- |
| 11,13,14,15 | 8,10,2,1 | 5 | 20 | 19 | $iijj$ |
| 11,12,13,14 | 7,8,2,1 | 5 | 19 | 18 | $ijij$ |
| 9,11,12,13 | 9,6,1,1 | 5 | 18 | 17 | $ijji$ |
| 9,10,12,13 | 6,6,1,1 | 3 | 16 | 15 | $ijkl$ |

In the first row the initial question can be $x=13$. Two negative replies agree, yet a change to $x=11$ is necessary. Banning continued inspection after first-pair agreement raises the optimum to 20 even if different first questions are allowed. A repeated query on a known equality can be omitted, since its truthful branch preserves all the clean possibilities. In the next three rows forcing the first pair to repeat already loses one. Four classes are minimal for both effects.

In the first line change only $y_1$ from 8 to 9, where the subscript counts from one. The noisy optimum increases to 20. Both instances have $(T,F,P,W,Q)=(20,18,19,18,18)$ in LIII notation. Indeed the **entire** truthful ordinary curves charging $z\ge0$ per inspection are $\min(20,19+z)$ for one question and $\min(20,18+z)$ for either two or three. With the third action they are constant 18. No longer truthful tree helps. The difference is local. On removing the class 13 the spent price changes from 16 to 17, which fails at the fourth reply. A second such pair changes only the final 1 to 2 in the second line. The calculation enumerates all orders of truthful isolation through depth three and every pairwise intersection of their affine terminal costs.
