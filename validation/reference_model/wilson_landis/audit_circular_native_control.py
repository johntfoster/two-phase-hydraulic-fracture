"""Mass and weak-work audits of a source-bound native benchmark control.

Resolve physical parameters from its bound source receipt without changing
either receipt. The control must preserve the source input except its damage
row scale and must carry an exact inherited Exodus prefix. Reuse the original
field reconstruction and audit equations. This adapter accepts only explicit
zero-compliance, rate-free matched benchmarks and requires the independent
common damage gate before mass/work verification.
"""
from pathlib import Path
from types import SimpleNamespace
import argparse
import copy
import hashlib
import json

import numpy as np
from netCDF4 import Dataset, chartostring

import circular_kgd_fields as fields


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


BaseFields = fields.Fields


class ControlFields(BaseFields):
    dependencies = set()
    qualifications = []

    def __init__(self, case):
        E = Path('validation/evidence/reference-model')
        receipt = E/(case+'.json'); raw = receipt.read_text(); run = json.loads(raw)
        assert run['exit_code'] == 0 and run['all_ranks_library_verified']
        assert 'parameters' not in run and run['inherited_frame_count'] > 0
        parent = E/(run['source_case']+'.json'); source = json.loads(parent.read_text())
        assert source['all_ranks_library_verified']
        for record in [run, source]:
            for path, digest in record['bindings'].items():
                assert sha(path) == digest, path
        assert run['library_sha256'] == source['library_sha256']
        p = copy.deepcopy(source['parameters'])
        assert p['material_interface'] == 'one_solid_s_g_w' and p['beta_s'] == 0
        assert p['water_bulk'] == 0 and p['stage'] == 'coupled_loading'
        deck = Path(run['command'][run['command'].index('-i')+1])
        template = Path('.agent-runtime/reference-model/wilson-landis/WL-step24-residual-monitor-input-r1/flow.i')
        control = deck.parent/'control.json'; c = json.loads(control.read_text())
        assert c['physics_unchanged'] and c['nonlinear_tolerances_unchanged']
        assert c['inherited_history_sha256'] == sha(c['inherited_history_source'])
        old = '  [d]\n    block = domain\n    scaling = 10000.0\n  []'
        new = old.replace('10000.0', str(run['new_damage_row_scale']))
        assert template.read_text().count(old) == 1
        assert deck.read_text() == template.read_text().replace(old, new)
        assert 'rate_coefficient' not in deck.read_text()
        p['name'] = case
        p.setdefault('residual_row_scaling', {})['d'] = run['new_damage_row_scale']
        derived = copy.deepcopy(run); derived['parameters'] = p
        # Replace only this module's JSON reader during the base constructor.
        # The JSON module and both source files remain untouched.
        original_json = fields.json
        def load_bound(text):
            assert text == raw, 'Unexpected metadata read during field construction.'
            return copy.deepcopy(derived)
        fields.json = SimpleNamespace(loads=load_bound)
        try:
            super().__init__(case)
        finally:
            fields.json = original_json
        inherited_path = Path(c['inherited_history_source'])
        n = run['inherited_frame_count']
        assert len(self.times) > n
        assert self.times[n-1] == run['inherited_final_time'] < self.times[-1]
        # Compare the original binary field arrays directly. The deliberately
        # stopped source retains exit1; it is not recast as a completed run.
        # Rounded CSV timestamps are not substituted for binary Exodus times.
        with Dataset(inherited_path) as f:
            assert len(f['time_whole']) == n
            np.testing.assert_array_equal(self.times[:n], f['time_whole'][:])
            np.testing.assert_array_equal(self.conn, np.asarray(f['connect1'][:], int)-1)
            np.testing.assert_array_equal(self.points,
                np.column_stack([np.asarray(f['coordx'][:]), np.asarray(f['coordy'][:])]))
            names = list(chartostring(f['name_nod_var'][:]))
            for key, values in self.nodal.items():
                np.testing.assert_array_equal(values[:n], f['vals_nod_var'+str(names.index(key)+1)][:])
            names = list(chartostring(f['name_elem_var'][:]))
            for key, values in self.cell.items():
                np.testing.assert_array_equal(values[:n], f['vals_elem_var'+str(names.index(key)+1)+'eb1'][:])
            names = list(chartostring(f['name_glo_var'][:]))
            for key, values in self.global_values.items():
                np.testing.assert_array_equal(values[:n], f['vals_glo_var'][:, names.index(key)])
        self.qualifications.append(dict(case=case, inherited_source_case=run['source_case'],
            inherited_frames=n, newly_saved_frames=len(self.times)-n,
            inherited_fields_bit_identical=True, original_execution_exit_code=run['exit_code'],
            source_execution_exit_code=source['exit_code']))
        self.dependencies.update([receipt, parent, deck, template, control,
                                  inherited_path, Path(__file__)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--mode', choices=['mass', 'work'], required=True)
    parser.add_argument('--damage-gate', required=True)
    parser.add_argument('--mass'); parser.add_argument('--name', required=True)
    args = parser.parse_args(); E = Path('validation/evidence/reference-model')
    out = E/(args.name+'.json'); assert not out.exists()
    damage = E/(args.damage_gate+'.json'); gate = json.loads(damage.read_text())
    assert gate['passed'] and gate['case'] == args.case
    for path, digest in gate['bindings'].items():
        assert sha(path) == digest, path
    if args.mode == 'mass':
        import verify_circular_kgd_mass as audit
    else:
        assert args.mass
        import verify_circular_kgd_work as audit
    original = audit.Fields; audit.Fields = ControlFields
    try:
        result = audit.audit(args.case) if args.mode == 'mass' else audit.audit(args.case, args.mass)
    finally:
        audit.Fields = original
    assert ControlFields.qualifications
    result.update(scope=__doc__, underlying_audit_scope=audit.__doc__,
        metadata_and_inherited_field_qualification=ControlFields.qualifications,
        independent_common_damage_gate=str(damage),
        full_figure_agreement_or_propagation_resolution_established=False)
    result['bindings'].update({str(p): sha(p) for p in
        [*ControlFields.dependencies, damage, Path(audit.__file__)]})
    out.write_text(json.dumps(result, indent=2)+'\n')
    print(out, result['passed'], flush=True)
    assert result['passed'], 'Preserve failed independent audit; do not relax gates.'


if __name__ == '__main__':
    main()
