import unittest

from events import dedupe


def ev(user, kind, ts):
    return {"user": user, "kind": kind, "ts": ts}


class TestDedupe(unittest.TestCase):
    def test_drops_repeat_inside_window(self):
        events = [ev("u1", "click", 0), ev("u1", "click", 30), ev("u1", "click", 61)]
        self.assertEqual(dedupe(events), [events[0], events[2]])

    def test_different_users_and_kinds(self):
        events = [ev("u1", "click", 0), ev("u2", "click", 1), ev("u1", "view", 2)]
        self.assertEqual(dedupe(events), events)


if __name__ == "__main__":
    unittest.main()
