"""Reject a nonaligned physical compact-source mesh before starting MOOSE."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    runtime=Path('.agent-runtime/reference-model')/(a.name+'-driver-log');runtime.mkdir(exist_ok=False);log=runtime/'rejection.log'
    case=a.name+'-must-not-start';case_dir=Path('.agent-runtime/reference-model')/case;assert not case_dir.exists()
    driver=Path(__file__).with_name('prepared_physical_fracture.py');mesh=Path('build/reference-model/physical-water-mesh-r1/normal32-nx96.msh')
    command=[sys.executable,str(driver),'--name',case,'--cells','96','--mesh-file',str(mesh),'--well-half-width','.75','--rate','.01','--dt','.05','--end','.1']
    with log.open('w') as f:result=subprocess.run(command,stdout=f,stderr=subprocess.STDOUT)
    passed=result.returncode!=0 and 'Compact source requires aligned support faces' in log.read_text() and not case_dir.exists()
    paths=[Path(__file__),driver,Path(__file__).with_name('compact_well_quadrature.py'),mesh,log]
    out.write_text(json.dumps(dict(passed=passed,scope=__doc__,command=command,exit_code=result.returncode,no_model_runtime_created=not case_dir.exists(),bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n');print(out,passed);assert passed


if __name__=='__main__':main()
