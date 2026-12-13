# Mass and work checks on new KGD intervals

The full KGD audit repeatedly evaluates every interval of an unchanged native
restart prefix. The new read-only view in `run_kgd_tail_mass_work_r1.py` begins
at the qualified source's final state and retains every new interval. Before
constructing that view, it compares every prefix field, mask, mesh variable and
saved time exactly and requires the source's complete physical suite.

The view uses the original precise mass/work audit bodies. It checks the
initial fields against the actual final fields of the source, then uses the
saved old and new times in backward Euler. Fields and times are neither
interpolated nor clipped. Source physical parameters and the application
library must match. This helper concerns the single-water, zero damaged-grain
compliance Wilson–Landis benchmark, not two-phase fracture or physical-viscosity
opening verification.

The control `KGD-tail-mass-work-control-r2.json` checks the last interval of
`KGD-main-iteration80-accepted-step-r1` against the existing complete independent
reassembly. All defined power components and every numerical value in the raw
weak-work record match exactly. The new-interval cell and continuous mass
checks pass their original thresholds. The first comparison attempt and its
scope error are preserved: rate quantities at the start of the view are zero
because that incoming interval belongs to the inherited prefix. State energy
and pressure-work source values at the anchor remain compared.

This result qualifies a data window. It does not qualify the entire target
history by itself, and its receipts must not replace full-history receipts in
figure extraction or continuation admission. Complete inherited coverage would
also require the source's mass, work and domain evidence; exact interval
coverage; the new signed damage-constraint work; and a cumulative global-mass
bound or direct endpoint check. No such complete replacement is claimed here.
The active predictor's full suite continues independently.
