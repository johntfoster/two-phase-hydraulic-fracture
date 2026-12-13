"""Current-section phase profiles for GOAL item 9; no aperture inferred from flow.

The caller supplies an independently measured interval and reconstructed phase
fractions, relative volume fluxes and solid velocities at exact current-map
inverse points. Interface traces are retained because intrinsic velocity can
jump when phase fraction is discontinuous. This is measurement infrastructure,
not evidence that a diffuse opening is physically identified or resolved.
"""
import numpy as np

from opening_geometry import MeasurementError, inverse_map, mesh_section, unit


def phase_section(cells, origin, normal, interval, evaluate, order=8):
    """Integrate each phase in current line measure, cell by cell.

    evaluate(cell, local_coordinate, current_point) returns phi (phases), q
    (phases,2), vs (2). q is the spatial solid-relative volume flux, not its
    Piola transform. Optional rho gives phase mass flux. No phase is clipped or
    weighted out: absent phases must be handled by a separate explicit adapter.
    """
    if not isinstance(order, int) or order < 2:
        raise MeasurementError('Require quadrature order at least two.')
    cells = np.asarray(cells, dtype=float)
    origin = np.asarray(origin, dtype=float)
    n = unit(normal); tangent = np.array([n[1], -n[0]])
    geometry = mesh_section(cells, origin, n, interval)
    z, w = np.polynomial.legendre.leggauss(order)
    samples, traces = [], []
    phase_count = None

    def sample(cell, coordinate):
        nonlocal phase_count
        point = origin+coordinate*n
        local = inverse_map(cells[cell], point)
        if local is None:
            raise MeasurementError('Current profile sample has no inverse map.')
        data = evaluate(cell, local, point)
        phi, q, vs = [np.asarray(data[key], dtype=float) for key in ['phi', 'q', 'vs']]
        if phi.ndim != 1 or not len(phi) or q.shape != (len(phi), 2) or vs.shape != (2,):
            raise MeasurementError('Inconsistent phase profile shapes.')
        if not all(np.all(np.isfinite(v)) for v in [phi, q, vs]) or np.any(phi <= 0) or np.any(phi > 1) or np.sum(phi) > 1+32*np.finfo(float).eps:
            raise MeasurementError('Nonfinite or absent/inadmissible phase; no clipping permitted.')
        if phase_count is None:
            phase_count = len(phi)
        if phase_count != len(phi):
            raise MeasurementError('Phase count changed along the section.')
        relative = q/phi[:, None]
        result = dict(cell=int(cell), coordinate=float(coordinate), point=point.tolist(),
                      phi=phi.tolist(), relative_volume_flux=(q@tangent).tolist(),
                      relative_velocity=(relative@tangent).tolist(),
                      intrinsic_velocity=((relative+vs)@tangent).tolist(),
                      solid_velocity=float(vs@tangent),
                      absolute_volume_flux=((q+phi[:, None]*vs)@tangent).tolist())
        for key in ['intrinsic_velocity_normal_gradient', 'relative_velocity_normal_gradient',
                    'physical_shear_heating', 'pressure']:
            if key in data:
                value = np.asarray(data[key], dtype=float)
                if value.shape != phi.shape or not np.all(np.isfinite(value)):
                    raise MeasurementError('Invalid phase profile diagnostic: '+key)
                result[key] = value.tolist()
        if 'rho' in data:
            rho = np.asarray(data['rho'], dtype=float)
            if rho.shape != phi.shape or np.any(rho <= 0) or not np.all(np.isfinite(rho)):
                raise MeasurementError('Invalid phase densities.')
            result['absolute_mass_flux'] = (rho*np.array(result['absolute_volume_flux'])).tolist()
        return result

    for chord in geometry['chords']:
        cell = chord['cell']; lo, hi = chord['clipped_interval']
        for coordinate, weight in zip((lo+hi)/2+(hi-lo)/2*z, (hi-lo)/2*w):
            result = sample(cell, coordinate); result['weight'] = float(weight)
            samples.append(result)
        traces.append(dict(cell=cell, lower=sample(cell, lo), upper=sample(cell, hi)))
    totals = {}
    for key in ['relative_volume_flux', 'absolute_volume_flux', 'absolute_mass_flux']:
        present = [key in row for row in samples]
        if any(present) and not all(present):
            raise MeasurementError('Density availability changed within the section.')
        if all(present):
            totals[key] = np.sum([row['weight']*np.asarray(row[key]) for row in samples], axis=0).tolist()
    jumps = []
    for left, right in zip(traces[:-1], traces[1:]):
        jumps.append(dict(coordinate=left['upper']['coordinate'], cells=[left['cell'], right['cell']],
            intrinsic_velocity_jump=(np.array(right['lower']['intrinsic_velocity'])-
                                     left['upper']['intrinsic_velocity']).tolist(),
            relative_volume_flux_jump=(np.array(right['lower']['relative_volume_flux'])-
                                       left['upper']['relative_volume_flux']).tolist()))
    return dict(geometry=geometry, tangent=tangent.tolist(), quadrature_order=order,
                samples=samples, one_sided_traces=traces, interface_jumps=jumps,
                integrated=totals, physical_side_identification_accepted=False,
                opening_resolution_item9='outstanding')


