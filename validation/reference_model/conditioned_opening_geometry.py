"""Evaluate current-cell inverses in a centered local affine frame.

The original section/intersection algorithms and their tolerances are retained.
The inverse map uses the center Jacobian to scale both physical directions
before Newton iteration. This prevents the long direction of a thin cell from
defining a premature convergence tolerance for its short direction. Historical
geometry readers and their source files remain unchanged.
"""
import types
import numpy as np
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'wilson_landis'))
import opening_geometry as original
from circular_mesh import shape


def inverse_map(nodes,point,tolerance=1e-11):
    nodes=np.asarray(nodes,float);point=np.asarray(point,float)
    center=nodes[8];shifted=nodes-center
    jacobian=shifted.T@shape(0.,0.)[1]
    if not np.all(np.isfinite(jacobian)) or np.linalg.det(jacobian)<=0:
        raise original.MeasurementError('Nonpositive or invalid center Jacobian.')
    try:
        normalized=np.linalg.solve(jacobian,shifted.T).T
        target=np.linalg.solve(jacobian,point-center)
    except np.linalg.LinAlgError as error:
        raise original.MeasurementError('Singular center Jacobian.') from error
    return original.inverse_map(normalized,target,tolerance)


# Reuse the unchanged edge intersections, sampled Jacobian and chord ledger.
# The private function contexts avoid modifying the historical module globals.
context=dict(original.cell_chords.__globals__,inverse_map=inverse_map)
cell_chords=types.FunctionType(original.cell_chords.__code__,context,
                              argdefs=original.cell_chords.__defaults__)
context=dict(original.mesh_section.__globals__,cell_chords=cell_chords)
mesh_section=types.FunctionType(original.mesh_section.__code__,context,
                               argdefs=original.mesh_section.__defaults__)
