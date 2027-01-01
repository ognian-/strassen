"""Consecutive periods with exactly the original phase and prefix."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortyseven.common import past
from ..sixtyfour.choicesgrow import MORE
from ._write import emit

MAIN = r"""
int main(){
 uint32_t seed=495172;int trials,cap;
 while(cin>>trials>>Q>>cap){
  Word keep{};
  int used;cin>>used;
  for(int j=0;j<used;j++)cin>>keep[j];
  for(int q=2;q<=15;q++){
    n=3*q; int r=n-2*q/3;
    int best=0,cost=0,steps=0;
    for(int trial=0;trial<trials&&best<r;trial++){
      Word F{};
      for(int j=0;j<r;j++){
        seed=1664525u*seed+1013904223u;
        int den=64+16*trial;
        F[j]=j<used?keep[j]:Q/den+seed%(Q/den*2);
      }
      V x{};int hits=0;
"""
CPP = MORE[: MORE.index("int main(){")] + MAIN + MORE[MORE.index("int cap=q*q*360") :]
CPP = (
    CPP.replace("int cap=q*q*360", "int end=q*q*cap")
    .replace("path(cap)", "path(end)")
    .replace("j<cap", "j<end")
    .replace("cout<<q<<", "if(trials>1){keep=F;used=r;}cout<<q<<", 1)
    .replace("if(best<r)cout", "if(best<r){cout")
    .replace("<<cost<<endl;", "<<cost<<endl;if(trials>1)break;}")
    + "}"
)


def run():
    old = next(v[7] for v in past(64, "choicesgrow") if v[0] == 15)
    jobs = [
        [1, 1000000007, 530, len(old), *old],
        [6, 1009000000, 480, 3, 3000000, 96000000, 121000000],
        [6, 1000000007, 480, 0],
    ]
    with TemporaryDirectory() as d:
        path = Path(d) / "chain"
        check_output(
            ["g++", "-x", "c++", "-std=c++20", "-O3", "-", "-o", str(path)],
            input=CPP,
            text=True,
        )
        words = check_output(
            [str(path)],
            text=True,
            input="\n".join(" ".join(map(str, x)) for x in jobs) + "\n",
        )
    data = []
    for s in words.splitlines():
        q, t, r, k, steps, cost, *z = map(int, s.split())
        if q == 2:
            data.append([])
            _, Q, _, _, *start = jobs[len(data) - 1]
        row = [q, t, r, k, steps, cost]
        if z:
            W = z[:r]
            v = z[r : r + 3 * q]
            A = z[r + 3 * q :]
            assert W[: len(start)] == start[: len(W)]
            if len(W) > len(start):
                start = W
            assert len(A) == 3 * q * r and all(0 < a < Q // 2 for a in W)
            R = [A[3 * q * i : 3 * q * (i + 1)] for i in range(r)]
            count = [(k + r - 1 - i) // r for i in range(r)]
            assert [sum(a) for a in R] == [4 * q * t for t in count]
            assert all(
                (sum(f * u for f, u in zip(W, c)) - x) % Q == 0
                for x, c in zip(v, zip(*R))
            )
            row.extend([W, v, R, sum(f * t for f, t in zip(W, count))])
        data[-1].append(row)
    assert len(data) == 3
    for group in data:
        print([a[:4] for a in group], flush=True)
    return [[x[:3], g] for x, g in zip(jobs, data)]


if __name__ == "__main__":
    emit(run)
