// SPDX-License-Identifier: Apache-2.0
// Pinned parent complete-inventory, affine-flux and facet entropy detector.
#include "ReferenceEGEntropyViscosityAux.h"
#include "MooseApp.h"
#include "metaphysicl/raw_type.h"
#include "libmesh/dense_matrix.h"
#include "libmesh/dense_vector.h"
#include <algorithm>
#include <cmath>
#include <limits>
registerMooseObject("FourPhaseFractureApp", ReferenceEGEntropyViscosityAux);
InputParameters ReferenceEGEntropyViscosityAux::validParams()
{
 auto p=AuxKernel::validParams();
 p.addClassDescription("Parent complete phase-inventory entropy viscosity, prepared from accepted states and frozen for the next solve.");
 for(auto name:{"saturation","saturation_enrichment"})p.addRequiredCoupledVar(name,"Raw saturation field component.");
 for(auto name:{"negative_mass_flux","density","porosity","reference_mass","wave_speed"})p.addRequiredParam<MaterialPropertyName>(name,"Accepted-state physical property.");
 p.addRequiredParam<PostprocessorName>("entropy_spread","Same-state raw entropy spread.");
 p.addRequiredParam<UserObjectName>("flux_jump_indicator","Same-state facet residual detector.");
 p.addParam<std::vector<UserObjectName>>("point_mass_sources", {}, "Shared reference point sources; their element means enter only the detector.");
 p.addParam<MaterialPropertyName>("reference_mass_source","Complete volume source in reference mass units.");
 p.addRangeCheckedParam<Real>("lambda_entropy",1,"lambda_entropy >= 0","Entropy residual coefficient.");
 p.addRangeCheckedParam<Real>("lambda_linear",2,"lambda_linear >= 0","Linear viscosity cap.");
 p.addRangeCheckedParam<Real>("entropy_regularization",1e-4,"entropy_regularization > 0","Parent entropy regularization.");
 p.addRangeCheckedParam<Real>("porosity_floor",1e-3,"porosity_floor > 0","Parent detector porosity floor.");
 p.addParam<MooseEnum>("quantity",MooseEnum("viscosity entropy_viscosity linear_viscosity residual wave_speed length","viscosity"),"Output diagnostic.");
 return p;
}
ReferenceEGEntropyViscosityAux::ReferenceEGEntropyViscosityAux(const InputParameters & p):AuxKernel(p),
 _S(coupledValue("saturation")),_enrichment(coupledValue("saturation_enrichment")),
 _negative_flux(getADMaterialProperty<RealVectorValue>("negative_mass_flux")),
 _rho(getADMaterialProperty<Real>("density")),_phi(getADMaterialProperty<Real>("porosity")),
 _J(getADMaterialProperty<Real>("fracture_J")),_mass(getADMaterialProperty<Real>("reference_mass")),
 _old_mass(getMaterialPropertyOld<Real>(getParam<MaterialPropertyName>("reference_mass"))),
 _speed(getMaterialProperty<RealVectorValue>("wave_speed")),
 _source(isParamValid("reference_mass_source") ? &getADMaterialProperty<Real>("reference_mass_source") : nullptr),
 _spread(getPostprocessorValue("entropy_spread")),_jumps(getUserObject<ReferenceEGFluxJumpIndicator>("flux_jump_indicator")),
 _lambda_entropy(getParam<Real>("lambda_entropy")),_lambda_linear(getParam<Real>("lambda_linear")),
 _epsilon(getParam<Real>("entropy_regularization")),_porosity_floor(getParam<Real>("porosity_floor")),
 _quantity(getParam<MooseEnum>("quantity"))
{
 for (const auto & name : getParam<std::vector<UserObjectName>>("point_mass_sources"))
  _point_sources.push_back(&getUserObjectByName<ReferenceEGPointMassSource>(name));
 if(_var.feType().family!=MONOMIAL || _var.feType().order!=CONSTANT)
  paramError("variable","Store the frozen viscosity or diagnostic on a constant monomial field.");
}
Real ReferenceEGEntropyViscosityAux::computeValue()
{
 // Native checkpoints already contain the coefficient prepared at acceptance.
 // Initialization must retain it and its diagnostics until the next acceptance.
 if ((_app.isRestarting() || _app.isRecovering()) &&
     _current_execute_flag==EXEC_INITIAL)
  return _u[_qp];
 const unsigned dim=_current_elem->dim(),n=dim+1;
 libMesh::DenseMatrix<Real> matrix(n,n);
 std::vector<libMesh::DenseVector<Real>> rhs(dim,libMesh::DenseVector<Real>(n));
 const auto center=_current_elem->vertex_average();const Real hfit=_current_elem->hmin();
 for(unsigned q=0;q<_qrule->n_points();++q)
 {
  std::vector<Real> z(n,1.);
  for(unsigned j=0;j<dim;++j)z[j+1]=(_q_point[q](j)-center(j))/hfit;
  const auto flux=-MetaPhysicL::raw_value(_negative_flux[q]);
  for(unsigned i=0;i<n;++i)
  {
   for(unsigned j=0;j<n;++j)matrix(i,j)+=_JxW[q]*z[i]*z[j];
   for(unsigned j=0;j<dim;++j)rhs[j](i)+=_JxW[q]*z[i]*flux(j);
  }
 }
 Real divergence=0;
 for(unsigned j=0;j<dim;++j)
 {
  auto local=matrix;libMesh::DenseVector<Real> coefficients(n);local.lu_solve(rhs[j],coefficients);
  divergence+=coefficients(j+1)/hfit;
 }
 const auto a=_speed[_qp];const Real norm=a.norm();Real h=hfit;
 if(norm>1e-30)
 {
  Real low=std::numeric_limits<Real>::max(),high=std::numeric_limits<Real>::lowest();
  for(unsigned i=0;i<_current_elem->n_vertices();++i)
  {const Real x=_current_elem->point(i)*(a/norm);low=std::min(low,x);high=std::max(high,x);}
  h=std::max(high-low,libMesh::TOLERANCE);
 }
 const Real s=std::clamp(_S[_qp]+_enrichment[_qp],0.,1.);
 const Real derivative=(2*s-1)/(s*(1-s)+_epsilon);
 const Real stored=_t_step ? (MetaPhysicL::raw_value(_mass[_qp])-_old_mass[_qp])/_dt : 0.;
 Real source=_source ? MetaPhysicL::raw_value((*_source)[_qp]) : 0.;
 if (!_point_sources.empty())
 {
  Real measure=0.;
  for (unsigned q=0; q<_qrule->n_points(); ++q) measure+=_JxW[q]*_coord[q];
  for (const auto * point : _point_sources)
   source+=point->weight(_current_elem->id())*point->massRate()/measure;
 }
 const Real storage=MetaPhysicL::raw_value(_J[_qp]*_rho[_qp])*std::max(MetaPhysicL::raw_value(_phi[_qp]),_porosity_floor);
 const Real residual=std::abs(derivative)*std::max(std::abs(stored+divergence-source)/storage,_jumps.rate(_current_elem->id()));
 const Real linear=_lambda_linear*h*norm,entropy=_lambda_entropy*h*h*residual/_spread;
 if(_quantity=="residual")return residual;
 if(_quantity=="wave_speed")return norm;
 if(_quantity=="length")return h;
 if(_quantity=="linear_viscosity")return linear;
 if(_quantity=="entropy_viscosity")return entropy;
 return std::max(0.,std::min(linear,entropy));
}
