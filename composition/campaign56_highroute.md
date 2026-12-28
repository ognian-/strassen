# The extra swap has a deadline

[Forecasts](fiftysix/high_plan.md) · [Physical model](campaign56_itinerary.md) · [Recovery](fiftysix/highroute.py) · [Exclusion and census](fiftysix/_highroute.cpp) · [Data](../artifacts/campaign56/highroute.json) · [Tests](../test_composition56_highroute.py)

Start at the identity on sixteen sites. Record the signed reading of the eight labels immediately following each swap position, in cyclic order. Swap positions themselves are on a line, numbered 0 through 14. The cap bounds the inversion count at every step. This is open service with no return. We require recovery of all thirty signed coordinates in the [LV basis](campaign55_oddmotion.md). A rational observer needs a full rank matrix. An integral observer needs the rows to generate the entire integer lattice. This is a question about linear reconstruction on that lattice. Possible populations can have further restrictions.

## An arithmetic gap that opens and closes

| Cap | Rational swaps | Integral swaps |
|---:|---:|---:|
| 10 | 34–44 | 34–44 |
| 11 | 34–37 | 34–37 |
| 12 | 34 | 34 |
| 13 | 32 | 33 |
| 14 or higher | 32 | 32 |

The upper bounds are actual schedules. At eleven the [return study](campaign56_homeward.md) improves the first 38-move witness to 37. For each integer upper bound the archive records a list of thirty **indices of readings**, starting at zero, with determinant of magnitude one. At thirteen, `FIRST` has 32 swaps. Only readings 1 and 3, counting from one, vanish. The other thirty have determinant of magnitude two. The unique nonzero binary column they annihilate has ones in coordinates

$$12,13,16,19,22,27,28,29$$

counting from one. The rows generate precisely the subgroup of vectors pairing evenly with this column. Pairing oddly is therefore necessary and sufficient for **one more reading** to remove the defect.

We excluded 31 moves even at cap 31, which permits every such route. The cap twelve exclusion at 33 applies also at ten and eleven since full visibility starts at nine. A binary search at thirteen excludes all 32-move integral routes, even those which might achieve index one by combining several minors. A binary upper bound alone would not prove integrality.

## Why the enumeration covers every shortest physical record

First allow periodic adjacent swaps on the infinite line with period sixteen, as in the [movement proof](campaign56_itinerary.md). This adds one gate at the seam. The ordinary line embeds by avoiding it. Rotate positions and labels together so the first crossing is zero. This preserves affine inversion length and transforms the signed readings by the corresponding symmetry. A complementary window has the same row for eight pairs. The search tracks the sixteen lifted labels, the eight half-window masks and a stack of pivots. It uses no graph cache, distance relaxation or assumed movement optimum. Subtract the missing rank from the remaining budget. If the difference is zero, every further move must add a pivot. A branch limit returns a distinct status and fails verification.

The only order reduction after that first crossing uses **legal** adjacent interchanges. Swaps commute if their edges are disjoint and their positions differ modulo eight. Each affects neither boundary of the other's window. They have independent up and down signs. When two adjacent steps exchange, with original levels $a,b,c$, the alternative middle level is $a+c-b$. Test the cap there. In the search, temporarily skip a generator already tried earlier at an ancestor only while it commutes with every intervening step and stays legal immediately after **every** intermediate prefix. Its later occurrence can then slide back one step at a time. The resulting word has the same multiset of rows and arrives at the same order. It is earlier in traversal order. The first successful word in a component under these exchanges cannot be skipped. For a shortest solution reaching full rank earlier is impossible by the independent length exclusion.

At cap thirteen and price 32 this search visits 710,420 prefixes and emits eight representatives. Keeping the first crossing fixed, close the eight under **all** adjacent interchanges of the specified kind that obey the cap. The result has 384 distinct normalized words. Every one omits seven of the sixteen gate positions. Each omitted position gives one way to place the actual seam. For a seam at $s$ replace every crossing $i$ by $i-1-s$ modulo sixteen. The new first crossing recovers $s$, so this counts each physical word once. Conversely a shortest physical word gives a normalized word together with its unused seam and must occur. The result is **2,688 physical words**, with their actual initial cut and time order. No reflection or time reversal quotient is taken.

## The price of one missing reading

All these words have **the very same set of thirty nonzero answers up to sign**. The first-level census checks the unsigned row set at every physical cut. On each representative two dates are blank. The allowed exchanges and rotations preserve this count. There are 49 distinct repairing menu entries up to sign. A detector can therefore be specified without knowing either the word or the wall.

The least cost for a repairing mask from the identity is six. One such window has labels $\{0,1,3,5,6,7,8,10\}$ reached by $1,0,3,2,1,9$. To price a free choice of angular origin, minimize the sorted displacement to an interval over all representatives as in the [LV comparison](campaign55_oddmotion.md). A cut across a window is covered by its complement. With a free return of the entire permutation to the identity, the extra journey to this first odd pairing would thus cost six. Keeping the terminal order instead costs only two. This compares two specified starting conditions for a new trip.

## When must the observer know the arithmetic?

For every physical word replay all rows and recover the binary kernel. Check a determinant of magnitude two, then search legal terminal continuations by breadth first search until the first odd pairing. All paths to the same order before the first hit can be merged because every intervening answer already lies in the old index-two subgroup. The forecast of immediate repair failed. Each of the 2,688 records needs exactly **two** further swaps. On `FIRST`, swaps 2 then 3 suffice. Testing all 495 choices of one insertion into this record also fails if every old signed answer must stay unchanged in sequence.

For a service \(\mathbb Q\) costing 32 or a service \(\mathbb Z\) costing 33, the latest common disclosure date is **28**. At date 32 the repair result suffices. At each earlier date keep the exact order and set of signed answers. Erasure is excluded here, so multiplicity does not affect a suffix. There are fourteen distinct such states at each of dates 31, 30, 29 and 28. From each try every legal suffix within the 33-move budget, cutting only when there are more missing binary pivots than steps. At 31, 30 and 29 there is no binary completion. At 28, for each state the first binary hit supplies a minor of magnitude one. The first 28 swaps of `FIRST` followed by

$$4,\ 3,\ 1,\ 2,\ 10$$

give one example. Thus even a client who picked the 32-move rational optimum in advance may switch services at date 28. Later disclosure costs exactly one move in worst-case excess through date 32. The lower bound is failure at the two original prices. For the upper bound finish the original rational path, then repair if requested.

## Limits

Among the trial runs, a direct census without interchange reduction stopped at fifty million visited prefixes. The complete census with expansion above supersedes its partial list. Exploratory price-34 searches at ten stopped after eighteen million rational and twenty-five million binary prefixes. The movement intervals here use only exhaustive exclusions and certified witnesses. None of these open words prices a mandatory return or deletion of a stored answer.
