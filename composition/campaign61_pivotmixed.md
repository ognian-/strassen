# An integral reverse price and a physical orientation

[Forecast](sixtyone/pivot.md#returning-a-prescribed-mixed-reading) · [Earlier 28 obstructions and sixteen-release service](campaign60_bridgewalk.md#the-two-conflicting-readings) · [Construction](sixtyone/pivotmixed.py) · [Evidence](../artifacts/campaign61/pivotmixed.json)

A cell of the two-pentagon experiment has the rank-two sign table
\[
                        Z=\begin{pmatrix}-1&1\\-1&-1\end{pmatrix}.
\]
It singles out **one direction** of an ordered comparison. Prescribing one of the two conflicting readings at its original value leaves only one feasible nonzero integer value on the reverse. Implemented on physical stock indicators, the same table identifies the two opposite repayments at 538 but misses the quote at 506. Changing its calibration to recover that quote loses the repayment decision.

## The forced sign

A retained group in the two-block experiment occupies the four addresses of its original pair by pair. A cell of type $X$ or $Y$ in both blocks specifies a product of two joint differences or sums. Require all such pure equations to have their original target one. Connected pure readings therefore have a common row value and the reciprocal column value. In a one-$Z$ cell apply the pure contraction in the other block first. Let $D,S$ be difference and sum of the two residual row weights, $E,T$ the corresponding column measurements. If $D E=1$ through a common component, write $x=S/D$ and $y=E/T$.

When the sum components are interchanged by the other cell in the [earlier witness](campaign60_bridgewalk.md#the-two-conflicting-readings), the two mixed contractions are
\[
       K(x,y)=\frac{1-x-y-xy}{2y},\qquad
       K(y,x)=\frac{1-x-y-xy}{2x}.
\]
Here $x,y$ are nonzero and finite since both sum components occur on both sides. Reinsert a group incident at the second reading, and require the first reading to be one. If the second is $\delta$, then
\[
       y=\delta x,\qquad \delta x^2+(3\delta+1)x-1=0.
\]
Unit response in both directions is impossible over the rationals. More sharply, **the only possible integer is $\delta=-1$**, attained on the pair at $x=-1,y=1$. At an integer the discriminant $9\delta^2+10\delta+1$ would have to be a square integer. For $\delta\ge1$ it lies strictly between the squares of $3\delta+1$ and $3\delta+2$. For $\delta=-m$ with $m\ge2$ it lies strictly between the squares of $3m-2$ and $3m-1$. Zero is excluded by the common numerator. The repeated root at minus one gives exactly the stated values. Nonintegral prices have more freedom, for example $x=2,y=-1/5$ gives $-1/10$.

Now return to the actual addresses. Build the connected components of the pure equations with the group restored, use value minus one on the component specifying the numerator of $x$ and plus one elsewhere, and invert the two-bit Walsh transform on each group. Take the reverse orientation if needed to leave the common denominator positive. The resulting signed rational weights have denominator dividing four. These are calibration experiments with the specified scalar readings fixed. Their other mixed and doubly mixed readings are measured at their actual values. They do **not** solve the original header with fifteen releases.

## What breaks on asking for a second coordinate?

Use each of the two endpoints of the reverse cell in turn as the group being restored. Keep the just-computed opposite weights. Replace a scalar response on that group by a two-by-two matrix with both diagonal entries equal to the calibrated scalar and zero off-diagonal entries. The four matrices supplied at its addresses must each have rank at most one. Test the incident pure constraints first, then the prescribed reverse reading, then the remaining one-$Z$ readings, finally the double-$Z$ readings. Within each set use lexicographic cell order. Each retained row in the archive gives four coefficients and the calibrated answer, scaled by four. A redundant linear equation cannot affect the feasible matrix list.

The first check looks for **two disjoint scalar answers**. For a proposed support take the corresponding columns and compare their rank before and after adjoining the scalar target. Two successes on complementary supports supply the two diagonal units. If any address is necessary in every scalar answer, a linear combination of the equations has a nonzero target and sees just that one position. It would force a nonzero multiple of the identity there, which is impossible. More generally on at most four slots the [rank-two splitting argument](campaign60_batchdistance.md#make-one-side-scalar) implies that two disjoint scalar answers are necessary as well. This rank test concerns free matrices on the returning group under the opposite calibration. A full fixed-placement solution would have to meet additional cross terms.

Here the outcome is particularly easy to certify without invoking the general splitting lemma. Every first failure forces a **single address**. All earlier independent prefixes have explicit disjoint solutions. The counts from the 28 two-way tests are

| Endpoint | Fails on pure | Fails on prescribed reverse | Fails on another one-$Z$ | Remains feasible |
|---|---:|---:|---:|---:|
| Row | 28 | 0 | 0 | 0 |
| Column | 5 | 0 | 14 | 9 |

The nine successes include the full remaining incident list, with three independent constraints. Each failure happens on a fourth independent row. For example, on the first board the marked pair is $(0,2,4,4)$ against $(0,4,1,2)$. At the reverse column $(1,2)$ the first three independent equations, after dividing the stored rows by four, are
\[
  (-1,-1,1,1),\quad (1,-1,1,-1),\quad (1,-1,-1,1),
\]
with targets all one. The second address alone, at weight $-1$, serves all three. The other three addresses together at weights $(1,1,1)$ serve the same demands. The prescribed reverse adds no independent condition. But the one-$Z$ cell $(3,2,1,2)$ requires the negated sum to equal minus one. Now the only scalar answer has entries $(1,-1,1,1)/2$. Each nonzero entry would have to be that multiple of the two-dimensional identity. The corrected reverse does not cure the next obligation. This is a return from local price to the actual incidence geometry.

There are many more obligations than the chosen pair. Group the one-$Z$ cells by their common denominator component and ordered numerator components. In each reversed pair of lists at least the shorter list's length of readings must depart from one. If both numerator components coincide, every cell in the list must depart, since $x^2+4x-1$ has no rational root. The lists used in the sum are disjoint. The resulting lower bounds over the 28 masks range from **16 to 50** changed cells with all pure equations fixed. The displayed calibration gives between **112 and 141** changes, all one-$Z$ cells with sign minus one. Every doubly mixed target stays at one. These counts are changes of requested scalar values under the common pure equations. They are separate from deleting an entire group, which also deletes pure equations.

## Using the same table to purchase a date

A one-hot stock pair $(x,y)$ is read by $Z$ after independently interchanging either pair of labels. Calibrate so that the question indexed by $t=00,01,10,11$ returns plus one exactly on $t$ and minus one elsewhere. Each costs one even on a predictable reply. The unchanged table singles out $01$. Hold the date labels when reading, then in a second test withhold the order, allowing either orientation of the same pair simultaneously for **all** questions. All sixteen fixed menus are checked. The prices below concern reading those two facts as a joint question, with both already present. They leave the execution costs unchanged.

* On [506](campaign61_choicesquotes.md), take the two live debt indicators at 57, 85. Equivalently test whether their following occurrences are 92 and 116 respectively, in place of 97 and 121. The nine lists of four script prices have the form $p,p+1,p+1,p+1$ in binary order. To quote this price, either ask just $00$ or include all three other questions. The same menus work with order forgotten. Full audit of the two flags takes any three distinct questions. It is impossible without their order.
* On [538](campaign60_choicesstock.md#does-the-calibration-travel-across-the-three-anchors), take the two indicators for a positive live term $(19,*,47)$ at dates four and six. Among the 34 actual returns there are seventeen $01$ with negative correction, seventeen $10$ with positive correction. Either $01$ or $10$ alone suffices. No menu survives erasing the time labels on those dates.
* The cheapest common fixed menu has **two questions**, $00$ and one of $01,10$, with the client given. Reversing the second calibration buys the missing 506 price but loses the 538 decision. A single physical table with its original marking cannot realize both.

A different choice of dates changes the answer. Use $(27,*,47)$ at three and seven and the original $(19,*,47)$ at four and six. Retain all other rules.

| Earlier and later dates | Sufficient single question | With order lost |
|---|---|---|
| 3, 4 | 10 | Impossible |
| 3, 6 | 11 | 11 |
| 3, 7 | None even with four | Impossible |
| 4, 6 | 01 or 10 | Impossible |
| 4, 7 | 11 | 11 |
| 6, 7 | 01 | Impossible |

The pair 3, 7 has eleven returns of **each** sign with answer $11$. At 3, 6 the $11$ event equals the negative correction. At 4, 7 it equals the positive correction. Thus on either of those date pairs a common two-question menu $00,11$ even survives loss of order. An unnamed **single surviving** indicator under erasure remains a different experiment.

Ask next whether a single prepaid reversal of a local sign at 506 can be implemented on its original script before the second debt exists. In the opposite direction pick a dated correction from 538 before fixing the pair of pure numerator components on the two pentagons. Test its price against the very next independent matrix obligation, including all earlier constraints.
