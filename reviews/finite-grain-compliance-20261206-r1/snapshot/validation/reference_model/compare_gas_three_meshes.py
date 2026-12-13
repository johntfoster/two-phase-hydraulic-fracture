"""Assess finite-well water and gas-water responses on three audited meshes."""
from pathlib import Path
import hashlib
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from fracture_observables import read


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    evidence = Path('validation/evidence/reference-model')
    path = evidence/'finite-well-water-gas-three-mesh-comparison.json'
    pdf = Path('build/reference-model/finite-well-water-gas-three-mesh-comparison.pdf')
    assert not path.exists() and not pdf.exists()
    # The independent batched audit must first pass its complete scalar
    # regression; the original n32 scalar audit remains separate.
    regression = evidence/'batched-finite-well-auditor-regression-r1.json'
    verified = json.loads(regression.read_text())
    for file, sha in verified['implementation_sha256'].items():
        assert digest(file) == sha
    assert len(verified['ledger_cases']) == 5
    bindings = {str(regression):digest(regression)}
    records, audits = {}, []
    keys = ('inlet_water_pressure', 'mean_water_pressure', 'normal_displacement_probe',
            'maximum_damage_growth', 'actual_injected_volume')
    for kind in ['water', 'gas-water']:
        records[kind] = []
        for n, ranks in [(8, 2), (16, 4), (32, 4)]:
            name = f'finite-well-{kind}-n{n}-dt0p01-mpi{ranks}-t3p2'
            execution_path = evidence/(name+'.json')
            run = json.loads(execution_path.read_text())
            audit_path = evidence/(name+('-batched-mass.json' if kind == 'gas-water' and n == 32 else '-mass.json'))
            result = json.loads(audit_path.read_text())['cases'][0]
            assert run['exit_code'] == result['execution_exit_code'] == 0
            assert result['case'] == name and abs(result['final_time']-3.2) < 1e-12
            assert run['library_unchanged_during_run'] and run['all_rank_library_bindings_validated']
            assert run['input_sha256'] == result['input_sha256'] and run['library_sha256'] == result['library_sha256']
            assert max(result['global_phase_mass_defects'].values()) < 2e-9
            assert max(result['maximum_element_phase_mass_rate_defects'].values()) < 3e-8
            assert result['independent_constitutive_mass_defect'] < 2e-10
            current = read(name)
            assert current['execution_receipt_sha256'] == digest(execution_path)
            for file in [execution_path, audit_path]:
                bindings[str(file)] = digest(file)
            bindings['build/reference-model/'+name+'.e'] = current['exodus_sha256']
            assert digest(Path('.agent-runtime/reference-model')/(name+'.i')) == run['input_sha256']
            current['library_sha256'] = run['library_sha256']
            records[kind].append(current)
            audits.append(dict(case=name, path=str(audit_path), sha256=digest(audit_path),
                               global_phase_mass_defects=result['global_phase_mass_defects'],
                               maximum_element_phase_mass_rate_defects=result['maximum_element_phase_mass_rate_defects']))
    reference = records['water'][0]
    for kind, cases in records.items():
        for case in cases:
            p, q = reference['parameters'], case['parameters']
            for key in ['dt', 'end', 'rate', 'well_half_width', 'water_bulk', 'capillary_curvature',
                        'condense_solid_velocity', 'matched', 'freeze']:
                assert p[key] == q[key], key
            assert case['library_sha256'] == reference['library_sha256']
            np.testing.assert_allclose([r['reference_injected_volume'] for r in case['history']],
                                      [r['reference_injected_volume'] for r in reference['history']], rtol=0, atol=1e-14)
            assert q['gas'] == q['gas_source_fraction'] == (0. if kind == 'water' else .1)
    adjacent, gas_effects = {}, []
    for kind, cases in records.items():
        adjacent[kind] = []
        for coarse, fine in zip(cases[:-1], cases[1:]):
            changes = {}
            for key in keys:
                a, b = [np.array([row[key] for row in c['history']]) for c in (coarse, fine)]
                changes[key] = dict(coarse_final=float(a[-1]), fine_final=float(b[-1]),
                    final_relative_change=float(b[-1]/a[-1]-1),
                    maximum_history_change_over_coarse_peak=float(np.max(abs(b-a))/np.max(abs(a))))
            adjacent[kind].append(dict(coarse_cells=coarse['parameters']['cells'],
                fine_cells=fine['parameters']['cells'], metrics=changes))
    for water, gas in zip(records['water'], records['gas-water']):
        a, b = water['history'][-1], gas['history'][-1]
        gas_effects.append(dict(cells=water['parameters']['cells'],
            final_changes={key:dict(water=a[key], gas_water=b[key], relative_change_percent=100*(b[key]/a[key]-1)) for key in keys}))
    fig, axes = plt.subplots(2, 3, figsize=(12, 7), layout='constrained')
    plotted = ('inlet_water_pressure', 'normal_displacement_probe', 'maximum_damage_growth')
    for row, kind in enumerate(['water', 'gas-water']):
        for case in records[kind]:
            x = [r['reference_injected_volume'] for r in case['history']]
            for ax, key in zip(axes[row], plotted):
                ax.plot(x, [r[key] for r in case['history']], label=f"n={case['parameters']['cells']}")
        for column, ax in enumerate(axes[row]):
            ax.set(xlabel='Injected reference volume', title=f'({"abcdef"[3*row+column]}) '+kind,
                   ylabel=['Source-weighted water pressure', 'Normal displacement at (3, 3.5)', 'Maximum damage increase'][column])
            ax.grid(alpha=.2)
            ax.legend(fontsize=8)
    fig.suptitle('Finite-well injection: water and gas-water on three meshes')
    fig.supxlabel('Same finite constituent law, intrinsic Newtonian shear, centered EG/entropy viscosity and Q2 displacement.\n'
        'Fixed source half-width 0.75, dt=0.01, zero capillary curvature; gas case has initial saturation and injected gas mass share 0.1.\n'
        'All six cases pass full phase/cell mass audits. Mesh sensitivities remain; these gas effects are not converged.', fontsize=9)
    fig.savefig(pdf)
    plt.close(fig)
    output = dict(scope='Audited three-mesh spatial sensitivity and matched-forcing gas effects; no asymptotic convergence or Wilson-Landis reproduction claim',
        protocol='Equal total injected reference volume; actual injected volumes use each phase EOS. Gas case changes both initial gas saturation and injected gas mass share to0.1.',
        common_library_sha256=reference['library_sha256'], cases=records, audits=audits,
        adjacent_mesh_changes=adjacent, gas_effects_by_mesh=gas_effects, source_sha256=bindings,
        artifact=str(pdf), artifact_sha256=digest(pdf), driver_sha256=digest(__file__),
        observer_sha256=digest('validation/reference_model/fracture_observables.py'))
    path.write_text(json.dumps(output, indent=2)+'\n')
    print(json.dumps(dict(adjacent_mesh_changes=adjacent, gas_effects_by_mesh=gas_effects), indent=2))


if __name__ == '__main__':
    main()
