from math import gcd

units = [t for t in range(1, 33) if gcd(t, 33) == 1]
a = (19, 7, 13, 10, 28, 22)
mandatory = [tuple(t*x % 33 for x in a) for t in units]
assert len(set(mandatory)) == 20
assert {sum(v) for v in mandatory} == {99}

def parts(k, n=6):
    if n == 1:
        yield (k,)
    else:
        for i in range(k+1):
            for tail in parts(k-i, n-1):
                yield (i,) + tail

code = [sum((x*t % 33) << (8*j) for j,t in enumerate(units))
        for x in range(33)]
target = sum(99 << (8*j) for j in range(len(units)))

def counts(k):
    live = list(parts(k))
    sizes = [len(live)]

    def partner(b, z):
        i,j,h,p,q,r = z
        for c in live:
            if c == b:
                continue
            u,v,w,x,y,s = c
            if u<i and v<j and w<h and x<p and y<q and s<r:
                total = (code[i-u]+code[j-v]+code[h-w]
                         +code[p-x]+code[q-y]+code[r-s])
                if total == target:
                    return True
        return False

    def survives(b):
        for v in mandatory:
            z = tuple(x+y for x,y in zip(b,v))
            if max(z) <= 32 and not partner(b,z):
                return False
        return True

    while live:
        new = [b for b in live if survives(b)]
        if len(new) == len(live):
            break
        live = new
        sizes.append(len(live))
    return sizes

expected = [[6,0], [21,0], [56,0], [126,0], [252,6,0],
            [462,92,1,0], [792,382,132,22,0],
            [1287,917,712,577,472,372,297,182,62,1,0],
            [2002,1732,1647,1612,1587,1567,1552,1542,1537]]
for k, answer in enumerate(expected, 1):
    observed = counts(k)
    print(k, observed)
    assert observed == answer
