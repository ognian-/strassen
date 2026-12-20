"""Recheck the surviving orders directly from full count intervals."""

from concurrent.futures import ThreadPoolExecutor
from .domains import Path, TemporaryDirectory, command, check_output, tables, HERE, get
from .coupled import program


def solver(cap):
    s = program()
    a = s.index("int solvepair(")
    src = (HERE / "boxes_count.inc").read_text()
    if cap:
        src = src.replace("++leaves;", f"if(++leaves>{cap})throw 1;")
    src = src.replace(
        "eq.push_back(d);cuts++;",
        "Case extra{0,{}, {d}};strengthen(extra,limit);eq.insert(eq.end(),extra.eq.begin(),extra.eq.end());cuts++;",
    )
    return (
        s[:a]
        + (HERE / "tight.inc").read_text()
        + src
        + "\n"
        + s[s.index("int main()") : s.index(" int i=0;\n for(auto &u:sides")]
        + """ for(auto&bank:sides)for(auto&c:bank)strengthen(c,bound);
    try{resolve(sides[0][0],sides[1][0],bound);}
    catch(int){cout<<-1<<endl;}
}"""
    )


def exhaust(inputs, jobs, cap, panel=None, *, enumerate_boxes=False):
    _, _, laws = tables()
    if panel is None:
        panel = get("ceiling", inputs)

    def cost_lines(z, costs):
        return "".join(
            " ".join(map(str, [x + z * a, y + z * a, 0, *w])) + "\n"
            for x, y, a, *w in costs
        )

    charges = {z: [cost_lines(z, c) for c in laws] for z in (3, 4, 5)}
    with TemporaryDirectory() as d:
        path = Path(d) / "finish.cpp"
        src = solver(cap)
        if enumerate_boxes:
            assert not cap
            src = src.replace(
                "hi.fill(limit-1);",
                "for(auto& x:lo)cin>>x;for(auto& x:hi)cin>>x;assert(cin);",
            )
        path.write_text(src)
        exe = path.with_suffix("")
        command(["g++", "-O3", path, "-o", exe], check=True)

        def work(job):
            z, i, j, limit = job
            data = str(limit) + "\n"
            for table, rows, k in zip(charges[z], panel[str(z)], (i, j), strict=True):
                r = rows[k]
                data += (
                    table
                    + "1\n"
                    + " ".join(map(str, [r[0], len(r) - 2, *r[2:]]))
                    + "\n"
                )

            def search(bounds=()):
                raw = check_output(
                    [exe], input=data + " ".join(map(str, bounds)), text=True
                )
                return list(map(int, raw.split()))

            if not enumerate_boxes:
                return [z, i, j, limit, *search()]
            todo = [([0] * 8, [limit - 1] * 8)]
            found = []
            total = 0
            while todo:
                lo, hi = todo.pop()
                nodes, cuts, *x = search(lo + hi)
                total += nodes
                if not x:
                    continue
                assert len(x) == 8 and sum(x) < limit
                found.append(x)
                # Disjoint boxes indexed by the first differing coordinate.
                for k, v in enumerate(x):
                    assert lo[k] <= v <= hi[k]
                    if lo[k] < v:
                        todo.append((lo.copy(), hi[:k] + [v - 1] + hi[k + 1 :]))
                    if v < hi[k]:
                        todo.append((lo[:k] + [v + 1] + lo[k + 1 :], hi.copy()))
                    lo[k] = hi[k] = v
            return [z, i, j, total, found]

        with ThreadPoolExecutor(7) as pool:
            return list(pool.map(work, jobs))


def run(times, inputs):
    jobs = [
        (t["z"], i, j, 303 - t["z"])
        for t in get("domains", inputs)
        for i, j, *v in t["remaining"]
    ]
    return exhaust(inputs, jobs, 1500000)
