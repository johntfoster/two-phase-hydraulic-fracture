"""Self-similar plane-strain KGD solution for arbitrary dimensionless toughness.

Zero fluid lag, zero leak-off, Newtonian lubrication and LEFM propagation.
For constant total injection rate Q the crack half-length, opening and net
pressure are self-similar for every value of
    K_m = K' (E'^3 mu' Q)^(-1/4),  K' = 4 sqrt(2/pi) K_Ic,  mu' = 12 mu:
    l = c t^(2/3),  w = t^(1/3) W(xi),  p = t^(-1/3) P(xi),  xi = x/l.
The opening is expanded as W = sqrt(1-xi^2) sum_k a_k U_2k(xi); then the
elastic pressure is exactly P = E'/(4c) sum_k (2k+1) a_k U_2k(xi).
The LEFM tip, global volume and least-squares lubrication collocation
determine a_k and c. The limits K_m -> infinity (closed form) and
K_m -> 0 (gamma_m0 ~ 0.616) are checked in main().
"""
import argparse
import json
import numpy as np
from numpy.polynomial import chebyshev as C
from scipy.optimize import least_squares


def U(n, x):
    """Chebyshev polynomial of the second kind, U_n(x), n even."""
    th = np.arccos(np.clip(x, -1, 1))
    s = np.sin(th)
    out = np.where(s > 1e-14, np.sin((n + 1) * th) / np.where(s > 1e-14, s, 1), (n + 1.0))
    return out


from scipy.integrate import quad


def _phiA(s):
    return (1 - s * s) ** (2. / 3.)


def _phiB(s):
    r = np.sqrt(max(1 - s * s, 0.))
    if s == 0:
        return 4.
    return 4 * r + 4 * s * s * np.log(s / (1 + r))


def _dphiA_over(s):
    """phi_A'(s) = -(4/3) s (1-s^2)^(-1/3) = h(s) (1-s)^(-1/3)."""
    return -(4. / 3.) * s * (1 + s) ** (-1. / 3.)


def _dphiB(s):
    r = np.sqrt(max(1 - s * s, 0.))
    return 8 * s * np.log(s / (1 + r)) if 0 < s < 1 else 0.


def _hilbert(xi, j):
    """H(xi) = PV int_{-1}^{1} phi_j'(s)/(xi-s) ds for the odd derivatives."""
    # = PV int_0^1 -2 s g(s)/(s+xi) * 1/(s-xi) ds
    m = .5 * (1 + xi)
    if j == 0:
        f = lambda s: -2 * s * _dphiA_over(s) * (1 - s) ** (-1. / 3.) / (s + xi)
        a = quad(f, 0, m, weight='cauchy', wvar=xi, limit=400, epsabs=1e-13, epsrel=1e-12)[0]
        g = lambda s: -2 * s * _dphiA_over(s) / (s + xi) / (s - xi)
        b = quad(g, m, 1, weight='alg', wvar=(0., -1. / 3.), limit=400, epsabs=1e-13, epsrel=1e-12)[0]
        return a + b
    # Exact (Adachi and Detournay 2002): the phi_B pressure is linear in |xi|;
    # verified against Cauchy quadrature in main().
    return 4 * np.pi * (2 - np.pi * abs(xi))


