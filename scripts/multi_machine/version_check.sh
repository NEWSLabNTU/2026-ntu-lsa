#!/usr/bin/env bash
# version_check.sh - can this host run its checkout's Autoware release?
#
#   scripts/multi_machine/version_check.sh [EXPECTED]
#
# The release is the checkout's own (versions.yaml, via
# scripts/autoware_version.sh). `just up` runs this here and, through
# on_orin.sh, on the orin with the master's release as EXPECTED, before it
# starts anything: both hosts must run the same Autoware (DiagNodeStatus, which
# crosses the link, changes between releases), so a host that cannot run it, or
# whose checkout names another release, stops the start rather than leaving one
# side down.
#
# Checks: EXPECTED (if given) matches this checkout's release; the release is
# installed (<prefix>/setup.bash); install/ is built against it (the stamp
# `just build` writes). Prints one line per miss with its fix. Exit 0 ready,
# 1 not, 2 usage.
set -uo pipefail

EXPECTED="${1:-}"
if [ -n "${EXPECTED}" ] && ! [[ "${EXPECTED}" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
    echo "usage: $(basename "$0") [X.Y.Z]" >&2; exit 2
fi

REPO="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
GOLFCART_REPO_ROOT="${REPO}"
# shellcheck source=scripts/autoware_version.sh
. "${REPO}/scripts/autoware_version.sh" || exit 1
VER="${GOLFCART_AUTOWARE_VERSION}"
HOST="$(hostname)"
rc=0
if [ -n "${EXPECTED}" ] && [ "${EXPECTED}" != "${VER}" ]; then
    echo "${HOST}: this checkout runs Autoware ${VER}, the other host's runs ${EXPECTED}." >&2
    echo "${HOST}:   fix: check out the same commit on both hosts (git pull), then just build" >&2
    rc=1
fi
if [ ! -f "${GOLFCART_AUTOWARE_PREFIX}/setup.bash" ]; then
    echo "${HOST}: Autoware ${VER} is not installed (no ${GOLFCART_AUTOWARE_PREFIX}/setup.bash)." >&2
    echo "${HOST}:   fix: ./setup.sh --only autoware-debian" >&2
    rc=1
fi
if [ ! -f "${GOLFCART_INSTALL_DIR}/local_setup.bash" ]; then
    echo "${HOST}: this checkout is not built (no ${GOLFCART_INSTALL_DIR}/local_setup.bash)." >&2
    echo "${HOST}:   fix: just build" >&2
    rc=1
elif why=$(golfcart_workspace_stale); then
    echo "${HOST}: ${why}." >&2
    echo "${HOST}:   fix: just build --clean" >&2
    rc=1
fi
[ "${rc}" -eq 0 ] && echo "${HOST}: Autoware ${VER} ready"
exit "${rc}"
