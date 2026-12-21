#!/usr/bin/env bash
# Fill a WRITABLE copy of Autoware's model data, in $GOLFCART_DATA_PATH
# (data/autoware_data).
#
#   scripts/setup_autoware_data.sh [downloader args...]
#   scripts/setup_autoware_data.sh --only lidar_centerpoint
#
# Why this exists
# ---------------
# Autoware's launch files default `data_path` to $HOME/autoware_data, which is
# what its online documentation tells you to create. This deployment installs
# Autoware from Debian packages instead, so the packaged data (when installed
# at all) lives under /opt/autoware/<version>/data — owned by root, mode 0755.
#
# That breaks TensorRT. Every engine path is a parameter derived from the model
# directory, e.g.
#
#     encoder_engine_path: "$(var model_path)/pts_voxel_encoder_$(var model_name).engine"
#     model_path         = $(var data_path)/$(var node_name)
#
# so a node compiles its .onnx and then tries to write the .engine NEXT TO IT.
# In a root-owned directory that write fails:
#
#     [E] [TRT] Fail to open engine file
#     component_node failed: ... Failed to setup TensorRT engine
#
# and because the engine is written at the END of the build, the work is
# discarded and repeated on every launch.
#
# What this does
# --------------
# Runs the release's autoware-download-models
# (${GOLFCART_AUTOWARE_PREFIX}/bin/autoware-download-models), which fetches the
# models into $GOLFCART_DATA_PATH (data/autoware_data) as this user, verifies
# each against its sha256, and drops an engine whose .onnx it replaces.
# Arguments are passed through, so
#     ./scripts/setup_autoware_data.sh --only lidar_centerpoint
# fetches one model, and --list shows the rest. If the optional autoware-data
# debs are installed (offline machines), it links from <prefix>/data instead of
# downloading. The downloader stamps the directory with the release
# (.autoware-version) and refuses one stamped for another.
#
# Moving from an older layout (once per checkout, renames only, nothing is
# deleted, engines stay):
#   - data/autoware_data a symlink (the per-version scheme pointed it at
#     data/autoware_data-<ver>): the link is removed.
#   - data/autoware_data a directory stamped for another release, or unstamped
#     (1.5.0 before stamps): renamed to data/autoware_data-<that release>.
#   - then data/autoware_data-<this release>, if a per-version checkout left
#     one, is renamed to data/autoware_data.
#
# Idempotent: safe to re-run, and must be after an Autoware or JetPack upgrade,
# because engines are tied to the TensorRT version and the GPU.
set -euo pipefail

GOLFCART_REPO_ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
export GOLFCART_REPO_ROOT
# shellcheck source=scripts/autoware_version.sh
. "${GOLFCART_REPO_ROOT}/scripts/autoware_version.sh"

FARM="${GOLFCART_DATA_PATH}"
VER="${GOLFCART_AUTOWARE_VERSION}"
PREFIX="${GOLFCART_AUTOWARE_PREFIX}"

# ── From an older layout ─────────────────────────────────────────────────────
migrate_layout() {
    local data="${GOLFCART_REPO_ROOT}/data"
    # Only the default location; a GOLFCART_DATA_PATH set by hand is the user's.
    [ "${FARM}" = "${data}/autoware_data" ] || return 0
    if [ -L "${FARM}" ]; then
        echo "removing the per-version symlink data/autoware_data -> $(readlink "${FARM}")"
        rm -- "${FARM}"
    elif [ -d "${FARM}" ]; then
        local have=""
        [ -f "${FARM}/.autoware-version" ] && read -r have < "${FARM}/.autoware-version"
        if [ "${have}" != "${VER}" ]; then
            have="${have:-1.5.0}"
            local aside="${data}/autoware_data-${have}"
            if [ -e "${aside}" ]; then
                echo "ERROR: data/autoware_data holds Autoware ${have}'s models and" >&2
                echo "       data/autoware_data-${have} exists too; move one away by hand." >&2
                exit 1
            fi
            echo "moving Autoware ${have}'s models aside: data/autoware_data -> data/autoware_data-${have}"
            mv -T -- "${FARM}" "${aside}"
        fi
    fi
    if [ ! -e "${FARM}" ] && [ -d "${data}/autoware_data-${VER}" ]; then
        echo "moving data/autoware_data-${VER} -> data/autoware_data (models and engines kept)"
        mv -T -- "${data}/autoware_data-${VER}" "${FARM}"
    fi
}
migrate_layout

report_engines() {
    local engines
    engines=$(find "${FARM}/" -name '*.engine' -type f 2>/dev/null | wc -l)
    echo "engines already built: ${engines}"
    if [ "${engines}" -eq 0 ]; then
        echo
        echo "No TensorRT engines yet. Build them before the first drive:"
        echo "    just build-engines"
        echo "Otherwise the first launch compiles them inline — minutes per model,"
        echo "with perception unavailable until it finishes."
    fi
}

DOWNLOADER="${PREFIX}/bin/autoware-download-models"
if [ ! -x "${DOWNLOADER}" ]; then
    echo "ERROR: ${DOWNLOADER} not found." >&2
    echo "  Is Autoware ${VER} installed?  ./setup.sh --only autoware-debian" >&2
    exit 1
fi

args=(--dir "${FARM}")
if [ -d "${PREFIX}/data" ]; then
    # The optional autoware-data debs are installed: link, no network.
    args+=(--link-from "${PREFIX}/data")
fi
echo "autoware:   ${VER}"
echo "downloader: ${DOWNLOADER}"
echo "farm:       ${FARM}"
# The farm is golf-cart's data_path (args.py passes it), so the downloader's
# closing "launch with data_path:=" hint needs no action.
"${DOWNLOADER}" "${args[@]}" "$@"
report_engines
