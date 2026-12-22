from ..thirtythree import suppliers


def run(times, inputs):
    return [
        suppliers.run(times, inputs, False, True),
        suppliers.run(times, inputs, True),
    ]
