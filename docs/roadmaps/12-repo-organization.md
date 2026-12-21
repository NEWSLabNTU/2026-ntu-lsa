# Phase 12: Repository organization after the 2.1.0 move

Goal: a layout someone who knows Autoware can navigate without a guide, and no
ad hoc files. The project binds to Autoware 2.1.0 (versions.yaml, commit
9740d30), so the target is 2.1.0's own conventions as installed under
`/opt/autoware/2.1.0/share`, not older ones.

Inventory taken 2026-12-21 from `main` at 9740d30.

## The convention, as 2.1.0 ships it

- **One launch package per component, one config package per component.**
  `autoware_{localization,planning,perception,control,map}_launch` hold launch
  files only; `autoware_{...}_config` hold their parameters
  (`autoware_planning_config/config/preset/` included). Both sit in the
  launcher repository beside `autoware_launch`.
- **`autoware_launch` keeps the top level only**: `autoware.launch.xml`, the
  simulators, `launch/components/component_<name>.launch.xml`, `rviz/`, and
  config for what has no component package: `config/{system,vehicle,simulator}`.
- **Vehicle and sensor kit** are `<name>_vehicle_{description,launch}` and
  `<name>_sensor_kit_{description,launch}`, with per-vehicle calibration in
  `individual_params`.
