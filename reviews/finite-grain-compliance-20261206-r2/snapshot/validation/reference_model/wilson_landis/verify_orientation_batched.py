"""Batched independent reconstruction of orientation-strip mass and work.

The scalar auditor remains the independent regression reference. This driver
changes array evaluation only, retaining its quadrature, fluxes and tolerances.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from netCDF4 import Dataset, chartostring
from verify_orientation import boundary_tags, shapes


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def basis(x, y):
    x, y = np.broadcast_arrays(x, y)
    lx = np.stack([x*(x-1)/2, 1-x*x, x*(x+1)/2], axis=-1)
    ly = np.stack([y*(y-1)/2, 1-y*y, y*(y+1)/2], axis=-1)
    dx = np.stack([x-.5, -2*x, x+.5], axis=-1)
    dy = np.stack([y-.5, -2*y, y+.5], axis=-1)
    index = [(0,0), (2,0), (2,2), (0,2), (1,0), (2,1), (1,2), (0,1), (1,1)]
    N = np.stack([lx[...,i]*ly[...,j] for i,j in index], axis=-1)
    G = np.stack([np.stack([dx[...,i]*ly[...,j], lx[...,i]*dy[...,j]], axis=-1)
                  for i,j in index], axis=-2)
    L = np.stack([(1-x)*(1-y), (1+x)*(1-y), (1+x)*(1+y), (1-x)*(1+y)], axis=-1)/4
    return N, G, L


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
        ux = p.get('displacement_x_variable', 'zero')
        nod = {n:np.asarray(mesh[f'vals_nod_var{nn.index(n)+1}'][-1])[conn]
               for n in (ux, 'uy', 'd', 'pw', 'qx', 'qy')}
        pe = np.asarray(mesh[f'vals_elem_var{en.index("pressure_cell")+1}eb1'][-1])
        glob = dict(zip(chartostring(mesh['name_glo_var'][:]), np.asarray(mesh['vals_glo_var'][-1])))
    transfer = None
    if p.get('relaxed_geometry_case'):
        source_path = base.parent/(p['relaxed_geometry_case']+'.e')
        assert digest(source_path) == p['geometry_exodus_sha256']
        with Dataset(source_path) as source:
            names = list(chartostring(source['name_nod_var'][:]))
            assert np.array_equal(conn, np.asarray(source['connect1'][:])-1)
            assert np.array_equal(coords, np.array([source['coordx'][:],source['coordy'][:]]).T)
            transfer = max(float(np.max(abs(nod[k]-np.asarray(source[f'vals_nod_var{names.index(k)+1}'][-1])[conn])))
                           for k in ('ux','uy'))
        assert transfer < 1e-12
    msh = Path('.agent-runtime/reference-model/wilson-landis/orientation')/(name+'.msh')
    tags = boundary_tags(msh)
    displacement = np.stack([nod[ux], nod['uy']], axis=-1)
    velocity = np.stack([nod['qx'], nod['qy']], axis=-1)
    eye, projector = np.eye(3), np.diag([1.,1.,0.])
    count, h = len(conn), p['spacing']
    all_cells = np.arange(count)
    current = xy[:,:4]+displacement[:,:4]
    def vertex_J(x, y):
        B = shapes(x,y,2.)[3]
        return np.linalg.det(np.swapaxes(current,-1,-2)@B)/np.linalg.det(np.swapaxes(xy[:,:4],-1,-2)@B)
    aperture = .7*vertex_J(0.,0.)+.3*np.max([vertex_J(x,y) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]],axis=0)
    critical = p['critical_stretch']
    scale = np.maximum(aperture,critical)/(np.maximum(aperture,critical)-1)
    mask = (aperture>1)&(aperture<2*critical-1)
    opening = aperture[mask]-1
    scale[mask] = (opening**2+4*critical*(critical-1))/(opening**2+4*(critical-1)**2)
    viscosity = scale**3
    def state(e, x, y):
        N, G, L = basis(x,y)
        reference = np.swapaxes(xy[e],-1,-2)@G
        det = np.linalg.det(reference)
        assert np.all(det>0)
        G = G@np.linalg.inv(reference)
        F = np.broadcast_to(eye,(len(e),3,3)).copy()
        F[:,:2,:2] += np.swapaxes(displacement[e],-1,-2)@G
        J = np.linalg.det(F)
        assert np.all(J>0)
        inverse = np.linalg.inv(F)
        q = np.zeros((len(e),3)); q[:,:2] = np.einsum('...n,...ni->...i',N,velocity[e])
        grad = np.zeros_like(F); grad[:,:2,:2] = np.swapaxes(velocity[e],-1,-2)@G
        grad = grad@inverse
        trace = np.trace(grad,axis1=-2,axis2=-1)
        rate = .5*(grad+np.swapaxes(grad,-1,-2))-trace[:,None,None]*eye/3
        damage = np.einsum('...n,...n->...',L,nod['d'][e,:4])
        drag, shear = (1-damage)**4/1e-14, damage**2*viscosity[e]
        metric = np.swapaxes(inverse,-1,-2)@projector@inverse/h**2
        resistance = drag[:,None,None]*eye+shear[:,None,None]*(np.trace(metric,axis1=-2,axis2=-1)[:,None,None]*eye+metric/3)
        if p.get('printed_trace',False): resistance += shear[:,None,None]*metric/3
        mobility = J[:,None,None]*(inverse@np.linalg.solve(resistance,np.swapaxes(inverse,-1,-2)))
        pressure = np.einsum('...n,...n->...',L,nod['pw'][e,:4])+pe[e]
        viscous = J*2*shear*np.sum(rate*rate,axis=(-1,-2))
        if p.get('printed_trace',False): viscous += J*shear*trace**2/3
        return dict(W=J[:,None]*np.einsum('eij,ej->ei',inverse,q), M=mobility,
                    pressure=pressure, det=det, shear=viscous, heating=viscous/J,
                    drag=J*drag*np.sum(q*q,axis=-1))
    nodes, weights = np.polynomial.legendre.leggauss(3)
    flow = shear_work = drag_work = heating = 0.
    cell = np.zeros(count)
    for x,wx in zip(nodes,weights):
        for y,wy in zip(nodes,weights):
            s = state(all_cells,x,y); weight = wx*wy*s['det']
            flow += np.sum(weight*s['W'][:,0]); shear_work += np.sum(weight*s['shear'])
            drag_work += np.sum(weight*s['drag']); heating += np.sum(weight*s['heating'])
            cell += weight*glob['pressure_gauge']
    edges = {}
    for e,corners in enumerate(conn[:,:4]):
        for side in range(4):
            key = tuple(sorted((int(corners[side]),int(corners[(side+1)%4]))))
            edges.setdefault(key,[]).append((e,side))
    assert all(len(o) in (1,2) for o in edges.values())
    numerical_work = input_work = net_boundary = 0.
    N0,G0,_,_ = shapes(0.,0.,2.)
    center = np.einsum('n,eni->ei',N0,xy)
    mapping = np.swapaxes(xy,-1,-2)@G0
    for interior in [True,False]:
        selected = [(edge,o) for edge,o in edges.items() if (len(o)==2)==interior]
        left = np.array([o[0][0] for _,o in selected]); side = np.array([o[0][1] for _,o in selected])
        a,b = xy[left,side],xy[left,(side+1)%4]
        tangent = b-a; length = np.linalg.norm(tangent,axis=-1)
        normal = np.stack([tangent[:,1],-tangent[:,0],np.zeros(len(left))],axis=-1)/length[:,None]
        if interior: right = np.array([o[1][0] for _,o in selected])
        else:
            tag = np.array([tags[tuple(sorted(tuple(np.round(coords[n],10)) for n in edge))] for edge,_ in selected])
            assert np.all(np.isin(tag,[11,12,13]))
        for t,w in zip(nodes,weights):
            point = ((1-t)*a+(1+t)*b)/2
            xi = np.linalg.solve(mapping[left],(point-center[left])[...,None])[...,0]
            s = state(left,xi[:,0],xi[:,1])
            mobility = np.einsum('ei,eij,ej->e',normal,s['M'],normal)
            if interior:
                xi = np.linalg.solve(mapping[right],(point-center[right])[...,None])[...,0]
                r = state(right,xi[:,0],xi[:,1]); jump = s['pressure']-r['pressure']
                penalty = p.get('pressure_penalty',4.)/h*.5*(mobility+np.einsum('ei,eij,ej->e',normal,r['M'],normal))
                flux = np.sum(.5*(s['W']+r['W'])*normal,axis=-1)+penalty*jump
                np.add.at(cell,right,-w*length/2*flux)
            else:
                no_flow = tag==13
                assert np.all(abs(np.sum(s['W'][no_flow]*normal[no_flow],axis=-1))<1e-12)
                prescribed = p.get('nominal_pressure_gradient',-1.)*point[:,0]; jump = s['pressure']-prescribed
                penalty = p.get('pressure_penalty',4.)/h*mobility
                flux = np.sum(s['W']*normal,axis=-1)+penalty*jump
                flux[no_flow] = 0.; penalty[no_flow] = 0.
                input_work -= np.sum(w*length/2*prescribed*flux)
                net_boundary += np.sum(w*length/2*flux)
            np.add.at(cell,left,w*length/2*flux)
            numerical_work += np.sum(w*length/2*penalty*jump**2)
    Q = flow/p['length']
    assert abs(Q/receipt['mean_reference_flow']-1)<1e-9
    assert abs(heating/glob['dissipation']-1)<1e-8
    defect = input_work-shear_work-drag_work-numerical_work
    result = dict(case=name, scope='Independent batched physical/penalty fluxes on all cells and reservoirs, shear/drag heating and reservoir work; no source-figure agreement claim',
        displacement_transfer_defect=transfer, maximum_cell_mass_rate_defect=float(np.max(abs(cell))),
        net_boundary_mass_rate=float(net_boundary), mean_reference_flow=float(Q), shear_dissipation=float(shear_work),
        compiled_heating_integral_reference_measure=float(glob['dissipation']),
        independently_reconstructed_heating_integral_reference_measure=float(heating),
        heating_measure='Physical power integrates J times the current-volume heating density; the raw compiled postprocessor integrates the density over the reference mesh',
        drag_dissipation=float(drag_work), numerical_pressure_work=float(numerical_work),
        reservoir_input_work=float(input_work), energy_balance_defect=float(defect),
        relative_energy_balance_defect=float(abs(defect)/abs(input_work)),
        receipt_sha256=digest(receipt_path), exodus_sha256=digest(base.with_suffix('.e')),
        driver_sha256=digest(__file__), scalar_reference_sha256=digest(Path(__file__).with_name('verify_orientation.py')),
        mesh_sha256=digest(msh))
    assert np.max(abs(cell))<3e-11, result
    assert abs(defect/input_work)<1e-5, result
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('case'); parser.add_argument('--evidence-name')
    args = parser.parse_args(); result = audit(args.case)
    output = Path('validation/evidence/reference-model')/((args.evidence_name or args.case+'-batched-mass-work')+'.json')
    with output.open('x') as stream: stream.write(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