def localization(coordinates, weights, cell_ids, density):
    """Signed integrals and quadrature-sampled positive localization.

    Quantile locations are weighted sample positions, not continuum width
    certificates. Repeat with finer section quadrature to establish their
    accuracy. Cell contributions retain full locations rather than just counts.
    """
    s, w, cells, f = [np.asarray(v) for v in [coordinates, weights, cell_ids, density]]
    if s.ndim != 1 or not len(s) or any(v.shape != s.shape for v in [w, cells, f]):
        raise MeasurementError('Inconsistent localization samples.')
    if not all(np.all(np.isfinite(v)) for v in [s, w, cells, f]) or np.any(w <= 0):
        raise MeasurementError('Invalid localization weights or samples.')
    positive = w*np.maximum(f, 0); total = float(np.sum(positive))
    result = dict(signed_integral=float(w@f), negative_integral=float(w@np.minimum(f, 0)),
                  positive_integral=total, quantile_convention='weighted_sample_positions',
                  span_5_95=None, peak_coordinate=None, cells_carrying_90_percent=[])
    if total == 0:
        return result
    order = np.argsort(s); cumulative = np.cumsum(positive[order])
    quantiles = [float(s[order[min(np.searchsorted(cumulative, q*total), len(s)-1)]]) for q in [.05, .95]]
    result.update(span_5_95=quantiles, peak_coordinate=float(s[np.argmax(f)]))
    contributions = []
    for cell in np.unique(cells):
        selected = cells == cell
        contributions.append(dict(cell=int(cell), positive_integral=float(np.sum(positive[selected])),
                                  sampled_interval=[float(np.min(s[selected])), float(np.max(s[selected]))]))
    contributions.sort(key=lambda v: (-v['positive_integral'], v['cell']))
    carried = 0.
    for record in contributions:
        result['cells_carrying_90_percent'].append(record); carried += record['positive_integral']
        if carried >= .9*total:
            break
    return result


