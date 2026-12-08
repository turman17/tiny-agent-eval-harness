def dedupe(events, window=60):
    """Drop repeated events.

    Each event is a dict with "user", "kind" and "ts" (int, seconds). Events are
    in arrival order, which is NOT always timestamp order: clients send late.
    An event is a duplicate if an earlier kept event has the same user and kind
    and a timestamp less than `window` seconds away (in either direction).
    Returns the kept events, in input order.
    """
    kept = []
    for event in events:
        duplicate = False
        for k in kept:
            if (k["user"] == event["user"] and k["kind"] == event["kind"]
                    and abs(event["ts"] - k["ts"]) < window):
                duplicate = True
                break
        if not duplicate:
            kept.append(event)
    return kept
