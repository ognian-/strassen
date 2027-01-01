# When one date tag and one value can both be wrong

[Prediction](campaign65_choicesforecast.md) · [Intact tariffs](campaign64_choicestriple.md#the-exact-copy-tariff-with-one-surviving-date-class) · [Counts and signs](sixtyfive/choicestags.py) · [Witnesses and exclusions](../artifacts/campaign65/choicestags.json)

Keep the actual two 506 quote instructions and every one of the marked 538 returns. All four dates are used. Choose a polarity for each individual copy. A tagged date places a one on **all** its copies and the remaining dates place a zero. The receiver obtains an unordered multiset of pairs of bits. Allow one wrong membership bit and up to $e\ge1$ wrong measured values, on possibly different copies. There are no withdrawals in this comparison. Write $k=2e+1$.

| Receipt | $k=3$ | $k\ge5$ |
|---|---:|---:|
| Ordered, first half together | 6 | $2k$ |
| One missing tag, first half together | 6 | $2k$ |
| One wrong tag, first half together | **7** | **$2k$** |
| One missing tag, first date alone before deciding $a$ | 7 | $2k+1$ |
| One wrong tag, first date alone before deciding $a$ | **8** | **$2k+2$** |
| All tags absent, price | 8 | $2k+2$ |
| All tags absent, audit | 9 | $3k$ |

The tagged answers serve the audit as well as the price. Each of the $n$ copies also pays one membership bit in the tagged models. With one visibly missing tag the original class size determines the lost value. That conclusion requires known counts, which is why the comparison changes only the tag error in this experiment.

## The exact distance after one tag error

Let $x,y$ be the differences of one-counts between two candidate words in the tagged and untagged classes. Both words have the same original class sizes. The minimum mismatch count after the allowed tag changes and a pairing within observed classes is
\[
                    \max\{|x+y|,\ |x|+|y|-2\}.
\]
The two explanations must have the same received tag count. If changed, their tags therefore move in the same direction. This shifts at most one unit of the difference from one class to the other. When $x,y$ have opposite signs this reduction by two is attained by moving a one in one explanation and a zero in the other. In every other case the total difference is already sharp. Align equal values within each resulting class. Any at most $2e$ outstanding mismatches can be split between the value errors in the two explanations. The distance above must therefore be at least $k$ for every required distinction.

Use signed counts $c_i$ of positive copies minus negative ones. The old differences are $aabb$ for 506 (apply the appropriate difference of two words), and $(-\delta,1,-1,\epsilon)$ for 538 up to reversal, $\delta,\epsilon\in\{0,1\}$. Every individual copy contributes its signed difference whether or not its tag is later changed. The first-half decision uses only that prefix of the same installed scheme.

## Upper and lower prices

Each half needs at least $k$ copies to distinguish the zero quote from one changed coordinate. For $k\ge4$ with the first half together take
\[
                     (1,k-1,-(k-1),-1)
\]
and tag date one, numbering from zero. On 506 a change of only one coordinate has total difference $k$, and opposing changes of the two coordinates have total difference $2k$. Equal changes give class distance $2(k-1)$ before tag damage. On 538 the total difference is at least $2k-4$. This proves the bound, including advance recovery of $a$. At three use $(1,2,-3,-1)$ tagged at one instead. Six would force each half to have three copies and the two signed counts in each half to have the same polarity, by the distance on individual changes. The small exclusion checks all splits, signs and tagged addresses. It permits even a mixed-polarity pair summing to zero before applying the half test.

If the first date alone has to decide $a$, buy at least $k$ there and another copy on date one. At total $2k+1$ this leaves $k$ copies on the final two dates, with the same polarity there. On 538 consider just $(0,1,-1,0)$ and $(0,1,-1,1)$. The first forces $k-1$ of the $k$ remaining copies to date two, with polarity opposite to the date-one copy. Now the second difference has absolute total $k-1$ and undamaged class distance at most $k+1$. The lower bound survives every choice of date tag. Instead use $(k,1,-k,-1)$ tagged at zero. A 506 change in both coordinates in the same direction yields opposite class differences of magnitude $k$. The other cases meet the total bound. On 538 the untagged difference is $k+1-\epsilon$, with the tagged difference either zero or $-k$. Both choices meet the damaged distance. Date zero repeats the same value $k$ times.

The first positive saving from a tag is therefore a property of the decision time as well as of the physical bits. The [tree experiment](campaign65_choicesfour.md) gets a nonlinear advantage even with perfect identification of the erased positions. Here replacing a flipped class by a visibly absent class gives back the full earlier bound by restoring one count. The two mechanisms require different knowledge about the receipt.
