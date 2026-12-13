"""Independent two-dimensional opening and current QUAD9 section measurements.

GOAL item 9 and OPENING_RESOLUTION.md define the measurement conventions.
No aperture is inferred from damage-band width, element stretch or flow.
"""
import numpy as np

from circular_mesh import shape


class MeasurementError(ValueError):
    """A section or side trace cannot be identified without ambiguity."""


def unit(vector):
    vector = np.asarray(vector, dtype=float)
    length = np.linalg.norm(vector)
    if vector.shape != (2,) or not np.isfinite(length) or length == 0:
        raise MeasurementError('Require a finite nonzero two-dimensional direction.')
    return vector / length


def side_traces(reference_normal_coordinate, displacement, damage, normal,
                degree=1, damage_threshold=.05, window=(.4, .8)):
    """Extrapolate each solid-side displacement to the same reference point.

    Coordinates are signed reference distances from that point. The supplied
    current normal must rotate with the section. Fits use samples satisfying
    the chosen intact-side damage threshold and reference-distance window.
    Fit residuals and changes under other windows are diagnostics, not error
    bounds on a diffuse-field physical opening.
    """
    r = np.asarray(reference_normal_coordinate, dtype=float)
    u = np.asarray(displacement, dtype=float)
    d = np.asarray(damage, dtype=float)
    n = unit(normal)
    if r.ndim != 1 or u.shape != (len(r), 2) or d.shape != r.shape:
        raise MeasurementError('Inconsistent side-sample arrays.')
    if not all(np.all(np.isfinite(a)) for a in (r, u, d)):
        raise MeasurementError('Nonfinite side samples.')
    lo, hi = window
    if degree not in (1, 2) or not 0 <= lo < hi or not 0 <= damage_threshold < 1:
        raise MeasurementError('Invalid side-fit degree, damage threshold or window.')
    result = {}
    for name, sign in [('minus', -1), ('plus', 1)]:
        selected = ((sign*r >= lo) & (sign*r <= hi) &
                    (sign*r > 0) & (d <= damage_threshold))
        if np.count_nonzero(selected) < degree + 2:
            raise MeasurementError(f'Insufficient intact {name}-side samples.')
        design = np.polynomial.polynomial.polyvander(r[selected]/hi, degree)
        coefficients, _, rank, singular = np.linalg.lstsq(design, u[selected], rcond=None)
        if rank != degree+1 or singular[0]/singular[-1] > 1e10:
            raise MeasurementError(f'Ill-conditioned {name}-side extrapolation.')
        result[name] = dict(trace=coefficients[0].tolist(),
                            samples=int(np.count_nonzero(selected)),
                            condition=float(singular[0]/singular[-1]),
                            maximum_fit_residual=float(np.max(np.linalg.norm(
                                design@coefficients-u[selected], axis=1))))
    jump = np.asarray(result['plus']['trace'])-result['minus']['trace']
    opening = float(n@jump)
    result.update(opening=opening, normal=n.tolist(),
                  tangential_jump=float(np.array([n[1], -n[0]])@jump),
                  degree=degree, damage_threshold=damage_threshold,
                  reference_window=list(window),
                  status='positive' if opening > 0 else 'closed_or_negative')
    return result


def inverse_map(current_nodes, point, tolerance=1e-11):
    """Invert a regular QUAD9 map; retain only reference-square solutions."""
    nodes = np.asarray(current_nodes, dtype=float)
    point = np.asarray(point, dtype=float)
    scale = max(np.ptp(nodes, axis=0).max(), np.finfo(float).tiny)
    solutions = []
    for seed in [(0., 0.), (-.7, -.7), (.7, -.7), (.7, .7), (-.7, .7)]:
        z = np.array(seed)
        for _ in range(35):
            N, gradient = shape(*z)
            error = N@nodes-point
            if np.linalg.norm(error) <= tolerance*scale:
                if np.max(abs(z)) <= 1+1e-8 and not any(
                        np.linalg.norm(z-old) < 1e-7 for old in solutions):
                    solutions.append(z.copy())
                break
            try:
                step = np.linalg.solve(nodes.T@gradient, error)
            except np.linalg.LinAlgError:
                break
            if not np.all(np.isfinite(step)) or np.linalg.norm(step) > 1e3:
                break
            z -= step
    if len(solutions) > 1:
        raise MeasurementError('Multiple inverse-map solutions in one current cell.')
    return solutions[0] if solutions else None


