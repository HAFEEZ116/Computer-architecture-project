"""Performance statistics."""


class CacheStatistics:
    """Counts hits and misses and calculates the rates."""

    def __init__(self):
        self.total_accesses = 0
        self.hits = 0

    def record(self, hit):
        self.total_accesses += 1
        if hit:
            self.hits += 1

    @property
    def misses(self):
        return self.total_accesses - self.hits

    @property
    def hit_rate(self):
        if self.total_accesses == 0:
            return 0.0
        return self.hits / self.total_accesses

    @property
    def miss_rate(self):
        if self.total_accesses == 0:
            return 0.0
        return self.misses / self.total_accesses

    def __str__(self):
        return (f"Total accesses : {self.total_accesses}\n"
                f"Cache hits     : {self.hits}\n"
                f"Cache misses   : {self.misses}\n"
                f"Hit rate       : {self.hit_rate:.4f}\n"
                f"Miss rate      : {self.miss_rate:.4f}")
