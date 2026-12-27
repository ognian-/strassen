# Campaign LIV · Same counts, different digits and a one-way cost

[Arc equation and counts](campaign54_arcs.md) · [Raw addresses](fiftyfour/arclabels.py) · [Projections](../artifacts/campaign54/arclabels.json) · [Relabellings](fiftyfour/arcwords.py) · [Tests of the maps](../artifacts/campaign54/arcwords.json)

Work over $R=\mathbb F_p[[\pi]]$ and $R'=\mathbb Z_p$ for the same odd prime, using $\pi=p$ on the right. Take $c=\pi^r$, including zero for infinite contact. Write
$$
      F(a)=a^2(a+c^2),\qquad G(y)=y^2,\qquad a,y\in\pi R.
$$
Compare the same labelled digits $0,\ldots,p-1$, least significant first. We distinguish literal agreement of the two record sets, an isomorphism of their continuation trees and isomorphisms implementable at separate sites. The unit in the contact and the choice of centred variables are fixed in this experiment.

**The two trees always admit a prefix-preserving bijection taking every successful level to its counterpart.** For $p\ne3$ or $r\le1$ it can use two independent maps. For $p=3$ and $r\ge2$ through horizon $M$, it takes exactly $3^{\max(0,M-8)}$ possible messages in one direction in the separate model below. At $M\ge9$ even full disclosure in the reverse direction cannot work in that model.

## Where the original addresses first differ

For any $1\le N\le M$, compare the projections to $N$ digits of solutions modulo $\pi^M$. The counts always coincide. The **sets** differ exactly when both thresholds in the corresponding row hold.

| Contact | Retained digits $N$ | Horizon $M$ |
|---|---:|---:|
| 0 | $\ge3$ | $\ge4$ |
| 1 | $\ge4$ | $\ge8$ |
| 2 or greater, including the cusp | $\ge5$ | $\ge8$ |

Each witness below is an infinite series solution. Reading its specified prefix with ordinary integer digits fails at the stated horizon, for every completion of that prefix.

* At zero contact take $a=\pi$ and $y=-\pi\sqrt{1+\pi}$ with the positive-residue square root. In the first three digits the second entry is $(p-1)p+((p-1)/2)p^2$ on the integer side. The coefficient of $p^3$ in $y^2-F(a)$ after dividing by $p^3$ and reducing is $-2$.
* At contact one use $a=-\pi^2,y=0$. The observed integer $a$ begins with $(p-1)p^2$ and a zero in position three, so $a+p^2$ has valuation three. The cubic has order seven while $y^2$ has order at least eight.
* For $r\ge2$ take normalized parameter $u=-\pi$, so $a=\pi^2-\pi^{2r},\ y=-\pi^3+\pi^{2r+1}$. On the right $a=p^2\bmod p^4$ and $y=(p-1)p^3\bmod p^5$. The residual divided by $p^7$ is $-2$ modulo $p$.

For necessity, with unit contact parameter the first possible cancellation is at order two and compares leading digits alone through horizon three. At positive contact, $v(a)=1$ gives odd cubic order three and no leading cancellation. For $v(a)\ge2$ both terms can first cancel at order six or later, again using only leading digits through horizon seven. Thus the finite solution sets themselves agree below the indicated $M$.

