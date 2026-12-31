# Seven bits with free stopping

[Question](campaign60_observations.md) · [Tariff proof](sixty/observations_surface.py) and [cells](../artifacts/campaign60/observations_surface.json) · [Placement](sixty/observations_paths.py) and [replays](../artifacts/campaign60/observations_paths.json)

## The full surface

In the [six-bit contract](campaign59_lastcut.md#closing-the-six-bit-surface) increase the number of input bits to seven. Write $p$ for a protected answer, $u$ for an ordinary answer, $a$ for the charge per unit of diameter. Any Boolean question is allowed and there is at most one hostile ordinary reply or flag. Free stopping remains available. For **all nonnegative prices** the exact worst bill is

$$
 \boxed{\min\{7p,\ 7a,\ 11u,\ 4p+2a,\ 7u+2a,\
 \max(10u,\ 4u+\min(4p,p+2a,2u+2a))\}} .
$$

At the previous test $(18,12,17)$ this gives **106** on seven bits. The [six-bit](campaign59_lastcut.md) bill of 100 uses crossed balls. We replay all flags and recalculate all 13 plus 11 archived capacity bounds for that control.

**Upper bound.** The seven-bit binary code whose occupied indices have XOR zero partitions the cube into sixteen unit balls. Its check columns 1 through 7 give dimension four and distance at least three. Columns 1 through 11 similarly send seven bits in eleven ordinary answers. Interpret flags as zero. Besides stopping or reading every bit with protection, one can send the exact eleven-answer code, or name the ball with four protected or seven ordinary answers and guess its centre. Guessing a unit ball costs $2a$.

For the last offer use three ordinary questions to name one of eight pairs of balls. Ask ordinarily whether that receipt is right. On yes, choose four protected questions to name one of sixteen inputs or one protected question to name the ball. On no the error is spent. The received pair and its three neighbours contain exactly 64 words so six ordinary answers suffice. This gives the first two options inside the inner minimum.

For the third option name a single ball $R$ by four ordinary bits. At the receipt the 32 members of the four adjacent balls form the spent list $T$. Choose eight of these as $E$. Ask ordinarily whether the word belongs to $R\cup E$. On no, all 32 candidates in $R\cup(T\setminus E)$ are spent. On yes ask ordinarily whether the word belongs to $R$. Affirmation permits guessing the centre. Otherwise the sixteen words of $R\cup E$ are spent. Ordinary indices after either rejection finish by answer ten. All six nontrivial policies are checked at every public transcript including each flag and flip.

**The missing stopping inequality.** A provisional population test at $(35,20,28)$ allowed 150 clean inputs for cost strictly below 196. It permitted a diameter-five leaf of size 63. Sharpening this to **44** lowers capacity to 120 and suffices globally.

For a family of diameter at most $d$ on $n$ bits use the following elementary compression proof. Shift each coordinate down whenever its lower mate is absent. A newly excessive distance could arise only against a retained upper point, whose lower mate was already present and would give the same violation before shifting. Similarly shift occupied indices left by any pair $i<j$, changing $01$ to $10$ where the new point is absent. Only a retained $01$ can give a new violation, again excluded by its old mate. Repeat both operations to stability, decreasing the sum of occupied indices. The family is now hereditary and left shifted.

Delete the last index. The subfamily formerly containing it has diameter at most $d-2$. Otherwise remove common indices from a violating pair by heredity, obtaining disjoint lower projections whose sizes sum to at least $d-1$. The sum is at most $d-1$ since we could drop the last index from just one member, so some smaller index is unused when $d<n$. Shift the last index of the other member there while retaining the last index of its partner. Distance exceeds $d$. Thus a capacity bound obeys $M(n,d)=M(n-1,d)+M(n-1,d-2)$ down to $M(n,n-1)=2^{n-1}$ by antipodes and zero at negative diameter. This gives $1,2,8,14,29,44,64$ on seven bits.

**Two polyhedra suffice.** Normalize by the least offer and cap the normalized coordinates $P,U,A$ at one. Linear tests against one are preserved. In addition to $7P,7A,11U,4P+2A,7U+2A\ge1$, require either $10U\ge1$ or all of $4U+4P,4U+P+2A,6U+2A\ge1$. The two closed polyhedra have 12 and 15 vertices. For each leaf with $i$ protected and $j$ ordinary questions, $0\le i<7,0\le j<11$, allow the largest diameter satisfying $iP+jU+dA<1$ at **any** vertex. This covers every strictly cheaper policy by linearity and even allows different vertices at different leaves.

Use the [population recurrence](fiftysix/firstballs.py). For $x,y$ clean inputs on the two answers and corresponding maximum spent counts $s,t$ after a question, protection admits $s+t$ spent at the parent. An ordinary split requires $s\ge y,t\ge x$ and admits $s+t-x-y$, since opposite clean inputs also occur as spent. Maximize with the stopping capacity. The two relaxed initial clean counts are at most **124 and 122**, both below 128. The homogeneous vertices, permitted diameters and independent replay commands are included. A zero offer is settled directly.


## Where matching loses information

There are no spare points in the perfect partition. Reuse of the old balls is always a solution. To test a **fresh** installation, retire a subset $A$ of old centres, retaining every other old ball untouched. Require a disjoint cover of exactly their former union by the same number of unit balls with new centres. Each old centre is a compulsory anchor. No candidate can see two anchors by minimum distance three. Offer each anchor $c$ the seven potential new centres $c\oplus e_j$, deleting candidates whose balls hit retained balls. Distinct anchors have disjoint menus. Matching asks just for a nonempty menu at each anchor. A full cover needs disjoint footprints as well.

Translating by an old codeword puts zero among the retired centres. For one through seven retirements **no matching exists**. At eight among 6,435 normalized subsets there are **35 matchings**, every menu singleton, and the complementary side also has a unique matching. Only **seven** give disjoint balls on both sides. They flip one common bit at every anchor. The other 28 force the eight new centres into a coordinate three-cube. Their union has size $8+4\cdot8=40$ instead of 64. One failure moves $0,7,25,30,42,45,75,76$ to $8,15,9,14,10,13,11,12$ in order. Even allowing voluntary reuse at a subset of the eight centres cannot produce a partial repair. Any nonempty change would require a matching on the changed subset, hence all eight. If the split is named late the seven successful installations have disjoint new centre sets, the seven different syndrome classes, so preserving the installation requires seven names.

The agreement with [35 and seven at six bits](campaign59_lastcut.md#when-does-a-spare-matching-suffice) hides a second loss. Deleting the seventh coordinate gives eight old centres from the lower slice and the eight old holes from the upper. For the six-bit split with protected lower centres $A_0$ and assigned holes $X$, try retiring the complementary four lower centres and the four lifted $X$. All seven successful splits lift to successes. Only one keeps the same projected assignments on all four holes. The other six change **every** assignment. Among 28 failed packings with a matching only twelve still give a matching at this lift. The other sixteen seven-bit failures have unbalanced slices. Thus the counting agreement does not identify a common physical plan.

**An all-length control.** In any perfect radius-one binary partition of length $n=2^m-1$, a fresh replacement must retire at least $2^{(n-1)/2}$ centres. The difference of the two centre indicators convolved with the unit ball vanishes, so its Walsh spectrum lies at weight $(n+1)/2$ by the multiplier $1+n-2|S|$. Multiplying by the all-bit character gives real multilinear degree $(n-1)/2$. Fixing the variables outside a highest-degree term leaves a nonzero polynomial for every such assignment, hence support at least $2^{(n+1)/2}$. The difference has twice as many points as retirements. The seven-bit threshold realizes equality. This argument bounds covers, while the sharper small matching test came from the menus themselves.

**The price after disclosure.** Start by asking ordinarily which half of the partition contains the input, then with protection whether it lies in the reported half. If so identify its old ball by three protected answers. If not, the opposite 64-word list is now spent. Retire its old centres on this branch. At $p\ge u>0,\ u\le a\le3u/2$ an optimal residual bill is $3u+2a$ for a good split and $6u$ for a failed one. This is a conditional price, separate from the unrestricted surface above.

Indeed, to beat $6u$, any input ending at diameter $d$ uses at most $5-d$ questions. For $d=0,\ldots,5$, the capacities times $2^{5-d}$ are at most $32,32,64,56,58,63$, even with the older loose bound. By Kraft equality a 64-input decision must use full eight-point diameter-two leaves all at depth three. Such a family is a unit ball. Translating one point to zero leaves singles and pairwise intersecting pairs. The pairs form a star or triangle and each singleton belongs to every pair, forcing a full ball at size eight. Thus fresh disjoint coverage is mandatory. The good split uses three ordinary answers there. An exact six-bit index always suffices and bypasses a failed installation. At the old prices the conditional difference is 70 versus 72. Restore the old centres and the same bad split permits 70. All three complete public scripts are replayed on all inputs and flags. The distinction disappears at $2a=3u$.


## Where 35 and seven come from

[Prediction](sixty/observations.md#seven-bits-sent-back-to-longer-hamming-boards) · [Physical checks](sixty/observations_halves.py) · [Longer boards](../artifacts/campaign60/observations_halves.json)

Let $n=2r+1=2^m-1$ with $m\ge3$. At the Walsh lower bound $2^r$ the linear Hamming board has exactly **$n$ successful retirement sets containing zero**. This statement has no constraint on the assigned directions. A separate theorem for mere matchings, under the public restriction below, adds exactly **$n(r+1)$ failures**. At seven bits all 35 old witnesses satisfy the restriction. Their split into seven and 28 follows from these two formulas.

### Equality forces one common direction

Use sign variables and the homogeneous degree-$r$ Walsh polynomial $g$ obtained after multiplying the difference of the two centre indicators by the all-bit character. Take a nonzero monomial on coordinates $T$ of size $r$, coefficient $a$. Write $x$ for variables on $T$, $y$ for the remaining $r+1$. Every fixed $y$ has a single nonzero value by equality in the support count. Write its position as $\xi(y)$. The leading coefficient forces
$$
              g(x,y)=a\prod_{i\in T}(x_i+\xi_i(y)).
$$
The coefficients at degree $r-1$ in $x$ show each sign $\xi_i$ is homogeneous linear in $y$. Its square is one, forcing a single term $\pm y_j$. No two can use the same $j$, since then their product would be constant in the coefficient required to be homogeneous of degree two. Thus the support pairs coordinates, leaving just one coordinate $t$ free. Changing it reverses the original difference of centre indicators.

For a linear Hamming board translate an old retired centre to zero and use nonzero vectors of $\mathbb F_2^m$ as coordinate names. Each matched pair of coordinates varies together since zero is in the support. Varying both and $t$ gives another old centre by the sign formula. Hence every such pair has labels $i,i+t$. The entire retired set is fixed,
$$
             R_t=\operatorname{span}\{e_t+e_i+e_{i+t}:i\ne0,t\}.
$$
The $r$ distinct generators are independent. Conversely flipping $t$ on $R_t$ gives a fresh Hamming replacement. Indeed the only old centres within two of $c+e_t$ are $c$ and its translates by these generators. Its ball can therefore meet only retired balls. The new balls are disjoint by translation. The sets $R_t$ are different since their weight-three words have exactly one common position, $t$. This completes the count and transfers the spectral equality back to an actual physical assignment.

### The same test with only a matching

Require the labels of the changed positions to belong to a common affine hyperplane $W=\{i:\ell(i)=1\}$, where $\ell$ is a nonzero linear form. The half may depend on the retirement set. The zero-side coordinates $V=\ker\ell\setminus\{0\}$ number $r$. Project a retired word to its bits $x$ on $V$. If its assigned change label is $t\in W$, each of the $r$ words obtained by adding $e_t+e_i+e_{i+t}$, $i\in V$, must be retired. They project to all one-bit neighbours of $x$. Thus a nonempty retirement needs at least $2^r$ centres even to match, under this rule.

At equality write $F(x)$ for the unique old $W$ part. Suppose zero is retired. The matched label $t(x)$ obeys
$$
 F(x+e_i)+F(x)=e_{t(x)}+e_{t(x)+i},\qquad
 t(x+e_i)=t(x)+b_i(x)i,\quad b_i(x)\in\{0,1\}.
$$
Computing $t$ two ways around an $i,j$ square shows $b_i$ unchanged along $j$ and conversely. Traversing an edge back gives the same on its own direction. These bits are therefore constant in $x$. The **other** square condition, for $F$, forces $b_i=b_j$. Indeed mixed bits would give the nonzero sum of the four basis vectors at $t,t+i,t+j,t+i+j$.

If the bits vanish we recover $R_{t(0)}$. Otherwise put $a=t(0)$. Then
$$ t(x)=a+\sum_{i\in V}x_i i,\qquad F(x)=e_a+e_{t(x)}. $$
The new centres now have a fixed $W$ part $e_a$ and fill a coordinate $r$-cube. They are genuine candidate centres by the neighbour formula, but their balls cover only $(r+2)2^r$ of $(2r+2)2^r$ old points. In particular the coverage ratio can approach one half.

Each failure has a unique assignment even when other directions are allowed. A proposed flip in $V$ would require translations by all pairs $w,w+i$ in $W$. At $F=0$ some pair avoids $a$. At $F=e_a+e_t$ use a pair containing $a$ but missing $t$, or a disjoint pair if $a,t$ are paired together. Either gives a forbidden $W$ part. For a flip in $W$ at $F=0$ all pairs through that label must contain $a$, forcing the label $a$. At $F=e_a+e_t$ a different label from $a,t$ can pair outside all three, and using $a$ can pair outside $a,t$. Both violate the form of $F$. Thus the failure itself reveals its half and the constant $a$. There are $n$ choices of $\ell$ and $r+1$ choices of $a$. For a success the assigned direction is also unique, since at the zero anchor the required generators would generate a second $R_t$ of the same size, and translation works at every anchor.

The checker starts from all 35 matchings, then tests both square equations on lengths 15 and 31. At 15 it checks all 128 anchors in each example and the actual union. At 31 it constructs both sets of 32,768 retired centres, checking all candidate directions on one anchor per syndrome in the collapsed case and one anchor for the linear translate. These representatives suffice by translation. Whether a matching can be cheaper or of another form **with no common affine half** at the larger lengths is open here.
