# LXI · A binary record cannot track the parabola with bounded overhead

[Hidden calibrations](campaign61_fibres.md) · [Predictions](sixtyone/fibres.md) · [Census](../artifacts/campaign61/fibres.json)

The fixed-date calibration price for the quadratic law over $\mathbb Z/p^e$ is
\[
 Q_e=p^{\lfloor e/2\rfloor}
 \begin{cases}1&e\ \text{even},\\ \lceil p/2\rceil&e\ \text{odd}.\end{cases}
\]
The optimum partitions can be chosen to refine each other forever. For odd $p$ **any** append-only fixed-width binary schedule for affine decoding pays an unbounded excess over the best widths at the individual dates. This holds even with complete advance information, arbitrary nonoptimal partitions, secants through different branches, and a redesigned decoder at every prefix. The optimum worst excess through date $2n$ is $\Theta_p(\log(n+1))$ as $n$ grows, even if the upper construction learns only the current residue at each date. With a nonlinear decoder all these message costs vanish.

## Two points pin a line only over a field

An admissible set is contained in the roots of $a^2-ma-b=0$ modulo $p^e$. If two roots have minimum difference valuation $s<e/2$, subtracting the equations gives $m\equiv a+a'\bmod p^{e-s}$. The monic quadratic splits exactly as $(X-a)(X-(m-a))$ over the ring, with factor roots at distance of valuation $s$. All roots are in two balls of depth $e-s$, since one distance valuation is at most $s$. Otherwise they are in one ball of depth $\lceil e/2\rceil$. A depth-$k$ ball means a fixed residue modulo $p^k$.

For $e=2k$ either case allows at most $p^k$ points. Every depth-$k$ ball has its tangent line. At $e=2k+1$ group the $p^{k}$ depth-$k$ parents into their own $p$ children each. A line internal to one parent hits at most two children, any desired pair by taking a secant through representatives, or a singleton by a tangent. Here and below a line can be assigned a subset of its roots. A line crossing parents has at most $2p^{k-1}$ points in total. With $j<\lceil p/2\rceil$ internal lines a parent leaves at least $(\lceil p/2\rceil-j)p^k$ uncovered. Adding deficits proves the lower bound even with cross-parent lines. For $k=0$ crossing is impossible. Choosing pairs and then naming their individual children gives the nested optimal partitions.

**Implementation distinction.** A law-specific instruction is fixed before the data. A nonlinear decoder can instead use the product $ua$ once $u$ is known. A late *data-dependent* instruction could do the same, which changes the model. The prices below assume fresh arbitrary data at each new precision. Earlier samples can always have been identically zero. We charge binary prefix capacity, without using the choice of a sending date or a variable length to signal anything.

## First obstruction at three

For $p=3$, dates 1 through 6 have prices $2,3,6,9,18,27$ and widths $1,2,3,4,5,5$. Pair and split each three-way branch in two bits. This attains the widths through date five and costs one extra bit at six. It only needs the next ternary digit when that digit first enters the cost. The strategy also works if all digits through current precision are available.

Even complete knowledge of the final residue cannot attain all six widths. At date two a prefix can cover one whole first-digit class or two second-digit points in distinct classes. Enlarge to one of these 30 maximal supports. Four such supports covering all nine points always leave a first-digit class meeting only **one** prefix. Indeed with three full classes the fourth support touches at most two. If a class has no full support, it needs three cross supports, each contributing one point to it. This leaves just three further incidences from them and at most one full class for the other six points, forcing an isolated class. The [exhaustion](sixtyone/fibres.py) checks all 48 covering multisets. Splitting any point across several prefixes in anticipation cannot remove this isolation. The isolated first digit has $3^5$ lifts at date six. Each final line covers at most $3^3$. Its unique two-bit prefix has only eight extensions. Nine are necessary. A rewritable fixed-width register escapes the obstruction by reusing the optimal codebook at each date.


## A finite bound forcing logarithmic overhead at every odd prime

