"""Fresh one-solid explicit-surface consolidation with the current material.

Use the preserved finite-material generator only as an input template. Adapt
its one-solid interface and require explicit zero damaged-grain compliance.
The intact pressure-only benchmark retains centered EG and Q2 displacement;
it does not test saturation transport, shock stabilization or fracture growth.
"""
from pathlib import Path
import argparse, hashlib, json
import numpy as np
import consolidation as source
import mpi_case_runner


def generate(path, cells, steps, load):
    parameters = source.generate(path, cells, steps, load)
    old = path.read_text(); text = old; changes = []
    for key, before, after in [
        ('G', "'1 0'", '1'),
        ('K', f"'{parameters['K']} 0'", str(parameters['K'])),
        ('K_s', f"'{parameters['Ks']} 1'", str(parameters['Ks'])),
        ('reference_fraction', "'.9 0'", '.9'),
        ('reference_density', "'1 1 1 1'", "'1 1 1'"),
        ('toughness', "'0 0'", '0'), ('length', "'2 2'", '2'),
        ('degradation_shape', "'1.01 1.01'", '1.01')]:
        before = f'{key} = {before}'; after = f'{key} = {after}'
        assert text.count(before) == 1, before
        text = text.replace(before, after); changes.append((before, after))
    marker = 'type = ADReferenceDamageEnergy\n'; assert text.count(marker) == 1
    text = text.replace(marker, marker+'    beta_s = 0\n')
    restored = text.replace('    beta_s = 0\n', '')
    for before, after in reversed(changes): restored = restored.replace(after, before)
    assert restored == old
    path.write_text(text)
    return dict(parameters, beta_s=0., material_interface='one_solid_s_g_w',
                grain_compliance_choice='explicit_zero', source_generator_sha256=sha(source.__file__),
                input_port_changes='one-solid material interface and explicit beta_s only')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name', required=True)
    p.add_argument('--cells', type=int, default=100)
    p.add_argument('--steps', type=int, default=40)
    p.add_argument('--load', type=float, default=1e-4)
    p.add_argument('--app', default='.agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt')
    a = p.parse_args(); assert a.cells > 0 and a.steps > 1 and a.load > 0
    runtime = Path('.agent-runtime/reference-model')/a.name
    runtime.mkdir(exist_ok=False); deck = runtime/'flow.i'
    parameters = generate(deck, a.cells, a.steps, a.load)
    parameters.update(name=a.name, app=str(Path(a.app).resolve()),
                      mpi_entrypoint_source=str(Path(__file__).resolve()))
    mpi_case_runner.RANKS = 1
    result = mpi_case_runner.run(a.app, deck, Path('build/reference-model')/a.name,
                                 runtime, a.name, parameters)
    history = result['history']; times = np.array([float(row['time']) for row in history])
    mass = np.array([float(row['water_mass']) for row in history])
    outflow = np.array([float(row['water_outflow']) for row in history])
    defect = float(np.max(abs(mass[1:]-mass[0]+np.cumsum(np.diff(times)*outflow[1:]))))
    records = []
    for row in history:
        time = float(row['time'])
        if not time: continue
        tau = parameters['diffusivity']*time/(4*parameters['L']**2)
        uref, pref = source.reference(tau, parameters)
        u = float(row['surface_displacement'])/(a.load*parameters['L']/(parameters['Ku']+4/3))
        pressure = float(row['pressure_right'])/a.load
        records.append(dict(tau=tau, settlement=u, reference_settlement=uref,
                            pressure=pressure, reference_pressure=pref,
                            settlement_error=float(abs(u-uref)), pressure_error=float(abs(pressure-pref))))
    evidence = Path('validation/evidence/reference-model')
    receipt = evidence/(a.name+'-series.json'); assert not receipt.exists()
    paths = [Path(__file__), Path(source.__file__), evidence/(a.name+'.json'),
             Path('build/reference-model')/(a.name+'.csv')]
    passed = defect < 1e-7 and len(records) == a.steps
    receipt.write_text(json.dumps(dict(scope=__doc__, case=a.name, parameters=parameters,
        records=records, maximum_global_water_mass_defect=defect, mass_gate=1e-7,
        expected_loaded_states=a.steps, initial_mass_error=float(abs(mass[0]-.1*parameters['L'])),
        maximum_settlement_series_error=max(r['settlement_error'] for r in records),
        maximum_pressure_series_error=max(r['pressure_error'] for r in records),
        passed=passed, acceptance_scope='execution, complete history and global inventory only; series discrepancies reported',
        figure4_all_panels_recovered=False, propagation_verified=False,
        bindings={str(path): sha(path) for path in paths}), indent=2)+'\n')
    print(receipt, passed, defect, flush=True)
    assert passed


if __name__ == '__main__':
    main()
