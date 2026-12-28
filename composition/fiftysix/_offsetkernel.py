"""Generate the XLV signed translations with a live floor on parent widths."""

from pathlib import Path
from subprocess import check_output

from ..fortyfive import jones


def program():
    code = jones.source()
    fragment = (Path(__file__).parents[1] / "fortythree/merge.inc").read_text()
    fragment = (
        fragment[: fragment.index("  queue.clear();")]
        + """
    for(auto const& [cd,rules]:translated){
        cout<<-3<<" "<<cd.first[0];
        for(auto i:cd.second)cout<<" "<<i;
        for(auto row:rules)for(auto x:row)cout<<" "<<x;
        cout<<'\\n';
    }
    exit(0);
    }
    """
    )
    guards = """
    multiset<int> broad;
    int floor_width=0;
    int span_of(const Box& b){
        int w=0;
        for(int i=0;i<10;i++)w+=b.hi[i]-b.lo[i];
        return w;
    }
    """
    # As in XLV, stop at the translated table. Never enter
    # the downstream graph-address search.
    lo = code.index("            work[5] = 0;")
    hi = code.index("all.pop_back();", code.index("nodes += work[5];", lo))
    code = (
        code[:lo]
        + """
            auto count=cache_boxes.size();
            retain(z, all);
            if(cache_boxes.size()>count){
                broad.insert(span_of(z));
                if(broad.size()>256)broad.erase(broad.begin());
                if(broad.size()==256)floor_width=*broad.begin();
            }
    """
        + code[hi:]
    )
    pos = code.rindex("  for", 0, code.index('    cout << "1";'))
    code = code[:pos] + "floor_width=0; solve_boxes(nodes);\n" + code[pos:]
    changes = [
        ("bool narrow(Box", guards + "\nbool narrow(Box"),
        (
            "    for (auto r : eq)",
            "    if(span_of(b)<floor_width)return false;\n    for (auto r : eq)",
        ),
        # On every branch the parent key, not the discovery order, breaks
        # width ties. Try broad cases first to obtain the best possible floor
        # sooner. Narrowing cannot make a smaller input box any larger.
        (
            "  assert(cin);\n  cout << endl;",
            """  assert(cin);
  for(auto &list:bank)stable_sort(list.begin(),list.end(),[](auto const&a,auto const&b){
       return span_of(a.bounds)>span_of(b.bounds);
  });
  cout << endl;""",
        ),
        (
            "Box b = p.bounds;",
            "if(span_of(q.bounds)<floor_width)break; Box b = p.bounds;",
        ),
        ("Box br = b;", "if(span_of(r.bounds)<floor_width)break; Box br = b;"),
        ("Box z = br;", "if(span_of(t.bounds)<floor_width)break; Box z = br;"),
        # Pre-apply just the new inequalities before redoing the whole sweep.
        # This is a monotone contraction by rules already in that sweep.
        (
            "all.push_back(&t.rules);",
            """bool changed=false;
          if(span_of(z)<floor_width || !t.rules.apply(z,changed))continue;
          all.push_back(&t.rules);""",
        ),
        ("int main() {", fragment + "\nint main() {"),
        ("if (b.hi[i] - b.lo[i] > w)", "if (k<0 && b.hi[i]>b.lo[i])"),
    ]
    for a, b in changes:
        assert a in code
        code = code.replace(a, b)
    # Earlier stream generation (single-threaded) never used private slots.
    return "#include <numeric>\n" + code


def kernel(d, branch=False, exact=False):
    assert branch and exact
    src = Path(d) / "offsets.cpp"
    src.write_text(program())
    exe = src.with_suffix("")
    check_output(["g++", "-std=c++20", "-O3", "-march=native", src, "-o", exe])
    return exe
