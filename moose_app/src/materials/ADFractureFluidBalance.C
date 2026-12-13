// SPDX-License-Identifier: Apache-2.0
#include "ADFractureFluidBalance.h"
#include "FEProblemBase.h"

registerMooseObject("FourPhaseFractureApp", ADFractureFluidBalance);

InputParameters
ADFractureFluidBalance::validParams()
{
  auto params = Material::validParams();
  params.addClassDescription("Pulls back one phase's mass flux, inertia, and Brinkman stress.");
  params.addRequiredParam<MooseEnum>("phase", MooseEnum("g w"), "Mobile phase.");
  params.addRequiredCoupledVar("velocity", "Fluid velocity components or, in flux form, "
                              "spatial relative volume flux components.");
  params.addRequiredCoupledVar("solid_velocity", "Solid velocity components, or displacement when eliminating the velocity.");
  params.addParam<bool>("solid_velocity_from_displacement", false, "Use the backward Euler displacement rate as skeleton velocity in a transient quasistatic calculation.");
  params.addCoupledVar("mass", "Fluid mass per unit reference volume.");
  params.addParam<MaterialPropertyName>("mass_property", "Reconstructed fluid reference mass.");
  params.addCoupledVar("fraction", "Current fluid volume fraction.");
  params.addParam<MaterialPropertyName>("fraction_property", "Reconstructed current fluid fraction.");
  params.addParam<MaterialPropertyName>("fraction_gradient_property",
                                        "Reference gradient of the reconstructed fluid fraction.");
  params.addParam<MaterialPropertyName>("pressure_gradient_property",
      "Reference phase-pressure gradient for the integrated-by-parts intrinsic-velocity pressure work. Pair with pressure-jump faces and exterior pressure work.");
  params.addCoupledVar("pressure", "Intrinsic fluid pressure.");
  params.addParam<MaterialPropertyName>("pressure_property", "Reconstructed intrinsic pressure.");
  params.addParam<MaterialPropertyName>("drag_weight", "fracture_drag_weight", "Constituent reference-energy drag weight.");
  params.addParam<MaterialPropertyName>("shear_weight", "fracture_shear_weight", "Constituent reference-energy shear weight.");
  params.addRequiredCoupledVar("damage", "Crack field, zero in intact material.");
  params.addRequiredRangeCheckedParam<Real>("viscosity", "viscosity > 0", "Dynamic viscosity.");
  params.addRequiredRangeCheckedParam<Real>(
      "permeability", "permeability > 0", "Isotropic intrinsic matrix permeability.");
  params.addParam<MaterialPropertyName>(
      "relative_permeability", "Positive phase relative permeability multiplying matrix permeability.");
  params.addParam<bool>("include_inertia", true, "Include local and convective fluid inertia.");
  params.addParam<bool>("relative_volume_flux_form", false,
                        "Test the quasistatic balance in the spatial relative volume flux.");
  params.addParam<MooseEnum>(
      "brinkman_shear",
      MooseEnum("intrinsic_newtonian wilson_landis_flux_gradient", "intrinsic_newtonian"),
      "Phase-volume-weighted intrinsic Newtonian shear or the matched Wilson–Landis flux gradient.");
  params.addParam<RealVectorValue>("body_acceleration", RealVectorValue(), "Spatial body force per mass.");
  params.addParam<MooseEnum>(
      "wilson_landis_trace_form",
      MooseEnum("legacy_deviatoric printed_one_third", "legacy_deviatoric"),
      "Legacy deviatoric stress or the one-third trace subtraction printed in Wilson–Landis Eq. (2.60).");
  params.addParam<RealVectorValue>("mean_pressure_gradient", RealVectorValue(),
                                  "Imposed spatial gradient added to a periodic pressure field.");
  params.addParam<Real>(
      "minimum_open_stretch", 0,
      "If nonzero, multiply the shear viscosity by the Wilson–Landis element-opening factor (a "
      "discretization correction for sub-element openings), using the supplied normal stretch.");
  params.addParam<unsigned int>(
      "wilson_landis_drag_exponent", 0,
      "Use Wilson–Landis Eq. (2.62) with the supplied positive Darcy exponent; zero uses the "
      "constituent shear-based weights.");
  params.addParam<MaterialPropertyName>("apparent_viscosity_stretch", "fracture_J",
                                        "Normal stretch used in apparent viscosity scaling.");
  params.addParam<MaterialPropertyName>(
      "aperture_solid_fraction", "fracture_solid_fraction",
      "Solid fraction; with the intrinsic closure the element-opening factor is weighted by the "
      "total fluid fraction 1 - phi_s, so each phase recovers the saturation-weighted slit law.");
  params.addParam<MooseEnum>(
      "slit_layer", MooseEnum("none wall core", "none"),
      "eq:slit-relperm. Layer this phase occupies in stratified two-phase slit flow: the wetting "
      "phase along the walls, the other in the core. The shear viscosity is multiplied by S/k_F(S) so "
      "that the crack flow is k_F(S) w^3/(12 mu); none keeps k_F = S.");
  params.addParam<MaterialPropertyName>("other_fraction", "Volume fraction of the other fluid phase.");
  params.addParam<Real>("other_viscosity", 0, "Viscosity of the other fluid phase.");
  params.addRangeCheckedParam<Real>("slit_permeability_floor", 1e-4, "slit_permeability_floor > 0",
                                    "Floor added to k_F in the shear multiplier S/(k_F + floor).");
  params.addParam<bool>("smooth_viscosity_scaling", false,
                        "Use the smooth apparent viscosity from Wilson–Landis Appendix C.");
  params.addParam<bool>(
      "element_mean_fraction", false,
      "With the element-opening correction, use the element-mean phase and fluid fractions in the "
      "shear closure, so that each cracked element acts as one slit of opening (lambda - 1) h "
      "whatever the distribution of that opening inside the element.");
  return params;
}