- **Tools live in the package that uses them**, installed by CMake or
  setup.py, with a README per package. Repository-level tooling is the
  installer and container files (Autoware's `ansible/`, `docker/`).
- **Docs**: a README per package; the narrative documentation is one site
  arranged as installation, tutorials, how-to guides, design, reference,
  contributing.

## Where we stand

| Area | Already Autoware-shaped | Off |
|---|---|---|
| `src/` placement | launcher/, sensor_kit/, vehicle/, param/, sensor_component/external/, localization/, sensing/ | `vehicle/control_test` is a test tool; `system/golfcart_runtime` is a leftover checkout of a removed submodule (untracked, built anyway) |
| Launch layer | `golfcart_localization_config` is a 2.1.0-style config package | `golfcart_launch` holds 41 parameter files beside its 24 launch files: planning (`slow_indoor`, presets), perception presets, localization presets and node params (aruco, reflective_pose, rigloc, cuda_ndt). Component files keep 1.5.0 names (`tier4_<name>_component.launch.xml`) for 2.1.0 content |
| `scripts/` | env, build and multi-machine glue is repository infrastructure, like Autoware's `ansible/` | 193 files mixing that glue with ROS tools (map, rosbag, localization reports) that belong in packages; a launch file and two RViz configs outside any package (`scripts/check/`); about 20 files nothing references |
| `docs/` | | 157 files in roadmaps/design/guides/research/handover plus `superpowers/specs/`; the same topic in two or three places (sphere view, aruco, ZED, MRM, multi-machine); a pasted log (`error.log`); figures at the repository root |
| `config/` | one source of truth per concern | `ntu_initial_poses/` beside the newer `initial_poses/` |

## Phases

Each phase is one commit (or a short series), behaviour-neutral, and checked
before it lands. "Neutral" for the launch layer means `play_launch resolve`
gives the same node, parameter and remap sets for `@mingda-loop`, `@ntu-r01`,
the planning simulator and the logging simulators before and after.

### P1. Remove what nothing uses

Files no recipe, unit, script, launch file or current doc refers to (checked
by exact file name; the roadmaps, research notes and handovers that mention
some of them are history and keep the mention):

- `docs/error.log` (a pasted terminal log), `scripts/check/demo.webm` (6 MB)
- `scripts/setup-can.sh` (an older copy of `scripts/hardware/can/setup-can.sh`,
  which is the one setup runs)
- `scripts/build/` (package-deb.sh and make-deb.sh, unused)
- `scripts/control/` (watch_actuator_log.sh, watch_control_cmd.sh)
- `scripts/utils/` (innovusion_lidar_util, synology-drive-download.sh)
- `scripts/testing/localization/` and `scripts/testing/rosbag/record-topics.*`
- `scripts/can/up-can0-can1.sh`, `scripts/rosbag/play_rosbag.sh`,
  `scripts/profiling/{compare_sessions.py,lidar_rate.sh}`,
  `scripts/map/generate_dummy_pcd.py`, `scripts/hardware/otocam/test-cam.sh`
- the untracked `src/system/golfcart_runtime/` checkout (its commit is on
  the fork's `2026-golfcart` branch)

Scripts referenced only from a guide or roadmap procedure (the CAN sweeps,
`monitor_can`, `restricted_fov/`) stay until P3 gives them a home.

### P2. Launch and config split, 2.1.0 style

- `launch/components/tier4_<name>_component.launch.xml` became
  `component_<name>.launch.xml` for sensing, localization, perception and
  planning. `tier4_system_component` keeps its name: 2.1.0 still ships it so.
- New `golfcart_planning_config` (`config/preset/`, `config/slow_indoor/`) and
  `golfcart_perception_config` (`config/preset/`).
- `golfcart_localization_config` gained `golfcart/{preset,aruco,
  reflective_pose,rigloc,cuda_ndt}/`. Beside `config/`, not in it: `config/`
  is an exact mirror of `autoware_localization_config`, which its test pins.
- `golfcart_launch` keeps `launch/`, `rviz/`, `scripts/`, `test/` and
  `config/{system,vehicle}`, as `autoware_launch` keeps `system` and `vehicle`.
- `scripts/check/sensors.{launch.xml,rviz}` are `golfcart_launch`'s
  `sensor_check.launch.xml` and `sensor_check.rviz`; `velodyne.rviz` is gone.
- `src/vehicle/control_test` is `src/tools/control_test`.

Check: the resolve comparison above, `audit_launch`, the golfcart_launch
tests, `just build --clean`.

### P3. Tools into a package

The Python tools that need ROS or the workspace are `src/tools/golfcart_tools`
(25 `ros2 run` entry points: map, localization, rosbag, diagnostics); its README
lists them. `scripts/` keeps what orchestrates a stack or must work without a
build: env, launch, multi_machine, rmw, recording, hardware, can, checks, the
replay shell scripts, the simulation and drive tests, and the restricted_fov
study kit. `shift_map_coordinates.py` (paths hardcoded to one machine) and
`_mrm_fake_inputs.py` (a fixture for a script that is gone) were removed.

### P4. Documentation

`docs/` arranged the way Autoware's documentation site is:

| Now | Becomes |
|---|---|
| `setup.md`, `hardware.md`, `maps.md` | `installation/` |
| `guides/`, `operating.md`, `multi-machine.md`, `recording.md` | `how-to-guides/` |
| `design/`, `superpowers/specs/` | `design/` (one document per topic: the sphere view, aruco, ZED and multi-machine duplicates merged) |
| `known-config-defects.md`, `roadblocks.md`, config tables | `reference/` |
| `research/`, `roadmaps/`, `handover/` | unchanged; `research/system/data/` (raw link-sim results) moves under `data/` |
| `/figures`, `ROADMAP.md` | `docs/images/`; `docs/roadmaps/README.md` as the index |

Links are rewritten in the same commit; `lychee` or a grep for the old paths
checks none dangle.

### P5. Inside the submodules (each in its own repository first)

- golfcart_sensor_kit_launch: `data/traffic_light_camera.yaml` into `config/`.
- autoware_manual_control: `build/ install/ log/` inside the checkout
  (untracked output).
- CalibrationTools tracks `1.5.0`; give it a `2.1.0` line or drop it.

## Not changing

- `sensor_component/`, `sensing/` and `sensor_kit/` side by side: Autoware has
  all three.
- The `.gitmodules` submodule names that differ from their paths: renaming a
  submodule rewrites every clone's `.git/config`; cosmetic only.
- Comments in launch files that explain what changed from 1.5.0: history,
  not configuration.

## Status

- P1: done 2026-12-21 (64b3bab)
- P2: done 2026-12-21. `play_launch resolve` before and after, moved files
  compared by content: 11 configurations (Ming-Da loop, NTU r01, basement,
  perception on, `pose_source:=ndt`, three planning simulators, three logging
  simulators) have identical nodes, parameters, remaps and topics. Not
  resolvable on the workstation: `host:=orin` and `sensor_only`, which need
  `zed_wrapper`.
- P3: done 2026-12-21. Every entry point starts; the tools' tests give the same
  results as before the move.
- P4, P5: open
