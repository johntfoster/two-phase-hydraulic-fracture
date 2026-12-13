"""Audit the printed KGD toughness numbers without changing benchmark inputs."""
from pathlib import Path
import hashlib
import json
import math

from kgd import parameters


def main():
    records=[]
    for regime,printed,tolerance in [('viscosity',.9714,.00005),('toughness',54.63,.005)]:
        p=parameters(regime,.2,40,8,.01,.02)
        alternate_KIc=math.sqrt(p['E']*p['Gc'])
        alternate_sigma0=alternate_KIc/math.sqrt(p['ell0'])
        alternate_viscosity_rate=p['viscosity_rate_group']*alternate_sigma0*p['ell0']**3
        alternate_toughness=4*alternate_KIc/(3*math.pi**2*p['Eprime']**3*alternate_viscosity_rate)**.25
        assert abs(alternate_toughness-printed)<tolerance
        assert abs(p['dimensionless_toughness']-printed)>tolerance
        records.append(dict(regime=regime,printed_dimensionless_toughness=printed,
                            reported_rounding_half_unit=tolerance,
                            active_plane_strain_KIc=p['KIc'],active_plane_strain_sigma0=p['sigma0'],
                            active_caption_matched_dimensionless_toughness=p['dimensionless_toughness'],
                            alternate_E_square_root_KIc=alternate_KIc,
                            alternate_E_square_root_sigma0=alternate_sigma0,
                            alternate_E_square_root_dimensionless_toughness=alternate_toughness,
                            alternate_difference_from_printed=alternate_toughness-printed,
                            active_relative_difference_from_printed=p['dimensionless_toughness']/printed-1,
                            active_parameters=p))
    source=Path('references/pdfs/wilson-landis-2016-phase-field-modeling-hydraulic-fracture-journal.pdf')
    result=dict(scope='Arithmetic audit of source normalizations; no new constitutive model and no changed solver inputs',
                source_pdf_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                source_locations=['Eq.(4.10), journal p282','Eq.(4.11) and Fig.6 caption, journal p283'],
                records=records,
                interpretation='Using E in both the KIc and sigma0 square roots while retaining Eprime in the Eq4.11 denominator reproduces both printed toughness values to their reported rounding. This identifies a normalization ambiguity; it does not establish the constitutive plane condition used in the published simulations. Active runs retain the declared plane-strain Griffith mapping and caption viscosity-rate group.',
                driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    Path('validation/evidence/reference-model/wilson-landis-toughness-normalization.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
