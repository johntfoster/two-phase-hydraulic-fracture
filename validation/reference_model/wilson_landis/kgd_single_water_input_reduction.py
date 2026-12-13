"""Verify the input-level single-water reduction without PDF dependencies."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from verify_kgd_bracket_prefix import checked, sha
from verify_intrinsic_pressure_input import read_parts


def reduction(case):
    E=Path('validation/evidence/reference-model');run_path=E/(case+'.json');r=checked(run_path)
    assert r['exit_code']==0 and r['all_ranks_library_verified']
    deck=Path(r['command'][r['command'].index('-i')+1]);parts=read_parts(deck.read_text())
    material=next(v for v in parts['Materials'].values() if v['type']=='ADReferenceDamageEnergy')
    assert 'gas_saturation' not in material and 'saturation_enrichment' not in material
    assert not any('satur' in n.lower() or n.lower()=='sg' for n in parts['Variables'])
    assert parts['Variables']['ux']['order']==parts['Variables']['uy']['order']=='SECOND'
    assert parts['Variables']['pw'].get('family','LAGRANGE')=='LAGRANGE'
    assert parts['Variables']['pw'].get('order','FIRST')=='FIRST'
    assert parts['Variables']['pressure_cell']['family']=='MONOMIAL' and parts['Variables']['pressure_cell']['order']=='CONSTANT'
    flows=[v for v in parts['Materials'].values() if v['type']=='ADFractureFluidBalance']
    assert len(flows)==1 and flows[0]['phase']=='w' and flows[0]['brinkman_shear']=='wilson_landis_flux_gradient'
    assert all(v['fluid_phases'].strip("'")=='w' for v in parts['Kernels'].values() if v['type']=='ADFractureMixtureMomentum')
    assert r['parameters']['beta_s']==r['parameters']['water_bulk']==0.
    code=Path(r['parameters']['app']).resolve().parent/'src/materials/ADReferenceDamageEnergy.C'
    text=code.read_text();assert 'addCoupledVar("gas_saturation", 0' in text and 'addCoupledVar("saturation_enrichment", 0' in text
    return dict(case=case,finite_reference_material=True,zero_damaged_grain_compliance=True,incompressible_water=True,gas_saturation_default_zero=True,saturation_gradient_and_jump_zero=True,entropy_saturation_diffusion_zero=True,one_water_momentum=True,EG_pressure=True,quadratic_displacement=True,published_flow_specialization_retained=True),[run_path,deck,code]
