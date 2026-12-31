"""Checks that the workload programs compute correct answers."""

import os
import tempfile
import unittest

from workloads import matrix_multiply as mm
from workloads import sorting
from workloads.trace_recorder import TraceRecorder


class TestWorkloads(unittest.TestCase):

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.folder.name, "trace.txt")

    def tearDown(self):
        self.folder.cleanup()

    def test_matrix_orders_agree(self):
        a, b = mm.make_matrix(8, 1), mm.make_matrix(8, 2)
        with TraceRecorder(self.path) as recorder:
            first = mm.multiply_ijk(a, b, recorder)
        self.assertEqual(recorder.count, 2 * 8**3 + 8**2)
        with TraceRecorder(self.path) as recorder:
            second = mm.multiply_ikj(a, b, recorder)
        self.assertEqual(recorder.count, 3 * 8**3 + 8**2)
        self.assertEqual(first, second)

    def test_sorting(self):
        data = sorting.make_data(500, 5)
        for sort in (sorting.merge_sort, sorting.quick_sort):
            with TraceRecorder(self.path) as recorder:
                self.assertEqual(sort(data, recorder), sorted(data))


if __name__ == "__main__":
    unittest.main()
