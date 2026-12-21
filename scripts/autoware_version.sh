# shellcheck shell=bash
# autoware_version.sh - the Autoware release this checkout builds and runs.
#
# Sourced by scripts/env.sh, scripts/_env_guard.sh and scripts that need the
# paths without the whole environment. Needs GOLFCART_REPO_ROOT, or derives it.
: "${GOLFCART_REPO_ROOT:=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)}"

# The project binds to one Autoware release: autoware.version in versions.yaml,
# read here and nowhere else. Every other script takes it from these exports
# instead of writing a version or a /opt/autoware/<ver> path of its own.
#
#   GOLFCART_AUTOWARE_VERSION  e.g. 2.1.0
#   GOLFCART_AUTOWARE_PREFIX   /opt/autoware/<ver>
#   GOLFCART_AUTOWARE_SUFFIX   the apt package suffix, e.g. 2-1-0
#   GOLFCART_BUILD_DIR         <repo>/build
#   GOLFCART_INSTALL_DIR       <repo>/install
#   GOLFCART_DATA_PATH         <repo>/data/autoware_data (kept if set by hand)
#
# There is no override. A value already in the environment is replaced, so a
# shell or unit left over from before cannot steer a build or a launch onto a
# release the checkout does not name.
#
# The workspace records the release it was built against in
# install/.autoware-version (written by `just build`). golfcart_workspace_stale
# says whether install/ belongs to another release; `just build` refuses such a
# workspace and env.sh does not source it.
golfcart_resolve_autoware_version() {
    local root="${GOLFCART_REPO_ROOT}" ver=""
    if [ -f "${root}/versions.yaml" ]; then
        # The value of `version:` directly under the top-level `autoware:` key.
        ver=$(awk '
            /^[^[:space:]#]/ { in_aw = ($0 ~ /^autoware:[[:space:]]*(#.*)?$/); next }
            in_aw && /^  version:/ {
                sub(/^  version:[[:space:]]*/, ""); sub(/[[:space:]]*#.*$/, "")
                gsub(/["\047]/, ""); print; exit
            }' "${root}/versions.yaml")
    fi
    if ! [[ "${ver}" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
        echo "ERROR: no autoware.version (X.Y.Z) in ${root}/versions.yaml" >&2
        return 1
    fi
    GOLFCART_AUTOWARE_VERSION="${ver}"
    GOLFCART_AUTOWARE_PREFIX="/opt/autoware/${ver}"
    GOLFCART_AUTOWARE_SUFFIX="${ver//./-}"
    GOLFCART_BUILD_DIR="${root}/build"
    GOLFCART_INSTALL_DIR="${root}/install"
    # A GOLFCART_DATA_PATH carrying GOLFCART_DATA_PATH_FOR was derived by the
    # per-version scheme this replaced (data/autoware_data-<ver>); drop it.
    if [ -n "${GOLFCART_DATA_PATH_FOR:-}" ]; then
        unset GOLFCART_DATA_PATH GOLFCART_DATA_PATH_FOR
    fi
    GOLFCART_DATA_PATH="${GOLFCART_DATA_PATH:-${root}/data/autoware_data}"
    export GOLFCART_AUTOWARE_VERSION GOLFCART_AUTOWARE_PREFIX GOLFCART_AUTOWARE_SUFFIX \
           GOLFCART_BUILD_DIR GOLFCART_INSTALL_DIR GOLFCART_DATA_PATH
}

# Prints why install/ cannot be used with this release and returns 0, or
# returns 1 when it can (or does not exist yet). A workspace without the stamp
# predates it: built against whatever the shell held then, so it counts as stale.
golfcart_workspace_stale() {
    local stamp="${GOLFCART_INSTALL_DIR}/.autoware-version" have=""
    [ -d "${GOLFCART_INSTALL_DIR}" ] || return 1
    [ -f "${stamp}" ] && read -r have < "${stamp}"
    [ "${have}" = "${GOLFCART_AUTOWARE_VERSION}" ] && return 1
    echo "${GOLFCART_INSTALL_DIR} was built against Autoware ${have:-(unrecorded)}, not ${GOLFCART_AUTOWARE_VERSION}"
    return 0
}

golfcart_resolve_autoware_version
