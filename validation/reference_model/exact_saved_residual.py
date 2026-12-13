"""Evaluate a small saved A*x-b exactly for the represented binary64 data.

Products and row sums use integers with power-of-two denominators. Only the
final norm is rounded, to eighty decimal significant digits. This diagnoses
residual-evaluation error; it does not change a solver acceptance tolerance.
"""
from pathlib import Path
from decimal import Decimal, localcontext
from fractions import Fraction
import argparse
import hashlib
import json

import numpy as np


def ratio(value):
    numerator, denominator = float(value).as_integer_ratio()
    return numerator, denominator.bit_length()-1


def norm(pairs):
    power = max(p for _, p in pairs)
    numerator = sum(n*n << (2*(power-p)) for n, p in pairs)
    with localcontext() as context:
        context.prec = 80
        return (Decimal(numerator)/Decimal(1 << (2*power))).sqrt()


def evaluate(matrix, rhs, solution):
    matrix, rhs, solution = map(Path, [matrix, rhs, solution])
    h = np.fromfile(matrix, dtype='>i8', count=4)
    assert len(h) == 4 and h[0] == 1211216
    _, rows, columns, nnz = map(int, h)
    assert 0 < rows == columns <= 10000, 'Exact diagnostic is limited to small systems.'
    assert matrix.stat().st_size == 32+8*rows+16*nnz
    counts = np.fromfile(matrix, dtype='>i8', count=rows, offset=32)
    assert np.all(counts >= 0) and int(counts.sum()) == nnz
    indices = np.fromfile(matrix, dtype='>i8', count=nnz, offset=32+8*rows)
    values = np.fromfile(matrix, dtype='>f8', count=nnz, offset=32+8*rows+8*nnz)
    assert np.all((indices >= 0) & (indices < columns)) and np.all(np.isfinite(values))

    def vector(path):
        assert list(np.fromfile(path, dtype='>i8', count=2)) == [1211214, rows]
        assert path.stat().st_size == 16+8*rows
        v = np.fromfile(path, dtype='>f8', offset=16)
        assert np.all(np.isfinite(v))
        return v

    b, x = vector(rhs), vector(solution)
    bx, xx = [ratio(v) for v in b], [ratio(v) for v in x]
    residuals, approximate, extended = [], [], []
    start = 0
    for i, count in enumerate(counts):
        end = start+int(count)
        c, v = indices[start:end], values[start:end]
        products = []
        for col, value in zip(c, v):
            if value == 0 or x[col] == 0:
                continue
            n, p = ratio(value)
            m, q = xx[col]
            products.append((n*m, p+q))
        power = max([bx[i][1], *[p for _, p in products]])
        total = sum(n << (power-p) for n, p in products) - (bx[i][0] << (power-bx[i][1]))
        residuals.append((total, power))
        approximate.append(float(np.sum(v*x[c])-b[i]))
        extended.append(np.sum(v.astype(np.longdouble)*x[c].astype(np.longdouble))-np.longdouble(b[i]))
        start = end
    exact = norm(residuals)
    rhs_norm = norm(bx)
    gate = max(1e-16, 1e-11*float(rhs_norm))
    exact_vector = np.array([float(Fraction(n, 1 << p)) for n, p in residuals])
    return dict(rows=rows, stored_nonzeros=nnz,
        binary_data_products_and_row_sums_exact=True, norm_decimal_significant_digits=80,
        exact_residual_norm_decimal=str(exact), exact_rhs_norm_decimal=str(rhs_norm),
        exact_residual_norm=float(exact), original_strict_gate=gate,
        exact_residual_passes_original_gate=exact <= Decimal.from_float(gate),
        numpy_binary64_residual_norm=float(np.linalg.norm(approximate)),
        extended_precision_residual_norm=float(np.sqrt(np.sum(np.asarray(extended)**2))),
        extended_precision_epsilon=float(np.finfo(np.longdouble).eps),
        binary64_evaluation_error_norm=float(np.linalg.norm(np.asarray(approximate)-exact_vector)),
        extended_evaluation_error_norm=float(np.sqrt(np.sum((np.asarray(extended)-exact_vector.astype(np.longdouble))**2))),
        physical_execution_or_nonlinear_loading_accepted=False)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--matrix', type=Path, required=True)
    p.add_argument('--rhs', type=Path, required=True)
    p.add_argument('--solution', type=Path, required=True)
    p.add_argument('--name', required=True)
    a = p.parse_args()
    result = evaluate(a.matrix, a.rhs, a.solution)
    paths = [Path(__file__), a.matrix, a.rhs, a.solution]
    result['bindings'] = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    out = Path('validation/evidence/reference-model')/(a.name+'.json')
    assert not out.exists()
    out.write_text(json.dumps(result, indent=2)+'\n')
    print(out)


if __name__ == '__main__':
    main()
