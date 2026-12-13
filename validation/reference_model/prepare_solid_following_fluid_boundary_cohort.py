"""Prepare an isolated no-slip material-boundary kinematic condition.

Preserve the physical-water application and every original source byte. The
new boundary relates intrinsic velocity to the solid displacement time rate;
it adds no material, transport or stabilization law.
"""
from pathlib import Path
import json,shutil,hashlib

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 source=Path('.agent-runtime/intrinsic-pressure-gradient-cohort-r1/moose_app')
 target=Path('.agent-runtime/solid-following-fluid-boundary-cohort-r1/moose_app');assert not target.exists()
 assert sha(source/'lib/libfour_phase_fracture-opt.so.0')=='47a1935953292f7330f20eb6d1237ceb8739600a6343a0f740ff537a8b158e24'
 originals={str(p.relative_to(source)):sha(p) for folder in ['src','include'] for p in (source/folder).rglob('*') if p.is_file() and p.suffix in ['.C','.h']}
 shutil.copytree(source,target,symlinks=True)
 header=target/'include/bcs/ADFluidFollowsSolidBC.h'
 implementation=target/'src/bcs/ADFluidFollowsSolidBC.C'
 assert not header.exists() and not implementation.exists()
 header.write_text("""// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "ADNodalBC.h"

// No-slip specialization of eq:active-normal-flow-pullback, using
// the displacement-rate kinematics in eq:ct-kinematic-weak.
class ADFluidFollowsSolidBC : public ADNodalBC
{
public:
  static InputParameters validParams();
  ADFluidFollowsSolidBC(const InputParameters & parameters);
protected:
  ADReal computeQpResidual() override;
  const ADVariableValue & _solid_velocity;
};
""")
 implementation.write_text("""// SPDX-License-Identifier: Apache-2.0
#include "ADFluidFollowsSolidBC.h"
#include "FEProblemBase.h"
#include "MooseVariableFE.h"

registerMooseObject("FourPhaseFractureApp", ADFluidFollowsSolidBC);

InputParameters
ADFluidFollowsSolidBC::validParams()
{
  auto p = ADNodalBC::validParams();
  p.addRequiredCoupledVar("displacement", "Solid displacement matching this intrinsic fluid velocity component.");
  p.addClassDescription("Sets intrinsic fluid velocity to the discrete solid displacement rate on a no-slip material boundary.");
  return p;
}

ADFluidFollowsSolidBC::ADFluidFollowsSolidBC(const InputParameters & p)
  : ADNodalBC(p), _solid_velocity(adCoupledDot("displacement"))
{
  if (!_fe_problem.isTransient())
    paramError("displacement", "Use a transient time integrator for displacement-rate boundary data.");
  if (_var.feType() != getVar("displacement", 0)->feType())
    paramError("displacement", "Use the same nodal interpolation for fluid velocity and displacement.");
}

ADReal
ADFluidFollowsSolidBC::computeQpResidual()
{
  return _u - _solid_velocity[_qp];
}
""")
 for relative,h in originals.items():assert sha(source/relative)==sha(target/relative)==h
 trace=Path('validation/solid_following_fluid_boundary_traceability.yml')
 manifest=dict(scope=__doc__,prepared=True,compiled=False,production_adoption=False,source=str(source),target=str(target),
  original_source_files_unchanged=originals,new_source_files={str(p):sha(p) for p in [header,implementation]},
  bindings={str(p):sha(p) for p in [Path(__file__),trace,Path('.agent-runtime/intrinsic-pressure-gradient-cohort-r1/source-manifest.json')]})
 out=target.parent/'source-manifest.json';out.write_text(json.dumps(manifest,indent=2)+'\n');print(out)
if __name__=='__main__':main()
