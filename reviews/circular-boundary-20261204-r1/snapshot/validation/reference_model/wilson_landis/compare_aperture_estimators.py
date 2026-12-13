"""Same-volume legacy viscosity estimator comparison with the same finite solid."""
from pathlib import Path
import argparse, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from analyze_kgd import trajectory, EVIDENCE, OUTPUT, digest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('pointwise')
    parser.add_argument('corner')
    parser.add_argument('--pointwise-audit', required=True)
    parser.add_argument('--corner-audit', required=True)
    parser.add_argument('--name', default='figure-06-aperture-estimator-comparison')
    args = parser.parse_args()
    names, audits = (args.pointwise, args.corner), (args.pointwise_audit, args.corner_audit)
    parameters, records, hashes = [], [], {}
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.8), layout='constrained')
    for name, audit_name, label in zip(names, audits, ('Pointwise normal stretch', 'Source corner estimate on Q2 vertices')):
        path = EVIDENCE/(name+'.json')
        run = json.loads(path.read_text())
        p = run['parameters']
        parameters.append(p)
        rows, state, chain, continuity = trajectory(name)
        audit_path = EVIDENCE/(audit_name+'.json')
        audit = json.loads(audit_path.read_text())
        assert audit['execution_receipt_sha256'] == digest(path)
        assert audit['execution_exit_code'] == 0
        heating_path = EVIDENCE/(name+'-heating-localization.json')
        heating = json.loads(heating_path.read_text())
        assert heating['execution_receipt_sha256'] == digest(path)
        volume = np.array([float(r['time'])*p['Q_full_per_unit_height'] for r in rows])
        pressure = np.array([float(r['pressure_continuous'])+float(r['pressure_enrichment']) for r in rows])
        opening = 2*np.array([float(r['half_opening']) for r in rows])
        axes[0].plot(volume, pressure/p['sigma0'], '.-', ms=2, label=label)
        axes[1].plot(volume, opening/p['ell0'], '.-', ms=2, label=label)
        records.append(dict(case=name, final_volume=float(volume[-1]),
            inlet_pressure=float(pressure[-1]), pressure_over_sigma0=float(pressure[-1]/p['sigma0']),
            full_seed_face_opening=float(opening[-1]), restart_field_continuity_defect=continuity,
            physical_heating=heating['total_physical_power'], shear_heating=heating['shear_power'],
            compressed_estimate_fraction_of_shear=heating['shear_fraction_at_compressed_aperture_estimate'],
            below_cutoff_estimate_fraction_of_shear=heating['shear_fraction_below_cutoff_aperture_estimate'],
            maximum_element_mass_rate_defect=audit['maximum_element_mass_rate_defect'],
            maximum_global_mass_defect=audit['maximum_global_mass_defect'], library_sha256=run['library_sha256']))
        hashes.update(chain)
        hashes.update({str(q):digest(q) for q in (audit_path, heating_path)})
    for key in ('regime', 'G', 'K', 'K_s', 'Gc', 'ell_s', 'water_bulk', 'reference_solid_fraction',
                'Q_full_per_unit_height', 'viscosity', 'permeability', 'cutoff_stretch',
                'darcy_exponent', 'spacing', 'radius', 'dt', 'starter_band_half_width'):
        assert parameters[0][key] == parameters[1][key], key
    assert abs(records[0]['final_volume']-records[1]['final_volume']) < 1e-12
    for ax, key, ylabel, panel in zip(axes, ('pressure', 'opening'),
                                     ('$p_{in}/\\sigma_0$', '$2u_y(0,b)/\\ell_0$'), 'de'):
        source = Path('references/data/wilson-landis-published-curves')/f'fig6-viscosity-{key}-{parameters[0]["darcy_exponent"]}.csv'
        points = np.genfromtxt(source, delimiter=',', names=True)
        selected = points['volume'] <= records[0]['final_volume']
        count = np.count_nonzero(selected)
        ax.plot(points['volume'][selected], points['value'][selected], color='.4',
                marker='o' if count == 1 else None,
                label='Published sample (single overlap)' if count == 1 else 'Published phase-field curve')
        hashes[str(source)] = digest(source)
        ax.set(xlabel='$V/\\ell_0^2$', ylabel=ylabel, title=f'Figure 6({panel}): aperture-estimator sensitivity')
        ax.grid(alpha=.2)
        ax.legend(fontsize=7)
    fig.suptitle('Same finite solid, Q2 displacement and EG pressure; only the viscosity estimate changes')
    fig.supxlabel('Finite clamped square and positive mineral storage remain. The corner estimate changes apparent viscosity only.\nThis controlled transient comparison does not establish full source agreement.', fontsize=8)
    artifact = OUTPUT/(args.name+'.pdf')
    fig.savefig(artifact)
    plt.close(fig)
    result = dict(scope='Same-parameter, same-volume legacy-flow aperture-estimator diagnostic; not full figure reproduction',
        cases=records, relative_inlet_pressure_change=records[1]['inlet_pressure']/records[0]['inlet_pressure']-1,
        relative_opening_change=records[1]['full_seed_face_opening']/records[0]['full_seed_face_opening']-1,
        relative_shear_heating_change=records[1]['shear_heating']/records[0]['shear_heating']-1,
        source_sha256=hashes, artifact=str(artifact), artifact_sha256=digest(artifact),
        driver_sha256=digest(Path(__file__)))
    (EVIDENCE/(args.name+'.json')).write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('source_sha256', 'cases')}, indent=2))


if __name__ == '__main__':
    main()
