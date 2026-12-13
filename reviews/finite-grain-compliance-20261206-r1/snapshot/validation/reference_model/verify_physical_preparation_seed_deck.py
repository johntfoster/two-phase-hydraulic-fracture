"""Input-only control: exact prescribed seed IC changes no preparation physics."""
from pathlib import Path
import argparse,hashlib,json,sys
import prepared_intrinsic_fracture as workflow
import prepared_physical_fracture as physical


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);a=p.parse_args()
    out=Path('validation/evidence/reference-model')/(a.name+'.json');assert not out.exists()
    captured=[]
    def no_execution(app,deck,base,runtime,name,parameters):
        captured.append(Path(deck));return {}
    workflow.run=no_execution
    sys.argv=[sys.argv[0],'--name',a.name,'--prepare-only','--preparation-initial-guess','physical-water-graded32-nx96-coarse-guess-growth-r1-prepare','--cells','96','--mesh-file','build/reference-model/physical-water-mesh-r2/source-aligned-normal32-nx96.msh','--rate','.01','--well-half-width','.75','--dt','.05','--end','.1']
    physical.main();assert len(captured)==1
    original=Path('.agent-runtime/reference-model/physical-water-source-aligned-graded32-nx96-two-step-mpi4-r2/prepare.i')
    block='  [d_starter]\n    type = ConstantIC\n    variable = d\n    boundary = starter\n    value = 1\n  []\n'
    text=captured[0].read_text();assert text.count(block)==1
    assert text.replace(block,'')==original.read_text()
    paths=[Path(__file__),Path(physical.__file__),Path(workflow.__file__),captured[0],original]
    out.write_text(json.dumps(dict(passed=True,scope=__doc__,MOOSE_executed=False,only_prescribed_seed_IC_block_added=True,no_constitutive_or_tolerance_change=True,bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n');print(out)


if __name__=='__main__':main()
