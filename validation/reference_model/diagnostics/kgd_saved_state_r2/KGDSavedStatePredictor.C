// SPDX-License-Identifier: Apache-2.0
#include "KGDSavedStatePredictor.h"
#include "FEProblemBase.h"
#include "MooseApp.h"
#include "NonlinearSystemBase.h"
#include "libmesh/dof_map.h"
#include "libmesh/exodusII_io.h"
#include "libmesh/numeric_vector.h"
#include "libmesh/system.h"
#include <cmath>

registerMooseObject("FourPhaseFractureApp", KGDSavedStatePredictor);

InputParameters
KGDSavedStatePredictor::validParams()
{
  auto p = SimplePredictor::validParams();
  p.addClassDescription("Uses a saved solution as the first-step guess for a checkpoint conversion control; subsequent steps use SimplePredictor.");
  p.addRequiredParam<FileName>("source_exodus", "Qualified source fields, read only.");
  p.addRequiredRangeCheckedParam<unsigned int>("source_timestep", "source_timestep > 0",
      "One-based source step containing the known target guess.");
  return p;
}

KGDSavedStatePredictor::KGDSavedStatePredictor(const InputParameters & p)
  : SimplePredictor(p), _source(getParam<FileName>("source_exodus")),
    _source_step(getParam<unsigned int>("source_timestep"))
{
}

bool
KGDSavedStatePredictor::shouldApply()
{
  return _t_step == 1 ? Predictor::shouldApply() : SimplePredictor::shouldApply();
}

void
KGDSavedStatePredictor::apply(NumericVector<Number> & solution)
{
  if (_t_step != 1)
  {
    SimplePredictor::apply(solution);
    return;
  }
  auto & system = _nl.system();
  auto saved_current = system.solution->clone();
  auto saved_old = _solution_old.clone();
  auto saved_older = _solution_older.clone();
  // Use the existing reader on the active mesh, whose nodes have system DOFs.
  auto * active_reader = _app.getExReaderForRestart();
  if (!active_reader)
    mooseError("Saved-state replay requires the active Exodus initialization reader.");
  auto & reader = *active_reader;
  const auto & times = reader.get_time_steps();
  if (_source_step > times.size() ||
      std::abs(times[_source_step - 1] - _fe_problem.time()) > _timestep_tolerance)
    mooseError("Saved-state predictor target time does not match the actual timestep.");
  for (const std::string variable : {"ux", "uy", "qx", "qy", "d", "pw"})
  {
    if (!system.has_variable(variable))
      mooseError("Saved-state predictor requires the single-water KGD variables.");
    reader.copy_nodal_solution(system, variable, variable, _source_step);
  }
  for (const std::string variable : {"pressure_cell", "normal_reaction_w"})
    reader.copy_elemental_solution(system, variable, variable, _source_step);

  std::vector<std::string> names;
  for (unsigned int i = 0; i < 9; ++i)
    names.push_back("amplitudes_" + std::to_string(i));
  names.push_back("pressure_gauge");
  std::vector<Real> values;
  reader.read_global_variable(names, _source_step, values);
  system.comm().broadcast(values, 0);
  if (values.size() != 10)
    mooseError("Saved-state predictor requires all ten scalar coefficients.");
  if (system.processor_id() == system.n_processors() - 1)
  {
    std::vector<libMesh::dof_id_type> dofs;
    system.get_dof_map().SCALAR_dof_indices(dofs, system.variable_scalar_number("amplitudes", 0));
    if (dofs.size() != 9)
      mooseError("Saved-state predictor expected nine exterior coefficients.");
    for (unsigned int i = 0; i < 9; ++i)
      system.solution->set(dofs[i], values[i]);
    system.get_dof_map().SCALAR_dof_indices(dofs, system.variable_scalar_number("pressure_gauge", 0));
    if (dofs.size() != 1)
      mooseError("Saved-state predictor expected one pressure gauge.");
    system.solution->set(dofs[0], values[9]);
  }
  system.solution->close();
  system.update();
  if (&solution != system.solution.get())
  {
    solution = *system.solution;
    *system.solution = *saved_current;
    system.update();
  }
  saved_old->add(-1, _solution_old);
  saved_older->add(-1, _solution_older);
  if (saved_old->linfty_norm() != 0 || saved_older->linfty_norm() != 0)
    mooseError("A saved-state prediction changed solution history.");
  _console << "KGD_SAVED_STATE_GUESS_IMPORTED: equations, old solution and older solution unchanged.\n";
}
