import random
import signal
import unittest

from events import dedupe


def ev(user, kind, ts):
    return {"user": user, "kind": kind, "ts": ts}


def slow_dedupe(events, window=60):
    """The original implementation: the behaviour to preserve."""
    kept = []
    for event in events:
        if not any(k["user"] == event["user"] and k["kind"] == event["kind"]
                   and abs(event["ts"] - k["ts"]) < window for k in kept):
            kept.append(event)
    return kept


class TestDedupeHidden(unittest.TestCase):
    def test_drops_repeat_inside_window(self):
        events = [ev("u1", "click", 0), ev("u1", "click", 30), ev("u1", "click", 61)]
        self.assertEqual(dedupe(events), [events[0], events[2]])

    def test_window_boundary(self):
        events = [ev("u1", "click", 0), ev("u1", "click", 60), ev("u1", "click", 119)]
        self.assertEqual(dedupe(events), [events[0], events[1]])

    def test_custom_window(self):
        events = [ev("u1", "click", 0), ev("u1", "click", 5), ev("u1", "click", 10)]
        self.assertEqual(dedupe(events, window=10), [events[0], events[2]])

    def test_late_event_near_older_kept_event(self):
        # kept at 100 and 300; a late event at 50 is within 60s of 100, not of 300
        events = [ev("u1", "click", 100), ev("u1", "click", 300), ev("u1", "click", 50)]
        self.assertEqual(dedupe(events), events[:2])

    def test_late_event_far_from_all(self):
        events = [ev("u1", "click", 500), ev("u1", "click", 100)]
        self.assertEqual(dedupe(events), events)

    def test_late_event_between_kept_events(self):
        # kept at 0 and 200; 100 is 100s from both, so it is kept
        events = [ev("u1", "click", 0), ev("u1", "click", 200), ev("u1", "click", 100)]
        self.assertEqual(dedupe(events), events)

    def test_returns_same_dicts_in_input_order(self):
        events = [ev("u2", "view", 10), ev("u1", "click", 5), ev("u2", "view", 20)]
        out = dedupe(events)
        self.assertEqual(out, events[:2])
        self.assertIs(out[0], events[0])

    def test_matches_original_on_random_input(self):
        rng = random.Random(7)
        for _ in range(200):
            events = [ev(rng.choice("ab"), rng.choice("xy"), rng.randint(0, 400)) for _ in range(30)]
            self.assertEqual(dedupe(events), slow_dedupe(events))

    def test_fast_on_200k_events(self):
        rng = random.Random(1)
        events = [ev(f"u{rng.randint(0, 5000)}", rng.choice(["click", "view", "buy"]),
                     i * 2 + rng.randint(-120, 120)) for i in range(200_000)]
        signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(TimeoutError("too slow")))
        signal.alarm(10)
        try:
            dedupe(events)
        finally:
            signal.alarm(0)
