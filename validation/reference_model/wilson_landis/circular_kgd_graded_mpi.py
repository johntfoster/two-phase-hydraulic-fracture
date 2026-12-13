"""Circular finite-material KGD recipe with a qualified graded transverse core.

The original constitutive/flow recipe stays unchanged. This adapter supplies
explicit mesh axes, their metadata and MUMPS workspace allowance. Preparation
can be completed and independently audited before coupled loading is launched.
"""
from pathlib import Path
import argparse
import hashlib
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import mpi_case_runner
import circular_kgd as workflow
from graded_circular_core import quarter_disk_axes


def main():
    p=argparse.ArgumentParser(description=__doc__,add_help=False)
    p.add_argument('--mpi-ranks',type=int,default=4)
    p.add_argument('--core-height',type=float,default=12.)
    p.add_argument('--normal-growth',type=float,default=1.15)
    p.add_argument('--workspace-percent',type=int,default=400)
    p.add_argument('--prepare-only',action='store_true')
    a,remaining=p.parse_known_args()
    assert a.mpi_ranks>0 and a.core_height>=4 and a.normal_growth>1 and a.workspace_percent>0
    assert not (a.prepare_only and '--prepared-from' in remaining)
    mpi_case_runner.RANKS=a.mpi_ranks; captured={}
    def mesh(path,width,height,radius,nx,ny,radial_cells):
        assert height==4. and not captured
        h=height/ny; x=np.linspace(0,width,nx+1); y=list(np.arange(ny+1)*h);step=h
        while y[-1]<a.core_height-1e-12:
            step*=a.normal_growth;y.append(min(a.core_height,y[-1]+step))
        captured.update(x=x.tolist(),y=y)
        return quarter_disk_axes(path,x,y,radius,radial_cells)
    original_decks=workflow.decks
    def decks(runtime,args):
        parts,tail,parameters=original_decks(runtime,args)
        assert '-mat_mumps_icntl_14' not in tail and tail.count("1e-14 bt'")==1
        tail=tail.replace("-snes_linesearch_type'","-mat_mumps_icntl_14 -snes_linesearch_type'")
        tail=tail.replace("1e-14 bt'",f"1e-14 {a.workspace_percent} bt'")
        prep=runtime/'prepare.i';text=prep.read_text()
        assert '-mat_mumps_icntl_14' not in text and text.count("lu mumps bt'")==1
        text=text.replace("-snes_linesearch_type'","-mat_mumps_icntl_14 -snes_linesearch_type'")
        text=text.replace("lu mumps bt'",f"lu mumps {a.workspace_percent} bt'")
        prep.write_text(text)
        parameters.update(core_height=a.core_height,core_x_edges=captured['x'],core_y_edges=captured['y'],
            near_crack_uniform_core_height=4.,normal_core_growth=a.normal_growth,
            mumps_workspace_percent=a.workspace_percent,numerical_geometry='graded_cartesian_core_polar_ring')
        return parts,tail,parameters
    def run(app,deck,base,runtime,name,parameters):
        if a.prepare_only: assert parameters['stage']=='mechanical_preparation'
        entry=Path(__file__).resolve();geometry=entry.with_name('graded_circular_core.py')
        params=dict(parameters,reference_mesh_runtime_path=str(runtime/'disk.msh'),
            mpi_entrypoint_source=str(entry),mpi_entrypoint_sha256=hashlib.sha256(entry.read_bytes()).hexdigest(),
            geometry_source=str(geometry),geometry_sha256=hashlib.sha256(geometry.read_bytes()).hexdigest(),
            prepare_only=a.prepare_only)
        result=mpi_case_runner.run(app,deck,base,runtime,name,params)
        if a.prepare_only: raise SystemExit(0)
        return result
    workflow.quarter_disk=mesh;workflow.decks=decks;workflow.run_stage=run
    sys.argv=[sys.argv[0],*remaining];workflow.main()


if __name__=='__main__':
    main()
