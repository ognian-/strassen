# The even seats are automatic through 22 boards

[The erasure problem](campaign60_fourteen.md) · [Integer certificates](sixty/fourteen_bounds.py) · [Actual pivots](sixty/fourteen_pivots.py)

Retain $V,C,D$ and the binary corner permutation from [the contract](campaign60_fourteen.md#physical-contract). Suppose **any** collection of at most $D$ distinct clients has already gone to compatible odd addresses. This section does not require their particular distribution over suffixes. Every even address has $C$ seats. For $1\le n\le22$ all $VC$ seats can be filled from the remainder by distinct clients, keeping every extreme client.

This changes the search. With a fixed relabelling one can maximize the opposite assignment without predicting the shape of the remaining requests. The [83-client cut](campaign60_fourteen.md#what-the-actual-tables-serve) shows that the opposite assignment itself still matters.

## A simultaneous extremum for all face dimensions

To use Hall's theorem on the seats take any $s$ corners. We need at least $Cs$ surviving requests meeting them. Any set of seats uses at most all seats of the corners it touches. Each extreme singleton is still available and meets only its own corner. If a resulting filling omits a singleton, put it into one of that corner's seats, displacing a nonsingleton.

Write $w(x)$ for binary digit sum. The greatest number of complete $j$-faces inside $a$ selected corners equals

$$
                   U_j(a)=\sum_{0\le x<a}\binom{w(x)}j .
$$

The first $a$ binary integers attain this for every $j$ simultaneously. A face with largest integer $x$ frees any $j$ of its one positions.

For the converse, a binary interval $[a,a+b)$ with $a\ge b$ has weight multiset dominating that of $[0,b)$ raised by one, under sorted comparison. Without the start restriction it still dominates the unraised weights. Prove the two statements by induction on the ambient number of bits, starting with the empty interval and zero bits. First prove the stronger one. Inside the low half use induction. Inside the high half remove the leading one and use the weaker induction statement. In the crossing case let $m$ be the half size, $t=m-a$ and $u=b-t$. The part $[m,m+u)$ supplies exactly the raised weights for $[0,u)$. The rest is the comparison of $[a,m)$ with $[u,b)$. Complementing the lower bits reverses the weight order, so this is precisely the strong comparison of $[m-b,m-u)$ with $[0,t)$. Here $m-b\ge t$. For the weaker result when $a<b$, cancel the overlap with $[0,b)$. The comparison left is $[b,b+a)$ against $[0,a)$.

Now split the selected corners along a coordinate into parts of sizes $a\ge b$. A crossing $j$-face requires the same $(j-1)$-face on both sides. By induction on dimension the total is at most $U_j(a)+U_j(b)+U_{j-1}(b)$. Pascal addition and the interval comparison bound this by $U_j(a+b)$, with $U_{-1}=0$.

For $B_h(k)=\sum_{j=0}^k\binom hj$ use zero when $k<0$. Complement the unselected vertices. The **least** number of requests of dimension through $k$ hitting the $s$ corners is then

$$
 T_k(s)=\sum_{x=0}^{s-1}B_{n-w(x)}(k),\qquad
 T_k(2^i)=\sum_{j=0}^i\binom ij B_{n-j}(k).
$$

On each interval $[2^i,2^{i+1}]$ the graph lies above the chord of its endpoints. Indeed $T_k(2^i+t)-T_k(2^i)$ is the sum of the first $t$ values of $B_{n-1-w(x)}(k)$ on the $i$-bit cube. Their average is at least the full average. Draw a uniform integer less than $t$ by revealing its bits from the top. Given the earlier bits, a one at the next position is at most as likely as a zero, by flipping it down. Coupling to fair bits with the same uniform draws gives coordinatewise domination by the full cube. The endpoint $t=0$ is immediate.

## How many of those requests could already be gone?

The least possible hull dimension at an odd address is $d=\lceil\log_2(n+1)\rceil$. At dimension through $k$, the total number removed globally cannot exceed

$$
 G_k=\min\{D,\ 2^n B_{n-d}(k-d)\}.
$$

For a bound local to a fixed physical corner $x$, let $j$ be the dimension of the smallest face containing both $x$ and the neighbourhood of an odd address. If $j\le h$ put both inside an $h$-face. At least $n+1-2^h+B_h(a)$ of its actual neighbourhood labels have distance at most $a$ from $x$, since the $h$-face has only $2^h-B_h(a)$ places farther away. Every physical label can occur in just $n+1$ address neighbourhoods. It follows that the number with $j\le h$ is bounded by

$$
 L_h=\min\left(2^n,\min_{0\le a\le h}
 \left\lfloor\frac{(n+1)B_n(a)}{n+1-2^h+B_h(a)}\right\rfloor\right).
$$

Use only positive denominators and set $L_h=0$ below $d$. For a neighbourhood with actual parameter $j$, the number of eligible requests through $k$ also containing $x$ is $B_{n-j}(k-j)$. This decreases weakly in $j$, so summation by parts gives the following local upper bound per corner.

$$
               R_k=\sum_{j=d}^k(L_j-L_{j-1})B_{n-j}(k-j).
$$

The [integer check](sixty/fourteen_bounds.py) chooses one $k$ and one deduction, either $G_k$ or $sR_k$, for each dyadic interval. It checks $T_k(s)$ minus that deduction is at least $Cs$ at both ends. The same choice works everywhere inside by the chord inequality. The archive gives both endpoint margins for every interval.

| At fourteen, range of $i$ for $2^i\le s\le2^{i+1}$ | Through dimension | Deduction | Smallest endpoint margin |
|---|---:|---|---:|
| 0–4 | 3 | zero | 214 |
| 5–8 | 4 | $56s$ | 12,698 |
| 9 | 4 | 16,384 | 31,616 |
| 10–11 | 5 | 180,224 | 72,960 |
| 12 | 7 | 588,665 | 282,503 |
| 13 | 14 | 588,665 | 0 |

All sizes one through 22 pass. At 23 the first misses of **this test** occur for $i=13,20,21$. The test uses an independent upper bound on prior purchases. It does not construct an adverse purchase list there.

## Independent groups of boards

Delete the parity position on each address class. Split the remaining positions into two nonempty groups of sizes $a,b$ and use a product of two independent permutations as the labelling, with a matching split of physical axes. We allow permutation of axes. Each projected closed neighbourhood varies in one group or in the other, so its physical hull is the Cartesian product of the two individual hulls. Thus the number of distinct requests eligible for any odd address also multiplies. No component is being promised its own paid suffix.

In a group of size $m$ put $r=\lceil\log_2(m+1)\rceil$. Even with every odd word available, a count by dimension gives the upper bound

$$
 W(m)=\sum_{k=r}^m\min\!\left\{2^{m-k}\binom mk,\ 2^m\binom{m-r}{k-r}\right\}.
$$

At seven boards the possible products $W(a)W(7-a)$ through the midpoint are $137,43,63$, all below 139. At fourteen they are $466643,131313,266077,105201,144609,114121,257049$, all below 588,665. The count-optimal totals of thirteen at seven and the proposed 24 at fourteen therefore cannot use any such independent split. The larger totals 14 and 25 always suffice. At twelve the singleton split has upper bound 38,011 against 7,153 required. The next experiment realizes a saving.

## One undisclosed change of axes

At twelve use a product of the identity on one board and a permutation on the other eleven. Take the 128 odd twelve-bit words with XOR of the occupied positions $1,\ldots,12$ equal to zero. There are five independent equations including parity. Distinct chosen words differ at four or more positions. Drop position twelve to get disjoint closed balls of size twelve in eleven dimensions.

Partition the eleven-dimensional physical cube into 128 four-faces by seven binary tests on each path. Map each ball into twelve of its face's sixteen corners. Complete the bijection arbitrarily. Twelve corners already span the four-face. In the projected twelve-board address cube use those 128 centres with the extra singleton coordinate fixed at zero. The hull now frees the singleton as well, since the extra neighbour obtained by flipping just that bit is present. Every one of these words admits exactly $2^7=128$ requests. This is precisely the suffix capacity. With these chosen odd words the available union is attainable by assigning each eligible client to any compatible word.

The [script](sixty/fourteen_pivots.py) starts the [axis generator](sixty/fourteen_faces.py) at one. Take the zero branch first. The initial union has 6,872 requests. In lexicographic order of leaf pairs seek parallel four-faces differing on just one fixed axis. The two faces fill a five-face. Repartition by another, formerly free axis, trying axes in increasing order and keeping the first strict increase. Each change preserves the full partition and the physical balls assigned to the named leaves. After 70 accepted changes the union is 7,383. At 7,153 the common-parity theorem gives all $3^{12}$ clients with 21 total bits.

| Completed pivots | Changed leaves, zero-based | New test | Lost | Gained | Eligible clients |
|---:|---|---:|---:|---:|---:|
| 30 | 82, 83 | 6 | 57 | 63 | 7,144 |
| 31 | 84, 85 | 9 | 69 | 84 | 7,159 |
| 32 | 86, 87 | 3 | 61 | 69 | 7,167 |

Thus pivot 31 is the first saving **along this sequence with those 128 words**. The success after it is also a success for the unrestricted twelve-board cost. Its predecessor only excludes that particular installation.

Now require a batch of clients going to those odd words to be reserved before learning if the table has completed 31 or 32 pivots. Reveal the table before normal transmission and before choosing the even assignment. Both tables separately work at 21 bits. The two lists have just $7159-61=7098$ clients in common. This is 55 too few even if the addresses within the odd list can be assigned after disclosure. If the addresses too must be reserved early, all 7,098 are still attainable. Any client common to the two lists either contains an unchanged leaf or contains one old and one new leaf from the changed pair. The latter span their whole five-face, so either changed address works at both dates. There is no seat overflow.

Consequently one bit identifying the table before the reservation is sufficient and necessary to keep the ordinary transmission at 21 bits. At 22 transmission bits no early reservation information is needed, since the even class can then handle all clients. Among adjacent changes after the first saving, the same loss of feasibility occurs exactly at pivots 32 through 36, counting from one. The [independent check](../test_composition60_fourteen.py) recomputes both client sets directly around the first crossing.