At smaller $N$ the node and contact-one cases have already stabilized by horizons three and seven respectively by [the precision theorem](campaign54_arcs.md#least-sufficient-precision). For $r\ge2$ the same argument works through $N=3$. For $N=4$ and $M\ge8$, order two in $a$ compares only the leading equality $y_3^2=a_2^3$ with lower $y$ digits zero. A matching leading root lifts. At order three the cubic has odd order nine so only zero $y$ digits survive and only through horizon nine. With zero $a$ record both records must be zero. These conditions agree literally. This proves the full table.

## The permitted changes of address

A map on one coordinate is a bijection of words preserving equality of every prefix in both directions. Equivalently it is an isometry for the valuation of differences. We require equality tests $F(a)=G(y)\bmod\pi^m$ to be preserved for **every** $m\le M$ and every pair. In the forward model the first map $\phi$ depends only on $a$. The sender also sends a message $b(a)$. For each message the second map $\psi_{b(a)}$ is an isometry on $y$ words. The resulting pair map must preserve joint prefixes. The reverse model interchanges these responsibilities. No loss of addresses, reordering across levels or bundling of unequal prefixes is free.

### Independent maps in the regular cases

Use a value-tree isometry $\chi:R\to R'$ preserving zero and the leading residue of every difference. The ordinary digit map has this property. If $p\ne3$ and $0<r<\infty$, also insist that it takes $4c^6/27$ to the corresponding target value. A translation on its leading-residue ball by the difference of the intended and current centres does this. The shift has higher valuation than the leading term. On $y$ take the root with the same leading digit of $\chi(y^2)$. This gives a bijective isometry. On each nonzero leading-residue ball the valuation of the difference of squares is the original difference valuation plus the fixed order of the root. Hensel lifting gives surjectivity there.

On a first-coordinate stratum $a=\pi^k v$ with $v$ a unit, normalize $F$ by removing $\pi^{2k+\min(k,2r)}$. For $k<2r$ the unit formula is $v^2(v+\pi^{2r-k})$. For $k>2r$ it is $v^2(1+\pi^{k-2r}v)$. On a fixed leading-residue ball both are isometries onto their output balls when their derivatives are units. Invert the target expression there to match $\chi(F(a))$. This handles both cases for $p\ne3$ and the second for $p=3$.

At $k=2r$ the expression is $v^2(v+1)$. The only exceptional unit ball occurs for $p\ne3$ at $v=-2/3+w$, where the expression is $4/27-w^2(1-w)$. The map $w\mapsto w\sqrt{1-w}$ with residue-one square root is a bijective isometry on the maximal ideal by the unit linear term. Use the same signed square-root construction around the matched critical value. This proves independence for $p\ne3$. For $p=3$ at $k=2r$ the derivative is already a unit. Below that stratum an odd $k$ gives odd valuation $3k$, hence cannot cancel a square. Keep those literal digits. At $r\le1$ this completes the construction for three as well.
## Why the first trit appears at nine

Now $p=3$, $r\ge2$. The remaining matches have even $2\le k<2r$ with unit residue one. Leading two would be a nonsquare. Put $n=3k,\ \ell=n/2$. For the same leading digit suppose two first words differ at position $k+d$, $d\ge1$. On the series side
$$
 v(F(a)-F(a'))\ge n+d+\min(2d,2r-k)\ge n+d+2 .
$$
Indeed the cube is additive in characteristic three and the other term is $c^2(a-a')(a+a')$. On the integer side with the same leading condition and distance the valuation is **exactly $n+d+1$**. In the difference of the unit cubes, after removing the unit difference, the three-term quadratic has order one by expanding around either unit. The $c^2$ term has strictly higher order because $2r-k\ge2$.

### Lower bound

Take $k=2$. All these series first words have $2\cdot3^3$ possible $y$ replies at $M\ge9$, since there are two signs and the three highest digits are free. The first isometry must send them to words with exactly this many replies. On the right this forces valuation two and leading unit one. A zero square at this precision has $3^{\lfloor M/2\rfloor}$ roots, every nonzero solvable square gives twice a power of three and the valuation-six case occurs only on the indicated first words.

Choose one representative per string of digits in positions $3,\ldots,M-6$, numbering the constant digit zero. Any two differ at $2+d$, $1\le d\le M-8$. The target square values differ at $7+d<M$ by the integer identity. The source values agree at least one digit longer. In one fixed sign ball the sets of $y$ replies are balls of depth $M-3$. The distance valuation between target replies on the same sign is $7+d-3$. On the source it can be taken strictly larger by subtracting roots, including identical replies if the sets coincide. Two replies close enough to witness this cannot map to opposite signs, whose distance valuation is three. A single isometry on $y$ cannot handle this pair. Thus all $3^{M-8}$ messages are necessary.

### A fixed substring suffices

Use the regular first map on $k\ge2r$ and the ordinary digit map below. Use the independent square map as the initial map on $y$. For $M>8$ send the **fixed** positions $3,\ldots,M-6$ of $a$. For each possible even $k$ use the subword beginning at $k+1$ of length $\max(0,M-3k-2)$. The last position, if present, is $M-2k-2\le M-6$. No message specifying $k$ or the sign is needed.

Indeed a second word of order $\ell=3k/2$ selects this $k$ itself, and its own leading digit selects the sign. On that ball the two required square values, $\chi(F(a))$ and $F'(\phi(a))$, are fixed through $M$ by the indicated subword under the assumed first leading digit and order. This follows from the difference estimates. When $M\le3k$ there is nothing to correct. Otherwise translate the corresponding sign ball by the difference of their chosen roots. Precision $M-\ell$ on the roots suffices. They have the same leading digit, so translation stays within the ball. Squaring on that ball increases difference valuations by exactly $\ell$. Thus the translation preserves all the equality tests through $M$. Applying it when the assumed first stratum was wrong is harmless. No other first stratum can cancel this square at leading order. Different even $k$ use disjoint second-coordinate balls.

To make this causal, complete each received subword with zero digits and take actual roots with the chosen sign. If two possible completions first differ at $k+d$ in that stratum, the corresponding changes in the roots have valuation at least $\ell+d+1>k+d$ by both estimates. Hence the correction of any second digit needs only earlier first digits. No future digit or choice of completion is needed to preserve prefixes. This yields a joint tree isomorphism at every depth, including as the available precision grows. The lower bound concerns the number of separate messages for a fixed horizon.

### The opposite direction fails even with arbitrary permutations

For $M\ge9$ on the integer side take a square root of $F'(3^2)$ as the second word. Exactly $3^5$ first words work. They must have order two and leading unit one. By the integer difference identity they agree with $3^2$ precisely through $M-5$ digits. On the series side every nonempty fibre over a second word has at least $3^6$ first words. Order one cannot occur at a solution. For any solution with $v(a)\ge2$, add an arbitrary multiple of $\pi^{M-6}$. Cubing changes by order at least $3(M-6)\ge M$, and the $c^2$ term changes by order at least $2r+2+M-6\ge M$. Thus the fibre stays successful. These fibre counts disagree for **any** attempted bijection of second words, even if a separate arbitrary first permutation is then allowed for each second word.

This asymmetry is a property of the specified two-site address problem. It does not assert an intrinsic communication cost for all changes of local coordinates.

## Reproduction

The [projection check](fiftyfour/arclabels.py) finds 144 distinct-address failures among 545 projections, exactly on the stated region. It builds the two univariate value tables independently and joins on equal values before truncating **both** addresses. The [map check](fiftyfour/arcwords.py) constructs finite permutations, verifies the prefix relation, checks the two univariate value identities on regular strata, tests every exceptional message and sign on the whole corresponding output ball, and counts the incompatible reverse fibres. These factored checks cover 58,661,688,033 address pairs over the named panels, without visiting every pair separately. The cases at $p=3$ run through 11 digits. Orders $r$ beyond half the horizon also check the exact cusp there. At $p=5$ the eight-digit run includes the nontrivial critical-value correction.