class Basis:
    def __init__(self, M, xi, h=1e-6):
        self.M, self.xi = M, xi
        k = np.arange(M); self.k = k; self.n = 2 * k
        r = np.sqrt(1 - xi ** 2)
        self.W = np.column_stack([np.array([_phiA(x) for x in xi]), np.array([_phiB(x) for x in xi])]
                                 + [r * U(m, xi) for m in self.n])
        # Pressures times 4 pi c / E': singular extra functions by quadrature, polynomials exactly (pi (n+1) U_n).
        HA = lambda x: _hilbert(x, 0); HB = lambda x: _hilbert(x, 1)
        dH = []
        for H in (HA, HB):
            dH.append(np.array([(H(x + h) - H(x - h)) / (2 * h) for x in xi]))
        self.H0 = np.array([HA(0.0 + 1e-12), HB(1e-12)])
        poly_d = [np.pi * (m + 1) * (U(m, xi + h) - U(m, xi - h)) / (2 * h) for m in self.n]
        self.dP = np.column_stack(dH + poly_d)
        tails = [np.array([quad(_phiA, x, 1, epsabs=1e-14)[0] for x in xi]),
                 np.array([quad(_phiB, x, 1, epsabs=1e-14)[0] for x in xi])]
        T = np.arccos(xi)
        def tail(m):
            a = m + 1
            if a == 1:
                return .5 * (T - np.sin(2 * T) / 2)
            return .5 * (np.sin((a - 1) * T) / (a - 1) - np.sin((a + 1) * T) / (a + 1))
        self.I = np.column_stack(tails + [tail(m) for m in self.n])
        vol = np.zeros(M + 2)
        vol[0] = quad(_phiA, 0, 1, epsabs=1e-14)[0]; vol[1] = quad(_phiB, 0, 1, epsabs=1e-14)[0]; vol[2] = np.pi / 4
        self.vol = vol
        tipc = np.zeros(M + 2); tipc[2:] = np.sqrt(2) * (2 * k + 1)
        self.tip = tipc
        self.P0 = np.concatenate([self.H0, [np.pi * (m + 1) * U(m, np.array([0.]))[0] for m in self.n]])

    def evalW(self, a, x):
        x = np.atleast_1d(x); r = np.sqrt(1 - x ** 2)
        cols = [np.array([_phiA(v) for v in x]), np.array([_phiB(v) for v in x])] + [r * U(m, x) for m in self.n]
        return np.column_stack(cols) @ a

    def evalP(self, a, x, c, Eprime):
        x = np.atleast_1d(x)
        cols = [np.array([_hilbert(max(v, 1e-12), 0) for v in x]), np.array([_hilbert(max(v, 1e-12), 1) for v in x])] \
            + [np.pi * (m + 1) * U(m, x) for m in self.n]
        return Eprime / (4 * np.pi * c) * (np.column_stack(cols) @ a)


_cache = {}


def solve(Kprime, muprime, Q=1.0, Eprime=1.0, M=12, N=240):
    key = (M, N)
    if key not in _cache:
        s = (np.arange(N) + .5) / N
        _cache[key] = Basis(M, np.sin(.5 * np.pi * s))
    B = _cache[key]
    xi = B.xi
    nb = M + 2

    def residual(z):
        a, c = z[:nb], np.exp(z[nb])
        W = B.W @ a
        Pp = Eprime / (4 * np.pi * c) * (B.dP @ a)
        F = B.I @ a + 2. / 3. * xi * W
        scale = muprime * c ** 2 * abs(B.vol @ a) + 1e-300
        lub = (Pp * W ** 3 + muprime * c ** 2 * F) / scale
        tip = (B.tip @ a - Kprime * np.sqrt(c) / Eprime) / (abs(a[2]) + abs(a[0]) + 1e-300)
        mass = (c * (B.vol @ a) - Q / 2) / Q
        return np.concatenate([lub / np.sqrt(N), [1e3 * tip, 1e3 * mass]])

    KIc = Kprime / (4 * np.sqrt(2 / np.pi))
    best = None
    guesses = []
    if KIc > 0:
        lk = (Q * Eprime / (2 * np.sqrt(np.pi) * KIc)) ** (2. / 3.)
        z = np.zeros(nb + 1); z[2] = 2 * Q / (np.pi * lk); z[nb] = np.log(lk); guesses.append(z)
    if muprime > 0:
        lm = 0.616 * (Eprime * Q ** 3 / muprime) ** (1. / 6.)
        z = np.zeros(nb + 1); z[0] = Q / (2 * lm * B.vol[0]); z[nb] = np.log(lm); guesses.append(z)
    for z0 in guesses:
        sol = least_squares(residual, z0, xtol=1e-15, ftol=1e-15, gtol=1e-15, max_nfev=50000, method='lm')
        if best is None or sol.cost < best.cost:
            best = sol
    a, c = best.x[:nb], np.exp(best.x[nb])
    return dict(c=c, a=a, cost=best.cost, success=best.success,
                W=lambda x: B.evalW(a, x), P=lambda x: B.evalP(a, x, c, Eprime))


