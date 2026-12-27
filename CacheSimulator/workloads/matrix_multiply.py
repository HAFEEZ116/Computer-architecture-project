"""Matrix multiplication C = A x B with two loop orders.

Matrices are stored in row-major order:
    address of M[i][j] = base of M + (i * n + j) * INT_SIZE
"""

import random

from workloads.trace_recorder import BASE_A, BASE_B, BASE_C, INT_SIZE


def make_matrix(n, seed):
    """n x n matrix of small random numbers (same seed, same matrix)."""
    generator = random.Random(seed)
    return [[generator.randint(0, 9) for _ in range(n)] for _ in range(n)]


def address(base, i, j, n):
    return base + (i * n + j) * INT_SIZE


def multiply_ijk(a, b, recorder):
    n = len(a)
    c = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            total = 0                      # kept in a register, not traced
            for k in range(n):
                recorder.read(address(BASE_A, i, k, n))
                recorder.read(address(BASE_B, k, j, n))
                total += a[i][k] * b[k][j]
            recorder.write(address(BASE_C, i, j, n))
            c[i][j] = total
    return c


def multiply_ikj(a, b, recorder):
    n = len(a)
    c = [[0] * n for _ in range(n)]        # setting C to zero is not traced
    for i in range(n):
        for k in range(n):
            recorder.read(address(BASE_A, i, k, n))
            value = a[i][k]                # reused for the whole j loop
            for j in range(n):
                recorder.read(address(BASE_B, k, j, n))
                recorder.read(address(BASE_C, i, j, n))
                c[i][j] += value * b[k][j]
                recorder.write(address(BASE_C, i, j, n))
    return c
