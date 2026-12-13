"""Compiled finite material against high-precision drained stress and energy.

Prescribe displacement gradients directly, retaining values below the rounding
threshold of I+H. The intact zero-pressure law has the analytic reference
neo-Hookean energy, evaluated here using ninety-digit Decimal arithmetic.
No direct small-strain material substitutes for the finite MOOSE material.
"""
from pathlib import Path
import argparse,csv,hashlib,json,os,re,subprocess,time
from decimal import Decimal,localcontext
import numpy as np
from generate_one_solid_probe import one_solid_probe,reference_data


def exact(H,G,K):
    with localcontext() as context:
        context.prec=90
        h=[[Decimal(str(value)) for value in row] for row in H]
        F=[[h[i][j]+int(i==j) for j in range(2)] for i in range(2)]
        J=F[0][0]*F[1][1]-F[0][1]*F[1][0]
        inverseT=[[F[1][1]/J,-F[1][0]/J],[-F[0][1]/J,F[0][0]/J]]
        trace=sum(value*value for row in F for value in row)+1
        factor=(-Decimal(2)/3*J.ln()).exp();g=Decimal(str(G));k=Decimal(str(K))
        P=np.zeros((3,3))
        for i in range(2):
            for j in range(2):P[i,j]=float(g*factor*(F[i][j]-trace/3*inverseT[i][j])+k*J.ln()*inverseT[i][j])
        P[2,2]=float(g*factor*(1-trace/3)+k*J.ln())
        energy=g/2*(factor*trace-3)+k/2*J.ln()**2
        return P,float(energy)


def execute(app,deck,base,log):
    lib=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    before=sha(lib);observed={}
    with log.open('w') as stream:
        child=subprocess.Popen([str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)],
            env=dict(os.environ,LD_PRELOAD=str(lib),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'),stdout=stream,stderr=subprocess.STDOUT)
        while child.poll() is None:
            try:
                proc=Path('/proc')/str(child.pid)
                libraries={row.split()[-1] for row in (proc/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt' in row}
                if libraries and not observed:
                    observed=dict(pid=child.pid,birth_ticks=(proc/'stat').read_text().split()[21],libraries={p:sha(p) for p in libraries})
            except (FileNotFoundError,ProcessLookupError):pass
            time.sleep(.01)
    assert child.returncode==0 and observed and set(observed['libraries'].values())=={before}
    assert sha(lib)==before
    return observed,before


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);p.add_argument('--app',required=True)
    p.add_argument('--strains',nargs='+',type=float,default=[1e-4,1e-8,1e-12,1e-16,1e-18]);a=p.parse_args()
    runtime=Path('.agent-runtime/reference-model')/a.name;runtime.mkdir(parents=True,exist_ok=False)
    out=Path('validation/evidence/reference-model')/(a.name+'.json');assert not out.exists()
    app=Path(a.app).resolve();data=reference_data();data.Gc[:]=0.;data.fluid_bulk[:]=0.;data.capillary_offset=data.capillary_curvature=0.
    records=[];paths=[Path(__file__),Path(__file__).with_name('generate_one_solid_probe.py'),Path(__file__).with_name('generate_material_probe.py'),app,app.parent/'lib/libfour_phase_fracture-opt.so.0',app.parent/'src/materials/ADReferenceDamageEnergy.C']
    for strain in a.strains:
        for mode,H in [('uniaxial',[[strain,0.],[0.,0.]]),('biaxial',[[strain,0.],[0.,strain]]),('shear',[[0.,strain],[strain,0.]])]:
            tag=mode+'-'+str(strain).replace('.','p');deck=runtime/(tag+'.i')
            one_solid_probe(deck,F=np.eye(3),d=0.,pw=0.,saturation=0.,data=data)
            text=deck.read_text()
            for i,name in enumerate(['ux','uy']):
                pattern=r'(  \['+name+r'_function\]\n    type = ParsedFunction\n)    expression = [^\n]+'
                expression=f"    expression = '({H[i][0]:.17g})*x+({H[i][1]:.17g})*y'"
                text,count=re.subn(pattern,lambda match:match[1]+expression,text);assert count==1
            deck.write_text(text);base=Path('build/reference-model')/(a.name+'-'+tag);log=runtime/(tag+'.log')
            observed,libsha=execute(app,deck,base,log)
            row=list(csv.DictReader(base.with_suffix('.csv').open()))[-1]
            expected,energy=exact(H,data.G[0],data.K[0])
            actual=np.array([[float(row[f'fracture_P{i}{j}']) for j in range(3)] for i in range(3)])
            stress_error=float(np.max(abs(actual-expected))/np.max(abs(expected)))
            energy_error=abs(float(row['fracture_reference_energy'])-energy)/abs(energy)
            records.append(dict(mode=mode,gradient=strain,stress_relative_error=stress_error,energy_relative_error=energy_error,
                stress_gate=2e-9,energy_gate=2e-9,passed=bool(stress_error<2e-9 and energy_error<2e-9),observed_process=observed))
            paths += [deck,log,base.with_suffix('.csv')]
            print(tag,stress_error,energy_error,flush=True)
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    result=dict(scope=__doc__,passed=all(r['passed'] for r in records),records=records,library_sha256=libsha,
        coupled_transport_or_propagation_verified=False,bindings={str(path):sha(path) for path in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,result['passed'])
    assert result['passed'],'Retain failed small-gradient evidence.'


if __name__=='__main__':main()