def kvertex(KIc, Q=1.0, Eprime=1.0):
    """Closed-form zero-viscosity KGD: uniform pressure, LEFM propagation."""
    c = (Q * Eprime / (2 * np.sqrt(np.pi) * KIc)) ** (2. / 3.)
    P = KIc / np.sqrt(np.pi * c)
    return dict(c=c, P0=P, W0=4 * P * c / Eprime)


def history(sol, V, Q=1.0):
    """Half-length, centre full opening and inlet net pressure versus injected volume V=Qt."""
    t = np.asarray(V) / Q
    return dict(V=np.asarray(V), length=sol['c'] * t ** (2. / 3.),
                opening=t ** (1. / 3.) * sol['W'](0.)[0], pressure=t ** (-1. / 3.) * sol['P'](0.)[0])


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--G', type=float, default=.375)
    p.add_argument('--K', type=float, default=.625)
    p.add_argument('--Gc', type=float, default=9.375e-7, help='Hat fracture energy per crack area, phi_s0*Gcs.')
    p.add_argument('--mu', type=float, nargs='+', default=[7.745966692414834e-19, 7.745966692414834e-12])
    p.add_argument('--M', type=int, default=12)
    p.add_argument('--Ms', type=int, nargs='+', default=[12, 24, 36])
    p.add_argument('--N', type=int, default=400)
    p.add_argument('--out')
    a = p.parse_args()
    E = 9 * a.K * a.G / (3 * a.K + a.G); nu = (3 * a.K - 2 * a.G) / (2 * (3 * a.K + a.G)); Ep = E / (1 - nu ** 2)
    KIc = np.sqrt(a.Gc * Ep); Kp = 4 * np.sqrt(2 / np.pi) * KIc
    record = dict(E=E, nu=nu, Eprime=Ep, KIc=KIc, Kprime=Kp, cases=[])
    qB = [quad(lambda s: -2 * s * _dphiB(s) / (s + x), 1e-9, 1, weight='cauchy', wvar=x, limit=600)[0] for x in (.1, .3, .6)]
    exB = [_hilbert(x, 1) for x in (.1, .3, .6)]
    print('phi_B pressure check, quadrature vs exact:', np.max(np.abs(np.array(qB) - exB)))
    record['phiB_pressure_check'] = float(np.max(np.abs(np.array(qB) - exB)))
    kv = kvertex(KIc, Eprime=Ep)
    print(f"E'={Ep:.6g} K_Ic={KIc:.6g}  K-vertex c={kv['c']:.6g} P0={kv['P0']:.6g} W0={kv['W0']:.6g}")
    # Limit checks: M-vertex gamma_m0 with K'=0.
    mv = solve(0.0, 1.0, M=a.M)
    record['k_vertex'] = kv
    print(f"M-vertex check: gamma_m0={mv['c']:.5f} Omega(0)={mv['W'](0.)[0]:.5f} Pi(0)={mv['P'](0.)[0]:.5f} cost={mv['cost']:.2e}")
    record['m_vertex'] = dict(gamma=mv['c'], W0=float(mv['W'](0.)[0]), P0=float(mv['P'](0.)[0]))
    for mu in a.mu:
        mup = 12 * mu
        Km = Kp / (Ep ** 3 * mup) ** .25
        rows = []
        for M in a.Ms:
            s = solve(Kp, mup, Eprime=Ep, M=M, N=a.N)
            rows.append((M, s['c'], s['W'](0.)[0], s['P'](0.)[0], s['cost']))
            print(f"mu={mu:.4g} K_m={Km:.5f} M={M}: c={s['c']:.6g} W0={s['W'](0.)[0]:.6g} P0={s['P'](0.)[0]:.6g} cost={s['cost']:.2e}")
        xs = np.linspace(0, .999, 400)
        record['cases'].append(dict(mu=mu, Km=Km, c=rows[-1][1], W0=float(rows[-1][2]), P0=float(rows[-1][3]),
                                    refinement=[list(map(float, r)) for r in rows],
                                    xi=xs.tolist(), W=s['W'](xs).tolist(), P=s['P'](xs).tolist()))
    if a.out:
        with open(a.out, 'w') as f:
            json.dump(record, f, indent=1)


if __name__ == '__main__':
    main()
