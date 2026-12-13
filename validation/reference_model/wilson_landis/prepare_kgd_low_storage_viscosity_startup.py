"""Prepare the viscosity-regime startup on the revised low-storage KGD path.

Retain the independently prepared zero-flow equilibrium and all finite-solid,
mesh, source, boundary, nonlinear and timestep data of the monitored coarse
startup. Change only the fluid viscosity by the published regime ratio.
The preparation is independent of viscosity when pressure and flux vanish.
This input construction supplies no solved viscosity-regime evidence.
"""
from pathlib import Path
import copy
import json
from compare_joint_startup_scales import checked, sha


def main():
    E = Path('validation/evidence/reference-model')
    source = 'KGD-h0p5-monitored-large-start-r1'
    case = 'KGD-low-storage-viscosity-monitored-start-r1'
    run_path = E/(source+'.json')
    run = checked(run_path)
    audit_path = E/(source+'-constraint-audits-r1-execution.json')
    audit = checked(audit_path)
    assert audit['passed'] and audit['case'] == source
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    p = copy.deepcopy(run['parameters'])
    assert p['regime'] == 'toughness' and p['beta_s'] == p['water_bulk'] == 0
    assert p['nl_abs_tol'] == 1e-12 and p['reference_storage'] < 1e-5
    assert p['time_stepper'] == 'ConstantDT'
    assert p['apparent_viscosity_geometry'] == 'source_Q1_vertex_reconstruction'
    transfer_path = E/(source+'-initial-transfer-r1.json')
    transfer = checked(transfer_path)
    assert transfer['passed'] and transfer['own_prepared_state_used']
    for key in ['initial_qx', 'initial_qy', 'initial_pw', 'initial_pressure_cell']:
        assert transfer['metrics'][key]['maximum_absolute_value'] == 0
    original = Path(run['command'][run['command'].index('-i')+1])
    assert sha(original) == run['input_sha256']
    old = original.read_text()
    line = '    viscosity = '+repr(p['viscosity'])+'\n'
    assert old.count(line) == 1
    ratio = 8e-9/8e-16
    viscosity = p['viscosity']*ratio
    replacement = '    viscosity = '+repr(viscosity)+'\n'
    text = old.replace(line, replacement)
    assert text.replace(replacement, line) == old
    p.update(name=case, regime='viscosity', viscosity=viscosity,
        viscosity_rate_group=p['viscosity_rate_group']*ratio,
        regime_control_source=source, regime_viscosity_ratio=ratio,
        requested_benchmark_scope='Fresh low-storage viscosity startup only; complete KGD, time, mesh and opening verification outstanding')
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/case
    assert not runtime.exists()
    runtime.mkdir()
    deck = runtime/'flow.i'
    deck.write_text(text)
    paths = [Path(__file__), run_path, audit_path, transfer_path, original, deck]
    plan = dict(scope=__doc__, input_only_verified=True, application_executed=False,
        source_execution=source, base_source_execution=source, parameters=p,
        deck=str(deck), coarse_solution_used=False, own_six_physical_audits_required=True,
        same_mesh_prepared_state_reused=True, initial_zero_pressure_and_flux_verified=True,
        mechanical_preparation_unchanged_at_zero_flow=True,
        original_input_exactly_restored=True,
        only_input_changes=['Fluid viscosity multiplied by8e-9/8e-16'],
        bindings={str(q):sha(q) for q in paths})
    out = E/(case+'-input.json')
    assert not out.exists()
    out.write_text(json.dumps(plan, indent=2)+'\n')
    print(out)


if __name__ == '__main__':
    main()
