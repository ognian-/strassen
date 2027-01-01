"""One reversal followed by three thresholds, with one false answer in total."""

from functools import cache
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyseven.movement import read
from ..sixty import movement_pascal
from ..sixtyone import movement_ridge
from ._write import emit


def geometry():
    # Bound ridge speed on 37.734375--37.8671875, and the opposing
    # directional slope of S below the smallest allowed upper endpoint.
    r = (
        Path(movement_ridge.__file__)
        .with_suffix(".cpp")
        .read_text()
        .split("int main(")[0]
    )
    body = (
        r
        + """
int main(){
       Piece p(1);
       for(int j=154560;j<155104;j++)p.cover(j/4096.,(j+1)/4096.);
       p.show();
    }"""
    )
    s = (
        Path(movement_pascal.__file__)
        .with_suffix(".cpp")
        .read_text()
        .split("struct Box")[0]
    )
    other = (
        s
        + r"""
    int main(){
        double lower=10,upper=0,minwall=10;
        int boxes=0;
        const double h=1./512;
        for(int i=10208;i<10336;i++)for(int j=9660;j<9694;j++){
            double m=(i+.5)/256,n=(j+.5)/256;
            auto f=[&](auto v){
                using T=decltype(v);
                Shape<T> p(T(m),T(n),v,1);
                return p.S.F(p.t,p.c);
            };
            double u=5;
            for(int t=0;t<5;t++)u-=f(u)*1e-5/(f(u+1e-5)-f(u));
            D M(span(m,h),0),N(span(n,h),1),U(span(u,h),3);
            Shape<D> p(M,N,U,1);
            auto g=p.S.F(p.t,p.c);
            I wall=0-g.d[3]-g.d[0].mag()-g.d[1].mag()-I(f(I(u)).mag())/h;
            assert(wall.l>0&&g.d[0].l>0&&U.v.inside(I(24,26.5)/5));
            minwall=min(minwall,wall.l);
            I q=(0-g.d[1])/g.d[0];
            lower=min(lower,q.l);upper=max(upper,q.h);boxes++;
        }
        printf("%d %lld %lld %lld\n",boxes,(long long)floor(down(minwall*1e12)),
                 (long long)floor(down(lower*1e12)),(long long)ceil(up(upper*1e12)));
    }"""
    )

    def execute(src):
        with TemporaryDirectory() as d:
            exe = Path(d) / "rate"
            check_output(
                [
                    "g++",
                    "-std=c++17",
                    "-O2",
                    "-ffp-contract=off",
                    "-x",
                    "c++",
                    "-",
                    "-o",
                    exe,
                ],
                input=src,
                text=True,
            )
            return list(map(int, check_output([exe], text=True).split()))

    ridge = execute(body)[:6]
    slope = execute(other)
    print(ridge, slope, flush=True)
    assert slope[2] + ridge[4] > 0
    return {"ridge": ridge, "slope": slope}


def solve(n, early):
    full = (1 << n) - 1

    @cache
    def mirror(mask):
        return int(f"{mask:0{n}b}"[::-1], 2)

    @cache
    def game(c, s, t):
        clean = c | mirror(c)
        all_ = clean | s | mirror(s)
        if all_.bit_count() + (t + 3) * clean.bit_count() > 2 ** (t + 3):
            # Valid since an arbitrary final sign can be selected
            # independently for each surviving explanation.
            return -1
        if not t:
            return (
                0
                if not c
                or (
                    all_.bit_count() <= 2
                    or clean.bit_count() == 1
                    and all_.bit_count() == 3
                )
                else -1
            )
        for delta in range(n + 1):
            q = n // 2 + (delta + 1) // 2 * (-1 if delta % 2 else 1)
            if not 0 <= q <= n:
                continue
            left = (1 << q) - 1
            right = full ^ left
            if (
                game(c & left, s & left | c & right, t - 1) >= 0
                and game(c & right, s & right | c & left, t - 1) >= 0
            ):
                return q
        return -1

    actions = []

    def walk(c, s, t):
        q = game(c, s, t)
        if q < 0:
            return False
        if not c | s:
            return True
        actions.append([c, s, t, q])
        if t:
            for a in ((1 << q) - 1, full ^ ((1 << q) - 1)):
                assert walk(c & a, s & a | (c & ~a), t - 1)
        return True

    win = walk(full, 0, early)
    return win, actions, game.cache_info().currsize


def run():
    geo = geometry()
    out = []
    cap = 2
    for t, q, *_ in read("movement_contact", 63)["one_lie"]:
        if t < 3 or t > 9:
            continue
        tests = []
        while True:
            ok, actions, calls = solve(cap, t - 3)
            tests.append([cap, ok, calls])
            if not ok:
                break
            last = actions
            cap += 1
        cap -= 1
        out.append([t, q, cap, tests, last])
        print(t, q, cap, tests[-1], flush=True)
    return {"geometry": geo, "cases": out}


if __name__ == "__main__":
    emit(run)
