"""Merge sort and quick sort, recording every read and write of the data.

    element i of the array      : BASE_SORT + i * INT_SIZE
    element i of the temp array : BASE_TEMP + i * INT_SIZE  (merge sort only)
"""

import random

from workloads.trace_recorder import BASE_SORT, BASE_TEMP, INT_SIZE


def make_data(size, seed):
    generator = random.Random(seed)
    return [generator.randint(0, 1000000) for _ in range(size)]


class TracedArray:
    """A list that records an access every time it is read or written."""

    def __init__(self, values, base, recorder):
        self.values = values
        self.base = base
        self.recorder = recorder

    def __getitem__(self, i):
        self.recorder.read(self.base + i * INT_SIZE)
        return self.values[i]

    def __setitem__(self, i, value):
        self.recorder.write(self.base + i * INT_SIZE)
        self.values[i] = value


def merge_sort(data, recorder):
    """Sort a copy of data and return it."""
    array = TracedArray(list(data), BASE_SORT, recorder)
    temp = TracedArray([0] * len(data), BASE_TEMP, recorder)
    _merge_sort(array, temp, 0, len(data) - 1)
    return array.values


def _merge_sort(array, temp, low, high):
    if low >= high:
        return
    middle = (low + high) // 2
    _merge_sort(array, temp, low, middle)
    _merge_sort(array, temp, middle + 1, high)

    # merge the two sorted halves into temp
    left, right = low, middle + 1
    for position in range(low, high + 1):
        if left > middle:
            temp[position] = array[right]
            right += 1
        elif right > high:
            temp[position] = array[left]
            left += 1
        else:
            first, second = array[left], array[right]
            if first <= second:
                temp[position] = first
                left += 1
            else:
                temp[position] = second
                right += 1

    # copy the result back
    for position in range(low, high + 1):
        array[position] = temp[position]


def quick_sort(data, recorder):
    """Sort a copy of data and return it (last element is the pivot)."""
    array = TracedArray(list(data), BASE_SORT, recorder)
    _quick_sort(array, 0, len(data) - 1)
    return array.values


def _quick_sort(array, low, high):
    if low >= high:
        return
    pivot = array[high]
    boundary = low                 # next position for a small element
    for i in range(low, high):
        value = array[i]
        if value < pivot:
            array[i] = array[boundary]
            array[boundary] = value
            boundary += 1
    array[high] = array[boundary]
    array[boundary] = pivot
    _quick_sort(array, low, boundary - 1)
    _quick_sort(array, boundary + 1, high)
