"""Measure frozen entropy-flux coverage without changing saved solution fields.

The fault control presents zero entropy viscosity to the independent ledger
reader. The original Exodus file and the physical acceptance limits remain
unchanged. Report whether those limits reject the omitted contribution.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
from netCDF4 import Dataset, chartostring
import audit_batched_compliant_mass_r2 as ledger


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--baseline', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    output = evidence / (args.name + '.json')
    assert not output.exists()
    baseline_path = evidence / (args.baseline + '.json')
    baseline = json.loads(baseline_path.read_text())
    assert baseline['passed'] and baseline['case'] == args.case
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for path, digest in baseline['bindings'].items():
        assert sha(path) == digest, path
    field = Path('build/reference-model') / (args.case + '.e')
    before = sha(field)
    with Dataset(field) as data:
        names = list(chartostring(data['name_elem_var'][:]))
        key = f'vals_elem_var{names.index("entropy_viscosity") + 1}eb1'
        viscosity = np.asarray(data[key][:])
        cell = np.asarray(data[f'vals_elem_var{names.index("saturation_cell") + 1}eb1'][:])
        times = np.asarray(data['time_whole'][:])
    used = viscosity[:-1]
    active = np.flatnonzero(np.max(used, axis=1) > 0)
    assert len(active) and np.max(abs(cell[active + 1])) > 0

    class OmittedEntropy:
        def __init__(self, *values, **keywords):
            self.data = Dataset(*values, **keywords)

        def __enter__(self):
            return self

        def __exit__(self, *values):
            self.data.close()

        def __getitem__(self, name):
            value = self.data[name]
            return np.zeros(value.shape) if name == key else value

    ledger.Dataset = OmittedEntropy
    try:
        omitted = ledger.audit(args.case)
    finally:
        ledger.Dataset = Dataset
    delta = {
        phase: abs(omitted['maximum_element_phase_mass_rate_defects'][phase] - value)
        for phase, value in baseline['maximum_element_phase_mass_rate_defects'].items()
    }
    assert delta['g'] > 1e-12
    assert sha(field) == before
    paths = [Path(__file__), Path(ledger.__file__), baseline_path, field]
    result = dict(
        passed=True, scope=__doc__, case=args.case,
        active_frozen_viscosity_intervals=[
            dict(start=float(times[i]), end=float(times[i+1]),
                 minimum=float(used[i].min()), maximum=float(used[i].max()))
            for i in active],
        maximum_saturation_cell_enrichment=float(np.max(abs(cell))),
        baseline_local_phase_rate_defects=baseline['maximum_element_phase_mass_rate_defects'],
        omitted_entropy_local_phase_rate_defects=omitted['maximum_element_phase_mass_rate_defects'],
        local_defect_change=delta,
        omitted_entropy_rejected_by_unchanged_physical_gates=not omitted['passed'],
        physical_gates_unchanged=True, solution_bytes_unchanged=True,
        physical_opening_resolution_verified=False,
        bindings={str(path): sha(path) for path in paths})
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(output, delta, 'omission rejected:', not omitted['passed'], flush=True)


if __name__ == '__main__':
    main()
