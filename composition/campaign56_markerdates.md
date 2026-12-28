# A quadratic table for changing one marker

[Prediction](fiftysix/decision_plan.md) · [LV equality rule](campaign55_inspectionword.md) · [Solver](fiftysix/markerdates.py) · [Tables](../artifacts/campaign56/markerdates.json) · [Direct-tree checks](../test_composition56_markerdates.py)

The effect of changing one marker has an exact summary of at most $(h+1)^2$ records at a given budget and horizon $h\ge1$. In the physical $2m$-cell family this can collapse to **four records for every $m$**, despite the unbounded length of necessary truthful continuations. For fixed numbers of deadline profiles the search itself is polynomial, including the entire zero-fee case. The general polynomial-time question with unbounded positive fees and independent deadlines remains open.

## A decision at a prescribed total bill

A marker tests equality with one input class. At most one reply is false, the first question is free and the remaining questions cost $f$. An ordinary decision chooses one of two actions. A third is available only when every survivor is spent. Fix budget $J$. Replace each action cost $v$ at a class by its last affordable answer date
$$
 d(v)=\begin{cases}
 -1&v>J,\\
 h&f=0,\ v\le J,\\
 \min(h,1+\lfloor(J-v)/f\rfloor)&f>0,\ v\le J.
 \end{cases}
$$
A date of one also permits stopping at zero questions. Compare the three entries to the actual answer date on each class and this recovers every budget comparison exactly. Equivalent dates can be merged further as the word progresses, replacing expired dates by $-1$.

After $t$ questions a spent set $S$ can use a truthful continuation exactly when some action $a$ and date $u$ between $t$ and $\min(h,t+|S|-1)$ have the following property. Take classes whose $a$-date is below $u$. There are at most $u-t$ of them. Sort their best singleton dates $\max_b d_{ib}$ in increasing order. The $j$th must reach at least $t+j$. Necessity follows from the truthful all-negative word. For sufficiency isolate these classes in that order. Unused terminal slots can be dropped.

On a noisy negative branch keep the counts of each deadline triple among the clean and spent classes separately. Stop if both sets admit one ordinary action, or apply the truthful test if none remain clean. The [LV reduction](campaign55_inspectionword.md#formula) makes every positive branch a current action test or a truthful test plus a singleton payment. Thus the same counts determine every legal choice. A changed class with an identical triple is interchangeable. Two classes with distinct markers remain distinct even at identical triples, and one question only moves one count. The code branches once per occupied type and uses the actual multiplicities. It compares with direct trees at 90 settings including tied deadlines, zero fee and zero depth.

If $K$ distinct profiles occur, there are at most $(h+1)(n+1)^{2K}$ states, each with polynomial work. By LV truncate $h$ at $2n-1$. The search is polynomial for bounded $K$ regardless of horizon. Zero fee gives $K\le8$. For a fixed number of distinct prices this also gives a polynomial optimization algorithm by testing the finitely many candidate bills $v+jf$ in increasing order or by bisection. The estimate does not give a polynomial independent of $K$. In particular two ordinary actions and one spent action alone have yet to yield that conclusion.

## Changing a named class while retaining its marker

Leave all other classes fixed. A winning schedule remains winning if any of the changed class's three deadlines increases. The winning region is upward closed in the product of three ordered lists $-1,1,\ldots,h$. It is completely represented by its minimal triples. At most one minimal triple can have each pair of first entries. For each fixed first entry, sweep the second upwards and maintain the least acceptable third entry. The latter can only decrease. All three-coordinate boundary points can therefore be obtained with **at most $2(h+1)^2$ decision calls**, even for arbitrary numbers of other markers. Keep only the minimal ones. This also supplies a direct way to reuse a solved installation across perturbations which can change the best policy. The records describe existence at a budget. A single policy need not work at every one of them.

At $h=4,J=19,f=1$ the first physical [fee-equivalent pair](campaign54_inspection.md#first-forced-changes-and-a-price-equivalent-pair) has the same other three cells. The complete response for the first marker is
$$
 (-1,4,4),\qquad (2,-1,2).
$$
Its two original triples are $(1,4,4)$ and $(-1,4,3)$, so only the first admits 19. The requirement for the third action survives to the last answer in that first option. The archive repeats the replacements at all four markers on both instances.

Even the sorted **individual** deadline columns and sorted ordinary and spent singleton deadlines need not suffice. The following two arrays differ by interchanging two spent-only entries. Their rowwise singleton deadlines are identical.
$$
 \begin{array}{c|c}
 P&Q\\\hline
 (4,-1,4)&(4,-1,-1)\\
 (k,-1,4)&(k,-1,4)\\
 (-1,4,-1)&(-1,4,4)\\
 (-1,4,4)&(-1,4,4)
 \end{array}
$$
Start with $k=4$ and change the same one marker to $k=2$. Initially both win. After the change only $Q$ wins. At $k=1$ neither wins, at three only $Q$. The direct full tree checks all four cases with fee one and budget nine by using costs $10-d$ when positive and ten when the deadline is absent. This swap control allows independent triples. The preceding four-cell response uses the physical formulas $(x+y,x+r,y+r+\rho)$.

## Four entries valid at every scale

In the [physical family](campaign55_inspectionword.md#a-family-forcing-both-types-of-growth) use $m\ge3$, budget $100m$ and horizon $2m+1$. The urgent marker $L_0$ is allowed a new price triple, with equality identity fixed. There are $m-1$ other low cells, all with deadline triple $(h,-1,h)$, and $m$ high cells, all with $(-1,h,-1)$. Write $v$ for the new triple of dates. The exact test is
$$
 \max(v_0,v_1)\ge2,\qquad \max(v_0,v_1,v_2)\ge3 .
$$
Equivalently the four minimal records are
$$
 (-1,2,3),\quad(-1,3,-1),\quad(2,-1,3),\quad(3,-1,-1).
$$

On an honest input at the changed cell the first answer leaves all classes possible, so a second answer with an ordinary payment must be affordable. There is also a two-answer transcript retaining **all** cells. Answer no first, then yes on a repetition or no on any different test. Both unchanged kinds remain and a third question is necessary, even granting everyone spent status. This gives both lower bounds. For attainment repeat the changed marker first. Two positive replies isolate it. On disagreement isolate that marker by one truthful test at date three and then isolate the other lows. On two negatives repeat each remaining low with the usual truthful continuation on the first disagreement. The [original depth argument](campaign55_inspectionword.md#a-family-forcing-both-types-of-growth) fits all branches. In particular this describes **all** possible changes of $y_0$ at the same $x_0$, as well as abstract triple replacements.

At $m=8$ and horizons 16 and 17 the solver visits 2,039 and 2,391 negative states, respectively, and the decision changes at 17. The truthful depths remain unbounded. The comparison with [Boolean balls](campaign56_firstballs.md) is operational. A price-column sort loses which candidate gets the spent action on the final mixed receipt, just as a volume bound loses the alignment of the two six-word decisions. Conversely grouping by the joint response profile gives an exact state because an equality marker touches only its own class. One transverse neighborhood test could break that symmetry and would have to enter the state description.
