"""Array traversal and linked list traversal over the same values.

Array element i : BASE_ARRAY + i * INT_SIZE
Linked list node: BASE_LIST + slot * NODE_SIZE
    value is at node address + 0, next pointer is at node address + 4
The slots are shuffled, so neighbouring nodes of the list are usually
not neighbours in memory.
"""

import random

from workloads.trace_recorder import (BASE_ARRAY, BASE_LIST, INT_SIZE,
                                      NODE_SIZE)


class Node:
    def __init__(self, value, address):
        self.value = value
        self.address = address   # simulated address of this node
        self.next = None


def make_values(size, seed):
    generator = random.Random(seed)
    return [generator.randint(0, 99) for _ in range(size)]


def build_linked_list(values, seed):
    """Build a linked list with a random node layout. Return the head."""
    slots = list(range(len(values)))
    random.Random(seed).shuffle(slots)

    head = None
    # build from the last value to the first
    for value, slot in zip(reversed(values), reversed(slots)):
        node = Node(value, BASE_LIST + slot * NODE_SIZE)
        node.next = head
        head = node
    return head


def traverse_array(values, passes, recorder):
    total = 0
    for _ in range(passes):
        for i in range(len(values)):
            recorder.read(BASE_ARRAY + i * INT_SIZE)
            total += values[i]
    return total


def traverse_linked_list(head, passes, recorder):
    total = 0
    for _ in range(passes):
        node = head
        while node is not None:
            recorder.read(node.address)              # value
            total += node.value
            recorder.read(node.address + INT_SIZE)   # next pointer
            node = node.next
    return total
