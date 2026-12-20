"""Remove the node caps at the remaining paired addresses."""

from .refine import close, get


def run(times, inputs):
    return close(
        inputs,
        (
            (q["z"], 169, [i], (w, v))
            for q in get("integral", inputs)
            for i, (w, v, _) in enumerate(q["remaining"])
        ),
    )