ADFractureFluidBalance::ADFractureFluidBalance(const InputParameters & parameters)
  : Material(parameters),
    _relative_volume_flux_form(getParam<bool>("relative_volume_flux_form")),
    _matched_flux_shear(getParam<MooseEnum>("brinkman_shear") == "wilson_landis_flux_gradient"),
    _solid_velocity_from_displacement(getParam<bool>("solid_velocity_from_displacement")),
    _printed_trace(getParam<MooseEnum>("wilson_landis_trace_form") == "printed_one_third"),
    _velocity(adCoupledValues("velocity")),
    _solid_velocity(_solid_velocity_from_displacement ? adCoupledDots("solid_velocity") : adCoupledValues("solid_velocity")),
    _velocity_rate(!_relative_volume_flux_form && _fe_problem.isTransient() &&
                           getParam<bool>("include_inertia")
                       ? adCoupledDots("velocity")
                       : std::vector<const ADVariableValue *>()),
    _velocity_gradient(adCoupledGradients("velocity")),
    _solid_velocity_gradient([&]() {
      std::vector<const ADVariableGradient *> gradients;
      if (_relative_volume_flux_form)
        for (unsigned i=0; i<coupledComponents("solid_velocity"); ++i)
          gradients.push_back(_solid_velocity_from_displacement ? &adCoupledGradientDot("solid_velocity",i)
                                                                : &adCoupledGradient("solid_velocity",i));
      return gradients;
    }()),
    _mass(isParamSetByUser("mass") ? &adCoupledValue("mass") : nullptr),
    _mass_property(isParamValid("mass_property") ? &getADMaterialProperty<Real>("mass_property")
                                                 : nullptr),
    _fraction(isParamSetByUser("fraction") ? &adCoupledValue("fraction") : nullptr),
    _fraction_property(isParamValid("fraction_property")
                           ? &getADMaterialProperty<Real>("fraction_property")
                           : nullptr),
    _fraction_gradient(_fraction && (!_matched_flux_shear || !_relative_volume_flux_form)
                           ? &adCoupledGradient("fraction")
                           : nullptr),
    _fraction_gradient_property(isParamValid("fraction_gradient_property")
                                    ? &getADMaterialProperty<RealVectorValue>("fraction_gradient_property")
                                    : nullptr),
    _pressure_gradient_property(isParamValid("pressure_gradient_property")
                                    ? &getADMaterialProperty<RealVectorValue>("pressure_gradient_property")
                                    : nullptr),
    _pressure(isCoupled("pressure") ? &adCoupledValue("pressure") : nullptr),
    _pressure_property(isParamValid("pressure_property")
                           ? &getADMaterialProperty<Real>("pressure_property")
                           : nullptr),
    _damage(adCoupledValue("damage")),
    _drag_weight_property(getADMaterialProperty<Real>("drag_weight")),
    _shear_weight_property(getADMaterialProperty<Real>("shear_weight")),
    _jacobian(getADMaterialProperty<Real>("fracture_J")),
    _inverse_deformation(getADMaterialProperty<RankTwoTensor>("fracture_F_inverse")),
    _apparent_viscosity_stretch(getADMaterialProperty<Real>("apparent_viscosity_stretch")),
    _aperture_solid_fraction(
        getParam<Real>("minimum_open_stretch") &&
                getParam<MooseEnum>("brinkman_shear") != "wilson_landis_flux_gradient"
            ? &getADMaterialProperty<Real>("aperture_solid_fraction")
            : nullptr),
    _relative_permeability(isParamValid("relative_permeability")
                               ? &getADMaterialProperty<Real>("relative_permeability")
                               : nullptr),
    _slit_layer(getParam<MooseEnum>("slit_layer")),
    _other_fraction(_slit_layer != "none" ? &getADMaterialProperty<Real>("other_fraction") : nullptr),
    _other_viscosity(getParam<Real>("other_viscosity")),
    _slit_floor(getParam<Real>("slit_permeability_floor")),
    _viscosity(getParam<Real>("viscosity")),
    _permeability(getParam<Real>("permeability")),
    _minimum_open_stretch(getParam<Real>("minimum_open_stretch")),
    _wilson_landis_drag_exponent(getParam<unsigned int>("wilson_landis_drag_exponent")),
    _include_inertia(getParam<bool>("include_inertia")),
    _smooth_viscosity_scaling(getParam<bool>("smooth_viscosity_scaling")),
    _element_mean_fraction(getParam<bool>("element_mean_fraction")),
    _body_acceleration(getParam<RealVectorValue>("body_acceleration")),
    _mean_pressure_gradient(getParam<RealVectorValue>("mean_pressure_gradient")),
    _mass_gradient_coefficient(declareADProperty<RealVectorValue>(
        "fracture_mass_gradient_" + static_cast<std::string>(getParam<MooseEnum>("phase")))),
    _volume_gradient_coefficient(declareADProperty<RealVectorValue>(
        "fracture_volume_gradient_" + static_cast<std::string>(getParam<MooseEnum>("phase")))),
    _intrinsic_density(declareADProperty<Real>(
        "fracture_intrinsic_density_" + static_cast<std::string>(getParam<MooseEnum>("phase")))),
    _inertia_and_body(declareADProperty<RealVectorValue>(
        "fracture_inertia_body_" + static_cast<std::string>(getParam<MooseEnum>("phase")))),
    _viscous_piola(declareADProperty<RankTwoTensor>(
        "fracture_viscous_piola_" + static_cast<std::string>(getParam<MooseEnum>("phase")))),
    _viscous_dissipation(declareADProperty<Real>(
        "fracture_viscous_dissipation_" + static_cast<std::string>(getParam<MooseEnum>("phase")))),
    _flow_drag_coefficient(declareADProperty<Real>("fracture_flow_drag_coefficient_" + static_cast<std::string>(getParam<MooseEnum>("phase")))),
    _flow_shear_coefficient(declareADProperty<Real>("fracture_flow_shear_coefficient_" + static_cast<std::string>(getParam<MooseEnum>("phase")))),
    _effective_viscosity(declareADProperty<Real>("fracture_flow_viscosity_" + static_cast<std::string>(getParam<MooseEnum>("phase")))),
    _flow_bulk_coefficient(declareADProperty<Real>("fracture_flow_bulk_coefficient_" + static_cast<std::string>(getParam<MooseEnum>("phase"))))
{
  if (_printed_trace && !_matched_flux_shear)
    paramError("wilson_landis_trace_form", "The printed trace option requires wilson_landis_flux_gradient.");
  if (_solid_velocity_from_displacement && (!_fe_problem.isTransient() || _include_inertia))
    paramError("solid_velocity_from_displacement", "Eliminate skeleton velocity only in a transient quasistatic calculation.");
  if (static_cast<bool>(_mass) == static_cast<bool>(_mass_property))
    paramError("mass", "Supply exactly one of mass and mass_property.");
  if (static_cast<bool>(_fraction) == static_cast<bool>(_fraction_property))
    paramError("fraction", "Supply exactly one of fraction and fraction_property.");
  if (_fraction_gradient_property && !_fraction_property)
    paramError("fraction_gradient_property", "Supply a reconstructed fraction with its gradient.");
  if (_pressure_gradient_property && (_relative_volume_flux_form || _matched_flux_shear))
    paramError("pressure_gradient_property", "Use only intrinsic velocity with intrinsic Newtonian shear.");
  if (_pressure_gradient_property && _fraction_gradient_property)
    paramError("fraction_gradient_property", "Omit this unused property in the reference pressure-gradient form.");
  if (_fraction_property && !_fraction_gradient_property && !_pressure_gradient_property &&
      (!_matched_flux_shear || !_relative_volume_flux_form))
    paramError("fraction_gradient_property", "This momentum form needs the reconstructed fraction gradient.");
  if (static_cast<bool>(_pressure) == static_cast<bool>(_pressure_property))
    paramError("pressure", "Supply exactly one of pressure and pressure_property.");

  if (_relative_volume_flux_form && _include_inertia)
    paramError("include_inertia", "The relative volume flux form uses quasistatic fluid momentum.");

  if (_velocity.empty() || _velocity.size() > 3 || _velocity.size() != _solid_velocity.size())
    paramError("velocity", "Supply the same one to three components for both velocities.");

  if (_minimum_open_stretch != 0 && !(_minimum_open_stretch > 1))
    paramError("minimum_open_stretch", "Set zero or a stretch greater than one.");
  // The element-opening viscosity factor is a discretization correction for openings
  // narrower than an element. It may multiply either shear measure.

  if (_slit_layer != "none" && !(_other_viscosity > 0))
    paramError("other_viscosity", "Stratified slit flow needs the positive viscosity of the other phase.");
  if (_element_mean_fraction && !_minimum_open_stretch)
    paramError("element_mean_fraction", "This option requires a minimum open stretch.");
  if (_smooth_viscosity_scaling && !_minimum_open_stretch)
    paramError("smooth_viscosity_scaling", "This option requires a minimum open stretch.");

  const std::string phase = getParam<MooseEnum>("phase");
  for (unsigned int i = 0; i < _velocity.size(); ++i)
  {
    const auto suffix = phase + "_" + std::to_string(i);
    _momentum_local.push_back(&declareADProperty<Real>("fracture_momentum_local_" + suffix));
    _momentum_gradient.push_back(
        &declareADProperty<RealVectorValue>("fracture_momentum_gradient_" + suffix));
  }
}

