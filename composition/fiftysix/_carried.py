"""Generate a charged carry-forward variant of the LV projection solver."""

from pathlib import Path
from subprocess import check_call

from ..fiftyfive import longdates
from ..fiftyfour._dates import read


def source():
    code = Path(longdates.__file__).with_suffix(".cpp").read_text()

    def change(a, b):
        nonlocal code
        assert code.count(a) == 1
        code = code.replace(a, b)

    change(
        "long long visits = 0;",
        """
    long long visits = 0, allowance = 0;
    bool carry=false, target=false, stopped=false;
    int earliest(int owner){
        U p=positions[owner]; assert(p);
        return (uint64_t)p ? __builtin_ctzll((uint64_t)p) : 64+__builtin_ctzll((uint64_t)(p>>64));
    }
    bool paid(){
        int h=earliest(73);
        auto &q=data[used[h]];
        for(int k=0;k<q.n;++k)
            if(q.w[k]>73 && earliest(q.w[k])==h) return false;
        return true;
    }""",
    )
    # Reachability up to a given depth. Any shallower witness has already
    # been tried against the current cap. Preserve only actual improvements.
    change("assert(d == 0);", "assert(d>=0);")
    change(
        "++visits;",
        """
    if(allowance && visits>=allowance){ stopped=true;return; }
    ++visits;
    bool active=carry && paid();""",
    )
    change(
        "if (first[81] <= 2 && first[82] <= 1 && bill < hi) {",
        """
    if (first[81] <= 2 && first[82] <= 1 && bill < hi &&
        (!carry || (active ? paid() : (target || !paid())))) {""",
    )
    change("if (hi == lo)", "if (stopped || hi == lo)")
    change(
        "int old = c.hi;",
        """
    cin >> c.carry >> c.target >> c.allowance;
    int old=c.hi;""",
    )
    change("<< c.visits;", '<< c.visits << " " << c.stopped;')
    change(
        "assert((int)c.solution.size() == c.D);",
        "assert((int)c.solution.size() <= c.D);",
    )
    # No shortest improved path has two consecutive changes at the same slot.
    # This shortening also preserves the implication on public service.
    change(
        "int prev = used[h];",
        "if(!path.empty() && path.back().first == h) continue; int prev = used[h];",
    )
    change(
        "  void traverse(State state,",
        """
    bool possible(int h,int to){
        if(!available[to])return false;
        int from=used[h];
        const auto&r=data[from]; const auto &s=data[to];
        for(int q=0;q<r.n;++q){
            int w=r.w[q];
            if(!required[w] || positions[w]!=(U(1)<<h))continue;
            int k=0;while(k<s.n&&s.w[k]!=w)++k;
            if(k==s.n)return false;
        }
        return true;
    }
    bool straight(int d, int cost,int *wrong, bool active){
        if(!d){
            hi=cost; solution=path; return true;
        }
        for(int t=0;t<d;++t){
            int h=wrong[t];
            if(!path.empty()&&h==path.back().first) continue;
            if(!possible(h,goal[h]))continue;
            int prev=used[h];
            install(h,goal[h]);
            if (first[81] <=2 && first[82]<=1 && bill<hi &&
                (!carry || (active ? paid() : (target || !paid())))){
                path.emplace_back(h,goal[h]);
                swap(wrong[t],wrong[d-1]);
                straight(d-1,max(cost,bill),wrong,carry&&paid());
                swap(wrong[t],wrong[d-1]);
                path.pop_back();
            }
            install(h,prev);
            if(hi==lo)return true;
        }
        return false;
    }
  void traverse(State state,""",
    )
    change("    Key touched{};", "    Key touched{}; int wrong[83];")
    change("diff += used[h] != goal[h];", "if(used[h]!=goal[h])wrong[diff++]=h;")
    change(
        "touched[9] = mask;",
        "if(d==diff && diff<=6){straight(d,cost,wrong,carry&&paid());return;} touched[9] = mask;",
    )
    change(
        "for (int next : *options) {",
        "for (int next : *options) { if(hi==96 && ((data[next].n>0&&!required[data[next].w[0]]) || (data[next].n>1&&!required[data[next].w[1]]) || (data[next].n>2&&!required[data[next].w[2]])))continue;",
    )
    return code


def build(path):
    path.with_suffix(".cpp").write_text(source())
    check_call(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-march=native",
            path.with_suffix(".cpp"),
            "-o",
            path,
        ]
    )


def replay(B, path, carry):
    Q = B.P[:]
    prev = False
    record = []
    for h, v in path:
        assert Q[h] != v
        Q[h] = v
        bill, free, date = read(Q, B.H, B.initial)
        assert not carry or free or not prev
        prev = free
        record.append([h, v, bill, free, date])
    return max(a[2] for a in record), record
