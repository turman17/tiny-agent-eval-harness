import unittest

from cache import TTLCache


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


def make(capacity=2, ttl=10):
    clock = FakeClock()
    return TTLCache(capacity, ttl=ttl, clock=clock), clock


class TestTTLCacheHidden(unittest.TestCase):
    def test_put_get(self):
        c, _ = make()
        c.put("a", 1)
        self.assertEqual(c.get("a"), 1)

    def test_expires_exactly_at_ttl(self):
        c, clock = make()
        c.put("a", 1)
        clock.now = 10
        self.assertIsNone(c.get("a"))

    def test_alive_just_before_ttl(self):
        c, clock = make()
        c.put("a", 1)
        clock.now = 9.99
        self.assertEqual(c.get("a"), 1)

    def test_get_counts_as_use(self):
        c, _ = make()
        c.put("a", 1)
        c.put("b", 2)
        c.get("a")
        c.put("c", 3)  # b is now least recently used
        self.assertEqual(c.get("a"), 1)
        self.assertIsNone(c.get("b"))
        self.assertEqual(c.get("c"), 3)

    def test_updating_key_does_not_evict(self):
        c, _ = make()
        c.put("a", 1)
        c.put("b", 2)
        c.put("a", 10)
        self.assertEqual(c.get("a"), 10)
        self.assertEqual(c.get("b"), 2)

    def test_put_counts_as_use(self):
        c, _ = make()
        c.put("a", 1)
        c.put("b", 2)
        c.put("a", 10)  # a is now most recent, b is least recent
        c.put("c", 3)
        self.assertEqual(c.get("a"), 10)
        self.assertIsNone(c.get("b"))

    def test_update_resets_ttl(self):
        c, clock = make()
        c.put("a", 1)
        clock.now = 8
        c.put("a", 2)
        clock.now = 15
        self.assertEqual(c.get("a"), 2)

    def test_expired_dropped_before_lru_eviction(self):
        c, clock = make()
        c.put("a", 1)
        clock.now = 1
        c.put("b", 2)
        clock.now = 2
        c.get("a")  # LRU order is now b, a
        clock.now = 10.5  # a expired (put at 0), b still live (put at 1)
        c.put("c", 3)
        self.assertEqual(c.get("b"), 2)
        self.assertEqual(c.get("c"), 3)

    def test_contains_ignores_expired(self):
        c, clock = make()
        c.put("a", 1)
        self.assertIn("a", c)
        clock.now = 10
        self.assertNotIn("a", c)

    def test_len_ignores_expired(self):
        c, clock = make()
        c.put("a", 1)
        clock.now = 5
        c.put("b", 2)
        self.assertEqual(len(c), 2)
        clock.now = 12
        self.assertEqual(len(c), 1)
