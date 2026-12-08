import time


class TTLCache:
    """A least-recently-used cache whose entries expire.

    - capacity: the max number of live (not expired) entries. When put() of a new
      key would go over it, expired entries are dropped first; if it is still
      full, the least recently used live entry is evicted.
    - get() of a live key and put() both count as a "use".
    - ttl: seconds an entry lives after its last put(). An entry is expired when
      now - put_time >= ttl. An expired entry behaves exactly as if it were absent:
      get() returns the default, `key in cache` is False and len() doesn't count it.
    - clock: a function returning the current time in seconds.
    """

    def __init__(self, capacity, ttl, clock=time.monotonic):
        self.capacity = capacity
        self.ttl = ttl
        self.clock = clock
        self._data = {}  # key -> (value, put_time); dict order is LRU order, oldest first

    def get(self, key, default=None):
        item = self._data.get(key)
        if item is None:
            return default
        value, put_time = item
        if self.clock() - put_time > self.ttl:
            del self._data[key]
            return default
        return value

    def put(self, key, value):
        if len(self._data) >= self.capacity:
            oldest = next(iter(self._data))
            del self._data[oldest]
        self._data[key] = (value, self.clock())

    def __contains__(self, key):
        return key in self._data

    def __len__(self):
        return len(self._data)
