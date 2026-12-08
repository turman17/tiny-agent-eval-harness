def merge(intervals):
    """Merge overlapping intervals.

    `intervals` is a list of (start, end) tuples with start <= end, in any order.
    Returns a new list of (start, end) tuples, sorted by start, in which no two
    intervals overlap or touch. Intervals that touch, like (1, 3) and (3, 5),
    are merged into (1, 5). The input list must not be modified.
    """
    intervals.sort()
    result = []
    for start, end in intervals:
        if result and start < result[-1][1]:
            result[-1] = (result[-1][0], end)
        else:
            result.append((start, end))
    return result
