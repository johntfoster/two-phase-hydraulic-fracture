"""Constituent data for controlled small-opening pressure-bath verification."""
import numpy as np
from circular_fixed_crack import data


def constitutive_data(run):
    eta = float(run['parameters'].get('opening_scale', 1.))
    assert np.isfinite(eta) and 0 < eta <= 1
    result = data()
    result.Gc = result.Gc*eta**2
    return result
