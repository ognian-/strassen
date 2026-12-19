"""Forward yields and validation intervals fitted across previous panels."""

import json
from ..campaign16 import ARCHIVE
from ..sixteen.execution import old, price, segment
from ..fifteen.execution import train as fit


def primes(times, inputs):
    return old.yields(times, inputs, archive=ARCHIVE, frozen_start=752, starts=(784, 816))


def run(times, inputs):
    from ..campaign15 import ARCHIVE as XV
    from ..campaign14 import ARCHIVE as XIV

    data = [json.loads((d / "execution.json").read_text())["streams"] for d in (XIV, XV, ARCHIVE)]
    # Select maximum gap by leave-one-panel-out charged cost. Break ties by smaller cap.
    cv = []

    def evaluate(stream, plan):
        return stream["training"] + sum(
            segment(stream["batches"], i, j) for i, j in zip(plan, plan[1:] + [24])
        )

    for cap in range(1, 25):
        losses = []
        for i, held in enumerate(data):
            train = [r for j, b in enumerate(data) if j != i for r in b]
            _, plan = fit(train, cap)
            losses.append(sum(evaluate(s, plan) for s in held))
        cv.append(losses)
    cap = min(range(1, 25), key=lambda k: sum(cv[k - 1]))
    train = sum(data, [])
    _, plan = fit(train, cap)
    period = min(range(1, 25), key=lambda j: sum(price(s, (j, j))[0] for s in train))
    switches = (12, 15, 7, 13, 16, 10, 9, 17, 8, 6, 14, 11)
    fresh = old.previous.run(times, inputs, start_seed=17001, switches=switches)
    for r, s in zip(fresh, switches, strict=True):
        r["switch"] = s
        r["prices"] = {str(i): price(r, (i, i))[0] for i in range(1, 25)}
        r["prices"].update(
            fit=evaluate(r, plan), adaptive=price(r, (4, 5))[0], frozen=r["nodes"][0]
        )
        if [r["prices"][str(i)] for i in (24, 1)] != r["nodes"][1:]:
            raise ArithmeticError("probe")
    return dict(
        cv=cv,
        cap=cap,
        plan=plan,
        period=period,
        streams=fresh,
        totals={k: sum(r["prices"][k] for r in fresh) for k in fresh[0]["prices"]},
    )