void
ADFractureFluidBalance::computeProperties()
{
  if (_element_mean_fraction)
  {
    ADReal volume = 0, fraction = 0, fluid = 0;
    for (unsigned int qp = 0; qp < _qrule->n_points(); ++qp)
    {
      const Real weight = _JxW[qp] * _coord[qp];
      volume += weight;
      fraction += weight * (_fraction_property ? (*_fraction_property)[qp] : (*_fraction)[qp]);
      if (_aperture_solid_fraction)
        fluid += weight * (1 - (*_aperture_solid_fraction)[qp]);
    }
    _mean_fraction = fraction / volume;
    _mean_fluid_fraction = fluid / volume;
  }
  Material::computeProperties();
}

void
ADFractureFluidBalance::computeQpProperties()
{
  const auto & jacobian = _jacobian[_qp];
  const auto & inverse = _inverse_deformation[_qp];
  const ADReal phi = _fraction_property ? (*_fraction_property)[_qp] : (*_fraction)[_qp];
  const ADReal mass = _mass_property ? (*_mass_property)[_qp] : (*_mass)[_qp];
  const ADReal pressure = _pressure_property ? (*_pressure_property)[_qp] : (*_pressure)[_qp];
  ADRealVectorValue motion, acceleration;
  ADRankTwoTensor motion_gradient;
  ADRankTwoTensor skeleton_gradient;
  for (unsigned int i = 0; i < _velocity.size(); ++i)
  {
    motion(i) = (*_velocity[i])[_qp];
    if (!_relative_volume_flux_form)
      motion(i) -= (*_solid_velocity[i])[_qp];
    if (!_velocity_rate.empty())
      acceleration(i) = (*_velocity_rate[i])[_qp];
    for (unsigned int j = 0; j < 3; ++j)
    {
      motion_gradient(i, j) = (*_velocity_gradient[i])[_qp](j);
      if (_relative_volume_flux_form)
        skeleton_gradient(i, j) = (*_solid_velocity_gradient[i])[_qp](j);
    }
  }

  const auto spatial_motion_gradient = motion_gradient * inverse;
  if (_include_inertia)
    acceleration += spatial_motion_gradient * motion;
  _inertia_and_body[_qp] = (acceleration - _body_acceleration) * mass;
  // Closure fraction: local, or the element mean with element_mean_fraction. The intrinsic
  // density keeps the local fraction.
  const ADReal phi_shear = _element_mean_fraction ? _mean_fraction : phi;
  const auto relative_volume_flux = _relative_volume_flux_form ? motion : motion * phi_shear;
  const auto reference_volume_flux = inverse * relative_volume_flux * jacobian;
  _intrinsic_density[_qp] = mass / (jacobian * phi);
  _mass_gradient_coefficient[_qp] = reference_volume_flux * (-_intrinsic_density[_qp]);
  _volume_gradient_coefficient[_qp] = -reference_volume_flux;

  const ADReal damage = _damage[_qp];
  ADReal drag_weight = _drag_weight_property[_qp];
  ADReal shear_weight = _shear_weight_property[_qp];
  if (_wilson_landis_drag_exponent)
  {
    drag_weight = pow(1 - damage, static_cast<Real>(_wilson_landis_drag_exponent));
    shear_weight = damage * damage;
  }
  ADRealVectorValue fraction_gradient;
  if (_fraction_gradient_property)
    fraction_gradient = inverse.transpose() * (*_fraction_gradient_property)[_qp];
  else if (_fraction_gradient)
    fraction_gradient = inverse.transpose() * (*_fraction_gradient)[_qp];
  if (_element_mean_fraction)
    fraction_gradient = ADRealVectorValue();
  ADRankTwoTensor shear_gradient = spatial_motion_gradient;
  if (_relative_volume_flux_form)
  {
    const auto spatial_skeleton_gradient = skeleton_gradient * inverse;
    if (_matched_flux_shear)
      shear_gradient += spatial_skeleton_gradient * phi;
    else
      shear_gradient = spatial_skeleton_gradient + spatial_motion_gradient / phi_shear -
                       ADRankTwoTensor::outerProduct(motion / (phi_shear * phi_shear), fraction_gradient);
  }
  else if (_matched_flux_shear)
    shear_gradient = spatial_motion_gradient * phi_shear +
                     ADRankTwoTensor::outerProduct(motion, fraction_gradient);
  const auto deviatoric_rate =
      (shear_gradient + shear_gradient.transpose()).deviatoric() / 2.0;
  ADReal apparent_viscosity = _viscosity;
  if (_minimum_open_stretch)
  {
    const ADReal normal_stretch = _apparent_viscosity_stretch[_qp];
    const ADReal stretch = normal_stretch > _minimum_open_stretch ? normal_stretch : _minimum_open_stretch;
    ADReal scale = stretch / (stretch - 1);
    if (_smooth_viscosity_scaling && normal_stretch > 1)
    {
      const Real critical_opening = _minimum_open_stretch - 1;
      const ADReal opening = normal_stretch - 1;
      if (opening < 2 * critical_opening)
      {
        const ADReal squared_opening = opening * opening;
        scale = (squared_opening + 4 * _minimum_open_stretch * critical_opening) /
                (squared_opening + 4 * critical_opening * critical_opening);
      }
      else
        scale = normal_stretch / opening;
    }
    apparent_viscosity *= scale * scale * scale;
    // The cubic factor converts element-scale shear of the volume flux to slit
    // flow. The intrinsic closure shears the fluid velocity and weights both
    // pressure force and shear by the phase fraction. Weighting the factor by
    // the total fluid fraction gives each phase the slit flow S_f w^3/(12 mu_f).
    if (_aperture_solid_fraction)
      apparent_viscosity *= _element_mean_fraction ? _mean_fluid_fraction
                                                   : 1 - (*_aperture_solid_fraction)[_qp];
  }

  if (_other_fraction)
  {
    // eq:slit-relperm: two-layer Poiseuille flow, wetting phase on the walls.
    const ADReal total = phi + (*_other_fraction)[_qp];
    ADReal S = total > 0 ? phi / total : ADReal(0);
    if (S < 0) S = 0;
    if (S > 1) S = 1;
    const ADReal k = _slit_layer == "wall"
        ? S * S * (3 - S) / 2
        : S * S * S + 1.5 * (_viscosity / _other_viscosity) * S * (1 - S * S);
    apparent_viscosity *= (S + _slit_floor) / (k + _slit_floor);
  }
  auto viscous_stress_over_fraction = deviatoric_rate * (2 * shear_weight * apparent_viscosity);
  _viscous_dissipation[_qp] = viscous_stress_over_fraction.doubleContraction(deviatoric_rate);
  _flow_bulk_coefficient[_qp] = _printed_trace ? shear_weight * apparent_viscosity / 3. : ADReal(0.);
  if (_printed_trace)
  {
    const ADReal dilation = shear_gradient.trace();
    viscous_stress_over_fraction += ADRankTwoTensor::Identity() * (_flow_bulk_coefficient[_qp] * dilation);
    _viscous_dissipation[_qp] += _flow_bulk_coefficient[_qp] * dilation * dilation;
  }
  if (!_matched_flux_shear)
    _viscous_dissipation[_qp] *= phi_shear;
  _viscous_piola[_qp] = viscous_stress_over_fraction * inverse.transpose() * (jacobian * phi_shear);
  const ADReal gradient_pressure = _pressure_gradient_property ? ADReal(0) : pressure;
  const auto unit_fraction_piola =
      (viscous_stress_over_fraction - ADRankTwoTensor::Identity() * gradient_pressure) *
      inverse.transpose() * jacobian;
  const ADReal relative_permeability = _relative_permeability ? (*_relative_permeability)[_qp] : 1.;
  if (!(relative_permeability > 0))
    mooseException("The phase relative permeability must be positive. Element ", _current_elem->id(), ".");
  _flow_drag_coefficient[_qp] = drag_weight * _viscosity / (_permeability * relative_permeability);
  _flow_shear_coefficient[_qp] = shear_weight * apparent_viscosity;
  _effective_viscosity[_qp] = apparent_viscosity;
  const auto unit_fraction_momentum =
      relative_volume_flux * (drag_weight * _viscosity / (_permeability * relative_permeability)) +
      _mean_pressure_gradient;
  auto momentum_gradient = unit_fraction_piola;
  auto momentum_local = unit_fraction_momentum * jacobian;
  if (_relative_volume_flux_form)
  {
    momentum_local += _inertia_and_body[_qp] / phi;
    if (!_matched_flux_shear)
      momentum_local -= viscous_stress_over_fraction * fraction_gradient * (jacobian / phi_shear);
  }
  else
  {
    momentum_gradient *= phi_shear;
    ADRealVectorValue fraction_force;
    if (_pressure_gradient_property)
      fraction_force = (inverse.transpose() * (*_pressure_gradient_property)[_qp]) * phi_shear;
    else
    {
      fraction_force = -fraction_gradient * pressure;
      if (_matched_flux_shear)
        fraction_force += viscous_stress_over_fraction * fraction_gradient;
    }
    momentum_local = momentum_local * phi_shear + _inertia_and_body[_qp] + fraction_force * jacobian;
  }

  for (unsigned int i = 0; i < _velocity.size(); ++i)
  {
    (*_momentum_local[i])[_qp] = momentum_local(i);
    for (unsigned int j = 0; j < 3; ++j)
      (*_momentum_gradient[i])[_qp](j) = momentum_gradient(i, j);
  }
}
