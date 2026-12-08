import time
from collections import OrderedDict


class TTLCache:
    """Reference solution."""

    def __init__(self, capacity, ttl, clock=time.monotonic):
        self.capacity = capacity
        self.ttl = ttl
        self.clock = clock
        self._data = OrderedDict()

    def _expired(self, put_time):
        return self.clock() - put_time >= self.ttl

    def _purge(self):
        for key in [k for k, (_, t) in self._data.items() if self._expired(t)]:
            del self._data[key]

    def get(self, key, default=None):
        item = self._data.get(key)
        if item is None:
            return default
        if self._expired(item[1]):
            del self._data[key]
            return default
        self._data.move_to_end(key)
        return item[0]

    def put(self, key, value):
        self._data.pop(key, None)
        self._purge()
        if len(self._data) >= self.capacity:
            self._data.popitem(last=False)
        self._data[key] = (value, self.clock())

    def __contains__(self, key):
        item = self._data.get(key)
        return item is not None and not self._expired(item[1])

    def __len__(self):
        self._purge()
        return len(self._data)
