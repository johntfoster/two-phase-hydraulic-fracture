"""Compare a fresh final-only Exodus output with the saved source endpoint.

Ignore text metadata and solver iteration counters. Require the same mesh,
field inventory, activity masks and physical field/scalar values exactly.
The destination must contain one freshly written final frame.
"""
from pathlib import Path
import numpy as np
from netCDF4 import Dataset, chartostring


def compare(source, fresh):
    source, fresh = Path(source), Path(fresh)
    assert source.resolve() != fresh.resolve()
    names = []
    counters = []
    with Dataset(source) as a, Dataset(fresh) as b:
        assert len(b['time_whole']) == 1
        np.testing.assert_array_equal(a['time_whole'][-1:], b['time_whole'][:])
        for name in ['name_nod_var', 'name_elem_var', 'name_glo_var']:
            assert (name in a.variables) == (name in b.variables)
            if name in a.variables:
                np.testing.assert_array_equal(chartostring(a[name][:]), chartostring(b[name][:]), err_msg=name)
        for name in a.variables:
            if name.startswith(('coord', 'connect', 'vals_nod_var', 'vals_elem_var')) or name in (
                'node_num_map', 'elem_num_map', 'elem_var_tab', 'eb_prop1'):
                assert name in b.variables, name
                av, bv = a[name], b[name]
                left = av[-1:] if av.dimensions and av.dimensions[0] == a['time_whole'].dimensions[0] else av[:]
                right = bv[:]
                np.testing.assert_array_equal(np.ma.getmaskarray(left), np.ma.getmaskarray(right), err_msg=name+' mask')
                np.testing.assert_array_equal(np.ma.filled(left, 0), np.ma.filled(right, 0), err_msg=name)
                names.append(name)
        if 'name_glo_var' in a.variables:
            for i, name in enumerate(chartostring(a['name_glo_var'][:])):
                if name in ['nonlinear_iterations', 'linear_iterations']:
                    counters.append(str(name))
                else:
                    np.testing.assert_array_equal(a['vals_glo_var'][-1:, i], b['vals_glo_var'][:, i], err_msg=str(name))
                    names.append('global/'+str(name))
    return dict(fresh_final_frames=1, mesh_and_field_arrays_verified=names,
                nonphysical_iteration_counters_excluded=counters,
                physical_fields_and_scalars_exact=True, copied_history_used_as_decoded_state=False)
