"""Pair the lines of one official release across languages.

Param 2 gives the similarity of every English line to every translated line.
Plain dynamic programming then picks the best pairing that keeps document order.
Equal line counts are NOT proof of alignment: Gujarati and Telugu have the same
number of lines as English, but are shifted.
"""
import numpy as np


def align(A, B, gap=0.0, floor=0.55):
    """A, B: unit vectors. Returns {row in A: (row in B, cosine, margin)}; margin is
    the lead over the best other line of B, so repeated sentences score about 0."""
    S = A @ B.T
    W = S - floor
    n, m = S.shape
    D = np.zeros((n + 1, m + 1))
    step = np.zeros((n + 1, m + 1), dtype=int)
    D[1:, 0] = np.arange(1, n + 1) * -gap
    D[0, 1:] = np.arange(1, m + 1) * -gap
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            opts = (D[i - 1, j - 1] + W[i - 1, j - 1], D[i - 1, j] - gap, D[i, j - 1] - gap)
            step[i, j] = int(np.argmax(opts))
            D[i, j] = opts[step[i, j]]
    out, i, j = {}, n, m
    while i and j:
        s = step[i, j]
        if s == 0:
            other = np.delete(S[i - 1], j - 1)
            if S[i - 1, j - 1] >= floor:
                out[i - 1] = (j - 1, float(S[i - 1, j - 1]), float(S[i - 1, j - 1] - other.max()))
            i, j = i - 1, j - 1
        elif s == 1:
            i -= 1
        else:
            j -= 1
    return out
