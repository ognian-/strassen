# Paying for even one more angular channel

[Setting and coarse exterior bound](campaign65_angles.md) · [Keeping all sizes together](campaign66_multisets.md) · [Moving frames](campaign66_aperture.md)

Use the LXV subject, $n$ equally spaced names, open width strictly above one and at most two spacings. In $n+r$ channels use $n+q$ entries, with $r\ge0$ fixed. The following **recursive** bound applies to each fixed number of extra channels. Write $H$ for binary entropy, set $a_0=1$, and take the unique $0<b_i<1/2$ solving
\[
             a_i=H(b_i)=a_{i-1}(1-b_i).
\]
Then
\[
    \log_2(n+r)\le a_r q+O_r(\sqrt q\log(q+2)).
\]
In particular the lower leading constant for one extra channel rises from $1/H(1/3)$ to $1/a_1>1.29$. The payment occurs even though a disclosed individual request only needs one good setting. The constants for successive extra channels strictly increase, without bound as $r$ grows. The error statement is for fixed $r$.

## Why one block tests every other color

As in LXV split into exactly $n$ blocks per channel, and keep the nonsingletons. Each color has excess $q$. An attack with $c$ distinct colors now needs only $q-r+c$ vertices, as all unused channels can hit one more each. Work with this survival condition abstractly and count colors $N$. It implies ordinary survival at excess $q$, so the coarse bound in [LXV Step 1](campaign65_angles.md#step-1-most-colors-have-exactly-two-large-blocks) proves the base case.

Choose a largest block $T$ of size $m$. Pay this one color. Every other color, restricted off $T$, still has excess at least $d=q-m$, since deleting one vertex loses at most one unit. Trim each to $d$ by shortening and discarding. Survival requires $m<q-r+1$ and hence $d\ge r$. An attack at $d$ with $r-1$ extra channels would combine with $T$ to give an attack in the original problem, with exactly the right excess. Therefore
\[
           \log_2(N-1)\le a_{r-1}(q-m)+O_r(\sqrt q\log(q+2)).
\]
This settles $m\ge b_r q$. The correction in the LXV single-block argument previously left most colors untested. The one additional channel makes **every** color pay.

If $m<b_r q$, run the coarse greedy procedure with threshold $\sqrt q$. At most $O(\sqrt q)$ colors are removed and their union $E$ has size at most $q+O(\sqrt q)$. In dimension $2q$ extend the Vandermonde vectors of $E$ to a basis. Each remaining block wedge uses at most $\sqrt q$ positions outside $E$ in each term. Within $E$ the number of subsets of size at most $b_r q$ is at most $2^{H(b_r)q+O(\sqrt q)}$, by giving positions independent weight $b_r$. The outside choices cost $O(\sqrt q\log q)$ bits. Take $q$ successive bases of all the remaining wedges, dropping the colors used after each round. Any surviving color could replace its disjoint blocks using one round per block, always preserving nonzero product, thus giving an attack even at excess $q$. This proves the other half. A positive limit of $a_i$ would force $b_i\to0$, contradicting $a_i=H(b_i)$.

## A sharper bounded-term test for physical two-block families

For colors having exactly two nonsingletons the old leading constant at $r=0$ can be sharpened **even with different supports**. Write $D=q+2$ and include each ordered pair $(A_i,B_i)$ and its reverse. Then
\[
                 \sum_i \binom D{|A_i|}^{-1}\le1 .
\]
Indeed $A_i$ meets $B_j$ whenever $i\ne j$ and $|A_i|\ge|A_j|$. Otherwise the two blocks give at least $D$ vertices, an attack. For the reversed pair of the same color the intersection is automatic.

Take Vandermonde wedges in dimension $D$. In degree $k$ take all exterior multiples of the earlier $A$ wedges, then adjoin the wedges of size $k$. Each new wedge is independent modulo the preceding span and the other new ones, by wedging with its own $B$. Between degrees the fraction of the ambient dimension occupied by the span cannot decrease. To see this take first positions in binary weight order in an echelon basis. Wedging with a missing letter realizes that enlarged first position. Double counting inclusions between levels gives the normalized assertion. Summing the increments gives the inequality.

Consequently at most 126 colors at excess eight and 231 at excess nine can have just two nonsingletons. Any 309 installation at 300 would need **at least 69** more complicated partitions. The general bounded constant in the LXV diagonal asymptotic still depends on those extra blocks.
