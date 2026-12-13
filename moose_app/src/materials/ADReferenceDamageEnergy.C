// SPDX-License-Identifier: Apache-2.0
#include "ADReferenceDamageEnergy.h"
#include "ReferenceDamageConstitutive.h"
#include "FEProblemBase.h"
#include "NonlinearSystemBase.h"
#include "ImplicitEuler.h"
#include "Assembly.h"
#include "MooseMesh.h"
#include "MooseVariableFE.h"
#include <algorithm>
#include <cmath>
#include <limits>

registerMooseObject("FourPhaseFractureApp", ADReferenceDamageEnergy);
namespace
{
template <typename T> RankTwoTensorTempl<T> cofactor(const RankTwoTensorTempl<T> & A)
{
  RankTwoTensorTempl<T> result;
  for (unsigned i=0;i<3;++i)
    for (unsigned j=0;j<3;++j)
      result(i,j)=A((i+1)%3,(j+1)%3)*A((i+2)%3,(j+2)%3)-
                  A((i+1)%3,(j+2)%3)*A((i+2)%3,(j+1)%3);
  return result;
}
template <typename T> T logVolumeFromGradient(const RankTwoTensorTempl<T> & H)
{
  Real size=0;
  for (unsigned i=0;i<3;++i)
    for (unsigned j=0;j<3;++j) size+=std::abs(MetaPhysicL::raw_value(H(i,j)));
  if (size<.25)
    return log1p(H.trace()+cofactor(H).trace()+H.det());
  return log((RankTwoTensorTempl<T>::Identity()+H).det());
}
// Difference of the same mineral equation: phi0*y+B*expm1(y)=D.
ADReal mineralLogIncrement(Real phi0, const ADReal & B, const ADReal & D)
{
  const Real b=MetaPhysicL::raw_value(B), target=MetaPhysicL::raw_value(D);
  const auto residual=[&](Real y){return phi0*y+b*std::expm1(y)-target;};
  Real upper=b<0 ? std::log(-phi0/b)-1e-10 : std::max(1.,target/phi0+1.);
  Real lower=std::min(-1.,target/phi0-1.);
  if (!(residual(upper)>0)) mooseException("Mineral increment has no positive-tangent root.");
  for (unsigned i=0;residual(lower)>=0 && i<64;++i) lower=2*lower-1;
  if (!(residual(lower)<0)) mooseException("Unable to bracket mineral increment.");
  Real y=std::clamp(target/(phi0+std::abs(b)),lower,upper);
  for (unsigned i=0;i<100;++i)
  {
    const Real value=residual(y), tangent=phi0+b*std::exp(y);
    const Real scale=std::max(1e-300,std::abs(phi0*y)+std::abs(b*std::expm1(y))+std::abs(target));
    if (std::abs(value)<=32*std::numeric_limits<Real>::epsilon()*scale && tangent>0)
      return y-(phi0*y+B*expm1(y)-D)/tangent;
    if (value>0) upper=y; else lower=y;
    const Real trial=tangent>0 ? y-value/tangent : upper;
    y=trial>lower && trial<upper ? trial : (upper+lower)/2;
  }
  mooseException("Mineral increment solve did not converge.");
}
// Positive-tangent solution of phi0*z+b*exp(z)-target=0. The AD correction
// supplies the implicit derivative, including pressure, damage and F effects.
ADReal mineralLogVolume(Real phi0, const ADReal & b, const ADReal & target)
{
  const Real b0 = MetaPhysicL::raw_value(b), t0 = MetaPhysicL::raw_value(target);
  Real upper = b0 < 0 ? std::log(-phi0 / b0) - 1e-10 : std::max(1., t0 / phi0 + 1.);
  Real lower = std::min(-1., t0 / phi0 - 1.);
  const auto residual = [&](Real z) { return phi0 * z + b0 * std::exp(z) - t0; };
  if (!(residual(upper) > 0))
    mooseException("Reference mineral state has no positive-tangent pressure-connected root.");
  for (unsigned i = 0; residual(lower) >= 0 && i < 64; ++i)
    lower = 2 * lower - 1;
  if (!(residual(lower) < 0))
    mooseException("Unable to bracket reference mineral state.");
  Real z = std::clamp(t0 / (phi0 + std::abs(b0)), lower, upper);
  for (unsigned i = 0; i < 80; ++i)
  {
    const Real r = std::exp(z), value = residual(z), tangent = phi0 + b0 * r;
    const Real tolerance = 16 * std::numeric_limits<Real>::epsilon() *
                           (1 + std::abs(phi0 * z) + std::abs(b0 * r) + std::abs(t0));
    if (std::abs(value) <= tolerance && tangent > 0)
      return z - (phi0 * z + b * r - target) / tangent;
    if (value > 0) upper = z;
    else lower = z;
    const Real trial = tangent > 0 ? z - value / tangent : upper;
    z = trial > lower && trial < upper ? trial : (upper + lower) / 2;
  }
  mooseException("Reference mineral pressure solve did not converge.");
}
struct ElasticAD
{
  ADReal energy, damage;
  ADRankTwoTensor piola;
};
ElasticAD elastic(const ADRankTwoTensor & H, const ADReal & d, Real G, Real K, Real shape)
{
  const auto F = ADRankTwoTensor::Identity() + H;
  // Diagonalize C-I directly. Forming I+H first rounds small strains before
  // their logarithm, introducing an O(epsilon*modulus) stress floor. The
  // shifted eigenvalues also retain gaps across signed strain branches.
  const auto CminusI = H + H.transpose() + H.transpose() * H;
  const RankTwoTensor C0 = MetaPhysicL::raw_value(CminusI);
  RankTwoTensor Q;
  std::vector<Real> shift;
  C0.symmetricEigenvaluesEigenvectors(shift, Q);
  std::array<Real, 3> lambda;
  std::array<Real, 3> e;
  for (unsigned i = 0; i < 3; ++i)
  {
    lambda[i] = 1 + shift[i];
    if (!(lambda[i] > 0)) mooseException("Nonpositive elastic squared principal stretch.");
    e[i] = .5 * std::log1p(shift[i]);
  }
  const Real d0 = MetaPhysicL::raw_value(d);
  const auto local = ReferenceDamage::elastic(e, d0, G, K, shape);
  const ADRankTwoTensor Qad(Q);
  const auto delta = Qad.transpose() * (CminusI - C0) * Qad;
  std::array<Real, 3> beta;
  for (unsigned i = 0; i < 3; ++i) beta[i] = local.gradient[i] / (2 * lambda[i]);
  ADRankTwoTensor B;
  ElasticAD result;
  result.energy = local.value + local.gradient[3] * (d - d0);
  result.damage = local.gradient[3] + local.hessian[3][3] * (d - d0);
  for (unsigned i = 0; i < 3; ++i)
  {
    result.energy += beta[i] * delta(i, i);
    result.damage += local.hessian[3][i] / (2 * lambda[i]) * delta(i, i);
    B(i, i) = beta[i] + local.hessian[i][3] / (2 * lambda[i]) * (d - d0);
    for (unsigned j = 0; j < 3; ++j)
    {
      const Real diagonal = local.hessian[i][j] / (4 * lambda[i] * lambda[j]) -
          (i == j ? local.gradient[i] / (2 * lambda[i] * lambda[i]) : 0);
      B(i, i) += diagonal * delta(j, j);
      if (i != j)
      {
        const Real gap = shift[i] - shift[j];
        // Zero and nonzero signed-strain branches also require the divided
        // difference. The repeated limit assumes the same strain branch.
        const bool different_branches = (e[i] > 0) != (e[j] > 0) ||
                                        (e[i] < 0) != (e[j] < 0);
        const Real divided = std::abs(gap) > 1e-8 * std::max(lambda[i], lambda[j]) || different_branches
            ? (beta[i] - beta[j]) / gap
            : (local.hessian[i][i] - local.hessian[i][j]) / (4 * lambda[i] * lambda[i]) -
              local.gradient[i] / (2 * lambda[i] * lambda[i]);
        B(i, j) = divided * delta(i, j);
      }
    }
  }
  result.piola = F * Qad * B * Qad.transpose() * 2;
  return result;
}
}

