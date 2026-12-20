"""Exhaustion of the last integral cuboids in the necessary order screen."""

from .coupled import (
    program,
    Path,
    TemporaryDirectory,
    command,
    check_output,
    get,
    tables,
    HERE,
)


def close(inputs, pairs, *, strengthen=False):
    _, _, laws = tables()
    out = []
    with TemporaryDirectory() as d:
        path = Path(d) / "narrow.cpp"
        s = program()
        a = s.index("int solvepair(")
        s = (
            s[:a]
            + (HERE / "boxes_count.inc").read_text()
            + "\n"
            + s[s.index("int main()") : s.index(" int i=0;\n for(auto &u:sides")]
            + "resolve(sides[0][0],sides[1][0],bound);}"
        )
        if strengthen:
            s = s.replace(
                "int main()", (HERE / "tight.inc").read_text() + "\nint main()"
            ).replace(
                "resolve(sides[0][0]",
                "for(auto&bank:sides)for(auto&c:bank)strengthen(c,bound);\n"
                "resolve(sides[0][0]",
            )
        path.write_text(s)
        exe = path.with_suffix("")
        command(["g++", "-O3", path, "-o", exe], check=True)
        for z, limit, desc, orders in pairs:
            data = [[limit]]
            for costs, order in zip(laws, orders, strict=True):
                data.extend([x + z * a, y + z * a, 0, *w] for x, y, a, *w in costs)
                data.extend([[1], [order[0], len(order) - 2, *order[2:]]])
            raw = check_output(
                [exe], input="\n".join(" ".join(map(str, r)) for r in data), text=True
            )
            out.append([z, *desc, *map(int, raw.split())])
    return out


def run(times, inputs):
    panel = get("representations", inputs)

    def cases():
        for q in get("coupled", inputs):
            z = q["z"]
            for row in q["saved"]:
                orders = [
                    panel["orders"][str(z)][i][q["selected"][i][row[i]]]
                    for i in range(2)
                ]
                yield z, q["limit"], row[:3], orders

    return close(inputs, cases())