def cumulative_localization(chords, evaluate, relative_tolerance=1e-9):
    """Integrate signed density cellwise and solve positive 5/95 percentiles.

    evaluate(cell, current_normal_coordinate) returns the scalar density.
    Discontinuities at cell interfaces are integrated from their own sides.
    Repeated chords of one cell are aggregated for the 90-percent cell set.
    Error estimates are quadrature diagnostics, not rigorous interval bounds.
    """
    from scipy.integrate import quad
    from scipy.optimize import brentq, minimize_scalar
    import warnings
    from scipy.integrate import IntegrationWarning

    if not np.isfinite(relative_tolerance) or not 1e-12 <= relative_tolerance <= 1e-3:
        raise MeasurementError('Require an integration tolerance from 1e-12 through 1e-3.')
    if not chords:
        raise MeasurementError('Require current section chords.')
    records, peak_candidates = [], []
    by_cell = {}; cursor = None
    scale = max(abs(float(v)) for r in chords for v in r['clipped_interval'])
    for chord in chords:
        cell = int(chord['cell']); lo, hi = map(float, chord['clipped_interval'])
        if not np.isfinite(lo+hi) or lo >= hi:
            raise MeasurementError('Invalid localization interval.')
        if cursor is not None and abs(lo-cursor)>max((hi-lo)*1e-8,128*np.finfo(float).eps*scale):
            raise MeasurementError('Localization intervals have a gap or overlap.')
        cursor = hi; cache = {}
        def value(s):
            s = float(s)
            if s not in cache:
                f = float(evaluate(cell, s))
                if not np.isfinite(f):
                    raise MeasurementError('Nonfinite localization density.')
                cache[s] = f
            return cache[s]
        def integral(low, high, positive=True):
            if low==high:
                return 0., 0.
            with warnings.catch_warnings():
                warnings.simplefilter('error', IntegrationWarning)
                return quad(lambda s:max(value(s),0.) if positive else min(value(s),0.),
                            low,high,epsabs=0.,epsrel=relative_tolerance,limit=200)
        positive, error_positive = integral(lo,hi)
        negative, error_negative = integral(lo,hi,False)
        records.append(dict(cell=cell,interval=[lo,hi],positive_integral=positive,
                            negative_integral=negative,estimated_error=error_positive+error_negative))
        row=by_cell.setdefault(cell,dict(cell=cell,positive_integral=0.,current_intervals=[]))
        row['positive_integral']+=positive;row['current_intervals'].append([lo,hi])
        # Retain endpoint and local subinterval maxima; do not claim a global
        # certificate for an arbitrary scalar callback.
        grid=np.linspace(lo,hi,33);values=np.array([value(s) for s in grid])
        peak_candidates.extend((float(v),float(s)) for v,s in zip(values,grid))
        for i in range(1,len(grid)-1):
            if values[i]>0 and values[i]>=values[i-1] and values[i]>=values[i+1]:
                optimum=minimize_scalar(lambda s:-value(s),bounds=(grid[i-1],grid[i+1]),method='bounded',
                                        options={'xatol':(hi-lo)*1e-10})
                if optimum.success:
                    peak_candidates.append((value(optimum.x),float(optimum.x)))
    total=sum(r['positive_integral'] for r in records);negative=sum(r['negative_integral'] for r in records)
    result=dict(signed_integral=total+negative,positive_integral=total,negative_integral=negative,
                quantile_convention='cellwise_adaptive_integral_root',relative_tolerance=relative_tolerance,
                estimated_integral_error=sum(r['estimated_error'] for r in records),
                span_5_95=None,peak_coordinate=None,peak_global_certificate=False,
                cells_carrying_90_percent=[],cell_intervals=records)
    if total==0:
        return result
    quantiles=[]
    for fraction in [.05,.95]:
        target=fraction*total;before=0.
        for row in records:
            amount=row['positive_integral'];lo,hi=row['interval'];cell=row['cell']
            if amount>0 and before+amount>=target:
                def residual(s):
                    if s==lo:return before-target
                    if s==hi:return before+amount-target
                    with warnings.catch_warnings():
                        warnings.simplefilter('error',IntegrationWarning)
                        portion=quad(lambda x:max(float(evaluate(cell,x)),0.),lo,s,
                                     epsabs=0.,epsrel=relative_tolerance,limit=200)[0]
                    return before+portion-target
                quantiles.append(float(brentq(residual,lo,hi,xtol=(hi-lo)*1e-10,rtol=8*np.finfo(float).eps)))
                break
            before+=amount
        else:
            raise MeasurementError('Positive localization quantile was not bracketed.')
    result['span_5_95']=quantiles
    result['peak_coordinate']=max(peak_candidates,key=lambda pair:pair[0])[1]
    carried=0.
    for row in sorted(by_cell.values(),key=lambda r:(-r['positive_integral'],r['cell'])):
        result['cells_carrying_90_percent'].append(row);carried+=row['positive_integral']
        if carried>=.9*total:break
    return result
