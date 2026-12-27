# One negative branch suffices at every inspection horizon

[LIV's four-marker controls](campaign54_inspection.md) · [Prediction](fiftyfive/disclosure_plan.md) · [Solver](fiftyfive/inspectionword.py) · [Replay](../artifacts/campaign55/inspectionword.json)

For arbitrary depth the noisy equality problem reduces to a single word of at most two occurrences of each marker and truthful continuations with a sorting rule. **Both the number of deleted classes at entry into a truthful problem and the number of further truthful inspections can be forced arbitrarily high.** One physical family forces both effects on different branches of every optimal tree.

## Formula

Keep the first inspection free, charge $f\ge0$ thereafter, and allow at most one false reply. An inspection asks equality with a class. A class has a triple of action prices after maximizing within the class. The third action is available only when **every** survivor has already lied. Let $A(S)$ be the minimum over the two ordinary action maxima on a set $S$, and $w_i$ the minimum of all three prices at class $i$.

First compute $W_h(S)$, the optimum when all histories are spent and at most $h$ **paid** inspections remain. Choose one of the three actions $a$. Sort the classes by decreasing price of this action. Choose a prefix $T$ of length $t\le\min(h,|S|-1)$. Write $v_1\ge\cdots\ge v_t$ for its singleton prices $w_i$ in decreasing order. Minimize over $a,t$ the maximum of
$$
tf+\max_{i\in S\setminus T}\operatorname{price}_i(a),
\qquad
jf+v_j\quad(1\le j\le t).
$$

Indeed a truthful yes isolates its class. Fix the end action after all no answers. Remove every query whose class is already cheap enough for that end action, meaning its price there does not exceed the maximum over the unqueried classes. This only shortens the other histories. All classes more expensive under the chosen action must have been isolated, giving a prefix. Swapping an inverted pair of singleton prices cannot raise the maximum when the more expensive one goes first. Thus this formula includes an optimum, even with ties.

Now follow only the negative branch. Write $C$ for the clean classes and $L$ for the spent ones. Initially all are clean. The following entries are **after** paying for the current question, with $h\ge1$ including it. Keep the no child recursively.

| Tested class | Yes price | No child |
| --- | --- | --- |
| $i\in C$ | $\min\{A(C),\ f+\max(A(i),W_{h-2}(C))\}$ | $(C\setminus i,L\cup i)$ |
| $i\in L$ | $W_{h-1}(C\cup i)$ | $(C,L\setminus i)$ |

Omit the repeat term at $h=1$. At an empty clean set use $W_h(L)$. Otherwise one can always stop at $A(C\cup L)$. Minimize over stopping and testing, charging the current fee plus the larger child price for a test. At exhausted depth stop. Each marker can appear at most twice on this branch. A query outside the surviving set can be replaced by its truthful no continuation. For a known singleton stop immediately if clean, since its truthful path can never use the third action.

For the first row the positive receipt leaves $i$ clean and $C\setminus i$ spent. The two displayed options are attainable by stopping and by repeating $i$. To see why these suffice **jointly with the no branch**, let $J$ be the affordable remaining price after the question. If $A(C)>J$ then $|C|>1$ in any winning policy and both replies must continue. A true $i$ requires $f+A(i)\le J$ via two honest replies. After a first no, consider the next question. If it is $i$, a yes retains all of $C$ as spent. For any other question a no retains every member of $C$, since $i$ can already be spent and each other class was clean. Giving these survivors spent status and discarding the others can only help. Thus $f+W_{h-2}(C)\le J$. The repeat succeeds. This argument makes no assertion that repeating is independently optimal on a positive subtree whose negative sibling has been discarded.

For $n$ classes depth $2n-1$ already realizes the unrestricted optimum. After $k$ distinct markers and $l$ repeated ones on the negative branch we have $n-k$ clean and $k-l$ spent. If $k=n$, at most $n-l-1$ truthful inspections remain useful. If $k=n-1$ and $l=k$, one clean singleton remains. Otherwise the additional lengths in the two positive cases are at most $2+(n-k-1)$ for a fresh test with at least two clean classes and $1+(n-k)$ for a spent test. In the first case $l=k$ would remove all earlier spent classes, giving the same problem on just the clean classes. The bound follows directly from $l\le k\le n-2$ there and $l<k\le n-1$ in the second case. For a final fresh singleton only one positive answer is needed.

## A family forcing both types of growth

For each $m\ge3$ take $2m$ cells, fee one, rent three and $r=30m$. Use the actual prices $(x+y,x+r,y+r+3)$. For $0\le i<m$ let
$$
L_i=(80m+i,\;20m-1\text{ if }i=0\text{ and }5m\text{ otherwise}),
\qquad H_i=(40m+i,\;80m).
$$
The pair denotes $(x,y)$. At total budget $J=100m$, the $H$ classes require the second action. The $L$ classes require the first action when clean and can use the third once spent. No mixed set admits any common action even when all are spent. All relevant charges leave room for $2m$ paid questions except for the first ordinary action on $L_0$, costing $J-1$.

The minimum noisy depth at this budget is exactly $2m+1$. The optimum total at that depth is exactly $J$. Ask about $L_0$ twice, then the remaining $L$ classes twice each, stopping on agreement yes. On disagreement the truth is among the remaining alternatives and the error has been used. Isolate the remaining $L$ classes truthfully, including the disputed one, and use the third action for an $L$ answer. If the disagreement is on the $j$-th pair this needs at most $2j+(m-j+1)\le2m+1$ reads. Two honest yes replies on $L_0$ cost exactly $J$. After only one question every class is possible with a clean history still present on the truthful $L_0$ path. This proves the matching price lower bound.

To win, that honest path has to stop by its second answer. Testing anything other than $L_0$ first leaves at least two clean $H$ alternatives on its honest reply. The next answer cannot eliminate all of them. Even after an initial yes for $L_0$ the spent $H$ alternatives can all be eliminated by just one question only by repeating $L_0$. Consequently the first yes followed by no **forces** the truthful problem on all $2m$ cells. It needs $m$ further questions by following the all-negative branch until an entire group has been removed. This establishes unbounded additional truthful depth.

Follow instead the all-negative path. If all classes have been asked once before either group is eliminated, at least $2m$ inspections have gone by. At most one extra inspection or one deletion has occurred by $2m+1$, insufficient to resolve the mixed spent set. Thus some group must be excluded by two negatives per member. At the second question on its last member, a yes would leave that member spent with at least $m-1$ opposite classes also spent, since there was room for at most one extra question. At least one more inspection must be available. Hence this decisive question must occur at position $2m$, with exactly two queries on every member of one group and no others. Since $L_0$ came first it is the $L$ group. The positive branch there is the truthful problem on the $m$ high classes and the last low, **after deleting $m-1$ original classes**. It needs the final inspection. This proves both the depth lower bound and unbounded subset deletion.

## Checks and transfer

The four old marker types and the price-equivalent pair were replayed at horizons zero through nine. The two instances continue to have identical entire truthful fee curves, yet their noisy prices from depth four onward are 19 and 20. The solver agrees with the full-tree recursion on 162 fresh arbitrary triples-of-prices tests through six classes and on the two small family controls. [Tests](../test_composition55_inspectionword.py) include every multiset of three zero-one action triples through depth six.

The lower bound uses the same last-answer ambiguity as [recovery rounds](campaign54_readers.md) with a changed terminal decision. In reverse it locates the branch on which an installation must retain the full truthful service. A proposed truncation keeping only the nearest fixed number of deletions fails on the branch after $2m$ replies. Whether a different representation can infer all such prices from a few aggregate values is a separate question. The formulas and counterfamily concern equality questions, with one false answer and the stated costs.
