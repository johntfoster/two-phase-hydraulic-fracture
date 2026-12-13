"""Independent last-step localization of legacy KGD drag and shear heating."""
from pathlib import Path
import argparse, hashlib, json, sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import Data, evaluate
from verify_fracture_transport import shapes
from analyze_kgd import fields, EVIDENCE


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('case')
    args = parser.parse_args()
    receipt = EVIDENCE/(args.case+'.json')
    run = json.loads(receipt.read_text())
    assert run['exit_code'] == 0
    p, state = run['parameters'], fields(args.case)
    xy, conn, nod, elem = (state[k] for k in ('xy', 'conn', 'nodal', 'elemental'))
    coordinates = xy[conn]
    widths = coordinates[:, :4].max(axis=1)-coordinates[:, :4].min(axis=1)
    areas = widths.prod(axis=1)
    t = state['times']
    dt = t[-1]-t[-2]
    assert dt > 0
    displacement = np.stack([nod['ux'][-1, conn], nod['uy'][-1, conn]], axis=-1)
    previous = np.stack([nod['ux'][-2, conn], nod['uy'][-2, conn]], axis=-1)
    q = np.stack([nod['qx'][-1, conn], nod['qy'][-1, conn]], axis=-1)
    d = nod['d'][-1, conn]
    pressure = nod['pw'][-1, conn]
    data = Data(G=np.array([p['G'], 0]), K=np.array([p['K'], 0]),
                Ks=np.array([p['K_s'], 1]), phi0=np.array([p['reference_solid_fraction'], 0]),
                rho0=np.ones(4), fluid_bulk=np.zeros(2),
                Gc=np.array([p['Gc']/p['reference_solid_fraction'], 0]),
                ell=np.full(2, p['ell_s']), shape=np.full(2, 1.01),
                capillary_offset=0, capillary_curvature=0)
    corner = p.get('apparent_viscosity_geometry') == 'source_Q1_vertex_reconstruction'
    nodes, weights = np.polynomial.legendre.leggauss(3)
    records, totals = [], np.zeros(4)
    for e, x in enumerate(coordinates):
        estimated = None
        if corner:
            # Independent bilinear interpolation at center and four corners.
            current = x[:4]+displacement[e, :4]
            determinants = []
            for xi, eta in ((0, 0), (-1, -1), (1, -1), (1, 1), (-1, 1)):
                g = np.array([[eta-1, xi-1], [1-eta, -xi-1],
                              [eta+1, xi+1], [-eta-1, 1-xi]])/4
                determinants.append(np.linalg.det(current.T@g)/np.linalg.det(x[:4].T@g))
            estimated = .7*determinants[0]+.3*max(determinants[1:])
        power = np.zeros(4)
        stretches, jacobians, viscosities = [], [], []
        for xi, wx in zip(nodes, weights):
            for eta, wy in zip(nodes, weights):
                q2, g2, q1, g1 = shapes(xi, eta, 2.)
                g2, g1 = g2*2/widths[e], g1*2/widths[e]
                F = np.eye(3)
                F[:2, :2] += displacement[e].T@g2
                inverse, J = np.linalg.inv(F), np.linalg.det(F)
                damage = q1@d[e, :4]
                pw = q1@pressure[e, :4]+elem['pressure_cell'][-1, e]
                physical = evaluate(F, damage, np.r_[g1.T@d[e, :4], 0.], pw, 0., data)
                stretch = float(estimated) if corner else 1/np.linalg.norm(inverse.T@np.array([0., 1., 0.]))
                opening, cutoff = stretch-1, p['cutoff_stretch']-1
                if opening <= 0:
                    ratio = p['cutoff_stretch']/cutoff
                elif opening < 2*cutoff:
                    ratio = (opening**2+4*p['cutoff_stretch']*cutoff)/(opening**2+4*cutoff**2)
                else:
                    ratio = stretch/opening
                mu = p['viscosity']*ratio**3
                gradq, gradvs = np.zeros((3, 3)), np.zeros((3, 3))
                gradq[:2, :2] = q[e].T@g2
                gradvs[:2, :2] = ((displacement[e]-previous[e])/dt).T@g2
                rate = (gradq+physical['fractions'][1]*gradvs)@inverse
                rate = (rate+rate.T)/2
                rate -= np.eye(3)*np.trace(rate)/3
                drag = (1-damage)**p['darcy_exponent']*p['viscosity']/p['permeability']*np.sum((q2@q[e])**2)
                shear = 2*damage**2*mu*np.sum(rate**2)
                measure = J*areas[e]*wx*wy/4
                power += measure*np.array([drag, shear, shear*(stretch <= 1), shear*(stretch < p['cutoff_stretch'])])
                stretches.append(stretch)
                jacobians.append(J)
                viscosities.append(mu)
        totals += power
        records.append(dict(element_index=e, reference_center=x[:4].mean(axis=0).tolist(),
                            minimum_aperture_stretch=min(stretches), maximum_aperture_stretch=max(stretches),
                            minimum_physical_J=min(jacobians), maximum_physical_J=max(jacobians),
                            maximum_apparent_viscosity=max(viscosities), drag_power=float(power[0]),
                            shear_power=float(power[1]), shear_power_at_compressed_estimate=float(power[2]),
                            shear_power_below_cutoff_estimate=float(power[3])))
    assert totals[0] >= 0 and totals[1] > 0
    ordered = sorted(records, key=lambda r:r['shear_power'], reverse=True)
    result = dict(scope='Last accepted step: independent positive legacy shear/drag heating localization; diagnostic of the numerical aperture estimate, not a constitutive replacement',
        case=args.case, final_time=float(t[-1]), dt=float(dt), parameters=p,
        drag_power=float(totals[0]), shear_power=float(totals[1]), total_physical_power=float(totals[0]+totals[1]),
        shear_fraction_at_compressed_aperture_estimate=float(totals[2]/totals[1]),
        shear_fraction_below_cutoff_aperture_estimate=float(totals[3]/totals[1]),
        highest_shear_power_elements=ordered[:20],
        execution_receipt_sha256=hashlib.sha256(receipt.read_bytes()).hexdigest(),
        exodus_sha256=state['exodus_sha256'], driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (EVIDENCE/(args.case+'-heating-localization.json')).write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('parameters', 'highest_shear_power_elements')}, indent=2))


if __name__ == '__main__':
    main()
