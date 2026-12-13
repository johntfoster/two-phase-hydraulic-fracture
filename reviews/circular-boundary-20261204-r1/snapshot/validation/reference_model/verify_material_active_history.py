"""Constant-state elastic energy history across the active-property change."""
from pathlib import Path
import csv
import hashlib
import json
import os
import subprocess
from generate_material_probe import generate
from input_file import block


def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    apps=[Path('.agent-runtime/entropy-restart-cohort/moose_app/four_phase_fracture-opt').resolve(),
          Path('.agent-runtime/active-property-prototype55-cohort/moose_app/four_phase_fracture-opt').resolve(),
          Path('moose_app/four_phase_fracture-opt').resolve()]
    results=[];bindings={}
    for tag,app in zip(['old','prototype','new'],apps):
        path=Path('.agent-runtime/reference-model')/('active-property-energy-history-r6-'+tag+'.i')
        base=Path('build/reference-model')/path.stem
        assert not path.exists();generate(path)
        text=path.read_text().replace('[AuxVariables]\n','[AuxVariables]\n'+block('energy_rate',dict(family='MONOMIAL',order='CONSTANT')),1)
        text=text.replace('[AuxKernels]\n','[AuxKernels]\n'+block('energy_rate',dict(type='ADMaterialRateRealAux',variable='energy_rate',property='fracture_reference_energy',execute_on='TIMESTEP_END')),1)
        text=text.replace('[Postprocessors]\n','[Postprocessors]\n'+block('energy_rate',dict(type='ElementAverageValue',variable='energy_rate',execute_on="'INITIAL TIMESTEP_END'")),1)
        text=text.replace('[Materials]\n','[Materials]\n'+block('regular_energy',dict(type='MaterialADConverter',ad_props_in='fracture_reference_energy',reg_props_out='energy_regular')),1)
        text=text.replace('[Materials]\n','[Materials]\n'+block('history_difference',dict(type='ParsedMaterial',enable_jit='false',property_name='stored_energy_change',material_property_names="'energy_regular e_old:=Old[fracture_reference_energy]'",expression="'energy_regular-e_old'")),1)
        text=text.replace('[Postprocessors]\n','[Postprocessors]\n'+block('stored_energy_change',dict(type='ElementAverageMaterialProperty',mat_prop='stored_energy_change',execute_on="'INITIAL TIMESTEP_END'")),1)
        assert '  type = Steady\n' in text
        text=text.replace('  type = Steady\n','  type = Transient\n  scheme = implicit-euler\n  dt = .1\n  end_time = .1\n',1)
        path.write_text(text);library=app.parent/'lib/libfour_phase_fracture-opt.so.0'
        env=dict(os.environ,LD_PRELOAD=str(library),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
        log=path.with_suffix('.log')
        with log.open('x') as out:code=subprocess.run([str(app),'--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)],env=env,stdout=out,stderr=subprocess.STDOUT).returncode
        assert code==0,str(log)
        rows=list(csv.DictReader(base.with_suffix('.csv').open()))
        values=[float(row['energy_rate']) for row in rows if float(row['time'])>0]
        changes=[float(row['stored_energy_change']) for row in rows]
        results.append(dict(case=tag,stored_energy_changes=changes,maximum_stored_energy_change=max(abs(v) for v in changes),energy_rates=values,library_sha256=digest(library),maximum_energy_rate= max(abs(v) for v in values)))
        for p in [path,log,base.with_suffix('.csv')]:bindings[str(p)]=digest(p)
    assert results[0]['maximum_energy_rate']<1e-12 and results[2]['maximum_energy_rate']<1e-12
    assert results[0]['maximum_stored_energy_change']<1e-12 and results[2]['maximum_stored_energy_change']<1e-12
    target=Path('validation/evidence/reference-model/active-property-stateful-energy-history-r6.json');assert not target.exists()
    bindings[str(Path(__file__))]=digest(__file__)
    target.write_text(json.dumps(dict(scope='Constant prescribed state has zero stored-energy rate including initial old/current material data; prototype retained as a separate initialization diagnostic, not active model.',results=results,prototype_nonzero_history_observed=results[1]['maximum_stored_energy_change']>1e-12,bindings=bindings),indent=2)+'\n')
    print(results)


if __name__=='__main__':main()