InputParameters ADReferenceDamageEnergy::validParams()
{
  auto p = Material::validParams();
  p.addClassDescription("Finite-deformation reference-model damage with one conserved solid and gas/water.");
  p.addRequiredCoupledVar("displacements", "Quadratic solid displacement components.");
  p.addRequiredCoupledVar("damage", "Solid crack damage, zero intact and one fully damaged.");
  p.addRequiredCoupledVar("pressure_w", "Continuous water pressure.");
  p.addCoupledVar("pressure_enrichment", 0, "Elementwise constant pressure correction.");
  p.addCoupledVar("gas_saturation", 0, "Continuous gas saturation; omit for single water.");
  p.addCoupledVar("saturation_enrichment", 0, "Elementwise constant saturation correction.");
  p.addCoupledVar("mass_A", "Retired input: variable solid reference mass is rejected.");
  p.addCoupledVar("mass_B", "Retired input: variable solid reference mass is rejected.");
  for (const auto & name : {"G", "K", "K_s", "reference_fraction", "toughness", "length", "degradation_shape"})
    p.addRequiredParam<std::vector<Real>>(name, "One solid material value; reference-mixture G and K.");
  p.addRequiredParam<std::vector<Real>>("reference_density", "Intrinsic reference densities in solid, gas, water order.");
  p.addRequiredParam<std::vector<Real>>("fluid_bulk", "Gas water bulk moduli; zero selects the incompressible limit.");
  p.addParam<Real>("capillary_offset", 0, "Gamma at zero gas saturation.");
  p.addRangeCheckedParam<Real>("capillary_curvature", 0, "capillary_curvature >= 0",
                               "Constant second derivative of gamma with respect to gas saturation in intact rock.");
  p.addParam<Real>("crack_capillary_curvature", -1,
      "eq:crack-capillary. Capillary curvature c_F of the broken material; gamma = c(d) S^2/2 with "
      "c(d) = c_R + m(d)(c_F - c_R), m = d^2(3-2d). Negative: equal to capillary_curvature.");
  p.addRequiredRangeCheckedParam<Real>("beta_s", "beta_s >= 0",
      "Fully damaged intrinsic grain compliance (inverse pressure): 1/K_s for physical mineral, 0 for Wilson-Landis.");
  p.addRangeCheckedParam<Real>("saturation_tolerance", 0, "saturation_tolerance >= 0",
      "Accept gas saturations in [-tol, 1+tol]; non-monotone transport can undershoot the bounds "
      "where an injected pure phase sweeps the other out. Zero enforces the exact bounds.");
  p.addParam<unsigned int>("flow_drag_exponent", 0,
      "eq:flow-weights. Zero ties the drag weight to the elastic degradation, g_D=g, g_S=1-g; "
      "n>0 uses the Wilson-Landis indicators g_D=(1-d)^n, g_S=d^2.");
  p.addParam<bool>("compute_fraction_gradients", true,
      "Compute spatial phase-fraction gradients. Disable only if neither gradient property has a consumer.");
  return p;
}
ADReferenceDamageEnergy::ADReferenceDamageEnergy(const InputParameters & p)
  : Material(p),
    _u_gradient(adCoupledGradients("displacements")),
    _d(adCoupledValue("damage")), _d_gradient(adCoupledGradient("damage")),
    _compute_fraction_gradients(getParam<bool>("compute_fraction_gradients")),
    _d_hessian(_compute_fraction_gradients ? &adCoupledSecond("damage") : nullptr),
    _pw(adCoupledValue("pressure_w")), _pw_enrichment(adCoupledValue("pressure_enrichment")),
    _sg(adCoupledValue("gas_saturation")), _sg_enrichment(adCoupledValue("saturation_enrichment")),
    _pw_gradient(adCoupledGradient("pressure_w")),
    _pw_enrichment_gradient(adCoupledGradient("pressure_enrichment")),
    _sg_gradient(adCoupledGradient("gas_saturation")),
    _sg_enrichment_gradient(adCoupledGradient("saturation_enrichment")),
    _G(getParam<std::vector<Real>>("G")), _K(getParam<std::vector<Real>>("K")),
    _Ks(getParam<std::vector<Real>>("K_s")), _phi0(getParam<std::vector<Real>>("reference_fraction")),
    _rho0(getParam<std::vector<Real>>("reference_density")),
    _fluid_bulk(getParam<std::vector<Real>>("fluid_bulk")),
    _Gc(getParam<std::vector<Real>>("toughness")), _ell(getParam<std::vector<Real>>("length")),
    _shape(getParam<std::vector<Real>>("degradation_shape")),
    _capillary_offset(getParam<Real>("capillary_offset")),
    _capillary_curvature(getParam<Real>("capillary_curvature")),
    _crack_capillary_curvature(getParam<Real>("crack_capillary_curvature") < 0 ?
        getParam<Real>("capillary_curvature") : getParam<Real>("crack_capillary_curvature")),
    _beta_s(getParam<Real>("beta_s")),
    _flow_drag_exponent(getParam<unsigned int>("flow_drag_exponent")),
    _saturation_tolerance(getParam<Real>("saturation_tolerance")),
    _J(declareADProperty<Real>("fracture_J")),
    _Finv(declareADProperty<RankTwoTensor>("fracture_F_inverse")),
    _P(declareADProperty<RankTwoTensor>("fracture_solid_pressure_piola")),
    _energy(declareADProperty<Real>("fracture_reference_energy")),
    _damage_force(declareADProperty<Real>("fracture_damage_force")),
    _microstress(declareADProperty<RealVectorValue>("fracture_microstress")),
    _gas_fraction(declareADProperty<Real>("fracture_gas_fraction")),
    _water_fraction(declareADProperty<Real>("fracture_water_fraction")),
    _gas_mass(declareADProperty<Real>("fracture_gas_reference_mass")),
    _water_mass(declareADProperty<Real>("fracture_water_reference_mass")),
    _old_gas_mass(getMaterialPropertyOld<Real>("fracture_gas_reference_mass")),
    _old_water_mass(getMaterialPropertyOld<Real>("fracture_water_reference_mass")),
    _gas_rate(declareADProperty<Real>("fracture_gas_mass_rate")),
    _water_rate(declareADProperty<Real>("fracture_water_mass_rate")),
    _pE(declareADProperty<Real>("fracture_equivalent_pressure")),
    _pg(declareADProperty<Real>("fracture_pressure_g")),
    _pw_property(declareADProperty<Real>("fracture_pressure_w")),
    _gas_gradient(declareADProperty<RealVectorValue>("fracture_gas_fraction_gradient")),
    _water_gradient(declareADProperty<RealVectorValue>("fracture_water_fraction_gradient")),
    _drag_weight(declareADProperty<Real>("fracture_drag_weight")),
    _shear_weight(declareADProperty<Real>("fracture_shear_weight")),
    _storage_u_gradient(declareProperty<RankTwoTensor>("fracture_storage_u_gradient")),
    _old_storage_u_gradient(getMaterialPropertyOld<RankTwoTensor>("fracture_storage_u_gradient")),
    _storage_damage_gradient(declareProperty<RealVectorValue>("fracture_storage_damage_gradient")),
    _old_storage_damage_gradient(getMaterialPropertyOld<RealVectorValue>("fracture_storage_damage_gradient"))
{
  if (_u_gradient.empty() || _u_gradient.size() > 3) paramError("displacements", "Use one to three components.");
  if (!std::isfinite(_beta_s)) paramError("beta_s", "Supply finite nonnegative intrinsic grain compliance.");
  for (const auto & name : {"G", "K", "K_s", "reference_fraction", "toughness", "length", "degradation_shape"})
    if (getParam<std::vector<Real>>(name).size() != 1)
      paramError(name, "Supply exactly one solid value.");
  if (_fluid_bulk.size() != 2) paramError("fluid_bulk", "Supply gas and water bulk moduli.");
  if (_rho0.size() != 3) paramError("reference_density", "Supply solid, gas and water densities.");
  if (isCoupled("mass_A") || isCoupled("mass_B"))
    paramError("reference_fraction", "Solid reference mass is fixed at phi_s0*rho_bar_s0; variable solid masses are retired.");
  for (Real value : _rho0) if (!(value > 0)) paramError("reference_density", "Densities must be positive.");
  for (Real value : _fluid_bulk) if (value < 0) paramError("fluid_bulk", "Use positive bulk or zero for incompressible.");
  for (unsigned i = 0; i < 1; ++i)
  {
    if (!(_phi0[i] > 0 && _phi0[i] < 1 && _G[i] > 0 && _K[i] >= 2*_G[i]/3 &&
          _K[i] < _phi0[i]*_Ks[i] && _ell[i] > 0 && _Gc[i] >= 0 && _shape[i] > 1))
      paramError("reference_fraction", "Invalid one-solid reference material data.");
    _solid_fraction[i] = &declareADProperty<Real>("fracture_solid_fraction");
    _mineral_volume[i] = &declareADProperty<Real>("fracture_mineral_volume");
    _solid_mass[i] = &declareADProperty<Real>("fracture_solid_reference_mass");
    _storage_log_mineral[i] = &declareProperty<Real>("fracture_storage_log_mineral");
    _old_storage_log_mineral[i] = &getMaterialPropertyOld<Real>("fracture_storage_log_mineral");
  }
  const std::array<std::string,5> history_names={{"damage","pressure","pressure_cell","saturation","saturation_cell"}};
  for (unsigned i=0;i<history_names.size();++i)
  {
    const auto name="fracture_storage_"+history_names[i];
    _storage_values[i]=&declareProperty<Real>(name);
    _old_storage_values[i]=&getMaterialPropertyOld<Real>(name);
  }
  if (_compute_fraction_gradients)
    for (unsigned i = 0; i < _u_gradient.size(); ++i)
      _u_hessian.push_back(&adCoupledSecond("displacements", i));
  for (unsigned i=0;i<3;++i)
    for (unsigned j=0;j<3;++j)
      _piola_components[3*i+j]=&declareADProperty<Real>("fracture_P"+std::to_string(i)+std::to_string(j));
}
void ADReferenceDamageEnergy::initialSetup()
{
  // The pinned lower-dimensional assembly requests Hessians after reinit.
  // Register them before mapping, using the same FE types as the bulk fields.
  if (!_compute_fraction_gradients &&
      (isPropertyActive(_gas_gradient.id()) || isPropertyActive(_water_gradient.id())))
    paramError("compute_fraction_gradients", "A consumer requests a phase-fraction gradient; enable its calculation.");
  if (_compute_fraction_gradients && _mesh.hasLowerD())
  {
    _assembly.fePhiLower<Real>(getVar("damage", 0)->feType());
    for (unsigned i = 0; i < coupledComponents("displacements"); ++i)
      _assembly.fePhiLower<Real>(getVar("displacements", i)->feType());
  }
  if (!_fe_problem.isTransient()) return;
  const auto & integrators = _fe_problem.getNonlinearSystemBase(0).getTimeIntegrators();
  if (integrators.size()!=1 || !dynamic_cast<const ImplicitEuler *>(integrators.front().get()))
    mooseError("Reference phase storage requires backward Euler (ImplicitEuler).");
}
void ADReferenceDamageEnergy::initQpStatefulProperties()
{
  _initializing_storage=true;
  computeQpProperties();
  _initializing_storage=false;
}
void ADReferenceDamageEnergy::computeQpProperties()
{
  // Active requests can change with the volume, face or neighbor assembly.
  if (!_compute_fraction_gradients &&
      (isPropertyActive(_gas_gradient.id()) || isPropertyActive(_water_gradient.id())))
    paramError("compute_fraction_gradients", "A consumer requests a phase-fraction gradient; enable its calculation.");
  const auto I = ADRankTwoTensor::Identity();
  ADRankTwoTensor H;
  for (unsigned i = 0; i < _u_gradient.size(); ++i)
    for (unsigned j = 0; j < 3; ++j) H(i,j) = (*_u_gradient[i])[_qp](j);
  const auto F = I+H;
  const ADReal J = F.det(), d = _d[_qp], S = _sg[_qp] + _sg_enrichment[_qp];
  // A bounded nodal damage field can interpolate a few ulps beyond its bounds.
  constexpr Real damage_roundoff = 32*std::numeric_limits<Real>::epsilon();
  if (!(J > 0) || d < -damage_roundoff || d > 1+damage_roundoff ||
      S < -_saturation_tolerance || S > 1+_saturation_tolerance)
    mooseException("Reference state requires positive J and admissible damage/saturation: J=",
                   MetaPhysicL::raw_value(J), ", d=", MetaPhysicL::raw_value(d),
                   ", d-1=", MetaPhysicL::raw_value(d)-1, ", S=", MetaPhysicL::raw_value(S));
  const auto Finv = F.inverse();
  const ADReal logJ=logVolumeFromGradient(H);
  _J[_qp] = J; _Finv[_qp] = Finv;
  const ADReal pw = _pw[_qp] + _pw_enrichment[_qp];
  // eq:crack-capillary: gamma(S,d) = c(d) S^2/2 interpolated with the coupling function m.
  const Real cap_jump=_crack_capillary_curvature-_capillary_curvature;
  const ADReal cap=_capillary_curvature+cap_jump*d*d*(3-2*d), cap_d=cap_jump*6*d*(1-d);
  const ADReal gamma_w = _capillary_offset - cap*S*S/2;
  const ADReal gamma_g = gamma_w + cap*S;
  const ADReal pE = pw - gamma_w, pg = pw + gamma_g - gamma_w;
  _pE[_qp]=pE; _pg[_qp]=pg; _pw_property[_qp]=pw;
  const auto gradS = _sg_gradient[_qp] + _sg_enrichment_gradient[_qp];
  const auto gradpE = _pw_gradient[_qp] + _pw_enrichment_gradient[_qp] +
                      gradS * (cap*S) + _d_gradient[_qp] * (cap_d*S*S/2);
  const auto spatial = Finv.transpose() * _d_gradient[_qp];
  const ADReal grad_squared = spatial*spatial;
  ADRealVectorValue grad_logJ, grad_spatial_squared;
  if (_compute_fraction_gradients)
  for (unsigned k = 0; k < 3; ++k)
  {
    ADRankTwoTensor dF;
    for (unsigned i=0;i<_u_hessian.size();++i)
      for (unsigned j=0;j<3;++j) dF(i,j)=(*_u_hessian[i])[_qp](j,k);
    grad_logJ(k)=(Finv*dF).trace();
    ADRealVectorValue dd;
    for (unsigned j=0;j<3;++j) dd(j)=(*_d_hessian)[_qp](j,k);
    const auto d_spatial=Finv.transpose()*(dd-dF.transpose()*spatial);
    grad_spatial_squared(k)=2*(spatial*d_spatial);
  }
  const ADReal chi=d*d*(3-2*d), chi_d=6*d*(1-d);
  const bool storage_step=_fe_problem.isTransient() && !_initializing_storage && _dt>0;
  RankTwoTensor oldF=RankTwoTensor::Identity();
  ADReal delta_pore_volume=0, delta_logJ=0, delta_damage=0, delta_chi=0, delta_S=0, delta_pw=0;
  Real old_damage=0, old_S=0, old_pw=0, old_logJ=0, old_cap=_capillary_curvature;
  RealVectorValue old_spatial;
  ADRealVectorValue delta_spatial;
  if (storage_step)
  {
    oldF+=_old_storage_u_gradient[_qp];
    const auto delta_H=H-_old_storage_u_gradient[_qp];
    const auto old_cofactor=cofactor(oldF);
    const auto delta_cofactor=cofactor(delta_H);
    ADReal delta_J=delta_H.det();
    for (unsigned i=0;i<3;++i)
      for (unsigned j=0;j<3;++j)
        delta_J+=old_cofactor(i,j)*delta_H(i,j)+delta_cofactor(i,j)*oldF(i,j);
    delta_pore_volume=delta_J;
    old_logJ=logVolumeFromGradient(_old_storage_u_gradient[_qp]);
    const ADReal relative_delta_J=delta_J/oldF.det();
    // A large contraction can round delta_J/J_old to -1 at positive J.
    delta_logJ=std::abs(MetaPhysicL::raw_value(relative_delta_J))<.5 ?
        log1p(relative_delta_J) : logJ-old_logJ;
    old_damage=(*_old_storage_values[0])[_qp];
    old_pw=(*_old_storage_values[1])[_qp]+(*_old_storage_values[2])[_qp];
    old_S=(*_old_storage_values[3])[_qp]+(*_old_storage_values[4])[_qp];
    delta_damage=d-old_damage;
    delta_chi=delta_damage*(3*(d+old_damage)-2*(d*d+d*old_damage+old_damage*old_damage));
    old_cap=_capillary_curvature+cap_jump*old_damage*old_damage*(3-2*old_damage);
    delta_pw=(_pw[_qp]-(*_old_storage_values[1])[_qp])+(_pw_enrichment[_qp]-(*_old_storage_values[2])[_qp]);
    delta_S=(_sg[_qp]-(*_old_storage_values[3])[_qp])+(_sg_enrichment[_qp]-(*_old_storage_values[4])[_qp]);
    old_spatial=oldF.inverse().transpose()*_old_storage_damage_gradient[_qp];
    delta_spatial=Finv.transpose()*(_d_gradient[_qp]-_old_storage_damage_gradient[_qp]-delta_H.transpose()*old_spatial);
  }
  ADReal pore=1, intact_weight=0, remaining_weight=0;
  ADRealVectorValue grad_pore, spatial_micro;
  // Flow-only prescribed states need the mineral and storage laws but have
  // no consumer of the drained elastic energy, stress or damage tangent.
  // Stateful initialization has no complete active-consumer list yet.
  bool elastic_needed = _initializing_storage || isPropertyActive(_P.id()) ||
                        isPropertyActive(_energy.id()) ||
                        isPropertyActive(_damage_force.id());
  for (const auto * component : _piola_components)
    elastic_needed = elastic_needed || isPropertyActive(component->id());
  _P[_qp].zero(); _energy[_qp]=0; _damage_force[_qp]=0;
  for (unsigned s=0;s<1;++s)
  {
    (*_solid_fraction[s])[_qp]=0; (*_solid_mass[s])[_qp]=0; (*_mineral_volume[s])[_qp]=1;
    (*_storage_log_mineral[s])[_qp]=0;
    // eq:ct-reference-mass fixes the transported solid mass.
    const ADReal mass=_phi0[s]*_rho0[s];
    const ADReal h=_Gc[s]*(d*d/_ell[s]+_ell[s]*grad_squared)/2;
    ADRealVectorValue grad_h;
    if (_compute_fraction_gradients)
      grad_h=(_d_gradient[_qp]*(d/_ell[s])+
              grad_spatial_squared*(_ell[s]/2))*_Gc[s];
    const Real compression=(_phi0[s]-_K[s]/_Ks[s])/_Ks[s];
    // eq:ct-damaged-grain-compliance. The strain coefficient x is unchanged.
    const Real damaged_compliance=_phi0[s]*_beta_s;
    const ADReal c=compression*(1-chi)+damaged_compliance*chi, x=(_K[s]/_Ks[s])*(1-chi);
    const ADReal c_d=(damaged_compliance-compression)*chi_d, x_d=-(_K[s]/_Ks[s])*chi_d;
    const ADReal z=mineralLogVolume(_phi0[s],c*(pE+h),x*logJ), r=exp(z);
    (*_storage_log_mineral[s])[_qp]=MetaPhysicL::raw_value(z);
    if (storage_step)
    {
      const Real old_mass=_phi0[s]*_rho0[s];
      const Real old_z=(*_old_storage_log_mineral[s])[_qp], old_r=std::exp(old_z);
      const Real old_h=_Gc[s]*(old_damage*old_damage/_ell[s]+_ell[s]*(old_spatial*old_spatial))/2;
      const Real old_pE=old_pw-_capillary_offset+old_cap*old_S*old_S/2;
      const ADReal delta_h=_Gc[s]*(delta_damage*(d+old_damage)/_ell[s]+
                                  _ell[s]*((spatial+old_spatial)*delta_spatial))/2;
      // Exact product increment of c(d) S^2/2; delta_chi = m(d) - m(d_old).
      const ADReal delta_pE=delta_pw+cap_jump*delta_chi*(S*S+old_S*old_S)/4+
                            (cap+old_cap)*(S+old_S)*delta_S/4;
      const ADReal delta_c=(damaged_compliance-compression)*delta_chi, delta_x=-(_K[s]/_Ks[s])*delta_chi;
      const ADReal delta_b=c*(delta_pE+delta_h)+delta_c*(old_pE+old_h);
      ADReal delta_z=z-old_z;
      // The incremental equation retains small changes; its large negative
      // roots instead suffer cancellation between B*expm1(delta_z) and D.
      if (std::abs(MetaPhysicL::raw_value(delta_z))<.125)
        delta_z=mineralLogIncrement(_phi0[s],c*(pE+h)*old_r,
            x*delta_logJ+delta_x*old_logJ-delta_b*old_r);
      delta_pore_volume-=old_mass*old_r*expm1(delta_z)/_rho0[s];
    }
    const ADReal phi=mass*r/(J*_rho0[s]), factor=mass/(_phi0[s]*_rho0[s]);
    const auto local = elastic_needed ? elastic(H,d,_G[s],_K[s],_shape[s]) :
        ElasticAD{ADReal(0),ADReal(0),ADRankTwoTensor()};
    const ADReal Pvol=(pE+h)*r;
    _P[_qp] += (local.piola + Finv.transpose()*(Pvol*x))*factor;
    _energy[_qp] += factor*(local.energy+c*Pvol*Pvol/2)+J*phi*h;
    _damage_force[_qp] += factor*(local.damage+Pvol*x_d*logJ-Pvol*Pvol*c_d/2)+
                              J*phi*_Gc[s]*d/_ell[s];
    spatial_micro += spatial*(phi*_Gc[s]*_ell[s]);
    if (_compute_fraction_gradients)
    {
      const auto grad_z=(grad_logJ*x+_d_gradient[_qp]*(x_d*logJ-r*c_d*(pE+h))-
                         (gradpE+grad_h)*(r*c))/(_phi0[s]+c*(pE+h)*r);
      grad_pore-=(grad_z-grad_logJ)*phi;
    }
    pore-=phi;
    (*_solid_fraction[s])[_qp]=phi; (*_mineral_volume[s])[_qp]=r; (*_solid_mass[s])[_qp]=mass;
    const ADReal g=-_shape[s]*expm1(std::log((_shape[s]-1)/_shape[s])*(1-d)*(1-d));
    const ADReal stiffness=mass/(J*_phi0[s]*_rho0[s])*_G[s];
    intact_weight+=stiffness; remaining_weight+=stiffness*g;
  }
  if (!(pore>0 && pore<=1))
    mooseException("Reference mineral state leaves inadmissible pore volume: phi=",
                   MetaPhysicL::raw_value(pore), ", J=", MetaPhysicL::raw_value(J),
                   ", d=", MetaPhysicL::raw_value(d), ", p=", MetaPhysicL::raw_value(pE));
  _P[_qp] -= (ADRankTwoTensor::outerProduct(spatial,spatial_micro)+I*pE)*Finv.transpose()*J;
  _microstress[_qp]=Finv*spatial_micro*J;
  if (_flow_drag_exponent)
  {
    const ADReal intact=d<1 ? ADReal(1-d) : ADReal(0);
    _drag_weight[_qp]=pow(intact, static_cast<Real>(_flow_drag_exponent));
    _shear_weight[_qp]=d*d;
  }
  else
  {
    _drag_weight[_qp]=intact_weight>0 ? remaining_weight/intact_weight : ADReal(0);
    _shear_weight[_qp]=1-_drag_weight[_qp];
  }
  _gas_fraction[_qp]=pore*S; _water_fraction[_qp]=pore*(1-S);
  _gas_gradient[_qp].zero(); _water_gradient[_qp].zero();
  if (_compute_fraction_gradients)
  {
    _gas_gradient[_qp]=grad_pore*S+gradS*pore;
    _water_gradient[_qp]=grad_pore-_gas_gradient[_qp];
  }
  std::array<ADReal,2> rho;
  for (unsigned f=0;f<2;++f)
  {
    const ADReal pressure=f==0 ? pg : pw;
    rho[f]=_rho0[f+1]*(_fluid_bulk[f]>0 ? 1+pressure/_fluid_bulk[f] : ADReal(1));
    if (!(rho[f]>0)) mooseException("Fluid pressure gives nonpositive intrinsic density.");
    const ADReal phi=f==0 ? _gas_fraction[_qp] : _water_fraction[_qp];
    if (_fluid_bulk[f]>0)
    {
      const ADReal ratio=rho[f]/_rho0[f+1];
      _energy[_qp]+=J*phi*ratio*_fluid_bulk[f]*(log(ratio)+1/ratio-1);
    }
  }
  _energy[_qp]+=J*pore*(_capillary_offset+cap*S*S/2);
  // eq:crack-capillary-force: the crack-dependent interfacial energy at fixed fractions.
  _damage_force[_qp]+=J*pore*cap_d*S*S/2;
  _gas_mass[_qp]=J*_gas_fraction[_qp]*rho[0]; _water_mass[_qp]=J*_water_fraction[_qp]*rho[1];
  _gas_rate[_qp]=0; _water_rate[_qp]=0;
  if (storage_step)
    for (unsigned f=0;f<2;++f)
    {
      const Real old_pressure=f==0 ? old_pw+old_cap*old_S : old_pw;
      const Real old_density=_rho0[f+1]*(_fluid_bulk[f]>0 ? 1+old_pressure/_fluid_bulk[f] : 1.);
      const Real old_fraction=f==0 ? old_S : 1-old_S;
      const ADReal fraction=f==0 ? S : 1-S, delta_fraction=f==0 ? delta_S : -delta_S;
      const ADReal delta_pressure=f==0 ? delta_pw+cap_jump*delta_chi*(S+old_S)/2+(cap+old_cap)*delta_S/2 : delta_pw;
      const ADReal delta_density=_fluid_bulk[f]>0 ? _rho0[f+1]*delta_pressure/_fluid_bulk[f] : ADReal(0);
      const ADReal rate=(old_fraction*old_density*delta_pore_volume+
          J*pore*old_density*delta_fraction+J*pore*fraction*delta_density)/_dt;
      (f==0 ? _gas_rate[_qp] : _water_rate[_qp])=rate;
    }
  _storage_u_gradient[_qp]=MetaPhysicL::raw_value(H);
  _storage_damage_gradient[_qp]=MetaPhysicL::raw_value(_d_gradient[_qp]);
  const std::array<ADReal,5> storage_values={{d,_pw[_qp],_pw_enrichment[_qp],_sg[_qp],_sg_enrichment[_qp]}};
  for (unsigned i=0;i<storage_values.size();++i)
    (*_storage_values[i])[_qp]=MetaPhysicL::raw_value(storage_values[i]);
  for (unsigned i=0;i<3;++i)
    for (unsigned j=0;j<3;++j)
      (*_piola_components[3*i+j])[_qp]=_P[_qp](i,j);
}
