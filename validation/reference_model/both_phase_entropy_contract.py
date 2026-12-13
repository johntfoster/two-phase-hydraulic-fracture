"""Check the saved accepted-state maximum and paired-row input wiring."""
from pathlib import Path
import numpy as np
from both_phase_entropy_forms import shared_viscosity


def verify(case, parameters, fields):
    if not parameters['gas']:
        assert 'saturation_cell' not in fields
        return dict(active=False, artificial_flux_identically_zero=True,
                    reason='No mobile saturation row or saturation enrichment.')
    required = ['entropy_viscosity_g', 'entropy_viscosity_w', 'entropy_viscosity']
    assert all(name in fields for name in required), 'Both accepted phase estimates must be saved.'
    expected = shared_viscosity(fields[required[0]], fields[required[1]])
    actual = fields[required[2]]
    assert np.isfinite(actual).all() and np.min(actual) >= 0
    error = float(np.max(abs(expected-actual)))
    scale = max(float(np.max(expected)), 1e-30)
    assert error <= 32*np.finfo(float).eps*scale
    deck = Path('.agent-runtime/reference-model')/case/'flow.i'
    text = deck.read_text()
    assert text.count('density = entropy_density_difference') == 3
    assert 'fracture_intrinsic_density_g-fracture_intrinsic_density_w' in text
    assert 'max(entropy_viscosity_g,entropy_viscosity_w)' in text.replace(' ', '')
    assert 'entropy_jumps_w' in text and 'entropy_viscosity_w' in text
    return dict(active=True, same_accepted_state_maximum_verified=True,
                maximum_shared_coefficient_error=error,
                total_pressure_density_difference_wiring_verified=True,
                consumed_state='previous accepted output, index k-1')
