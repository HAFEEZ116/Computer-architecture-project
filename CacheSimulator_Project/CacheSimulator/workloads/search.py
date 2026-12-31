"""Linear and binary search over the same sorted array."""
import random
from workloads.trace_recorder import BASE_ARRAY, INT_SIZE


def search(size, recorder, binary, lookups=200, seed=6):
    data = list(range(0, size * 2, 2))           # sorted values
    targets = random.Random(seed).choices(data, k=lookups)
    for target in targets:
        low, high = 0, size - 1
        i = 0
        while low <= high:
            i = (low + high) // 2 if binary else low
            recorder.read(BASE_ARRAY + i * INT_SIZE)
            if data[i] == target:
                break
            if data[i] < target:
                low = i + 1
            else:
                high = i - 1
