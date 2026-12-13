"""Evaluate the original damage inequality on a frozen live-run endpoint.

Use the original scientific assembly verbatim, with its previous saved state
and unchanged gates. This diagnostic has no completed execution receipt and
cannot qualify the source history, a native continuation or KGD agreement.
"""
from pathlib import Path
import argparse
import hashlib
import inspect
import json

import numpy as np
import verify_saved_damage_kkt as core


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('capture'); parser.add_argument('--name', required=True)
    a = parser.parse_args(); E = Path('validation/evidence/reference-model')
    target = E/(a.name+'.json'); assert not target.exists()
    source = E/(a.capture+'.json'); capture = json.loads(source.read_text())
    assert capture['passed'] and capture['source_running_at_capture'] and not capture['source_execution_complete']
    for path, digest in capture['bindings'].items(): assert core.sha(path) == digest, path
    packet = Path(capture['packet']); data = np.load(packet)
    indices = data['selected_indices']; assert len(indices) >= 2 and indices[-1]-indices[-2] == 1
    p = capture['parameters']; assert p['beta_s'] == 0 and p['nl_abs_tol'] == 1e-12
    assert p['material_interface'] == 'one_solid_s_g_w' and p.get('quadrature_type','GAUSS') == 'GAUSS'
    # Retain the source assembly and its exact threshold logic, excluding only
    # the completed-execution reader. Never manufacture an execution status.
    original = inspect.getsource(core.audit)
    start = original.index('    data = Data(')
    end = original.index('    paths += [', start)
    body = original[start:end]
    assert body.endswith('    passed = bool(normalized < 1e-4 and l2 < gate and bounds)\n')
    code = 'def assemble(p, points, conn, nod, cell, lower, deck):\n'+body
    code += '    return dict(passed=passed, damage_KKT_divided_by_Gc=normalized, common_scaled_inactive_damage_l2=l2, maximum_bound_violation=violation, fixed_seed_error=fixed_error, damage_row_scaling=scaling, absolute_gate=gate)\n'
    namespace = dict(core.audit.__globals__)
    exec(compile(code, '<unchanged-captured-damage-assembly>', 'exec'), namespace)
    nod = {key:data['nodal_'+key][-1] for key in ['ux','uy','d','pw']}
    result = namespace['assemble'](p, data['points'], data['connectivity'], nod,
                                   {'pressure_cell':data['cell_pressure_cell'][-1]}, data['nodal_d'][-2],packet.parent/'source-input.i')
    result.update(scope=__doc__,source_case=capture['source_case'],capture=str(source),
        source_state=int(indices[-1]),previous_source_state=int(indices[-2]),time=float(data['times'][-1]),old_time=float(data['times'][-2]),
        actual_source_execution_status='live at capture; no terminal execution observation',
        completed_execution_qualified=False,complete_history_qualified=False,KGD_agreement_verified=False,
        original_scientific_assembly_preserved_verbatim=True,physical_gates_changed=False,
        scientific_assembly_sha256=hashlib.sha256(body.encode()).hexdigest(),
        bindings={str(path):core.sha(path) for path in [Path(__file__),source,packet,Path(core.__file__),
                  Path(core.__file__).parents[1]/'damaged_grain_field_reference.py',
                  Path(core.__file__).with_name('pressure_potential_direction.py'),
                  Path(core.__file__).with_name('circular_kgd_fields.py')]})
    target.write_text(json.dumps(result,indent=2)+'\n')
    print(target,result['passed'],result['common_scaled_inactive_damage_l2'],flush=True)
    assert result['passed'], 'Preserve a failed captured-endpoint diagnostic; do not relax its gates.'


if __name__ == '__main__': main()
