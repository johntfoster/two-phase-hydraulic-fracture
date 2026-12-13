"""Audit weak normal-flux refinement and serial/MPI fields from saved flow states."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from netCDF4 import Dataset, chartostring
from circular_mesh import quarter_disk
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fields(path):
    with Dataset(str(path)+'.e') as e:
        xy = np.array([e['coordx'][:], e['coordy'][:]]).T
        coords = [tuple(np.round(p, 10)) for p in xy]
        names = list(chartostring(e['name_nod_var'][:]))
        def nodal(v):
            return np.asarray(e[f'vals_nod_var{names.index(v)+1}'][-1])
        velocity = np.array([nodal(v) for v in ['vx', 'vy']]).T
        values = {(v, coords[i]): float(a) for v in ['vx', 'vy'] for i, a in enumerate(nodal(v))}
        enames = list(chartostring(e['name_elem_var'][:]))
        for block, var in [(1, 'pressure_cell'), (10, 'reaction')]:
            ib = list(e['eb_prop1'][:]).index(block)+1
            conn = np.asarray(e[f'connect{ib}'][:])-1
            data = np.asarray(e[f'vals_elem_var{enames.index(var)+1}eb{ib}'][-1])
            for ids, a in zip(conn, data):
                values[(var, tuple(sorted(coords[i] for i in ids)))] = float(a)
            if block == 1:
                pressure = nodal('pw')
                for i in set(int(i) for ids in conn for i in ids[:4]):
                    values[('pw', coords[i])] = float(pressure[i])
    return dict(zip(coords, velocity)), values


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model'); evidence = E/(args.name+'.json')
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    artifact = Path('build/reference-model/wilson-landis')/(args.name+'.pdf')
    assert not evidence.exists() and not runtime.exists() and not artifact.exists()
    runtime.mkdir(parents=True)
    bindings = {}; historical = {}; records = []
    aliases = list(Path('.archive/20261203-previous-work/normal-flow-circular-water-first-auditor').glob('*.py'))
    alias_by_hash = {sha(p): p for p in aliases}
    cases = [(2, 'circular-water-flow-n2-r2'), (4, 'circular-water-flow-n4-r2'), (8, 'circular-water-flow-n8-r3')]
    for n, name in cases+[(4, 'circular-water-flow-n4-mpi2-r3')]:
        rp = E/(name+'.json'); receipt = json.loads(rp.read_text()); bindings[str(rp)] = sha(rp)
        for p, expected in receipt['bindings'].items():
            path = Path(p)
            if path.is_file() and sha(path) == expected:
                bindings[p] = expected
            else:
                archived = alias_by_hash[expected]
                historical[p+'@'+name] = str(archived); bindings[str(archived)] = expected
        base = Path('build/reference-model/wilson-landis')/name
        velocity, data = fields(base)
        if name.endswith('mpi2-r3'):
            _, serial = fields(base.with_name('circular-water-flow-n4-r2'))
            assert data.keys() == serial.keys()
            field_difference = max(abs(data[k]-serial[k]) for k in data)
            field_relative = field_difference/max(1., max(abs(v) for v in serial.values()))
            assert field_relative < 2e-10
            continue
        mesh = runtime/f'n{n}.msh'; points, cells, boundary = quarter_disk(mesh, cells=n, radial_cells=2*n)
        original_mesh = next(Path(p) for p in receipt['bindings'] if p.endswith('/disk.msh'))
        assert sha(mesh) == sha(original_mesh)
        nodes, weights = np.polynomial.legendre.leggauss(5)
        normal_squared = tangent_squared = 0.; moments = []
        for _, ids in boundary:
            xy = points[np.array(ids)-1]
            v = np.array([velocity[tuple(np.round(p, 10))] for p in xy]); moment = 0.
            for s, w in zip(nodes, weights):
                N = np.array([s*(s-1)/2, s*(s+1)/2, 1-s*s])
                tangent = np.array([s-.5, s+.5, -2*s])@xy
                length = np.linalg.norm(tangent); unit_t = tangent/length
                normal = np.array([unit_t[1], -unit_t[0]])
                vn = np.dot(N@v, normal); vt = np.dot(N@v, unit_t)
                normal_squared += w*length*vn*vn; tangent_squared += w*length*vt*vt
                moment += w*length*vn
            moments.append(moment)
        result = receipt['result']
        records.append(dict(core_subdivisions=n, cells=len(cells), case=name,
            normal_to_total_boundary_velocity_L2_ratio=float(np.sqrt(normal_squared/(normal_squared+tangent_squared))),
            normal_velocity_L2=float(np.sqrt(normal_squared)), maximum_mean_flux_moment=float(max(abs(np.array(moments)))),
            body_work=result['body_work'], viscous_heating=result['viscous_heating'],
            numerical_pressure_work=result['numerical_pressure_work'], maximum_cell_mass_residual=result['maximum_cell_mass_residual'],
            relative_power_defect=result['relative_power_defect']))
    assert records[-1]['normal_velocity_L2'] < records[1]['normal_velocity_L2'] < records[0]['normal_velocity_L2']
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6), layout='constrained')
    axes[0].loglog([r['cells'] for r in records], [r['normal_to_total_boundary_velocity_L2_ratio'] for r in records], 'o-')
    axes[0].set(xlabel='Bulk cells', ylabel='Normal / total boundary velocity L2 norm', title='(a) Weak normal constraint under refinement')
    axes[1].plot([r['cells'] for r in records], [r['body_work'] for r in records], 'o-', label='Body-force power')
    axes[1].plot([r['cells'] for r in records], [r['viscous_heating'] for r in records], 'x--', label='Viscous heating')
    axes[1].set(xlabel='Bulk cells', ylabel='Power', title='(b) Stationary flow observables'); axes[1].legend()
    for ax in axes: ax.grid(alpha=.25)
    fig.suptitle('Closed curved-boundary pure-water verification')
    fig.supxlabel('Face means are constrained; pointwise normal velocity is measured, not assumed zero.\n'
                  'Intrinsic shear and centered EG pressure. No fracture propagation or Wilson–Landis comparison.', fontsize=9)
    fig.savefig(artifact); plt.close(fig)
    bindings.update({str(Path(__file__)): sha(__file__), str(Path(__file__).with_name('circular_mesh.py')): sha(Path(__file__).with_name('circular_mesh.py'))})
    evidence.write_text(json.dumps(dict(scope=__doc__, records=records, MPI_field_maximum_difference=field_difference,
        MPI_field_relative_difference=field_relative, historical_source_resolution=historical, bindings=bindings,
        artifact=str(artifact), artifact_sha256=sha(artifact)), indent=2)+'\n')
    print(records, field_difference, flush=True)


if __name__ == '__main__':
    main()
