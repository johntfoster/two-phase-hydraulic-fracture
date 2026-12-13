"""Guard the fixed-absent gas EOS extension for physical single-water loading.

With S_g identically zero and zero capillary energy, the gas energy and mass
are identically zero. Matching its unused bulk modulus to water makes their
density domains identical without changing the restricted water equations.
Present-gas inputs are rejected by this entry point and retain their physical
EOS through the standard two-fluid recipe. No material source is changed.
"""
from pathlib import Path
import argparse,hashlib,json,sys
import mpi_case_runner
import prepared_checkpointed_compliant_fracture as entry


def main():
    parser=argparse.ArgumentParser(description=__doc__,add_help=False)
    parser.add_argument('--gas',type=float,default=0.)
    own,remaining=parser.parse_known_args()
    if own.gas!=0:raise ValueError('This entry point requires identically absent gas; use the physical two-fluid recipe for present gas.')
    gate=Path('validation/evidence/reference-model/fixed-absent-gas-matched-water-EOS-r1.json')
    check=json.loads(gate.read_text());assert check['passed'] and check['matched_unused_gas_EOS_adds_no_water_density_bound']
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for source,digest in check['bindings'].items():assert sha(source)==digest,source
    original=mpi_case_runner.run
    def run(app,deck,base,runtime,name,parameters):
        material=parameters['material'];assert parameters['gas']==0.
        assert material['gas_bulk']==material['water_bulk']>0
        assert material['capillary_curvature']==material['capillary_offset']==0
        assert 'saturation_enrichment' not in Path(deck).read_text()
        params=dict(parameters,single_water_reduction='S_g=0; unused gas EOS bulk matched to water; active water energy unchanged',
                    fixed_absent_gas_required=True,present_gas_EOS_calibration=False,
                    absent_EOS_qualification=str(gate),absent_EOS_qualification_sha256=sha(gate),
                    previous_MPI_entrypoint_source=parameters['mpi_entrypoint_source'],
                    mpi_entrypoint_source=str(Path(__file__).resolve()),mpi_entrypoint_sha256=sha(__file__))
        return original(app,deck,base,runtime,name,params)
    mpi_case_runner.run=run;sys.argv=[sys.argv[0],*remaining,'--gas','0'];entry.main()


if __name__=='__main__':main()
