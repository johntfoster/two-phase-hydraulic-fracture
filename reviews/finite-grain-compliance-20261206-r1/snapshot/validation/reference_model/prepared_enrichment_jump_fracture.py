"""Evaluate the centered EG phase-pressure jump from its P0 enrichments.

The conforming CG traces cancel identically. With the active quadratic
capillary energy, jump(p_w)=jump(p_cell) and jump(p_g)=jump(p_cell)+
gamma''*jump(S_cell). This restores the pinned parent's P0 jump evaluation
without rebuilding any application or changing physical/entropy fluxes.
"""
from pathlib import Path
import hashlib
import sys

import mpi_case_runner
import prepared_intrinsic_fracture as workflow
import prepared_compliant_fracture as entry


def main():
    original_render = workflow.render
    original_run = mpi_case_runner.run

    def render(parts, tail):
        if 'pw' in parts['Variables']:
            active = parts['Materials']['active']
            curvature = float(active['capillary_curvature'])
            pressure = active['pressure_enrichment']
            saturation = active.get('saturation_enrichment')
            assert parts['Variables'][pressure]['family']=='MONOMIAL' and parts['Variables'][pressure]['order']=='CONSTANT'
            for phase in ['w', 'g'] if saturation else ['w']:
                name = 'eg_pressure_enrichment_'+phase
                variables = pressure
                expression = pressure
                if phase=='g':
                    assert parts['Variables'][saturation]['family']=='MONOMIAL' and parts['Variables'][saturation]['order']=='CONSTANT'
                    variables += ' '+saturation
                    expression += f'+({curvature:.17g})*'+saturation
                parts['Materials'][name] = dict(type='ADParsedMaterial', property_name=name,
                                                coupled_variables="'"+variables+"'", expression="'"+expression+"'")
            changed = 0
            for parameters in parts['DGKernels'].values():
                if parameters['type']=='ADEGPhaseMassFlux':
                    previous = parameters['pressure']
                    assert previous in ['fracture_pressure_g', 'fracture_pressure_w']
                    parameters['pressure']='eg_pressure_enrichment_'+previous[-1]
                    changed += 1
            assert changed==(3 if saturation else 1)
        return original_render(parts, tail)

    def run(app, deck, base, runtime, name, parameters):
        source = Path(__file__).resolve(); digest=hashlib.sha256(source.read_bytes()).hexdigest()
        params = dict(parameters, pressure_jump_evaluation='P0 enrichment; active linear capillary pressure included for gas',
                      pressure_jump_equation='eq:active-eg-phase-flux', pressure_jump_adapter_source=str(source),
                      pressure_jump_adapter_sha256=digest,
                      previous_bound_mpi_entrypoint_source=parameters['mpi_entrypoint_source'],
                      mpi_entrypoint_source=str(source), mpi_entrypoint_sha256=digest)
        return original_run(app, deck, base, runtime, name, params)

    workflow.render = render
    mpi_case_runner.run = run
    entry.main()


if __name__=='__main__':
    main()
