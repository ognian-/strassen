# Fourteen decisions in a shorter time window

Use the [joint one-error rules](campaign56_paidlength.md) for the other two [installed games](campaign55_stopaddress.md). New interrogation trees save up to **two** on the fourteen-decision task, even with no change in header width. Exposing the header can remove the improvement at a fixed width. The following are achievable upper bounds from the displayed books. The [subsequent waiver test](campaign56_waived.md#outcomes) proves the fourteen-decision price of 16 for two lengths, improves two entries on six decisions and updates the fee thresholds.

| Counts | LV reliable, $b=0,1,2,3$ | Here, reliable | Here, exposed, $b=0,\ldots,5$ |
|---|---|---|---|
| 4,2,2 | 19, 18, 17, 16 | 19, 16, 15, 14 | 19, 19, 16, 16, 15, 14 |
| 3,3,2 | 18, 17, 16, 15 | 18, 17, 16, 15 | 18, 18, 17, 17, 16, 15 |

The widths here count bits reserved for the length. The numbers are worst actual interrogation plus payload. Reusing the last price is allowed at every larger width. Add $\lambda b$ to get the fee-bearing lines. For the least available bills, the positive breakpoints from low fee to high are

* $4,2,2$ reliable uses widths $3,1,0$ with ties at $1,3$, also width 2 at the first tie.
* $4,2,2$ exposed uses $5,2,0$ with ties at $2/3,3/2$.
* $3,3,2$ reliable uses $3,0$ with all four columns tying at 1.
* $3,3,2$ exposed uses $5,0$ with a tie at $3/5$.

Any adaptive solution costs at least 13 before header fees, by the [deepest unresolved question argument](campaign56_paidlength.md#why-the-books-suffice-including-a-damaged-stop-signal) and both LIV depth bounds of 12. Both fixed-length columns are sharp by the protected payload requirements at lengths 7 and 6 respectively. One exposed header bit gives exactly the fixed-length cost. Therefore the first and fourth best displayed positive-width prices imply that fixed length is already beaten below fees 3 and $3/5$ respectively. Fixed length must be optimal at fees at least 6 and $5/2$ respectively by the 13 bound. This brackets genuine transitions even where there may be a further undetected winner.

## Which paths pay first?

Run the [same interrogation recurrence](campaign56_paidlength.md#exact-deadline-tests) with a different protected and post-lie length for each terminal decision. Each line in the [tree file](fiftysix/_largequeries.txt) gives the instance name, cap, protected widths, post-lie widths, and a tree in preorder. Uppercase A through Z then 0 and 1 designate equality queries 0 through 27 with no and yes children, lower-case letters are terminal decisions beginning at zero. The [ledger](../artifacts/campaign56/bookbounds.json) replays every permitted single error and the clean request. Every leaf reachable honestly uses a protected word, even on a path reaching it by a lie. The [implementation](fiftysix/bookbounds.py) also reinstalls all four LV options per game and exposes their headers.

The first $4,2,2$ tree reserves seven bits on honest leaves but allows four after a certified lie. Thus truthful clients reach a decision by depth nine while damaged clients can take twelve. With two exposed header bits, use 00 for seven and 11 for four. If the header is corrupted the payload is necessarily long, and a received 11 still certifies the short length. The third tree makes three different truthful reservations and uses all four short lengths zero through three after a certified lie. The seven lengths fit in three reliable header bits. Five exposed bits suffice for the three protected lengths and four spent-only addresses.

On $3,3,2$ the same new tree supports two prices. With a single protected width of six and four after the lie, an exposed header of two bits suffices for 17. Giving two decisions four protected bits and the other four five, with three after the lie, attains 16 on four exposed bits. Thus even a tree that fails to improve the reliable joint envelope can be useful under damaged stopping information. In reverse it is worth pricing a common-prefix plan again at a different disclosure rule before discarding it.

A search varying protected profiles and exact targeted deadlines also rejected several individual books. These tests do not exclude every shorter adaptive policy. The reproducible panel retains the constructive certificates, the installed controls and the depth lower bound. The larger global exclusion remains a separate search, with a much larger space of ordered length assignments than on the two four-plus-four games.
