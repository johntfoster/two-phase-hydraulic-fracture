// SPDX-License-Identifier: Apache-2.0
#include "ReferenceDamageConstitutive.h"
#include <algorithm>
#include <iostream>

int main()
{
  double maximum_gradient = 0, maximum_hessian = 0;
  for (const auto & e : {std::array<double, 3>{.08, .03, .01},
                         std::array<double, 3>{-.08, -.03, -.01},
                         std::array<double, 3>{.08, -.05, .02},
                         std::array<double, 3>{.03, .03, -.02}})
    for (double d : {.0, .2, .65, 1.})
    {
      const auto base = ReferenceDamage::elastic(e, d, 3, 8, 1.01);
      for (unsigned i = 0; i < 4; ++i)
      {
        // Damage derivatives at endpoints use states inside the physical interval.
        if (i == 3 && (d == 0 || d == 1))
          continue;
        auto ep = e, em = e;
        double dp = d, dm = d;
        const double h = 1e-6;
        if (i < 3) { ep[i] += h; em[i] -= h; }
        else { dp += h; dm -= h; }
        const auto plus = ReferenceDamage::elastic(ep, dp, 3, 8, 1.01);
        const auto minus = ReferenceDamage::elastic(em, dm, 3, 8, 1.01);
        maximum_gradient = std::max(maximum_gradient,
            std::abs((plus.value - minus.value) / (2*h) - base.gradient[i]));
        for (unsigned j = 0; j < 4; ++j)
          maximum_hessian = std::max(maximum_hessian,
              std::abs((plus.gradient[j] - minus.gradient[j]) / (2*h) - base.hessian[j][i]));
      }
    }
  const auto zero = ReferenceDamage::elastic({0,0,0}, .3, 3, 8, 1.01);
  if (zero.value != 0 || maximum_gradient > 2e-7 || maximum_hessian > 2e-6)
    return 1;
  std::cout << "local gradient defect " << maximum_gradient
            << ", local Hessian defect " << maximum_hessian << '\n';
}
