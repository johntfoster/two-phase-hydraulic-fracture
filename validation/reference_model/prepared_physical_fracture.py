"""Physical-data recipe for the existing active equilibrium/EG flow workflow.

The original workflow owns preparation, exact boundary initialization, mesh
staging and strict prepared-state reuse. This entry point supplies its explicit
case factory and run metadata through those two function interfaces. It changes
no source file of that workflow. Default SI data are illustrative, not calibrated.
"""
from dataclasses import asdict
from pathlib import Path
import argparse,hashlib,json,sys
from fracture_case_data import CaseData,Scales,generate_case
import prepared_intrinsic_fracture as workflow


def main():
    parser=argparse.ArgumentParser(description=__doc__,add_help=False)
    parser.add_argument('--physical-data-json',type=Path)
    parser.add_argument('--scale-length',type=float,default=.001)
    parser.add_argument('--scale-pressure',type=float,default=1.2e9)
    parser.add_argument('--scale-time',type=float,default=.01)
    parser.add_argument('--scale-density',type=float,default=1000.)
    own,remaining=parser.parse_known_args()
    mesh_parser=argparse.ArgumentParser(add_help=False)
    mesh_parser.add_argument('--mesh-file',type=Path);mesh_parser.add_argument('--well-half-width',type=float,default=0.)
    mesh_args,_=mesh_parser.parse_known_args(remaining)
    if mesh_args.mesh_file and mesh_args.well_half_width:
        from compact_well_quadrature import source_check
        control=source_check(mesh_args.mesh_file,mesh_args.well_half_width)
        if not control['passed']:raise ValueError('Compact source requires aligned support faces and exact cell quadrature: '+str(control))
    scales=Scales(own.scale_length,own.scale_pressure,own.scale_time,own.scale_density)
    si=CaseData(**json.loads(own.physical_data_json.read_text())) if own.physical_data_json else CaseData()
    case=si.nondimensional(scales)
    supplied=dict(water_bulk=case.water_bulk,gas_viscosity=case.gas_viscosity,
                  water_viscosity=case.water_viscosity,capillary_curvature=case.capillary_curvature)
    for key,value in supplied.items():
        flag='--'+key.replace('_','-')
        if any(x==flag or x.startswith(flag+'=') for x in remaining):
            raise ValueError('Specify '+key+' in the SI case JSON, not the normalized workflow arguments.')
        remaining += [flag,str(value)]
    if '--app' not in remaining:
        remaining += ['--app','.agent-runtime/conforming-reference-face-cohort-r1/moose_app/four_phase_fracture-opt']
    original_run=workflow.run
    original_render=workflow.render

    def factory(path,**options):
        for key,value in supplied.items():
            assert options.pop(key)==value
        return generate_case(path,case=case,**options)

    def render(parts,tail):
        if set(parts['Variables'])=={'ux','uy','d'}:
            # Prescribed essential data precedes material/state initialization.
            parts['ICs']['d_starter']=dict(type='ConstantIC',variable='d',boundary='starter',value=1)
        # Scale both stages before the original exact-input reuse check.
        assert tail.count('[Executioner]\n')==1
        tail=tail.replace('[Executioner]\n','[Executioner]\n  automatic_scaling = true\n  compute_scaling_once = false\n  off_diagonals_in_auto_scaling = true\n')
        tail=tail.replace("  nl_abs_tol = 1e-10\n","  nl_abs_tol = 1e-13\n").replace("  nl_rel_tol = 1e-8\n","  nl_rel_tol = 1e-11\n")
        tail=tail.replace("  nl_abs_tol = 1e-12\n","  nl_abs_tol = 1e-14\n").replace("  nl_rel_tol = 1e-11\n","  nl_rel_tol = 1e-13\n")
        return original_render(parts,tail)

    def run(app,deck,base,runtime,name,parameters):
        manifest=runtime/'physical-case-manifest.json'
        paths=[Path(__file__),Path(__file__).with_name('fracture_case_data.py'),Path(workflow.__file__),Path(__file__).with_name('fracture_injection.py'),Path(__file__).with_name('compact_well_quadrature.py')]
        if own.physical_data_json:paths.append(own.physical_data_json)
        sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
        data=dict(scope=__doc__,scales_SI=asdict(scales),prescribed_SI=asdict(si),normalized=asdict(case),
            source_rate_units='rho_star L_star^2 / T_star; reference mass per time per unit thickness in 2D',
            source_rate_scale_kg_per_m_s=scales.mass_rate_per_thickness,
            physical_viscosities_Pa_s=[si.gas_viscosity,si.water_viscosity],
            apparent_viscosity_correction=False,physical_opening_range_verified=False,
            bindings={str(p):sha(p) for p in paths})
        content=json.dumps(data,indent=2)+'\n'
        if manifest.exists():assert manifest.read_text()==content
        else:manifest.write_text(content)
        params=dict(parameters,gas_bulk=case.gas_bulk,capillary_offset=case.capillary_offset,
            damage_viscosity=case.damage_viscosity,physical_case_manifest=str(manifest),
            physical_case_manifest_sha256=sha(manifest),unit_scales_SI=asdict(scales),
            viscosity_units='nondimensional_from_explicit_physical_Pa_s',automatic_scaling=True)
        return original_run(app,deck,base,runtime,name,params)

    workflow.generate=factory
    workflow.run=run
    workflow.render=render
    sys.argv=[sys.argv[0],*remaining]
    workflow.main()


if __name__=='__main__':main()
