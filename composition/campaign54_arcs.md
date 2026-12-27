# Campaign LIV · When a finite deformation has an infinite continuation

[Completed Abel map](campaign54_abel.md) · [Projected counts](fiftyfour/arcprices.py) · [Prices](../artifacts/campaign54/arcprices.json) · [Independent digit lifts](fiftyfour/arcjets.py) · [Data](../artifacts/campaign54/arcjets.json) · [Relabelling](campaign54_arcdigits.md)

On a complete discrete valuation ring $R$ with uniformizer $\pi$ and 2 invertible, put $s=2c$, $v(c)=r$ and allow $r=\infty$ when $c=0$. Fix this **whole** base arc. Centre the Abel equation by $y=b-ca$ to obtain
$$
             f(a,y)=y^2-a^2(a+c^2)=0,\qquad a,y\in\pi R .
$$
We follow only the two coordinates at the nonfree point. The smooth Picard coordinate is freely liftable. In finite and mixed characteristic these are direct tests of this equation over the indicated rings. The complex moduli proof is separate.

An $N$-digit record means $(a,y)\bmod\pi^N$. It passes horizon $M\ge N$ when some continuation satisfies $f=0\bmod\pi^M$. It is permanent when it comes from an actual solution in $R$. Every permanent record is obtained from
$$
                  a=u^2-c^2,\qquad y=a u .
$$
Indeed use $u=y/a$ if $a\ne0$, integral since $u^2=a+c^2$. If $a=0$ use $u=c$. The two formal normalized branches of a node contribute to one set of records.

## Least sufficient precision

For $N=1$ the answer is one. For $N\ge2$ write $j_*$ for the greatest integer below $N$ at which a nonsquare of that valuation is possible. This is $N-1$ over every finite residue field of odd characteristic. If every nonzero residue is a square, take the largest **odd** integer below $N$. The least horizon at which every surviving record is permanent is
$$
 \boxed{M_*=\max\{2N-1,\ 1+j_*+2\min(j_*,2r)\}} .
$$
For finite fields the node costs $2N-1$, the exact cusp $3N-2$. In particular the middle regime depends on the branch contact through **twice** the contact in the centred square.

For the proof use actual representatives at the later horizon and write $x=a+c^2$, $k=v(a)$. If $x$ is square in $R$ and $M\ge2N-1$, one of $y\pm a\sqrt x$ must vanish modulo $\pi^N$ by factoring. This gives a permanent record. When $v(x)\ge N$ and $k\ge(N-1)/2$, the same precision forces $v(y)\ge N$, and one can use $u=0$. If $v(x)\ge N$ but $k<(N-1)/2$, then $y/a$ is integral and its square equals $x$ modulo $\pi^N$ since $M\ge N+2k$. This again suffices.

Otherwise a nonsquare $x$ has valuation $j\le j_*$. The only obstructions are odd valuation and nonsquare leading unit by Hensel lifting. We have $k=\min(j,2r)$, including $j=2r$ since cancellation there would require a square leading coefficient. A square cannot cancel the first term of $a^2 x$ and the residual valuation is at most $2k+j$. This proves sufficiency.

For sharpness take $a=0,\ y=\pi^{N-1}$. These digits survive to $2N-2$ but cannot be permanent. When the second bound is larger take $x$ nonsquare of valuation $j_*$, $a=x-c^2$ and $y=0$. Now $r>0$, so this is a centred record. It survives through $2\min(j_*,2r)+j_*$ and no lift of $x$ can be square. These are full negative certificates, independent of enumerating arcs.

## Counts at every horizon

Let the residue size be odd $q$. Fix $a\bmod\pi^N$ and now cap both $k=v(a)$ and $j=v(x)$ at $N$. Set $H=\lceil M/2\rceil$. The number of different $y$ records over it is as follows, in priority order.

| Condition | Count |
|---|---:|
| $j=N$ | $q^{N-\min(N,H,k+\lceil N/2\rceil)}$ |
| $k=N$ or $2k+j\ge M$ | $q^{\max(0,N-H)}$ |
| $j$ odd or the leading unit of $x$ nonsquare | 0 |
| Otherwise let $h=j/2$. If $k+h\ge N$ | 1 |
| Remaining case | $2q^{N-\min(N,M-k-h,N+k-h)}$ |

When $j=N$ one can set $x=0$ for the records of valuation at least $H$ or use normalized $u$ of valuation at least $\lceil N/2\rceil$. The latter gives all multiples of $\pi^{k+\lceil N/2\rceil}$ in the record since $a$ is fixed to precision $N$. These choices exhaust the possible leading valuations. For the next row choose the lift $a=0$ if its record is zero. Otherwise the cubic term vanishes at the stated precision. When cancellation is required, fix a lift of $x$ with root of order $h$. Then one of the two signs must match $y$ through $M-k-h$ digits since the other factor has valuation $k+h$. The roots of all lifts with a fixed sign run over one ball modulo $\pi^{N-h}$ by squaring and Hensel lifting. Multiplying by the fixed observed $a$ gives the other cutoff $N+k-h$. The signs give disjoint balls when $k+h<N$.

The [summation](fiftyfour/arcprices.py) groups the $a$'s by $k$. Below $2r$, $j=k$ with half the leading units square. Above $2r$, $j=2r$ is square. At equality separate the residue where the leading terms cancel and count arbitrary deeper $x$. This explains why the counts agree in equal and mixed characteristic.

For instance with $q=5,N=8$ the same finite population can have different sets and different last corrections.

| Contact | Current records | Permanent records | Least sufficient horizon |
|---:|---:|---:|---:|
| 0 | 2,265,625 | 156,249 | 15 |
| 1 | 3,125,000 | 13,120 | 15 |
| 2 | 3,515,625 | 12,996 | 16 |
| 3 | 3,515,625 | 13,011 | 20 |
| 4 or higher | 3,515,625 | 13,011 | 22 |

The last two rows agree at both ends and disagree in between. At horizon 20 they have 13,011 and 13,015 records respectively. Thus two endpoint counts do not even specify the future sequence of counts.

The formula run covers 650 combinations through $N=20$ and seven length-50 examples. The [independent lift](fiftyfour/arcjets.py) constructs every surviving digit pair in thirty panels over $\mathbb F_p[[\pi]]$ and $\mathbb Z_p$, applying the gradient-zero rule at the closed point to test extensions. It visits 10,609,312 solutions counted across levels and checks all 630 indicated projections. A [further comparison](campaign54_arcdigits.md) uses the **same labelled digits** across the two rings.
