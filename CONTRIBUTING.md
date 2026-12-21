# Contributing to 2026 Golf Cart

## Pushing changes

Push to `main`. There is no merge queue and no required pull request; open one
when you want a review. GitHub enforces three rules on `main`: linear history
(no merge commits), no force-push, no deletion. So:

```bash
git pull --rebase
just build && just test        # what your change touches, at least
git push
```

Put larger or risky work (a new Autoware release, anything that must not reach
the cart half done) on a branch, rebase it onto `main` when it is ready, then
fast-forward `main`.

## Plans and problems are GitHub issues

What to do and what is broken live in
[issues](https://github.com/NEWSLabNTU/2026-ntu-lsa/issues), not in files.
The repository keeps what stays true: design and principles (`docs/design/`),
operating guides, and the measurements behind a design (`docs/research/`).

- **Tracking issue** (`tracking`): one per phase or larger effort. The goal, the
  state today, and the open work as a checklist. Tick a line when it is done;
  turn it into its own issue when someone takes it or it needs discussion.
- **Bug** (`bug`) or **known limitation** (`limitation`): one per defect.
- **Task** (`task`): one piece of work with a clear result.
- Add one `area:` label. Assign yourself when you start; add `blocked` when you
  are waiting for something, and say for what.
- A commit that finishes an issue says `Closes #N` in its body, which closes the
  issue when it reaches `main`; one that only relates to it says `Refs #N`.
- Put a result that explains a design (a measurement, a rejected option) in the
  design or research doc, and link it from the issue.

This repository is public: no passwords, accounts or personal data in issues.

## Branching Convention

### Submodule Repositories: one line per what the source follows

A submodule's branch is chosen by what its **source** has to follow, not by
what it links. Most Autoware message types are stable across releases, so a
package that only uses them shares one source and is rebuilt when the
project moves to another Autoware release (`versions.yaml`).

| Class | Line | When |
|---|---|---|
| Golf cart | `2026-golf` | the content is this vehicle's: its launch, description, parameters |
| Autoware release | the upstream version, `1.5.0`, `2.1.0`; a golf cart patch on top is `2026-golf-<ver>` | the source itself differs between Autoware releases |
| ROS edition | `main` (or upstream's `ros2`); `humble`/`jazzy` only once the code splits | drivers and nodes with no Autoware dependency |
| Standalone | `main`, semver tags if a version is needed | libraries and tools shared with other projects |

`golfcart_launch` (in this repository, not a submodule) is the glue: anything
that names an Autoware launch file, config package or path lives there or in
the config packages beside it. A submodule that has to reach such a path takes it
as a launch argument with a default, so it keeps one source.

Superseded branch names are frozen, never deleted: no new commits, but
superproject history pins commits that may be reachable only from them.
Earlier names include `golfcart`, `golfcart-1.5.0`, `1.5.0` on seyond_ros_driver,
and `main` on the two repos that moved to `2026-golf`. This file used to
prescribe a `2026-golfcart` branch that no repository adopted.

Record the line in `.gitmodules`, then `git submodule sync`:

```ini
[submodule "src/sensor_kit/golfcart_sensor_kit_launch"]
    path = src/sensor_kit/golfcart_sensor_kit_launch
    url = https://github.com/NEWSLabNTU/golfcart_sensor_kit_launch.git
    branch = 2026-golf
```

---

## Submodule Overview

| Submodule path | Class | Line |
|---|---|---|
| `src/vehicle/golfcart_vehicle_launch` | golf cart | `2026-golf` |
| `src/system/golfcart_system_monitor` | golf cart | `2026-golf` |
| `src/param/autoware_individual_params` | golf cart | `2026-golf` |
| `src/sensor_kit/golfcart_sensor_kit_launch` | golf cart | `2026-golf` |
| `src/calibration/CalibrationTools` | Autoware release | `1.5.0` (then `2.1.0`) |
| `src/sensor_component/external/seyond_ros_driver` | ROS edition | `main` (vendor syncs merged in) |
| `src/sensor_component/external/ublox` | ROS edition | `ros2` |
| `src/sensor_component/external/xsens_mti_can_ros2_driver` | ROS edition | `main` |
| `src/sensor_component/external/gmslcam` | ROS edition | `main` |
| `src/sensor_component/external/zed-ros2-wrapper` | ROS edition | upstream tag `v5.4.1`, no branch |
| `src/localization/cuda_ndt_matcher` | standalone | `main` |
| `src/sensing/cuda_pointcloud_filters` | standalone | `main` |
| `src/localization/reflective_pose_detector` | standalone | `main` |
| `src/localization/rig_localization` | standalone | `main` |
| `src/vehicle/external/autoware_manual_control` | standalone | `main` |
| `src/sensor_component/external/gnss_locator` | standalone | `main` |

---

## Commit Messages

Use [Conventional Commits](https://www.conventionalcommits.org/) format:

```
<type>: <short description>

[optional body]
```

Types: `feat`, `fix`, `chore`, `docs`, `refactor`, `test`, `style`

Examples:
- `feat: add check-sensors justfile recipe`
- `fix: correct imu topic name in record_outdoor.sh`

---

## Submodule Workflow

**Rule: push the submodule before you push the pointer.**

A superproject commit records a submodule as a bare SHA. If that SHA only exists
on someone's laptop, every fresh clone fails at `git submodule update` with

```
fatal: remote error: upload-pack: not our ref <sha>
```

and the superproject commit is unusable — the parent repo cannot tell you what
was supposed to be there. So, in order:

1. Push the submodule commit to its NEWSLabNTU fork on GitHub.
2. Push it to a **long-lived branch**, not just a feature branch. A pointer whose
   only home is `feat/…` breaks the moment that branch is deleted after merging —
   normal hygiene that silently invalidates history.
3. Only then commit and push the parent's pointer update.

Check before pushing the parent:

```bash
# every pointer, and which remote branches contain it
git submodule foreach --quiet \
  'echo "$sm_path $(git branch -r --contains HEAD | tr -d " " | tr "\n" " ")"'
```

Anything printing no remote branch, or only a feature branch, is not ready.

```bash
# Initialize all submodules (first time)
just checkout

# Update submodules to latest tracked commit
git submodule update --remote

# After changing a submodule: push it FIRST, then the parent pointer
git -C src/sensor_kit/golfcart_sensor_kit_launch push origin HEAD:2026-golf
git add src/sensor_kit/golfcart_sensor_kit_launch
git commit -m "chore: update golfcart_sensor_kit_launch submodule"
```
