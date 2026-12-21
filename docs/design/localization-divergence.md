# When localization has diverged, and what happens then

NDT can lose the cart in two ways: it stops producing poses, or it settles on a
confident wrong one. Autoware's stock checks see only the first.

## What the stock checks miss

Measured on 2026-10-24 by displacing NDT while replaying a Ming-Da lap. The EKF was
fed a perfect-odometry twist, so the recovery times are optimistic.

| Displacement | What NDT did | What noticed |
|---|---|---|
| 1 m sideways | recovered in one scan | nothing needed |
| 15 degrees of yaw | recovered in 0.5 s | nothing needed |
| 3 m sideways | every scan at the iteration cap, nothing published; recovered after 55 s | the EKF, with an error after 2.6 s |
| 5 m along the aisle | settled 2.5 to 4 m off, at a plausible score | nothing but one error of about 1.3 s |

## What counts as diverged

`cuda_ndt` reports either of these through its `scan_matching_status` diagnostic:

1. **It stops publishing**: 5 consecutive skipped scans, about 0.5 s
   (`validation.skipping_publish_num`, always on).
2. **Its score stays low**: the median NVTL of the last 10 scans is below a gate
   (`divergence.nvtl_median_gate`, set by the launch argument
   `ndt_divergence_nvtl_median_gate`; 0.0 turns it off). The gate belongs to one map
   and one input cloud. Ming-Da uses 2.1: healthy locks have a median around 2.5, wrong
   poses scored 1.5 to 1.66. Derive it from a healthy drive, never copy it.

The EKF separately reports an error after about 2 s without an accepted pose. A fourth
check, comparing the reflective board with the current pose while driving, is not
written ([#32](https://github.com/NEWSLabNTU/2026-ntu-lsa/issues/32)).

## Why the error is held

An error on this diagnostic leads to an emergency stop. Autoware resumes driving as
soon as a fault clears, because `use_emergency_holding` is false. A diverged matcher
can look healthy again for a moment, so its error stays until a successful
`ndt_align`; publishing `/initialpose3d` alone does not clear it.

Limits: the check is off in the logging simulations unless the argument is passed,
and with `batch.enabled` the matcher publishes no `scan_matching_status` at all.

## Restarting from the board

Only when stopped, and only on the operator's request. A detection counts when the
board is 4 to 17 m away, within 60 degrees of the cart's heading and 35 degrees of the
board's normal (`detector.seed_zone`). Offline, on two laps with the cart's motion
removed, detection in that zone was 100% from 3 to 18 m; above 35 degrees off the
normal it falls to 46% at 9 to 12 m and to nothing from 15 m.

The zone also rejects a reflector on the top aisle at Ming-Da (15.2, 21.7) that passes
every other test and would place the cart 19.5 m away. Do not raise `range_max`: at
30 m a second false board appears.