def cell_chords(current_nodes, origin, normal, tolerance=1e-10):
    """Intersect the current line origin+s*normal with exact Q2 cell edges.

    The Jacobian is checked on a 5 by 5 reference grid. This is a diagnostic
    for regular maps, not a global injectivity certificate. Coincident edges
    are rejected rather than counted twice. Multiple disjoint chords are
    retained when their inverse-map midpoint lies in the reference cell.
    """
    nodes = np.asarray(current_nodes, dtype=float)
    origin = np.asarray(origin, dtype=float)
    n = unit(normal)
    t = np.array([n[1], -n[0]])
    if nodes.shape != (9, 2) or not np.all(np.isfinite(nodes)):
        raise MeasurementError('Require nine finite current QUAD9 coordinates.')
    scale = max(np.ptp(nodes, axis=0).max(), np.finfo(float).tiny)
    # Tensor Bernstein coefficients bound the entire curved map, including
    # excursions beyond its nodal or vertex bounding box.
    projected = (nodes-origin)@t
    bound = projected[np.array([[0, 4, 1], [7, 8, 5], [3, 6, 2]])].copy()
    bound[:, 1] = 2*bound[:, 1]-(bound[:, 0]+bound[:, 2])/2
    bound[1, :] = 2*bound[1, :]-(bound[0, :]+bound[2, :])/2
    if np.min(bound) > tolerance*scale or np.max(bound) < -tolerance*scale:
        return []
    for xi in np.linspace(-1, 1, 5):
        for eta in np.linspace(-1, 1, 5):
            determinant = np.linalg.det(nodes.T@shape(xi, eta)[1])
            if determinant <= 0:
                raise MeasurementError('Nonpositive sampled current-map Jacobian.')
    intersections = []
    for a, b, m in [(0, 1, 4), (1, 2, 5), (2, 3, 6), (3, 0, 7)]:
        A = (nodes[a]+nodes[b])/2-nodes[m]
        B = (nodes[b]-nodes[a])/2
        C = nodes[m]-origin
        coefficients = np.array([t@C, t@B, t@A])
        coefficients[abs(coefficients) < tolerance*scale] = 0
        if not np.any(coefficients):
            raise MeasurementError('Section coincides with a current cell edge.')
        for root in np.polynomial.polynomial.polyroots(coefficients):
            if abs(root.imag) > 1e-8 or not -1-1e-8 <= root.real <= 1+1e-8:
                continue
            z = float(np.clip(root.real, -1, 1))
            s = float(n@(A*z*z+B*z+C))
            if not any(abs(s-old) < tolerance*scale for old in intersections):
                intersections.append(s)
    intersections.sort()
    chords = []
    for lo, hi in zip(intersections[:-1], intersections[1:]):
        if hi-lo <= tolerance*scale:
            continue
        midpoint = origin+(lo+hi)/2*n
        if inverse_map(nodes, midpoint) is not None:
            chords.append([lo, hi])
    return chords


def mesh_section(current_cells, origin, normal, opening_interval, cell_ids=None):
    """Report full current chords and their clipped portions in the opening."""
    cells = np.asarray(current_cells, dtype=float)
    low, high = opening_interval
    if not low < high:
        raise MeasurementError('Opening interval is closed, negative or reversed.')
    ids = range(len(cells)) if cell_ids is None else cell_ids
    if len(ids) != len(cells) or len(set(ids)) != len(cells):
        raise MeasurementError('Cell identifiers must be unique and complete.')
    records = []
    coordinate_scale = max(np.max(abs(cells)), np.max(abs(np.asarray(origin))), high-low)
    roundoff = np.finfo(float).eps*coordinate_scale
    overlap_tolerance = max((high-low)*1e-12, 16*roundoff)
    coverage_tolerance = max((high-low)*1e-8, 128*roundoff)
    for identifier, nodes in zip(ids, cells):
        for lo, hi in cell_chords(nodes, origin, normal):
            clipped = max(0., min(hi, high)-max(lo, low))
            if clipped > overlap_tolerance:
                records.append(dict(cell=int(identifier), full_interval=[lo, hi],
                                    full_chord=hi-lo, opening_overlap=clipped,
                                    clipped_interval=[max(lo, low), min(hi, high)]))
    records.sort(key=lambda r: r['clipped_interval'][0])
    cursor = low
    for record in records:
        lo, hi = record['clipped_interval']
        if abs(lo-cursor) > coverage_tolerance:
            raise MeasurementError('Current section has a coverage gap or overlapping cells.')
        cursor = hi
    if not records or abs(cursor-high) > coverage_tolerance:
        raise MeasurementError('Current mesh does not cover the measured opening.')
    lengths = [r['full_chord'] for r in records]
    return dict(opening=high-low, opening_interval=[low, high], chords=records,
                intersecting_cells=len(set(r['cell'] for r in records)),
                current_spacing_minimum=min(lengths),
                current_spacing_median=float(np.median(lengths)),
                current_spacing_maximum=max(lengths),
                effective_current_elements=(high-low)/max(lengths))
