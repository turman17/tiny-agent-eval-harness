from bisect import bisect_left, insort


def dedupe(events, window=60):
    """Reference: per (user, kind), a sorted list of kept timestamps."""
    kept_ts = {}
    kept = []
    for event in events:
        times = kept_ts.setdefault((event["user"], event["kind"]), [])
        ts = event["ts"]
        i = bisect_left(times, ts)
        near = (i < len(times) and abs(times[i] - ts) < window) or (i > 0 and abs(ts - times[i - 1]) < window)
        if not near:
            insort(times, ts)
            kept.append(event)
    return kept
