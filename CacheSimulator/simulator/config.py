"""Cache configuration: the values chosen by the user."""

POLICIES = ("LRU", "FIFO", "RANDOM")


def is_power_of_two(number):
    """True for 1, 2, 4, 8, 16 and so on."""
    return number > 0 and (number & (number - 1)) == 0


def format_size(size_in_bytes):
    """Turn 4096 into '4 KB' for printing."""
    if size_in_bytes >= 1024 and size_in_bytes % 1024 == 0:
        return f"{size_in_bytes // 1024} KB"
    return f"{size_in_bytes} B"


class CacheConfig:
    """Holds one cache setup and checks that it makes sense.

    capacity      : total data size of the cache in bytes
    block_size    : size of one block in bytes
    associativity : 1 (direct mapped), 2, 4, 8, ... or "full"
    policy        : "LRU", "FIFO" or "RANDOM"
    seed          : seed for Random replacement, so results can be repeated
    """

    def __init__(self, capacity, block_size, associativity,
                 policy="LRU", seed=42, address_bits=32):
        if not is_power_of_two(capacity):
            raise ValueError("Capacity must be a power of two")
        if not is_power_of_two(block_size):
            raise ValueError("Block size must be a power of two")
        if block_size > capacity:
            raise ValueError("Block size cannot be larger than capacity")

        self.capacity = capacity
        self.block_size = block_size
        self.num_blocks = capacity // block_size

        # "full" means every block can go in any line, so there is one set
        self.is_fully_associative = (associativity == "full"
                                     or associativity == self.num_blocks)
        if associativity == "full":
            self.ways = self.num_blocks
        else:
            self.ways = associativity

        if not is_power_of_two(self.ways):
            raise ValueError("Associativity must be a power of two or 'full'")
        if self.ways > self.num_blocks:
            raise ValueError("Associativity is larger than the number of blocks")

        self.num_sets = self.num_blocks // self.ways

        self.policy = policy.upper()
        if self.policy not in POLICIES:
            raise ValueError("Policy must be LRU, FIFO or RANDOM")

        self.seed = seed
        self.address_bits = address_bits

    @property
    def organization(self):
        """Name of the cache organization."""
        if self.ways == 1:
            return "direct-mapped"
        if self.is_fully_associative:
            return "fully associative"
        return f"{self.ways}-way set associative"

    def __str__(self):
        return (f"{format_size(self.capacity)}, {self.block_size} B blocks, "
                f"{self.organization}, {self.policy}")
