"""Import both planned normal-refinement grids in the current MOOSE app.

Verify QUAD9 topology, element/node counts and exterior/seed boundaries. This
mesh-only check supplies no coupled fields or physical-opening acceptance.
"""
from pathlib import Path
import argparse,hashlib,json,os,subprocess,time
from netCDF4 import Dataset,chartostring


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--plan',required=True);p.add_argument('--name',required=True)
    p.add_argument('--app',default='.agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt')
    a=p.parse_args();E=Path('validation/evidence/reference-model');source=E/(a.plan+'.json')
    plan=json.loads(source.read_text());sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for path,digest in plan['bindings'].items():assert sha(path)==digest,path
    assert plan['source_edges_and_tangential_spacing_preserved']
    root=Path('.agent-runtime/reference-model')/a.name;out=E/(a.name+'.json')
    assert not root.exists() and not out.exists();root.mkdir()
    app=Path(a.app).resolve();library=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve();digest=sha(library)
    records=[];paths=[Path(__file__),source,app,library]
    for row in plan['records']:
        target=row['target_current_elements'];mesh=Path(row['mesh']);assert sha(mesh)==row['mesh_sha256']
        lines=mesh.read_text().splitlines();nodes=int(lines[lines.index('$Nodes')+1])
        deck=root/f'target{target}.i';generated=Path('build/reference-model')/(a.name+f'-target{target}.e')
        assert not generated.exists()
        deck.write_text(f"""[Mesh]
  [domain]
    type = FileMeshGenerator
    file = '{mesh.resolve()}'
  []
  [starter]
    type = BoundingBoxNodeSetGenerator
    input = domain
    new_boundary = starter
    bottom_left = '2 2.99999999 0'
    top_right = '4 3.00000001 0'
  []
[]
""")
        log=root/f'target{target}.log';command=[str(app),'--n-threads=1','-i',str(deck),'--mesh-only',str(generated)]
        observed={}
        with log.open('x') as stream:
            child=subprocess.Popen(command,stdout=stream,stderr=subprocess.STDOUT,
                env=dict(os.environ,LD_PRELOAD=str(library),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
            while child.poll() is None:
                try:
                    proc=Path('/proc',str(child.pid));maps={v.split()[-1] for v in (proc/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in v}
                    if maps and not observed:observed=dict(pid=child.pid,libraries={v:sha(v) for v in maps})
                except (OSError,ProcessLookupError):pass
                time.sleep(.005)
        assert child.returncode==0 and observed
        assert set(observed['libraries'].values())=={digest}
        with Dataset(generated) as f:
            assert len(f.dimensions['num_elem'])==row['elements']
            assert len(f.dimensions['num_nodes'])==nodes
            assert f['connect1'].elem_type=='QUAD9'
            names=set()
            for key in ['ss_names','ns_names']:
                if key in f.variables:names.update(str(v).strip() for v in chartostring(f[key][:]))
            assert {'left','right','bottom','top','starter'}<=names
            assert list(f['eb_prop1'][:])==[1]
        records.append(dict(target_current_elements=target,elements=row['elements'],nodes=nodes,
                            command=command,exit_code=child.returncode,observed_process=observed,
                            boundary_names=sorted(names)))
        paths.extend([mesh,deck,log,generated])
    assert sha(library)==digest
    result=dict(scope=__doc__,passed=True,records=records,library_sha256=digest,
                coupled_flow_or_propagation_verified=False,physical_opening_resolution_verified=False,
                bindings={str(p):sha(p) for p in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,True)


if __name__=='__main__':main()
