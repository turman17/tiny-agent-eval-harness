`dedupe()` in `events.py` is far too slow on real traffic (about 200,000 events per call). Make it fast without changing what it returns. `test_events.py` has the existing tests.