Allow prefixes to split a calibration in arbitrarily many ways and to mix branches. Keep only the even dates $2k$ up to $2n$. Let $b_k$ be the number of bits written by then and $D$ the maximum of $2^{b_k}/p^k$. Each ratio is at least one. We will prove
\[
                        n\le O_p(D^{17}\log(2D)).
\]
In particular the worst additive excess over the separately rounded widths grows at least as $(1/17-o(1))\log_2 n$. The constant need not be sharp.

Give the calibration $a\bmod p^{2n}$ uniform probability, and allow even a randomized choice of the whole binary record provided every pair of positive probability works. Let $\mu$ be the fair-coin measure on length-$b_n$ words. Write $f_k$ on a length-$b_k$ prefix for its actual probability times $2^{b_k}$. The even-date root bound implies $0\le f_k\le D$. These are successive conditional averages relative to $\mu$. Thus for any increasing subsequence, the squared $L^2(\mu)$ norms of successive differences sum to at most $\int f_n^2\,d\mu\le D$ by orthogonality.

Choose $L$ minimal nonnegative with $2D p^{-L-1}<1/4$. For a threshold $\eta\in[1/4,1/2]$, any prefix at date $2(k+L)$ with $f_{k+L}>\eta$ determines a unique depth-$k$ calibration ball. If two supported residues differed before that depth, the crossing bound with $s\le k-1$ would give it probability at most $2p^{k-1-2(k+L)}$, contradicting the threshold.

On the **actual joint distribution** set
\[
       r_k=\mathbf1_{f_{k+L}>\eta}/f_{k+L},\qquad
       g_k=\mathbb E[r_k\mid a\bmod p^k] ,
\]
using zero off the indicated set. Each accepted prefix contributes exactly its fair-coin mass to the weighted law, all in one ball. Consequently
\[
 g_k=p^k 2^{-b_{k+L}}N_k,\quad 0\le g_k\le4,\qquad
 N_k\in\{0,\ldots,\lfloor4Dp^L\rfloor\}.
\]
Here $N_k$ counts accepted prefixes assigned to that ball. Also $\Pr(g_k>0)\ge1/2$ because the rejected prefixes have actual probability at most $\eta$.

Take the smallest $j$ with $p^j>4Dp^L$. Wherever $N_k>0$, equality $g_k=g_{k+j}$ would require
\[
                 2^{b_{k+j+L}-b_{k+L}}N_k=p^jN_{k+j}.
\]
It is impossible by oddness of $p$. The gap is at least $p^k2^{-b_{k+j+L}}\ge1/(Dp^{L+j})$. As $p^L=O_p(D)$ and $p^j=O_p(D^2)$, each such step has $\mathbb E|g_{k+j}-g_k|^2\ge c_p D^{-8}$ for some $c_p>0$, uniformly in the threshold.

There cannot be too many of these steps. Indeed
\[
 \mathbb E|g_{k+j}-g_k|^2
 \le \mathbb E g_{k+j}^2-\mathbb E g_k^2
       +8\,\mathbb E|r_{k+j}-r_k|.
\]
To see this expand the square and test both conditional averages against $g_k$. Average this inequality over a uniform threshold on $[1/4,1/2]$. The last expectation without its factor 8 averages to at most $8\|f_{k+j+L}-f_{k+L}\|_{L^1(\mu)}$. In detail let $x,y$ be the old and new densities on a fine prefix. Multiply the absolute difference of thresholded reciprocals by $y$ to pass to $\mu$. When both pass it is at most $4|x-y|$. When just one passes it is at most one, with threshold probability at most $4|x-y|$. Otherwise it vanishes.

Sum along $k=1,1+j,\ldots$ through $n-L$, with $m$ steps. Orthogonality and Cauchy–Schwarz give
\[
                 m c_p D^{-8}\le16+64\sqrt{mD}.
\]
Hence $m=O_p(D^{17})$ and the stated bound follows. This argument imposes no advance-information restriction. At two, an additional bit for each even step suffices, as the same parent fits one line at the intervening odd step.

## Matching order with only current precision

