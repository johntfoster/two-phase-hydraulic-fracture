"""Prepare an isolated extrapolated-momentum solver, preserving its source app.

The additional material evaluates exactly the source finite law with separate
property names. Only the solid momentum stress selects this evaluation.
Candidate convergence and the original coupled-equation defect are distinct.
"""
from pathlib import Path
import argparse
import json
import re
import shutil

from verify_kgd_bracket_prefix import sha


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--destination', type=Path, required=True)
    args = parser.parse_args()
    source, destination = args.source.resolve(), args.destination.resolve()
    assert source.is_dir() and not destination.exists()
    shutil.copytree(source, destination, symlinks=True)
    original = {}
    for directory in ['src', 'include']:
        for path in sorted((source / directory).rglob('*')):
            if path.suffix in ['.C', '.h']:
                relative = path.relative_to(source)
                assert path.read_bytes() == (destination / relative).read_bytes()
                original[str(relative)] = sha(path)
    additions = []

    def write(relative, text):
        path = destination / relative
        assert not path.exists()
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(text)
        additions.append(path)

    for directory, suffix in [('include', '.h'), ('src', '.C')]:
        original_path = source / directory / 'materials' / ('ADReferenceDamageEnergy' + suffix)
        text = original_path.read_text()
        changed = text.replace('ADReferenceDamageEnergy', 'ADLeeWheelerDamageEnergy')
        changed = changed.replace('"fracture_', '"lw_fracture_')
        helpers = ['cofactor', 'logVolumeFromGradient', 'mineralLogIncrement',
                   'mineralLogVolume', 'ElasticAD']
        for name in helpers:
            changed = re.sub(r'\b' + name + r'\b', 'lw_' + name, changed)
        # Preserve ReferenceDamage::elastic; only rename the local lift helper.
        changed = re.sub(r'(?<!::)\belastic\(', 'lw_elastic(', changed)
        reverse = changed.replace('ADLeeWheelerDamageEnergy', 'ADReferenceDamageEnergy')
        reverse = reverse.replace('"lw_fracture_', '"fracture_')
        for name in helpers:
            reverse = re.sub(r'\blw_' + name + r'\b', name, reverse)
        reverse = reverse.replace('lw_elastic(', 'elastic(')
        assert reverse == text
        write(Path(directory) / 'materials' / ('ADLeeWheelerDamageEnergy' + suffix), changed)

    write(Path('include/problems/LeeWheelerProblem.h'), '''// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "FractureProblem.h"
class LeeWheelerProblem : public FractureProblem
{
public:
  static InputParameters validParams();
  LeeWheelerProblem(const InputParameters & p);
  bool originalMomentum() const { return _original; }
  void originalMomentum(bool value) { _original = value; }
private:
  bool _original = false;
};
''')
    write(Path('src/problems/LeeWheelerProblem.C'), '''// SPDX-License-Identifier: Apache-2.0
#include "LeeWheelerProblem.h"
registerMooseObject("FourPhaseFractureApp", LeeWheelerProblem);
InputParameters LeeWheelerProblem::validParams()
{
  auto p = FractureProblem::validParams();
  p.addClassDescription("Selects candidate or original solid momentum for a bounded solver experiment.");
  return p;
}
LeeWheelerProblem::LeeWheelerProblem(const InputParameters & p) : FractureProblem(p) {}
''')
    for directory, suffix in [('include', '.h'), ('src', '.C')]:
        path = source / directory / 'kernels' / ('ADFractureMixtureMomentum' + suffix)
        text = path.read_text().replace('ADFractureMixtureMomentum', 'ADLeeWheelerMomentum')
        if suffix == '.h':
            text = text.replace('#include "RankTwoTensor.h"',
                '#include "RankTwoTensor.h"\nclass LeeWheelerProblem;')
            text = once(text, '  const unsigned _component;',
                '  const LeeWheelerProblem & _candidate_problem;\n'
                '  const ADMaterialProperty<RankTwoTensor> & _predicted_piola;\n'
                '  const unsigned _component;')
        else:
            text = text.replace('#include "FEProblemBase.h"',
                '#include "FEProblemBase.h"\n#include "LeeWheelerProblem.h"')
            text = once(text, ': ADKernel(p), _component', ': ADKernel(p),\n'
                '    _candidate_problem(dynamic_cast<const LeeWheelerProblem &>(_fe_problem)),\n'
                '    _predicted_piola(getADMaterialProperty<RankTwoTensor>("lw_fracture_solid_pressure_piola")),\n'
                '    _component')
            text = once(text, '  ADReal result=_test[_i][_qp]*local;',
                '  ADReal result=_test[_i][_qp]*local;\n'
                '  const auto & solid = _candidate_problem.originalMomentum() ?\n'
                '      _solid_pressure_piola[_qp] : _predicted_piola[_qp];')
            text = once(text, '_solid_pressure_piola[_qp](_component,j)', 'solid(_component,j)')
        write(Path(directory) / 'kernels' / ('ADLeeWheelerMomentum' + suffix), text)

    for directory, suffix in [('include', '.h'), ('src', '.C')]:
        path = source / directory / 'convergence' / ('FlowMechanicsSplitConvergence' + suffix)
        text = path.read_text().replace('FlowMechanicsSplitConvergence', 'LeeWheelerSplitConvergence')
        if suffix == '.C':
            text = text.replace('#include "FEProblemBase.h"',
                '#include "FEProblemBase.h"\n#include "LeeWheelerProblem.h"')
            start = text.index('  // The augmentation is now exactly zero.')
            end = text.index('  _last_step = _t_step;', start)
            old = text[start:end]
            loop = old[old.index('  Real sum = 0.;'):old.index('  const Real norm = std::sqrt(sum);')]
            loop = loop.replace('"Split original residual "',
                '(original ? "LW original residual " : "LW candidate residual ")')
            replacement = '''  auto & candidate = dynamic_cast<LeeWheelerProblem &>(_problem);
  const auto evaluate = [&](bool original) {
    candidate.originalMomentum(original);
'''+loop+'''    candidate.originalMomentum(false);
    return std::sqrt(sum);
  };
  const Real norm = evaluate(false);
  if (std::isfinite(norm) && norm <= _tolerance)
  {
    const Real defect = evaluate(true);
    _console << "LW original coupled defect = " << defect << std::endl;
  }
'''
            text = text[:start] + replacement + text[end:]
            text = text.replace('Split original combined residual', 'LW candidate combined residual')
            text = text.replace('Checks both original residual blocks after converging subproblems.',
                'Checks candidate blocks and separately reports the original coupled defect.')
        write(Path(directory) / 'convergence' / ('LeeWheelerSplitConvergence' + suffix), text)

    for relative, digest in original.items():
        assert sha(source / relative) == sha(destination / relative) == digest
    manifest = destination.parent / 'source-manifest.json'
    assert not manifest.exists()
    manifest.write_text(json.dumps(dict(scope=__doc__, source=str(source),
        destination=str(destination), original_source_files_unchanged=original,
        material_renaming_reversed_exactly=True, additions={str(p): sha(p) for p in additions},
        full_solver_compiled=False, loaded_candidate_verified=False,
        production_adoption=False, bindings={str(p): sha(p) for p in [Path(__file__),
            Path('validation/lee_wheeler_extrapolated_momentum_traceability.yml')]}), indent=2)+'\n')
    print(manifest, flush=True)


if __name__ == '__main__':
    main()
