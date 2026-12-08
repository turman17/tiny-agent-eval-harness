import unittest

from cache import TTLCache


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


class TestTTLCache(unittest.TestCase):
    def test_put_get(self):
        c = TTLCache(2, ttl=10, clock=FakeClock())
        c.put("a", 1)
        self.assertEqual(c.get("a"), 1)
        self.assertIsNone(c.get("missing"))

    def test_expires(self):
        clock = FakeClock()
        c = TTLCache(2, ttl=10, clock=clock)
        c.put("a", 1)
        clock.now = 11
        self.assertIsNone(c.get("a"))


if __name__ == "__main__":
    unittest.main()
