"""Match saved normalized KGD times without interpolating adaptive histories."""
import numpy as np


def saved_time_pairs(coarse, fine, requested):
    arrays = [np.asarray(a, dtype=float) for a in [coarse, fine]]
    for a in arrays:
        assert a.ndim == 1 and len(a) and np.isfinite(a).all()
        assert a[0] == 0 and np.all(np.diff(a) > 0)
    targets = sorted({0., *map(float, requested)})
    assert targets and np.isfinite(targets).all() and min(targets) >= 0
    records = []
    for target in targets:
        tolerance = 1e-12*max(1., abs(target))
        indices = []
        actual = []
        for a in arrays:
            found = np.flatnonzero(abs(a-target) <= tolerance)
            assert len(found) == 1, ('Requested time must identify one saved state.', target, found.tolist())
            indices.append(int(found[0]))
            actual.append(float(a[found[0]]))
        assert abs(actual[0]-actual[1]) <= tolerance
        records.append(dict(requested_normalized_time=target, indices=indices,
            actual_normalized_times=actual, absolute_time_difference=abs(actual[0]-actual[1]),
            normalized_time_matching_tolerance=tolerance))
    return records
