"""Independent path permutations, including acceptance and deliberate collisions."""

import json
from argparse import ArgumentParser
from itertools import accumulate, combinations, pairwise, permutations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfive.halfprice import EXPLICIT
from ..fiftynine._jacobitails import controls
from ..fiftyseven.rightsets import read

DRIVER = r"""
int main() {
  int n;
  while(scanf("%d",&n)==1) {
    calls=found=0;
    for(int i=1;i<=33;i++){op[i]=i;degree[i]=0;assert(!near_[i].a&&!near_[i].b);}
    B live=0,refl=0,twice=0,sums=0;
    int x;
    for(int i=0;i<n;i++) {
      assert(scanf("%d",&x)==1);
      live|=bit(x);refl|=bit(33-x);degree[x]=1;
      if(i && i+1<n){twice|=bit(x);degree[x]=2;}
    }
    for(int i=0;i<n-1;i++){
      assert(scanf("%d",&x)==1);sums|=bit(x);
    }
    assert(scanf("%d",&x)==1);
    fill(used,used+573,false);
    begin_=sums;
    for(int i=0;i<64;i++)used[i]=(sums>>i)&1;
    if(x){
      used[x]=true;
      if(x<128)begin_|=W(1)<<x;
    }
    end_=10000000;
    visit(live,refl,twice,sums);
    assert(depth==0 && calls<=end_);
    printf("t %lld %lld\n",calls,found);
  }
}
"""


def exact(w, sums, p):
    x, y = sorted((w[0], w[-1]))
    for body in permutations(w[1:-1]):
        t = (x, *body, y)
        if any(a + b not in sums for a, b in pairwise(t)):
            continue
        X = list(accumulate(t, initial=0))
        D = [b - a for a, b in combinations(X, 2)]
        if len(set(D)) == len(D) and p not in D:
            yield t


def run():
    data = []
    for n in (32, 33):
        for w in EXPLICIT[n]:
            if len(w) <= 2:
                continue
            s = sorted(a + b for a, b in pairwise(w))
            for z in [0, sum(w), sum(w[:3])]:
                data.append((w, s, z))
    payload = "".join(
        " ".join(map(str, (len(w), *w, *s, z))) + "\n" for w, s, z in data
    )
    with TemporaryDirectory() as t:
        exe = Path(t) / "trial"
        source = exe.with_suffix(".cpp")
        source.write_text(
            Path(__file__)
            .with_name("movement_forest.cpp")
            .read_text()
            .split("int main()")[0]
            + DRIVER
        )
        check_output(["g++", "-std=c++17", "-O2", source, "-o", exe])
        lines = check_output([exe], input=payload, text=True).splitlines()
    results = []
    choices = []
    for line in lines:
        tag, *a = line.split()
        if tag == "w":
            force, d, *path = map(int, a)
            assert not force and d == len(path)
            choices.append(tuple(path))
        else:
            assert tag == "t"
            w, s, p = data[len(results)]
            calls, num = map(int, a)
            assert num == len(choices) and sorted(choices) == sorted(exact(w, s, p))
            results.append([w, s, p, calls, sorted(choices)])
            choices = []
    assert len(results) == len(data) and not choices
    return results


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--physical", action="store_true")
    a = p.parse_args()
    if a.physical:
        result = controls()
        assert json.loads(json.dumps(result)) == read("jacobiforest", 59)["controls"]
    else:
        result = run()
    Path(a.out).write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
