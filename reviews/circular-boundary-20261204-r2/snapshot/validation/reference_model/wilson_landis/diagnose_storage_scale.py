"""Estimate intact storage and pressure-diffusion scales in KGD fixtures.

This linear uniform-pressure diagnostic does not reconstruct an evolving
solution or attribute a measured propagation discrepancy to one mechanism.
"""
from pathlib import Path
import hashlib,json
import numpy as np
from kgd import parameters
from kgd_reference import toughness_solution


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    evidence=Path('validation/evidence/reference-model')
    compiled=evidence/'kgd-calibration-phi1em4-B2em4.json'
    verified=json.loads(compiled.read_text())['cases'][1]
    assert abs(verified['calibration_margin']-1e-6)<1e-15
    records=[]
    for porosity,B in ((.01,.02),(.0001,.000101)):
        for regime in ('viscosity','toughness'):
            p=parameters(regime,porosity=porosity,biot=B)
            storage=(B-porosity)/p['K_s']
            np.testing.assert_allclose(storage,p['reference_storage'],rtol=2e-12)
            if porosity==.0001:
                np.testing.assert_allclose(storage,verified['storage_at_reference'],rtol=1e-8)
                np.testing.assert_allclose(p['undrained_Eprime'],verified['undrained_Eprime'],rtol=1e-12)
            diffusion=p['permeability']/(p['viscosity']*(storage+B*B/(p['K']+4*p['G']/3)))
            for radius in (40.,400.):
                scales=[]
                for volume in (.001,.01,.1,.42904276540489167):
                    # The inviscid reference is a pressure scale in both
                    # regimes, not a viscosity-regime solution prediction.
                    reference=toughness_solution(volume,p);pressure=float(reference['pressure'])*p['sigma0']
                    stored=radius*radius*storage*pressure
                    quarter_injected=volume/4
                    scales.append(dict(full_injected_volume=volume,inviscid_reference_half_length=float(reference['length']),
                        inviscid_reference_pressure=pressure,uniform_pressure_intact_storage_quarter_volume=stored,
                        storage_over_injected_quarter_volume=stored/quarter_injected,
                        intact_diffusion_length=np.sqrt(diffusion*volume/p['Q_full_per_unit_height'])))
                records.append(dict(regime=regime,initial_porosity=porosity,intact_B=B,reference_storage=storage,
                    undrained_to_drained_plane_strain_modulus=p['undrained_Eprime']/p['Eprime'],
                    quarter_square_radius=radius,intact_diffusivity=diffusion,scales=scales))
    result=dict(scope='Linear intact-medium storage and diffusivity diagnostic, using the verified small-strain Biot reduction and a separately checked compiled low-storage calibration; not an evolving-field inventory audit',
        assumptions=['Uniform pressure for the storage estimate; intact coefficients throughout the square; local damage and nonuniform pressure are excluded',
            'Storage is at fixed strain; a globally clamped intact body has zero integral of linear volumetric strain',
            'The diffusion length uses the intact linear consolidation coefficient; it is a scale estimate in the damaged coupled problem',
            'Inviscid LEFM pressure is only a common scale in the viscosity regime'],
        compiled_calibration_receipt=str(compiled),compiled_calibration_sha256=digest(compiled),cases=records,
        driver_sha256=digest(Path(__file__)))
    (evidence/'kgd-intact-storage-scales.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
