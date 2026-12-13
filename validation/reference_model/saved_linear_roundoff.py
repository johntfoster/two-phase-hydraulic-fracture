"""Read real64/int64 PETSc exports and bound residual evaluation roundoff.

The bound applies to evaluating the same saved A, x and b, not to solving
the system. It never replaces the required true-residual convergence gate.
"""
from pathlib import Path
import numpy as np


def residual_roundoff(matrix, rhs, solution):
    matrix, rhs, solution = map(Path, (matrix, rhs, solution))
    header = np.fromfile(matrix, dtype='>i8', count=4)
    assert len(header) == 4 and header[0] == 1211216
    _, rows, columns, nnz = map(int, header)
    assert rows == columns and rows > 0 and nnz > 0
    assert matrix.stat().st_size == 32 + 8*rows + 16*nnz
    counts = np.memmap(matrix, dtype='>i8', mode='r', offset=32, shape=(rows,))
    assert np.all(counts >= 0) and int(counts.sum()) == nnz
    indices = np.memmap(matrix, dtype='>i8', mode='r', offset=32+8*rows, shape=(nnz,))
    values = np.memmap(matrix, dtype='>f8', mode='r', offset=32+8*rows+8*nnz, shape=(nnz,))

    def vector(path):
        h = np.fromfile(path, dtype='>i8', count=2)
        assert list(h) == [1211214, rows]
        assert path.stat().st_size == 16+8*rows
        v = np.fromfile(path, dtype='>f8', offset=16)
        assert np.all(np.isfinite(v))
        return v

    b, x = vector(rhs), vector(solution)
    residual = np.empty(rows)
    error = np.empty(rows)
    eps = np.finfo(float).eps

    def gamma(n):
        assert n*eps < 1
        return n*eps/(1-n*eps)

    start = 0
    for i, count in enumerate(counts):
        end = start + int(count)
        cols = np.asarray(indices[start:end], dtype=np.int64)
        row = np.asarray(values[start:end], dtype=float)
        assert np.all((cols >= 0) & (cols < columns)) and np.all(np.isfinite(row))
        products = row*x[cols]
        magnitude = float(np.sum(np.abs(products))) + abs(b[i])
        residual[i] = np.sum(products)-b[i]
        # Cover separate products, summation and subtraction. Inflate the
        # computed absolute sum by its own rounding error.
        error[i] = gamma(2*int(count)+2)*magnitude/(1-gamma(int(count)+2))
        start = end
    norm = float(np.linalg.norm(residual))
    evaluation_bound = float(np.linalg.norm(error))
    norm_bound = gamma(2*rows+2)*(norm+evaluation_bound)
    # Both evaluations can round in opposite directions. Include the
    # independently bounded accumulation and Euclidean-norm errors twice.
    comparison_bound = 2*(evaluation_bound+norm_bound)
    return dict(rows=rows, nonzeros=nnz, maximum_row_nonzeros=int(counts.max()),
                rhs_norm=float(np.linalg.norm(b)), residual_norm=norm,
                same_saved_system_residual_comparison_bound=comparison_bound,
                strict_solution_gate=max(1e-16, 1e-11*float(np.linalg.norm(b))),
                all_entries_finite=True)
