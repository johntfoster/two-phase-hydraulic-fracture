"""Require nonzero capillarity throughout matrix and fractured material.

Use explicit SI data with the single active capillary energy. One damage
field describes both regions on the same mesh; capillary curvature is a
positive material constant and is not degraded by damage.
"""
import argparse
import hashlib
import json
from pathlib import Path

from fracture_case_data import CaseData
import mpi_case_runner
import prepared_intrinsic_fracture as workflow
import prepared_intrinsic_pressure_gradient as entry


def main():
    parser=argparse.ArgumentParser(description=__doc__,add_help=False)
    parser.add_argument('--gas',required=True,type=float)
    parser.add_argument('--physical-data-json',required=True,type=Path)
    parser.add_argument('--scale-pressure',type=float,default=1.2e9)
    own,_=parser.parse_known_args()
    data=CaseData(**json.loads(own.physical_data_json.read_text()))
    if not 0<own.gas<1 or data.capillary_curvature<=0:
        raise ValueError('The capillary gas-water driver requires both fluids and positive capillary curvature.')
    curvature=data.capillary_curvature/own.scale_pressure
    old_render,old_run=workflow.render,mpi_case_runner.run
    def render(parts,tail):
        active=parts['Materials']['active']
        assert float(active['capillary_curvature'])==curvature
        for value in parts['Materials'].values():
            if value.get('type')=='ADFracturePhasePressureGradient':
                assert float(value['capillary_curvature'])==curvature
        return old_render(parts,tail)
    def run(app,deck,base,runtime,name,parameters):
        assert parameters['capillary_curvature']==parameters['material']['capillary_curvature']==curvature
        source=Path(__file__).resolve()
        params=dict(parameters,capillary_active_in_matrix_and_fracture=True,
            capillary_curvature_SI=data.capillary_curvature,
            capillary_curvature_degraded_by_damage=False,
            capillary_configuration_source=str(own.physical_data_json),
            capillary_configuration_sha256=hashlib.sha256(own.physical_data_json.read_bytes()).hexdigest(),
            preceding_capillary_entrypoint=parameters['mpi_entrypoint_source'],
            mpi_entrypoint_source=str(source),mpi_entrypoint_sha256=hashlib.sha256(source.read_bytes()).hexdigest())
        return old_run(app,deck,base,runtime,name,params)
    workflow.render,mpi_case_runner.run=render,run
    entry.main()


if __name__=='__main__':main()
