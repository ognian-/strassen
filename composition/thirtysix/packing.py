from ..thirtyfive.packing import p, assess


def run(times, inputs):
    work, _, extra, _ = p.old.prepare()
    return [
        [case, i, assess(*work[extra[case][1]], i, True)]
        for case in [204, 261, 783, 864]
        for i in range(6)
    ]
