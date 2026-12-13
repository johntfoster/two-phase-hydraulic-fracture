"""Set the common entropy face penalty in a paired gas--water fracture deck.

This changes four SIP face rows in active-eg-paired-rows. The physical
phase-pressure penalty stays at four. No constraint is added to saturation.
"""
import argparse
import math
from pathlib import Path
import re


ROWS = {'pw_entropy': ('pw', 'entropy_density_difference'),
        'pressure_cell_entropy': ('pressure_cell', 'entropy_density_difference'),
        'sg_entropy': ('sg', 'fracture_intrinsic_density_g'),
        'saturation_cell_entropy': ('saturation_cell', 'fracture_intrinsic_density_g')}
BLOCK = re.compile(r'^  \[([^]\n]+)\]\n(.*?)^  \[\]\n', re.M | re.S)


def parameters(body):
    result = {}
    for line in body.splitlines():
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        match = re.fullmatch(r'    (\w+) = ([^\n]+)', line)
        if not match or match[1] in result:
            raise ValueError('Use flat, uniquely assigned generated input blocks.')
        result[match[1]] = match[2].strip()
    return result


def inspect(text):
    section = re.search(r'^\[DGKernels\]\n(.*?)^\[\]\n', text, re.M | re.S)
    if not section:
        raise ValueError('Missing DGKernels section.')
    rows, pressure = {}, {}
    for block in BLOCK.finditer(section[1]):
        values = parameters(block[2])
        if values.get('type') == 'ADEGEntropyDiffusionFace':
            name = block[1]
            if name not in ROWS or name in rows:
                raise ValueError('Unexpected or duplicated entropy face row: '+name)
            variable, density = ROWS[name]
            if (values.get('variable'), values.get('density')) != (variable, density):
                raise ValueError('Wrong paired test or density in '+name)
            if values.get('saturation') != 'sg' or values.get('saturation_enrichment') != 'saturation_cell':
                raise ValueError('All rows must use the one enriched saturation.')
            if values.get('viscosity') != 'entropy_viscosity':
                raise ValueError('All rows must use the common frozen viscosity.')
            value = float(values['penalty'])
            if not math.isfinite(value) or value <= 0:
                raise ValueError('Entropy penalty must be finite and positive.')
            rows[name] = value
        if values.get('type') == 'ADEGPhaseMassFlux':
            # The compiled ADEGPhaseMassFlux default is four.
            value = float(values.get('penalty', '4'))
            if value != 4:
                raise ValueError('Keep every physical phase-pressure penalty at four.')
            pressure[block[1]] = value
    if set(rows) != set(ROWS) or len(set(rows.values())) != 1:
        raise ValueError('All four paired entropy face rows must have the same penalty.')
    if set(pressure) != {'mass_pw_g', 'mass_sg_g', 'mass_pw_w'}:
        raise ValueError('Expected the three conservative phase-pressure face rows.')
    return dict(entropy_penalty=next(iter(rows.values())), entropy_rows=rows,
                phase_pressure_rows=pressure)


def penalty_deck(text, penalty):
    if not math.isfinite(penalty) or penalty <= 0:
        raise ValueError('Entropy penalty must be finite and positive.')
    inspect(text)
    section = re.search(r'^\[DGKernels\]\n(.*?)^\[\]\n', text, re.M | re.S)
    def replace(block):
        if block[1] not in ROWS:
            return block[0]
        return re.sub(r'^    penalty = [^\n]+$', '    penalty = '+format(penalty, '.17g'),
                      block[0], flags=re.M)
    result = text[:section.start(1)]+BLOCK.sub(replace, section[1])+text[section.end(1):]
    assert inspect(result)['entropy_penalty'] == penalty
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--entropy-penalty', required=True, type=float)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    result = penalty_deck(args.input.read_text(), args.entropy_penalty)
    with args.output.open('x') as output:
        output.write(result)
