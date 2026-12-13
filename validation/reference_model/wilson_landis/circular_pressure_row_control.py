"""Apply a qualified positive pressure-row scale to the finite-material recipe.

Independent preparation checks remain mandatory. Qualifying a row weight on a
short control does not qualify a new material or its propagation history;
each calculation still needs its own original damage, phase and work audits.
"""
from pathlib import Path
import argparse
import copy
import json
import sys
import circular_low_storage_control as entry
import circular_kgd as workflow
import mpi_case_runner
from capture_wl_diagnostic_states import sha


def main():
    parser=argparse.ArgumentParser(description=__doc__,add_help=False)
    parser.add_argument('--pressure-row-factor',type=float,required=True)
    parser.add_argument('--pressure-row-qualification')
    parser.add_argument('--qualification-run',action='store_true',
        help='Run at most two startup advances to qualify this material and row weighting together.')
    a,remaining=parser.parse_known_args()
    assert 0<a.pressure_row_factor<1 and '--prepared-from' in remaining
    assert '--prepare-only' not in remaining and '--restart-from' not in remaining
    qualification=None;gates=[]
    if a.pressure_row_qualification:
        qualification=Path('validation/evidence/reference-model')/(a.pressure_row_qualification+'.json')
        q=json.loads(qualification.read_text());assert q['passed'] and q['original_physical_gates_unchanged']
        assert {r['label'] for r in q['stages']}=={'common-damage','damage-history','mass','admissibility','work','matrix-storage'}
        for row in q['stages']:
            path=Path(row['receipt']);record=json.loads(path.read_text())
            assert row['exit_code']==0 and record['passed']
            for item,digest in record['bindings'].items():assert sha(item)==digest,item
            gates.append(path)
        case=Path('validation/evidence/reference-model')/(q['case']+'.json')
        execution=json.loads(case.read_text());assert execution['exit_code']==0 and execution['all_ranks_library_verified']
        assert execution['parameters']['pressure_row_scaling_factor']==a.pressure_row_factor
        assert execution['parameters']['nl_abs_tol']==1e-12
        gates += [qualification,case]
    else:
        assert '--input-only' in remaining or a.qualification_run, \
            'Long execution requires completed original-gate qualification; a short qualification run is separate.'
    original_decks,original_run=workflow.decks,mpi_case_runner.run

    def decks(runtime,args):
        parts,tail,p=original_decks(runtime,args)
        assert p['nl_abs_tol']==1e-12
        if a.qualification_run:
            assert args.end<=2*args.dt and '--input-only' not in remaining
        before=copy.deepcopy(parts)
        rows={}
        for name in ['pw','pressure_cell']:
            old=parts['Variables'][name]['scaling'];new=old*a.pressure_row_factor
            assert old>new>0
            parts['Variables'][name]['scaling']=new
            p['residual_row_scaling'][name]=new
            rows[name]=dict(original=old,revised=new)
        restored=copy.deepcopy(parts)
        for name,row in rows.items():restored['Variables'][name]['scaling']=row['original']
        assert restored==before
        p.update(pressure_row_scaling_factor=a.pressure_row_factor,pressure_row_control_rows=rows,
                 damage_row_scaling_changed_by_pressure_control=False,physics_changed_by_pressure_control=False,
                 pressure_row_qualification_run_only=a.qualification_run)
        return parts,tail,p

    def run(app,deck,base,runtime,name,p):
        assert p['stage']=='coupled_loading' and (qualification is not None or a.qualification_run)
        if qualification is not None:
            assert execution['library_sha256']==sha(Path(app).parent/'lib/libfour_phase_fracture-opt.so.0')
        material_manifest=Path(p['physical_case_manifest'])
        manifest=runtime/'input-control.json';assert not manifest.exists()
        source=Path(__file__).resolve()
        p=dict(p,name=name,app=str(Path(app).resolve()),mpi_ranks=mpi_case_runner.RANKS,
               material_control_manifest=str(material_manifest),material_control_manifest_sha256=sha(material_manifest),
               physical_case_manifest=str(manifest),preceding_pressure_row_entrypoint_source=p['mpi_entrypoint_source'],
               mpi_entrypoint_source=str(source),mpi_entrypoint_sha256=sha(source),
               pressure_row_qualification=None if qualification is None else str(qualification),
               pressure_row_qualification_sha256=None if qualification is None else sha(qualification))
        manifest.write_text(json.dumps(dict(scope=__doc__,parameters=p,input_sha256=sha(deck),
            physical_gates_weakened=False,propagation_qualified=False,
            bindings={str(path):sha(path) for path in [source,deck,material_manifest,*gates]}),indent=2)+'\n')
        return original_run(app,deck,base,runtime,name,p)

    workflow.decks,mpi_case_runner.run=decks,run
    sys.argv=[sys.argv[0],*remaining]
    entry.main()


if __name__=='__main__':main()
