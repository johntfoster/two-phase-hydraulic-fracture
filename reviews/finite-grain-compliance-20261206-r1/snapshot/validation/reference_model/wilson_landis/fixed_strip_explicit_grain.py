"""Fresh fixed-strip Figures2/3 with one solid and explicit beta_s=0.

Preserve the archived fixed-strip geometry, flow, cutoff and solver choices.
Adapt only the material input interface to the current one-solid energy.
The named legacy flux-gradient closure and published viscosity correction
remain benchmark specializations. Prescribed fields do not verify propagation.
"""
from pathlib import Path
import argparse,csv,hashlib,json,os,subprocess,time
import fixed_strip as source


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def generate(path,h,opening,scaled,permeability,cutoff):
    source.generate(path,h,opening,scaled,permeability,cutoff)
    old=path.read_text();text=old;changes=[]
    for key,before,after in [('G',"'.375 0'",'.375'),('K',"'.625 0'",'.625'),
        ('K_s',"'10 1'",'10'),('reference_fraction',"'.8 0'",'.8'),
        ('reference_density',"'1 1 1 1'","'1 1 1'"),('toughness',"'0 0'",'0'),
        ('length',"'2 2'",'2'),('degradation_shape',"'1.01 1.01'",'1.01')]:
        oldline=f'{key} = {before}';newline=f'{key} = {after}'
        assert text.count(oldline)==1,oldline
        text=text.replace(oldline,newline);changes.append((oldline,newline))
    marker='type = ADReferenceDamageEnergy\n';assert text.count(marker)==1
    text=text.replace(marker,marker+'    beta_s = 0\n');restored=text.replace('    beta_s = 0\n','')
    for before,after in reversed(changes):restored=restored.replace(after,before)
    assert restored==old,'Only the material interface may change.'
    path.write_text(text)
    return dict(material_interface='one_solid_s_g_w',beta_s=0.,grain_compliance_choice='explicit_zero',
                original_generator_sha256=sha(source.__file__),only_changes='one-solid input vectors and required explicit zero compliance')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True)
    p.add_argument('--mode',choices=['smoke','profiles','sweep'],required=True)
    p.add_argument('--app',default='.agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt')
    a=p.parse_args();runtime=Path('.agent-runtime/reference-model/wilson-landis')/a.name
    output=Path('build/reference-model/wilson-landis')/a.name;receipt=Path('validation/evidence/reference-model')/(a.name+'.json')
    assert not runtime.exists() and not output.exists() and not receipt.exists();runtime.mkdir();output.mkdir()
    app=Path(a.app).resolve();lib=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve();digest=sha(lib)
    if a.mode=='profiles':cases=[(.25,x,True,.001,1.002) for x in [.01,2.]]
    elif a.mode=='smoke':cases=[(.25,.01,False,1e-14,1.0001),(.25,.01,True,1e-14,1.0001)]
    else:cases=[(h,x,scaled,1e-14,1.0001) for h in [.5,.25,.125]
                for x in [0.,2.5e-5,1e-4,.0003,.001,.01,.1,.5,1.,2.,10.,50.,250.]
                for scaled in [False,True]]
    records=[];paths=[Path(__file__),Path(source.__file__),app,lib]
    env=dict(os.environ,LD_PRELOAD=str(lib),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
    for index,(h,opening,scaled,kappa,cutoff) in enumerate(cases):
        label=f'case{index:03d}';deck=runtime/(label+'.i');base=output/label;log=runtime/(label+'.log')
        interface=generate(deck,h,opening,scaled,kappa,cutoff)
        command=[str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)]
        observed={};started=time.time()
        with log.open('x') as stream:
            child=subprocess.Popen(command,stdout=stream,stderr=subprocess.STDOUT,env=env)
            while child.poll() is None:
                try:
                    proc=Path('/proc',str(child.pid));maps={line.split()[-1] for line in (proc/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in line}
                    if maps and not observed:observed=dict(pid=child.pid,birth_ticks=int((proc/'stat').read_text().rsplit(')',1)[1].split()[19]),libraries={path:sha(path) for path in maps})
                except (OSError,ProcessLookupError):pass
                time.sleep(.005)
        verified=bool(observed) and set(observed['libraries'].values())=={digest}
        row=dict(h=h,opening=opening,scaled=scaled,permeability=kappa,critical_stretch=cutoff,
                 output_base=str(base),input_sha256=sha(deck),command=command,exit_code=child.returncode,
                 library_verified=verified,observed_process=observed,elapsed_seconds=time.time()-started,**interface)
        if child.returncode==0:
            csvpath=base.with_suffix('.csv');data=list(csv.DictReader(csvpath.open()))[-1]
            row['volume_flow']=float(data['flow']);row['discrete_slit_reference']=opening**3/12
            row['darcy_matrix_reference']=200*kappa
            row['relative_difference_from_slit']=abs(row['volume_flow']/row['discrete_slit_reference']-1) if opening else None
            paths.extend([csvpath,*output.glob(label+'_profile*.csv')])
        paths.extend([deck,log]);records.append(row)
        result=dict(scope=__doc__,mode=a.mode,records=records,completed_cases=len(records),requested_cases=len(cases),
                    passed=bool(len(records)==len(cases) and all(r['exit_code']==0 and r['library_verified'] for r in records)),
                    execution_and_interface_only=True,figure_agreement_established=False,
                    physical_intrinsic_flow_or_propagation_verified=False,
                    library_sha256=digest,library_unchanged=sha(lib)==digest,
                    bindings={str(p):sha(p) for p in paths})
        (runtime/'progress.json').write_text(json.dumps(result,indent=2)+'\n')
        print(label,child.returncode,verified,row.get('volume_flow'),flush=True)
        if child.returncode or not verified:break
    receipt.write_text(json.dumps(result,indent=2)+'\n');assert result['passed']
    print(receipt,True,flush=True)


if __name__=='__main__':main()
