#!/usr/bin/env bash
# Build this application against an already built, verified MOOSE checkout.
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
cd "$repo"
moose_rel=${MOOSE_FRAMEWORK_PATH:-.agent-runtime/moose}
case "$moose_rel" in /*) echo 'MOOSE_FRAMEWORK_PATH must be repository-relative' >&2; exit 2;; esac
moose_root="$repo/$moose_rel"
if [[ ! -f "$moose_root/framework/libmoose-opt.so.0" ]]; then
  echo 'Prebuilt MOOSE framework is required; run the shared setup/verification workflow first.' >&2
  exit 2
fi
# The shared binary can contain the framework builder's original source path.
# MOOSE searches the application's installed data location first.
if [[ ! -e share/moose/data ]]; then
  mkdir -p share/moose
  ln -s "../../$moose_rel/framework/data" share/moose/data
fi
args=(make -C "$repo/moose_app" -j2 BUILD_TEST_OBJECTS_LIB=no)
# Freeze external build products so an application build cannot relink shared libraries.
for file in framework/libmoose-opt.la framework/contrib/pcre/libpcre-opt.la framework/contrib/hit/libhit-opt.la modules/module_loader/lib/libmodule_loader_with-opt.la framework/include/base/MooseRevision.h framework/include/base/MooseConfig.h; do
  test -f "$moose_root/$file"
  args+=(-o "$moose_root/$file")
done
MOOSE_FRAMEWORK_PATH="$moose_rel" .agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- "${args[@]}" "$@"
