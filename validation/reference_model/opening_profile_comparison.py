"""Compare recorded cellwise phase profiles on opening-normalized coordinates.

Each cell has its own interpolant through Gauss samples and both one-sided
traces. Integrate differences on the union of cell boundaries, retaining
jumps and each phase's unweighted velocity. These are errors between recorded
interpolants; source sampling, physical sides and matched growth stages need
separate verification before a physical-resolution claim.
"""
import numpy as np
from numpy.polynomial import legendre as L


QUANTITIES = ('intrinsic_velocity', 'relative_velocity', 'relative_volume_flux')


def relative_error(error, reference):
    """Retain absolute error when the reference is exactly zero."""
    return None if reference == 0 else float(error/reference)


class RecordedProfile:
    def __init__(self, profile):
        self.profile = profile
        lo, hi = profile['geometry']['opening_interval']
        self.width = float(hi-lo)
        if not np.isfinite(self.width) or self.width <= 0:
            raise ValueError('Require a positive recorded section width.')
        self.cells = []
        traces = profile['one_sided_traces']
        if not traces:
            raise ValueError('Require one-sided cell traces.')
        samples_by_cell = {}
        for row in profile['samples']:
            samples_by_cell.setdefault(row['cell'], []).append(row)
        self.phase_count = len(traces[0]['lower']['intrinsic_velocity'])
        if not self.phase_count:
            raise ValueError('Require at least one present phase.')
        for trace in traces:
            rows = [trace['lower'], *samples_by_cell.pop(trace['cell'], []), trace['upper']]
            rows.sort(key=lambda r: r['coordinate'])
            x = np.array([r['coordinate'] for r in rows], float)
            if len(x) < 4 or not np.all(np.isfinite(x)) or np.any(np.diff(x) <= 0):
                raise ValueError('Require distinct finite samples and both traces in each cell.')
            if x[0] != trace['lower']['coordinate'] or x[-1] != trace['upper']['coordinate']:
                raise ValueError('Cell samples must lie inside their one-sided traces.')
            interval = ((x[0]-lo)/self.width, (x[-1]-lo)/self.width)
            z = 2*(x-x[0])/(x[-1]-x[0])-1
            coefficients = {}
            for key in QUANTITIES:
                values = np.array([r[key] for r in rows], float)
                if values.shape != (len(x), self.phase_count) or not np.all(np.isfinite(values)):
                    raise ValueError('Inconsistent or nonfinite phase samples: '+key)
                coefficients[key] = L.legfit(z, values, len(x)-1)
            self.cells.append(dict(interval=interval, coefficients=coefficients))
        self.cells.sort(key=lambda c: c['interval'][0])
        if samples_by_cell:
            raise ValueError('Samples have no matching one-sided traces.')
        boundaries = [self.cells[0]['interval'][0]]
        for cell in self.cells:
            if cell['interval'][0] != boundaries[-1]:
                raise ValueError('Recorded cells have a gap or overlapping coverage.')
            boundaries.append(cell['interval'][1])
        if boundaries[0] != 0 or boundaries[-1] != 1:
            raise ValueError('Cell traces must cover the entire measured interval.')
        self.boundaries = np.array(boundaries)

    def cell_at(self, coordinate):
        index = int(np.searchsorted(self.boundaries, coordinate, side='right')-1)
        if index < 0 or index >= len(self.cells):
            raise ValueError('Comparison point outside recorded profile.')
        return self.cells[index]

    @staticmethod
    def evaluate(cell, key, coordinates):
        lo, hi = cell['interval']
        z = 2*(np.asarray(coordinates)-lo)/(hi-lo)-1
        return L.legval(z, cell['coefficients'][key]).T


def polynomial_peak(coefficients):
    """Peak absolute value on [-1,1], including both one-sided endpoints."""
    derivative = L.legder(coefficients)
    roots = L.legroots(derivative) if len(derivative) > 1 else []
    points = [-1., 1.]
    points.extend(float(r.real) for r in roots if abs(r.imag) < 1e-11 and -1 < r.real < 1)
    return float(np.max(abs(L.legval(points, coefficients))))


