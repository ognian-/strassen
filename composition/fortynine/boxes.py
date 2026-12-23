from ..fortyeight.displacement import run as scan


def run(times, inputs):
    result = []
    for d in range(1, 5):
        row = scan(times, inputs, radius=d, zero=True)
        result.append([d, row])
        if row["rows"]:
            break
    return result
