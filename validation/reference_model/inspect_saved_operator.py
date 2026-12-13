"""Inspect a real64/int64 PETSc matrix without changing or factoring it."""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np


def inspect(path):
    path = Path(path)
    h = np.fromfile(path, dtype='>i8', count=4)
    assert len(h) == 4 and h[0] == 1211216
    _, rows, cols, nnz = map(int, h)
    assert rows == cols and rows > 0 and nnz > 0
    assert path.stat().st_size == 32+8*rows+16*nnz
    counts = np.memmap(path, mode='r', dtype='>i8', offset=32, shape=(rows,))
    assert np.all(counts >= 0) and int(counts.sum()) == nnz
    indices = np.memmap(path, mode='r', dtype='>i8', offset=32+8*rows, shape=(nnz,))
    values = np.memmap(path, mode='r', dtype='>f8', offset=32+8*rows+8*nnz, shape=(nnz,))
    row_counts = np.zeros(rows, dtype=np.int64)
    column_counts = np.zeros(cols, dtype=np.int64)
    diagonal = np.zeros(rows)
    row_norms = np.zeros(rows)
    smallest, largest, start = float('inf'), 0., 0
    for i, count in enumerate(counts):
        end = start+int(count)
        c = np.asarray(indices[start:end], dtype=np.int64)
        v = np.asarray(values[start:end], dtype=float)
        assert np.all((c >= 0) & (c < cols)) and np.all(np.isfinite(v))
        assert len(np.unique(c)) == len(c), 'Duplicate stored columns in a row.'
        nonzero = v != 0
        row_counts[i] = np.count_nonzero(nonzero)
        np.add.at(column_counts, c[nonzero], 1)
        d = v[c == i]
        assert len(d) <= 1
        if len(d):
            diagonal[i] = d[0]
        absolute = np.abs(v[nonzero])
        if len(absolute):
            smallest = min(smallest, float(absolute.min()))
            largest = max(largest, float(absolute.max()))
        row_norms[i] = np.sum(absolute)
        start = end
    def top(count):
        return [dict(index=int(i), numerical_nonzeros=int(count[i]))
                for i in np.argsort(count, kind='stable')[-12:][::-1]]
    nzdiag = np.abs(diagonal[diagonal != 0])
    return dict(rows=rows, columns=cols, stored_nonzeros=nnz,
                numerical_nonzeros=int(row_counts.sum()), all_entries_finite=True,
                all_zero_rows=int(np.count_nonzero(row_counts == 0)),
                all_zero_columns=int(np.count_nonzero(column_counts == 0)),
                exact_zero_diagonal_entries=int(np.count_nonzero(diagonal == 0)),
                smallest_nonzero_diagonal_magnitude=None if not len(nzdiag) else float(nzdiag.min()),
                largest_diagonal_magnitude=float(np.max(np.abs(diagonal))),
                smallest_nonzero_entry_magnitude=smallest,
                largest_entry_magnitude=largest,
                maximum_row_absolute_sum=float(row_norms.max()),
                most_connected_rows=top(row_counts), most_connected_columns=top(column_counts),
                nonsingularity_or_condition_number_verified=False,
                semantic_variable_indices_identified=False)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--matrix', required=True, type=Path)
    p.add_argument('--name', required=True)
    a = p.parse_args()
    result = inspect(a.matrix)
    h = hashlib.sha256()
    with a.matrix.open('rb') as f:
        for block in iter(lambda: f.read(8*1024**2), b''):
            h.update(block)
    out = Path('validation/evidence/reference-model')/(a.name+'.json')
    assert not out.exists()
    out.write_text(json.dumps(dict(passed=True, scope=__doc__, matrix=str(a.matrix),
        matrix_sha256=h.hexdigest(), statistics=result, physical_execution_accepted=False,
        bindings={__file__: hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}), indent=2)+'\n')
    print(out)


if __name__ == '__main__':
    main()
