"""Explicit-compliance prepared crack in the original verification units.

Use the same one-solid energy for mechanical preparation and coupled flow,
with centered EG/entropy viscosity and the qualified P0 phase-pressure jump.
These arbitrary verification-unit viscosities do not certify physical crack
flow or aperture resolution. The original generators remain unchanged.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys
import types

import mpi_case_runner
import prepared_intrinsic_fracture as workflow
import prepared_enrichment_jump_fracture as pressure_jump


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--grain-compliance',choices=['physical','zero'],required=True)
    parser.add_argument('--mpi-ranks',type=int,default=2)
    args,remaining = parser.parse_known_args()
    assert args.mpi_ranks>0 and not any(v.startswith('--app') for v in remaining)
    app = Path('.agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt').resolve()
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0')=='f79f04a964e664433c6c673316f7dcf7b783399ac11807743939f6bba34284a5'
    original_factory = workflow.generate
    selected = {}

    def factory(path,**options):
        material = original_factory(path,**options)
        beta = 1/material['K_s'] if args.grain_compliance=='physical' else 0.
        options['components']['Materials']['active']['beta_s'] = beta
        text = Path(path).read_text()
        marker = '    type = ADReferenceDamageEnergy\n'
        assert text.count(marker)==1 and 'beta_s =' not in text
        Path(path).write_text(text.replace(marker,marker+f'    beta_s = {beta:.17g}\n'))
        selected['beta_s'] = beta
        return dict(material,beta_s=beta)

    def run(app,deck,base,runtime,name,parameters):
        beta = selected['beta_s']
        source = Path(__file__).resolve()
        params = dict(parameters,grain_compliance_choice=args.grain_compliance,beta_s=beta,
                      beta_s_units='inverse verification pressure; no physical SI interpretation',
                      compliance_adapter_source=str(source),compliance_adapter_sha256=sha(source),
                      mpi_entrypoint_source=str(source),mpi_entrypoint_sha256=sha(source),
                      physical_viscosity_opening_range_verified=False)
        manifest = runtime/'grain-compliance-manifest.json'
        content = json.dumps(dict(choice=args.grain_compliance,beta_s=beta,units=params['beta_s_units'],
                                  source=str(source),source_sha256=sha(source),
                                  material_library_sha256=sha(Path(app).parent/'lib/libfour_phase_fracture-opt.so.0')),
                             indent=2)+'\n'
        if manifest.exists(): assert manifest.read_text()==content
        else: manifest.write_text(content)
        params.update(grain_compliance_manifest=str(manifest),grain_compliance_manifest_sha256=sha(manifest))
        receipt = mpi_case_runner.run(app,deck,base,runtime,name,params)
        extra = [source,Path(workflow.__file__),Path(__file__).with_name('fracture_injection.py'),manifest]
        receipt['bindings'].update({str(path):sha(path) for path in extra})
        target = Path('validation/evidence/reference-model')/(name+'.json')
        target.write_text(json.dumps(receipt,indent=2)+'\n')
        return receipt

    workflow.generate = factory
    workflow.run = run
    mpi_case_runner.RANKS = args.mpi_ranks
    # Reuse the qualified jump adapter while selecting the original verification
    # factory instead of the physical-unit factory it normally delegates to.
    pressure_jump.entry = types.SimpleNamespace(main=workflow.main)
    sys.argv = [sys.argv[0],*remaining,'--app',str(app)]
    pressure_jump.main()


if __name__=='__main__':
    main()
