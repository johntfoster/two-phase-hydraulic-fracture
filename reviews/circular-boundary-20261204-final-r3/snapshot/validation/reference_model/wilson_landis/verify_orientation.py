"""Independent cell flux and work reconstruction for finite orientation strips."""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import numpy as np
from netCDF4 import Dataset, chartostring

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from verify_fracture_transport import shapes


def boundary_tags(path):
    lines = path.read_text().splitlines()
    start = lines.index('$Nodes')
    count = int(lines[start+1])
    nodes = {int(v[0]): tuple(round(float(c), 10) for c in v[1:3])
             for v in (row.split() for row in lines[start+2:start+2+count])}
    start = lines.index('$Elements')
    count = int(lines[start+1])
    result = {}
    for row in lines[start+2:start+2+count]:
        v = list(map(int, row.split()))
        if v[1] == 1:
            result[tuple(sorted(nodes[n] for n in v[3+v[2]:]))] = v[3]
    return result


def audit(name):
    receipt_path = Path('validation/evidence/reference-model')/(name+'.json')
    receipt = json.loads(receipt_path.read_text())
    assert receipt['exit_code'] == 0
    p = receipt['parameters']
    base = Path('build/reference-model/wilson-landis/orientation')/name
    with Dataset(base.with_suffix('.e')) as mesh:
        conn = np.asarray(mesh['connect1'][:])-1
        coords = np.array([mesh['coordx'][:], mesh['coordy'][:]]).T
        xy = coords[conn]
        nn = list(chartostring(mesh['name_nod_var'][:]))
        en = list(chartostring(mesh['name_elem_var'][:]))
        displacement_x = p.get('displacement_x_variable','zero')
        nod = {n: np.asarray(mesh[f'vals_nod_var{nn.index(n)+1}'][-1])[conn]
               for n in (displacement_x, 'uy', 'd', 'pw', 'qx', 'qy')}
        pe = np.asarray(mesh[f'vals_elem_var{en.index("pressure_cell")+1}eb1'][-1])
        gn = list(chartostring(mesh['name_glo_var'][:]))
        glob = dict(zip(gn, np.asarray(mesh['vals_glo_var'][-1])))
    displacement_transfer_defect = None
    if p.get('relaxed_geometry_case'):
        source_path = Path('build/reference-model/wilson-landis/orientation')/(p['relaxed_geometry_case']+'.e')
        assert hashlib.sha256(source_path.read_bytes()).hexdigest() == p['geometry_exodus_sha256']
        with Dataset(source_path) as source:
            names = list(chartostring(source['name_nod_var'][:]))
            assert np.array_equal(conn,np.asarray(source['connect1'][:])-1)
            assert np.array_equal(coords,np.array([source['coordx'][:],source['coordy'][:]]).T)
            displacement_transfer_defect = max(float(np.max(abs(nod[key]-np.asarray(source[f'vals_nod_var{names.index(key)+1}'][-1])[conn]))) for key in ('ux','uy'))
        assert displacement_transfer_defect < 1e-12
    side_tags = boundary_tags(Path('.agent-runtime/reference-model/wilson-landis/orientation')/(name+'.msh'))
    h = p['spacing']
    pressure_penalty = p.get('pressure_penalty',4.)
    projector = np.diag([1., 1., 0.])
    identity = np.eye(3)
    displacement = np.stack([nod[displacement_x], nod['uy']], axis=-1)
    velocity = np.stack([nod['qx'], nod['qy']], axis=-1)

    def mapping(e, x, y):
        N, G, L, B = shapes(x, y, 2.)
        reference = xy[e].T@G
        det = np.linalg.det(reference)
        assert det > 0
        inverse_reference = np.linalg.inv(reference)
        return N, G@inverse_reference, L, B@inverse_reference, det

    def F_at(e, x, y):
        N, G, L, B, det = mapping(e, x, y)
        F = identity.copy()
        F[:2, :2] += displacement[e].T@G
        return F

    aperture = np.empty(len(conn))
    for e in range(len(conn)):
        reference = xy[e,:4];current = reference+displacement[e,:4]
        def vertex_jacobian(x,y):
            _,_,_,G = shapes(x,y,2.)
            return np.linalg.det(current.T@G)/np.linalg.det(reference.T@G)
        corner = [vertex_jacobian(x,y) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
        aperture[e] = .7*vertex_jacobian(0.,0.)+.3*max(corner)
    critical = p['critical_stretch']
    scale = np.maximum(aperture, critical)/(np.maximum(aperture, critical)-1)
    transition = (aperture > 1) & (aperture < 2*critical-1)
    opening = aperture[transition]-1
    scale[transition] = (opening**2+4*critical*(critical-1))/(opening**2+4*(critical-1)**2)
    viscosity = scale**3

    def state(e, x, y):
        N, G, L, B, det = mapping(e, x, y)
        F = F_at(e, x, y)
        J = np.linalg.det(F)
        inverse = np.linalg.inv(F)
        q = np.r_[N@velocity[e], 0.]
        grad = np.zeros((3,3));grad[:2,:2] = velocity[e].T@G
        grad = grad@inverse
        rate = .5*(grad+grad.T)
        rate -= np.trace(rate)*identity/3
        damage = L@nod['d'][e,:4]
        drag = (1-damage)**4/1e-14
        shear = damage**2*viscosity[e]
        metric = inverse.T@projector@inverse/h**2
        resistance = drag*identity+shear*(np.trace(metric)*identity+metric/3)
        if p.get('printed_trace',False):
            resistance += shear*metric/3
        mobility = J*inverse@np.linalg.solve(resistance, inverse.T)
        pressure = L@nod['pw'][e,:4]+pe[e]
        viscous = J*2*shear*np.sum(rate*rate)
        if p.get('printed_trace',False):
            viscous += J*shear*np.trace(grad)**2/3
        return dict(W=J*inverse@q, M=mobility, pressure=pressure, det=det,
                    shear=viscous, current_shear_density=viscous/J, drag=J*drag*(q@q))

    nodes, weights = np.polynomial.legendre.leggauss(3)
    flow = shear_work = drag_work = reported_shear = 0.
    cell = np.zeros(len(conn))
    for e in range(len(conn)):
        area = 0.
        for x, wx in zip(nodes, weights):
            for y, wy in zip(nodes, weights):
                s = state(e, x, y);weight = wx*wy*s['det']
                flow += weight*s['W'][0]
                shear_work += weight*s['shear'];drag_work += weight*s['drag']
                reported_shear += weight*s['current_shear_density']
                area += weight
        cell[e] += area*glob['pressure_gauge']
    edges = {}
    for e, corners in enumerate(conn[:,:4]):
        for side in range(4):
            key = tuple(sorted((int(corners[side]), int(corners[(side+1)%4]))))
            edges.setdefault(key, []).append((e, side))
    numerical_work = input_work = net_boundary = 0.
    for edge, owners in edges.items():
        assert len(owners) in (1,2)
        left, side = owners[0]
        a, b = xy[left,side], xy[left,(side+1)%4]
        tangent = b-a;length = np.linalg.norm(tangent)
        normal = np.r_[tangent[1],-tangent[0],0.]/length
        for t, weight in zip(nodes, weights):
            point = ((1-t)*a+(1+t)*b)/2
            N0,G0,L0,B0,det0 = mapping(left,0.,0.)
            xi = np.linalg.solve(xy[left].T@shapes(0.,0.,2.)[1], point-N0@xy[left])
            s = state(left,*xi)
            if len(owners)==2:
                right,_ = owners[1]
                N0 = shapes(0.,0.,2.)[0]
                xi = np.linalg.solve(xy[right].T@shapes(0.,0.,2.)[1],point-N0@xy[right])
                r = state(right,*xi)
                jump = s['pressure']-r['pressure']
                penalty = pressure_penalty/h*.5*(normal@s['M']@normal+normal@r['M']@normal)
                flux = .5*(s['W']+r['W'])@normal+penalty*jump
                cell[right] -= weight*length/2*flux
            else:
                key = tuple(sorted(tuple(np.round(coords[n],10)) for n in edge))
                tag = side_tags[key]
                if tag == 13:
                    assert abs(s['W']@normal)<1e-12
                    continue
                assert tag in (11,12)
                prescribed = p.get('nominal_pressure_gradient',-1.)*point[0]
                jump = s['pressure']-prescribed
                penalty = pressure_penalty/h*(normal@s['M']@normal)
                flux = s['W']@normal+penalty*jump
                input_work -= weight*length/2*prescribed*flux
                net_boundary += weight*length/2*flux
            cell[left] += weight*length/2*flux
            numerical_work += weight*length/2*penalty*jump**2
    Q = flow/p['length']
    assert abs(Q/receipt['mean_reference_flow']-1)<1e-9
    assert abs(reported_shear/glob['dissipation']-1)<1e-8, (reported_shear, glob['dissipation'])
    defect = input_work-shear_work-drag_work-numerical_work
    result = dict(case=name, scope='Independent physical/penalty fluxes on all cells and reservoirs, shear/drag heating and reservoir work; no source-figure agreement claim',
                  displacement_transfer_defect=displacement_transfer_defect,
                  maximum_cell_mass_rate_defect=float(np.max(abs(cell))), net_boundary_mass_rate=float(net_boundary),
                  mean_reference_flow=float(Q), shear_dissipation=float(shear_work),
                  compiled_heating_integral_reference_measure=float(glob['dissipation']),
                  independently_reconstructed_heating_integral_reference_measure=float(reported_shear),
                  heating_measure='Physical power integrates J times the current-volume heating density; the raw compiled postprocessor integrates the density over the reference mesh', drag_dissipation=float(drag_work),
                  numerical_pressure_work=float(numerical_work), reservoir_input_work=float(input_work),
                  energy_balance_defect=float(defect), relative_energy_balance_defect=float(abs(defect)/abs(input_work)),
                  receipt_sha256=hashlib.sha256(receipt_path.read_bytes()).hexdigest(),
                  exodus_sha256=hashlib.sha256(base.with_suffix('.e').read_bytes()).hexdigest())
    assert np.max(abs(cell))<3e-11, result
    assert abs(defect/input_work)<1e-5, result
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser();parser.add_argument('case');args = parser.parse_args()
    result = audit(args.case)
    result['driver_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    Path('validation/evidence/reference-model',args.case+'-mass-work.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
