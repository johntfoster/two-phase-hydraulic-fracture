// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "MooseTypes.h"
#include "RankTwoTensor.h"
namespace ReferenceEG
{
inline ADReal reservoirFlux(const ADRealVectorValue & negative_flux,const ADReal & pressure,
                           const ADRankTwoTensor & mobility,const ADRealVectorValue & normal,
                           Real length,Real penalty,Real reservoir_pressure)
{
 return -(negative_flux*normal)+penalty/length*(normal*(mobility*normal))*(pressure-reservoir_pressure);
}
}