def compare_profiles(coarse, fine):
    """Compare at the same fraction of each independently recorded interval.

    Normalized L2 has the units of the plotted quantity. Physical L2 uses
    the fine interval measure. Flux-integral errors use the independently
    recorded current-section integrals, not the interpolants.
    """
    a, b = RecordedProfile(coarse), RecordedProfile(fine)
    if a.phase_count != b.phase_count:
        raise ValueError('The compared profiles must have the same ordered phases.')
    breaks = np.unique(np.r_[a.boundaries, b.boundaries])
    degree = max(len(c['coefficients'][QUANTITIES[0]])-1 for p in [a, b] for c in p.cells)
    # Products have degree at most 2*degree on every union interval.
    order = degree+1
    z, w = L.leggauss(order)
    results = {}
    for key in QUANTITIES:
        squared_error = np.zeros(a.phase_count)
        squared_reference = np.zeros(a.phase_count)
        peak_difference = np.zeros(a.phase_count)
        for lo, hi in zip(breaks[:-1], breaks[1:]):
            mid = (lo+hi)/2
            ca, cb = a.cell_at(mid), b.cell_at(mid)
            coordinates = mid+(hi-lo)/2*z
            va, vb = a.evaluate(ca, key, coordinates), b.evaluate(cb, key, coordinates)
            difference = va-vb
            squared_error += (hi-lo)/2*(w@(difference*difference))
            squared_reference += (hi-lo)/2*(w@(vb*vb))
            for phase in range(a.phase_count):
                polynomial = L.legfit(z, difference[:, phase], degree)
                peak_difference[phase] = max(peak_difference[phase], polynomial_peak(polynomial))
        peak_coarse = [max(polynomial_peak(c['coefficients'][key][:, p]) for c in a.cells)
                       for p in range(a.phase_count)]
        peak_fine = [max(polynomial_peak(c['coefficients'][key][:, p]) for c in b.cells)
                     for p in range(a.phase_count)]
        results[key] = []
        for p in range(a.phase_count):
            error, reference = np.sqrt(squared_error[p]), np.sqrt(squared_reference[p])
            peak_change = abs(peak_coarse[p]-peak_fine[p])
            results[key].append(dict(normalized_L2_absolute=float(error),
                fine_measure_L2_absolute=float(np.sqrt(b.width)*error),
                normalized_L2_reference=float(reference),
                relative_L2=relative_error(error, reference),
                pointwise_absolute_difference_peak=float(peak_difference[p]),
                pointwise_relative_difference_peak=relative_error(peak_difference[p], peak_fine[p]),
                coarse_absolute_peak=peak_coarse[p], fine_absolute_peak=peak_fine[p],
                absolute_peak_magnitude_change=peak_change,
                relative_peak_magnitude_change=relative_error(peak_change, peak_fine[p])))
    integrals = {}
    if coarse['integrated'].keys() != fine['integrated'].keys():
        raise ValueError('Both profiles must record the same integral quantities.')
    for key in fine['integrated']:
        x, y = np.asarray(coarse['integrated'][key]), np.asarray(fine['integrated'][key])
        if x.shape != (a.phase_count,) or y.shape != x.shape or not np.all(np.isfinite([x,y])):
            raise ValueError('Invalid phase integrals.')
        integrals[key] = [dict(coarse=float(x[p]), fine=float(y[p]),
            signed_difference=float(x[p]-y[p]), absolute_difference=float(abs(x[p]-y[p])),
            relative_difference=relative_error(abs(x[p]-y[p]), abs(y[p]))) for p in range(a.phase_count)]
    return dict(coordinate_convention='(s-section_lower_bound)/section_width on [0,1]',
        coarse_width=a.width, fine_width=b.width,
        opening_or_interval_relative_difference=relative_error(abs(a.width-b.width), b.width),
        union_subintervals=len(breaks)-1, integration_order=order,
        quantities=results, integrals=integrals,
        source_profile_interpolation_error_verified=False,
        matched_growth_stages_verified=False, physical_sides_accepted=False,
        physical_viscosity_opening_range_established=False)
