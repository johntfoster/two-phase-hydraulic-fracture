#include "ReferenceDamageConstitutive.h"
#include <iostream>
#include <iomanip>
int main()
{
  std::cout << std::setprecision(17);
  for (double ratio : {-0.5, -0.9, -2.0, 0.5})
    for (double scale : {1e-4, 1e-6, 1e-8, 1e-10, 1e-11, 3e-12, 2e-12, 1e-12, 1e-13})
    {
      const auto r = ReferenceDamage::elastic({scale,ratio*scale,0.},.65,.375,.625,1.01);
      std::cout << ratio << ',' << scale << ',' << r.value << ',' << r.gradient[0] << ','
                << r.gradient[1] << ',' << r.hessian[0][0] << ',' << r.hessian[0][1] << ','
                << r.hessian[1][1] << '\n';
    }
}