There are two natural meanings of online. If the sender only knows $a\bmod p^k$ at date $2k$, a deterministic record through that date is constant on every depth-$k$ ball. Different balls require different records by capacity. Every old prefix needs at least $p$ extensions two dates later. At odd $p$ this costs at least $\lceil\log_2 p\rceil$ new bits each time and has linear overhead. Sending each digit in full at the preceding odd date realizes that increment when the digit becomes available then.

If the sender knows $a\bmod p^e$ at date $e$, the **extra digits that the decoder does not yet need** permit a logarithmic overhead. We give a construction. For a fixed number $K$ of initial digits send the digits in full, digit $i$ at date $2i-1$. Order the remaining low-to-high digits lexicographically, so fixing the first $t$ of them gives a depth-$t$ interval. At date $2(K+t)-1$ the sender knows $d_t=K+2t-1$ remaining digits. Give the suffix of the binary record total width
\[
 B_0=0,\qquad B_t=\lceil t\log_2 p+2\log_2(t+1)+3\rceil,\quad t\ge1 .
\]
We will make its prefix identify the depth-$t$ interval. A tangent at a representative serves both dates $2(K+t)-1,2(K+t)$.


Charge an interval its uniform mass plus a toll of $2^{1-B_j}$ at each interior cut where two neighbouring depth-$j$ intervals first separate at depth $j$. Count each cut just once. The toll is released when the interval is split there. The whole charge is at most $1+2\sum_{j\ge1}p^j 2^{-B_j}<3/2$. By counting finer cuts, any depth-$d$ interval has charge at most $2p^{-d}$. Capacity at stage $t$ per prefix is $\gamma_t 2^{-B_t}$ where
\[
            \gamma_0=3/2,\qquad
            \gamma_t=\gamma_{t-1}+2^{B_t+1}p^{-d_t}.
\]
Choose $K$ so the increments sum to less than $1/2$, possible by geometric decay. The toll at a depth-$t$ cut therefore covers one new capacity.

Each parent is split greedily from the left, taking whole depth-$d_t$ intervals up to the new capacity and never crossing a depth-$t$ cut. A single such small interval fits by the increment formula. With each nonfinal piece charge the following cut as well. If a digit change forced the cut, its toll alone pays the new capacity. Otherwise including one more interval would have exceeded capacity, so the piece plus cut costs at least
\[
             \gamma_t 2^{-B_t}-2p^{-d_t}=\gamma_{t-1}2^{-B_t}.
\]
Consequently at most $2^{B_t-B_{t-1}}$ pieces are needed. Assign them distinct extensions of the binary prefix. Since old boundaries are also boundaries at depth $d_t$, the current residue determines the new prefix. These choices can be prepared for any finite horizon by charging only cuts through the finest depth used. This is a fixed-width, append-only schedule with at most $2\log_2(n+1)+O_p(1)$ extra bits through $2n$. The sharp leading coefficient and the minimum sufficient lookahead for a given overhead remain open.


### How many digits actually have to arrive early?

A refinement suggested in review improves the upper coefficient to $1+o(1)$ and needs just logarithmic preview. Use
\[
 B_t=\left\lceil t\log_2 p+\log_2(t+1)+2\log_2\log_2(t+2)+C\right\rceil,\qquad
 d_t=t+K_0+\lceil3\log_p(t+2)\rceil .
\]
Choose $C$ so that $\sum_{t\ge1}2p^t2^{-B_t}<1/2$, possible by the integral test. The uniform bound inside any depth-$d$ ball uses the tail of this same series. Next choose $K_0$ large enough for the increments of $\gamma_t$ to sum to less than $1/2$, since after removing the factor $O_p(2^C p^{-K_0})$ they are bounded by a constant times $\log^2(t+2)/(t+1)^2$. Finally enlarge the initial offset $K$ so that $d_t\le K+2t-1$ always. All greedy cuts remain legal. Only $O_p(\log(t+2))$ digits beyond the current ball have to be known, even though the newly required answer depends on just one new digit every two dates.
