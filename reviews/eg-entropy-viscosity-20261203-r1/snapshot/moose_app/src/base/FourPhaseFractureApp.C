#include "FourPhaseFractureApp.h"
#include "Moose.h"
#include "AppFactory.h"
#include "ModulesApp.h"
#include "MooseSyntax.h"

InputParameters
FourPhaseFractureApp::validParams()
{
  InputParameters params = MooseApp::validParams();
  params.set<bool>("use_legacy_material_output") = false;
  params.set<bool>("use_legacy_initial_residual_evaluation_behavior") = false;
  return params;
}

FourPhaseFractureApp::FourPhaseFractureApp(InputParameters parameters) : MooseApp(parameters)
{
  FourPhaseFractureApp::registerAll(_factory, _action_factory, _syntax);
}

FourPhaseFractureApp::~FourPhaseFractureApp() {}

void
FourPhaseFractureApp::registerAll(Factory & f, ActionFactory & af, Syntax & syntax)
{
  ModulesApp::registerAllObjects<FourPhaseFractureApp>(f, af, syntax);
  Registry::registerObjectsTo(f, {"FourPhaseFractureApp"});
  Registry::registerActionsTo(af, {"FourPhaseFractureApp"});

  /* register custom execute flags, action syntax, etc. here */
}

void
FourPhaseFractureApp::registerApps()
{
  registerApp(FourPhaseFractureApp);
}

/***************************************************************************************************
 *********************** Dynamic Library Entry Points - DO NOT MODIFY ******************************
 **************************************************************************************************/
extern "C" void
FourPhaseFractureApp__registerAll(Factory & f, ActionFactory & af, Syntax & s)
{
  FourPhaseFractureApp::registerAll(f, af, s);
}
extern "C" void
FourPhaseFractureApp__registerApps()
{
  FourPhaseFractureApp::registerApps();
}
