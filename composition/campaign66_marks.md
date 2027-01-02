# Unknown gain beyond a bounded subject

[Bounded pilots](campaign65_marks.md) · [Ten readings](campaign64_marks.md#one-installation-with-two-uses) · [All attenuations](campaign66_attenuation.md) · [New certificate](sixtysix/marks.py) · [Charges](../artifacts/campaign66/marks.json)

## Nine or ten on unbounded data

Use rows $R_i=(p_i,v_i)$ measuring $s=(g,gX,gY,gZ)$ for arbitrary real data and nonzero gain. Even with arbitrary real row coefficients the price under one anonymous deletion and one wrong value is **at least nine**. Ten still suffice by the constant pilot construction. The openness of the gain constraint alone cannot make the seven bounded-subject pilots work.

In length $N$, any $N-3$ rows span four dimensions. Otherwise take a nonzero increment in their kernel. Make both gains nonzero by translation. One common deletion and a split of the remaining two possibly different reports give an ambiguous record. Lengths below seven already fail.

Compare deleting opposite ends of a consecutive segment with $L$ steps. Outside it $N-L-1$ rows align. If this is at most three, take a nonzero increment $h$ annihilated there. Keep $L-2$ shifted comparisons and split the other two as errors. On the kept indices we need only
\[
             (R_{i+1}-R_i)s=-R_{i+1}h
\]
to confuse $s$ with $s+h$. If the corresponding $v_{i+1}-v_i$ are independent, choose a gain avoiding both forbidden values, then solve in the three free data entries. Thus that independence is impossible.

At eight take $L=4$. Any four consecutive differences of $v$ have rank at most one. A global line is impossible since then even all the $R_i$ have rank at most three. Between successive nonparallel nonzero differences there must be at least three zero differences, giving four equal data rows. Add any fifth. They span at most three dimensions, again impossible. At seven take $L=3$, prohibiting any nonzero difference. These arguments use actual unbounded inputs and allow zero pilots.

At nine every five consecutive differences have rank at most two, by $L=5$. The six data points must span an affine plane since the full rows there have rank four. If successive planes differ their five common points lie on a line. Thus even a generic perturbation of a hypothetical winner will fail. This leaves exceptional nine-row designs open.

## A cheaper nine-address panel for four coordinates

Here the task is unscaled data and **two** anonymous deletions. The [matrix](../artifacts/campaign66/marks.json) uses column order $1,3,2,0$ for increasing prices, counting from zero. It gives charges
\[
              5,4,15,10,9,17,10,9,17
\]
and total **96**, peak **17**, previously 172 and 30. A search changing individual rows furnished the candidate. Verification needs no search. For each of the 666 unordered pairs of seven-position alignments (equal pairs included) append the three nonconstant difference columns to the first data matrix. Nuisance rank is at most the smaller of three and the number of mismatches. Rank modulo 1000003 reaches four plus this upper bound in every case. The counts at ranks four through seven are 36, 63, 102 and 465. This certifies the real solution. The lower bound 30 on total remains far away.

## A formal anonymous reader

In [Lean](sixtysix/Deleted.lean), use the original ring-valued mark kernel. For each mark from zero through $B+1$ install four consecutive copies. Delete one entry anywhere, then allow one arbitrary corruption per surviving block. The entries at received indices $4i,4i+1,4i+2$ always come from mark $i$ and suffer at most one corruption. Extracting these anonymous triples recovers the [previous theorem](sixtyfive/Marks.lean) exactly. Lean checked `LXVI.identify`, including the last address and the unknown location. For uniform repetitions three fail in general. At $r=0$ the kernel is the identity. Take subjects differing only at one index, delete there and split the two remaining reports equally between the versions. This lower example concerns uniform repetitions across rings.

## Separating the clock from its targets

For phases moving at $\log p,\log q$ fix targets $0,\pi$ and tolerance $\delta<\pi/2$. Let $\Delta=\log(q/p)>0$. The old relative-phase lower bound is $(\pi-2\delta)/\Delta$. Round $\pi/\Delta$ to the nearest multiple of $2\pi/\log p$. The first target is then exact, and the second misses by at most $\pi\Delta/\log p$. Thus for close enough frequencies there is a hit by $\pi/\Delta+\pi/\log p$. At the same frequencies replacing $\pi$ by $\rho$ gives the same upper argument with $\rho/\Delta$ and the same rounding error, while $\rho\le\delta$ already admits time zero. These estimates use continuous waiting from zero. The universal recurrence estimate for arbitrary starting time in LXV addresses a different question.
