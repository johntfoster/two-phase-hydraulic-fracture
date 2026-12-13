// SPDX-License-Identifier: Apache-2.0
// FE data-registration diagnostic; this supplies no physical residual.
#include "libmesh/libmesh.h"
#include "libmesh/elem.h"
#include "libmesh/node.h"
#include "libmesh/fe_base.h"
#include "libmesh/quadrature_gauss.h"
#include <iostream>
#include <string>

int main(int argc, char ** argv)
{
  using namespace libMesh;
  LibMeshInit init(argc, argv);
  const bool early = argc == 2 && std::string(argv[1]) == "early";
  if (!early && !(argc == 2 && std::string(argv[1]) == "late"))
    return 2;
  for (const bool curved : {false, true})
  {
    auto elem = Elem::build(EDGE3);
    auto a = Node::build(Point(0., 0., 0.), 0);
    auto b = Node::build(Point(1., 0., 0.), 1);
    auto c = Node::build(Point(.5, curved ? .03 : 0., 0.), 2);
    elem->set_node(0) = a.get();
    elem->set_node(1) = b.get();
    elem->set_node(2) = c.get();
    auto fe = FEBase::build(1, FEType(SECOND, LAGRANGE));
    QGauss rule(1, NINTH);
    fe->attach_quadrature_rule(&rule);
    fe->get_phi();
    fe->get_dphi();
    fe->get_xyz();
    fe->get_JxW();
    if (early)
      fe->get_d2phi();
    std::cout << "before first mapping, curved=" << curved << std::endl;
    fe->reinit(elem.get());
    std::cout << "after first mapping" << std::endl;
    // This deliberately violates the libMesh prerequest rule in the negative control.
    fe->get_d2phi();
    std::cout << "before second mapping" << std::endl;
    fe->reinit(elem.get());
    std::cout << "after second mapping" << std::endl;
  }
}
