"""Audit Figure 4's listed Biot parameters against the source's own Eq. (4.7)."""
from pathlib import Path
import hashlib,json
import sympy as s
from consolidation import parameters

nu=s.Rational(22,100);nuu=s.Rational(26,100);B=s.Rational(45,100);phi=s.symbols('phi')
# Wilson–Landis, journal p.280, Eq.(4.7), incompressible cf=0.
source=(3*nu*phi*(-1)+B**2*(1-2*nu)+3*B*nu*(1+phi))/(3*phi*(-1)-B**2*(1-2*nu)+3*B*(1+phi))
required=s.solve(s.Eq(source,nuu),phi)[0]
assert required==-s.Rational(7407,5500)
assert s.diff(source,phi).subs(phi,0)>0
par=parameters();ph=s.Rational(1,10);cf=1/par['Kfluid'];K=par['K']
matched=float((3*nu*ph*(cf*K-1)+B**2*(1-2*nu)+3*B*nu*(1+ph))/(3*ph*(cf*K-1)-B**2*(1-2*nu)+3*B*(1+ph)))
assert abs(matched-float(nuu))<1e-14
pdf=Path('references/pdfs/wilson-landis-2016-phase-field-modeling-hydraulic-fracture-journal.pdf')
receipt={'scope':'source parameter consistency, not a claim of an error in all Wilson–Landis results','source_pdf_sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),'source_locations':['journal p.280 Eq.(4.7)','journal p.281 Fig.4 caption and paragraph after Eq.(4.8)'],'listed':{'drained_poisson':float(nu),'undrained_poisson':float(nuu),'Biot':float(B),'caption_fluid':'incompressible'},'required_porosity_if_fluid_incompressible':str(required),'minimum_undrained_poisson_at_zero_porosity':str(s.simplify(source.subs(phi,0))),'physical_implication':'The listed ratios and Biot coefficient cannot all hold with nonnegative porosity and incompressible water in the source Eq.(4.7). A compressible-water calibration reproduces the listed storage; the caption assumption remains unmatched.','compressible_water_calibration':par,'source_formula_undrained_poisson_with_calibration':matched}
Path('validation/evidence/reference-model/figure4-parameter-compatibility.json').write_text(json.dumps(receipt,indent=2)+'\n')
print('Figure 4 cf=0 would require porosity',required,'; compressible calibration gives nu_u',matched)
