// SPDX-License-Identifier: Apache-2.0
#pragma once

#include <array>
#include <cmath>
#include <limits>
#include <stdexcept>

// Local derivatives of the sole active energy. Global FE differentiation is
// performed by the material's spectral lift, not by differentiating eigenvectors.
namespace ReferenceDamage
{
template <unsigned N> struct Jet
{
  double value = 0;
  std::array<double, N> gradient{};
  std::array<std::array<double, N>, N> hessian{};
  Jet() = default;
  Jet(double x) : value(x) {}
  static Jet variable(double x, unsigned index)
  {
    Jet result(x);
    result.gradient.at(index) = 1;
    return result;
  }
};
template <unsigned N> Jet<N> operator+(const Jet<N> & a, const Jet<N> & b)
{
  Jet<N> r(a.value + b.value);
  for (unsigned i = 0; i < N; ++i)
  {
    r.gradient[i] = a.gradient[i] + b.gradient[i];
    for (unsigned j = 0; j < N; ++j)
      r.hessian[i][j] = a.hessian[i][j] + b.hessian[i][j];
  }
  return r;
}
template <unsigned N> Jet<N> operator-(const Jet<N> & a)
{
  Jet<N> r(-a.value);
  for (unsigned i = 0; i < N; ++i)
  {
    r.gradient[i] = -a.gradient[i];
    for (unsigned j = 0; j < N; ++j)
      r.hessian[i][j] = -a.hessian[i][j];
  }
  return r;
}
template <unsigned N> Jet<N> operator-(const Jet<N> & a, const Jet<N> & b)
{
  return a + (-b);
}
template <unsigned N> Jet<N> operator*(const Jet<N> & a, const Jet<N> & b)
{
  Jet<N> r(a.value * b.value);
  for (unsigned i = 0; i < N; ++i)
  {
    r.gradient[i] = a.gradient[i] * b.value + a.value * b.gradient[i];
    for (unsigned j = 0; j < N; ++j)
      r.hessian[i][j] = a.hessian[i][j] * b.value + a.value * b.hessian[i][j] +
                        a.gradient[i] * b.gradient[j] + b.gradient[i] * a.gradient[j];
  }
  return r;
}
template <unsigned N>
Jet<N> unary(const Jet<N> & a, double value, double first, double second)
{
  Jet<N> r(value);
  for (unsigned i = 0; i < N; ++i)
  {
    r.gradient[i] = first * a.gradient[i];
    for (unsigned j = 0; j < N; ++j)
      r.hessian[i][j] = first * a.hessian[i][j] + second * a.gradient[i] * a.gradient[j];
  }
  return r;
}
template <unsigned N> Jet<N> inverse(const Jet<N> & a)
{
  if (a.value == 0)
    throw std::domain_error("Zero local energy denominator");
  const double r = 1 / a.value;
  return unary(a, r, -r * r, 2 * r * r * r);
}
template <unsigned N> Jet<N> operator/(const Jet<N> & a, const Jet<N> & b)
{
  return a * inverse(b);
}
template <unsigned N> Jet<N> exp(const Jet<N> & a)
{
  const double e = std::exp(a.value);
  return unary(a, e, e, e);
}
template <unsigned N> Jet<N> expm1(const Jet<N> & a)
{
  const double e = std::exp(a.value);
  return unary(a, std::expm1(a.value), e, e);
}
template <unsigned N> Jet<N> expm1MinusLinear(const Jet<N> & a)
{
  const double x = a.value;
  const double first = std::expm1(x);
  // Evaluate the same exponential remainder without subtracting nearly
  // equal values. Its first derivative also needs expm1, rather than exp-1.
  const double value = std::abs(x) < 0.01
      ? x*x*(0.5+x*(1./6+x*(1./24+x*(1./120+x*(1./720+
          x*(1./5040+x*(1./40320+x/362880)))))))
      : first-x;
  return unary(a, value, first, std::exp(x));
}
template <unsigned N> Jet<N> signedSquare(const Jet<N> & a, bool positive)
{
  if (a.value == 0)
    // Symmetric semismooth Hessian of the squared signed part at its switch.
    // The positive and negative Hessians sum to the exact unsplit Hessian.
    return unary(a, 0, 0, 1);
  return ((a.value > 0) == positive) ? a * a : Jet<N>(0);
}
using EnergyJet = Jet<4>;

// Equations ct-reference-finite-split and ct-constituent-energy: the inputs
// e_i are principal logarithmic stretches; the last local coordinate is damage.
inline EnergyJet elastic(const std::array<double, 3> & principal_log_stretch,
                         double damage, double G, double K, double shape)
{
  constexpr double damage_roundoff = 32*std::numeric_limits<double>::epsilon();
  if (!(G > 0 && K >= 2 * G / 3 && shape > 1 && damage >= -damage_roundoff && damage <= 1+damage_roundoff))
    throw std::domain_error("Invalid reference damage material data/state");
  std::array<EnergyJet, 3> e;
  EnergyJet trace, norm, tensile, compressive, isochoric;
  for (unsigned i = 0; i < 3; ++i)
  {
    e[i] = EnergyJet::variable(principal_log_stretch[i], i);
    trace = trace + e[i];
    norm = norm + e[i] * e[i];
  }
  const EnergyJet d = EnergyJet::variable(damage, 3);
  const EnergyJet intact = EnergyJet(1) - d;
  const EnergyJet g = EnergyJet(shape) *
      (-expm1(EnergyJet(std::log((shape - 1) / shape)) * intact * intact));
  const EnergyJet lambda(K - 2 * G / 3);
  tensile = lambda * signedSquare(trace, true) / EnergyJet(2);
  compressive = lambda * signedSquare(trace, false) / EnergyJet(2);
  for (unsigned i = 0; i < 3; ++i)
  {
    tensile = tensile + EnergyJet(G) * signedSquare(e[i], true);
    compressive = compressive + EnergyJet(G) * signedSquare(e[i], false);
    const EnergyJet twice_deviator = EnergyJet(2) * (e[i] - trace / EnergyJet(3));
    isochoric = isochoric + expm1MinusLinear(twice_deviator);
  }
  // The reference neo-Hookean energy is evaluated without subtracting 3
  // from a nearly equal trace. This retains its exact value and derivatives.
  const EnergyJet drained = EnergyJet(G / 2) * isochoric + EnergyJet(K / 2) * trace * trace;
  const EnergyJet spectral = tensile + compressive;
  if (spectral.value < 1e-24 * (K + G))
    // At rotations the ratio has its quadratic constitutive limit. No
    // residual stiffness or separate small-strain material is introduced.
    return g * tensile + compressive;
  return drained * (g * tensile + compressive) / spectral;
}
} // namespace ReferenceDamage
