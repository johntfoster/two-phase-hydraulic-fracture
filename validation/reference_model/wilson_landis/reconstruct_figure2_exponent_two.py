"""Check a conditional Figure2 reconstruction without changing production inputs.

The closed-profile cutoff fit is frozen before either compiled solve. The
open profile is a holdout. The finite material and named matched flow are
retained; only the explicit benchmark drag exponent and cutoff are selected.
"""
from pathlib import Path
import argparse
import csv
import json
import os
import subprocess
import time

import numpy as np

from fixed_strip_explicit_grain import generate, sha
from reference_strip_drag_exponent import reference
import identify_fixed_strip_cutoff as coordinates


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name',required=True)
    parser.add_argument('--fit',required=True)
    parser.add_argument('--app',default='.agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt')
    args = parser.parse_args()
    fit_path = Path(args.fit)
    fit = json.loads(fit_path.read_text())
    selected = next(row for row in fit['records'] if row['exponent'] == 2)
    cutoff = selected['cutoff']
    assert 1 < cutoff < 2
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json')
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    folder = Path('build/reference-model/wilson-landis')/args.name
    assert not output.exists() and not runtime.exists() and not folder.exists()
    runtime.mkdir();folder.mkdir()
    app = Path(args.app).resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    digest = sha(library)
    paths = [Path(__file__),fit_path,Path('validation/reference_model/wilson_landis/fixed_strip_explicit_grain.py'),
             Path('validation/reference_model/wilson_landis/fixed_strip.py'),
             Path('validation/reference_model/wilson_landis/reference_strip_drag_exponent.py'),
             Path('validation/reference_model/wilson_landis/identify_fixed_strip_cutoff.py'),app,library]
    rows = []
    coordinates.reference = reference
    for kind,opening in [('closed',.01),('open',2.)]:
        deck = runtime/(kind+'.i')
        base = folder/kind
        interface = generate(deck,.25,opening,True,.001,cutoff)
        original = deck.read_text()
        changes = [('wilson_landis_drag_exponent = 4','wilson_landis_drag_exponent = 2'),
                   ("start_point = '96 0 0'","start_point = '90 0 0'"),
                   ("end_point = '104 0 0'","end_point = '110 0 0'"),
                   ('num_points = 801','num_points = 2001')]
        text = original
        for before,after in changes:
            assert text.count(before) == 1
            text = text.replace(before,after)
        restored = text
        for before,after in reversed(changes):
            restored = restored.replace(after,before)
        assert restored == original
        deck.write_text(text)
        command = [str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)]
        log = runtime/(kind+'.log')
        observed = {}
        started = time.time()
        with log.open('x') as stream:
            child = subprocess.Popen(command,stdout=stream,stderr=subprocess.STDOUT,
                env=dict(os.environ,LD_PRELOAD=str(library),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
            while child.poll() is None:
                try:
                    proc = Path('/proc',str(child.pid))
                    libs = {line.split()[-1] for line in (proc/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in line}
                    if libs and not observed:
                        fields = (proc/'stat').read_text().rsplit(')',1)[1].split()
                        observed = dict(pid=child.pid,birth_ticks=int(fields[19]),libraries={p:sha(p) for p in libs})
                except (OSError,ValueError):
                    pass
                time.sleep(.01)
        verified = bool(observed) and set(observed['libraries'].values()) == {digest}
        row = dict(panel=kind,h=.25,opening=opening,scaled=True,permeability=.001,
                   critical_stretch=cutoff,darcy_exponent=2,**interface,
                   used_for_identification=kind == 'closed',command=command,exit_code=child.returncode,
                   library_verified=verified,observed_process=observed,elapsed_seconds=time.time()-started)
        paths += [deck,log]
        if child.returncode == 0 and verified:
            csvpath = base.with_suffix('.csv')
            samplepath = Path(str(base)+'_profile_0001.csv')
            row['volume_flow'] = float(list(csv.DictReader(csvpath.open()))[-1]['flow'])
            ref = reference(row)
            samples = np.genfromtxt(samplepath,delimiter=',',names=True)
            edges = ref['edges']
            cells = np.clip(np.searchsorted(edges,samples['x'],side='right')-1,0,len(edges)-2)
            z = 2*(samples['x']-edges[cells])/(edges[cells+1]-edges[cells])-1
            N = np.column_stack([z*(z-1)/2,z*(z+1)/2,1-z*z])
            ids = np.column_stack([2*cells,2*cells+2,2*cells+1])
            expected = np.sum(N*ref['q'][ids],axis=1)
            row['relative_integrated_flow_error'] = abs(row['volume_flow']/ref['flux']-1)
            row['relative_maximum_profile_error'] = float(max(abs(samples['q']-expected))/max(abs(expected)))
            published_path = Path('references/data/wilson-landis-published-curves')/('fig2-'+kind+'-flux.csv')
            published = np.genfromtxt(published_path,delimiter=',',names=True)
            prediction = coordinates.profile(row,published['x'])
            error = prediction-published['value']
            peak = max(abs(published['value']))
            row['published_peak_normalized_maximum_error'] = float(max(abs(error))/peak)
            row['published_RMS_peak_normalized_error'] = float(np.sqrt(np.mean(error**2))/peak)
            row['points_within_digitized_half_stroke'] = int(np.sum(abs(error)<=published['half_stroke_width']))
            row['published_points'] = len(published)
            row['independent_operator_passed'] = row['relative_integrated_flow_error'] < 1e-8 and row['relative_maximum_profile_error'] < 1e-8
            paths += [csvpath,samplepath,published_path]
        rows.append(row)
        result = dict(scope=__doc__,passed=len(rows)==2 and all(r.get('independent_operator_passed',False) for r in rows),
            records=rows,relative_operator_gate=1e-8,library_sha256=digest,
            closed_only_fitted_cutoff=cutoff,open_profile_is_holdout=True,
            source_inputs_uniquely_identified=False,exact_published_figure_recovery_verified=False,
            physical_or_KGD_inputs_changed=False,existing_figures_changed=False,
            bindings={str(p):sha(p) for p in paths})
        (runtime/'progress.json').write_text(json.dumps(result,indent=2)+'\n')
        assert child.returncode == 0 and verified
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(output,result['passed'],[(r['panel'],r['published_peak_normalized_maximum_error']) for r in rows],flush=True)
    assert result['passed']


if __name__ == '__main__':
    main()
