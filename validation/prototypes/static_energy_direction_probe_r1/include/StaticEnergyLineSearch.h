// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "GeneralUserObject.h"
#include "petscsnes.h"

class StaticEnergyLineSearch : public GeneralUserObject
{
public:
  static InputParameters validParams();
  StaticEnergyLineSearch(const InputParameters & parameters);
  void initialSetup() override;
  void initialize() override {}
  void execute() override;
  void finalize() override {}

private:
  void install();
  PetscErrorCode merit(SNES snes, Vec state, Vec residual, PetscReal & value);
  static PetscErrorCode search(SNESLineSearch line_search, void * context);
  const PostprocessorName _merit_name;
  const Real _scale;
  const Real _armijo;
  const unsigned int _maximum_cuts;
  const unsigned int _reverse_maximum_cuts;
  const bool _reverse_input_for_control;
  const bool _frozen_direction_probe;
};
