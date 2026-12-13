"""Circular matched benchmark on the current finite material, explicit beta_s0.

Retain the published printed-trace flow and apparent viscosity correction.
Use the parent's direct P0 pressure jump. Old mapped libraries and inputs
remain unchanged; preparation/restart reuse requires explicit-zero metadata.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import circular_kgd as workflow
import circular_kgd_graded_mpi as entry
import mpi_case_runner


def main():
    parser=argparse.ArgumentParser(description=__doc__,add_help=False)
    parser.add_argument('--prepared-from');parser.add_argument('--restart-from')
    reuse,remaining=parser.parse_known_args()
    for key,value in [('prepared-from',reuse.prepared_from),('restart-from',reuse.restart_from)]:
        if value:
            receipt=Path('validation/evidence/reference-model')/(value+'.json')
            p=json.loads(receipt.read_text())['parameters']
            if p.get('beta_s')!=0. or p.get('grain_compliance_choice')!='explicit_zero':
                raise ValueError('Matched preparation/restart requires explicit beta_s0: '+str(receipt))
            remaining+=['--'+key,value]
    if '--app' not in remaining:
        remaining+=['--app','.agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt']
    original_render=workflow.render
    original_decks=workflow.decks
    original_run=mpi_case_runner.run

    def render(parts,tail):
        active=[v for v in parts['Materials'].values() if v['type']=='ADReferenceDamageEnergy']
        assert len(active)==1
        active[0]['beta_s']=0.
        for params in parts.get('DGKernels',{}).values():
            if params['type']=='ADEGPhaseMassFlux':
                assert params['pressure']=='fracture_pressure_w'
                pc=active[0]['pressure_enrichment']
                material=dict(type='ADParsedMaterial',property_name='eg_pressure_enrichment_w',
                              coupled_variables=pc,expression=pc)
                if 'block' in active[0]:material['block']=active[0]['block']
                parts['Materials']['eg_pressure_enrichment_w']=material
                params['pressure']='eg_pressure_enrichment_w'
        return original_render(parts,tail)

    def decks(runtime,args):
        parts,tail,parameters=original_decks(runtime,args)
        parameters.update(beta_s=0.,grain_compliance_choice='explicit_zero',
                          pressure_jump_evaluation='P0 enrichment, conforming CG traces cancel',
                          constitutive_authority='eq:ct-damaged-grain-compliance; beta_s0 matched specialization',
                          flow_specialization='published printed trace and apparent viscosity retained')
        return parts,tail,parameters

    def run(app,deck,base,runtime,name,parameters):
        source=Path(__file__).resolve();digest=hashlib.sha256(source.read_bytes()).hexdigest()
        assert parameters['beta_s']==0. and parameters['grain_compliance_choice']=='explicit_zero'
        params=dict(parameters,explicit_grain_entrypoint_source=str(source),explicit_grain_entrypoint_sha256=digest,
                    preceding_mpi_entrypoint_source=parameters['mpi_entrypoint_source'],
                    mpi_entrypoint_source=str(source),mpi_entrypoint_sha256=digest)
        return original_run(app,deck,base,runtime,name,params)

    workflow.render=render;workflow.decks=decks;mpi_case_runner.run=run
    sys.argv=[sys.argv[0],*remaining];entry.main()


if __name__=='__main__':main()
