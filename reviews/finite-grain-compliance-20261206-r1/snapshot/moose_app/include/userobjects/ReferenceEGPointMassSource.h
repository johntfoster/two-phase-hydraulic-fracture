// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "GeneralUserObject.h"
#include <vector>
class Function;
class ReferenceEGPointMassSource : public GeneralUserObject
{
public:
  static InputParameters validParams();
  ReferenceEGPointMassSource(const InputParameters &);
  void initialSetup() override;
  void meshChanged() override;
  void initialize() override {}
  void execute() override {}
  void finalize() override {}
  dof_id_type elementID() const { return _element; }
  const std::vector<dof_id_type> & elementIDs() const { return _elements; }
  Real weight(dof_id_type element) const;
  const Point & point() const { return _point; }
  Real massRate() const;
protected:
  void locate();
  const Point _point;
  const Function & _function;
  const bool _average_trace;
  dof_id_type _element;
  std::vector<dof_id_type> _elements;
};
