# Measuring performance on the cart's computers

Most wrong numbers in this project came from the measurement, not the code. Before
trusting a CPU, GPU or rate figure, go through this list.

## Before you start

- **Nothing else may be running.** `play_launch` stacks can outlive Ctrl-C. Six
  leftover ones once turned a 1.29x improvement into a reported 3x. Check for
  `play_launch`, `component_container` and `ros2 bag` processes, and wait for the load
  average to fall below about 6.
- **Check who owns what you find** (`ps -eo user,pid,comm`). These are shared
  machines. If the processes are not yours, wait; do not stop them.
- **Source `scripts/env.sh`.** Without `RMW_IMPLEMENTATION` a test falls back to
  FastDDS, which delivered 2.2 times fewer Velodyne clouds.

## Tools that mislead

| Tool | Problem | Use instead |
|---|---|---|
| `ros2 topic hz` on clouds or images | it is Python and dropped about 75% of 300 KiB clouds | message counts from `ros2 bag record`, or the node's own diagnostics |
| `pgrep -x cuda_ndt_matcher` | process names are cut to 15 characters | `pgrep -x cuda_ndt_matche` |
| `pgrep -f cuda_ndt_matcher` | also matches paths, scripts and the shell running it | match the short process name |
| `perf` on the Orin | no package for the Jetson kernel | sample `/proc/<pid>/task/*/stat` |
| play_launch's GPU figures | not usable on Jetson | `tegrastats` |

Absolute CPU depends on play_launch's container mode, so compare only runs that used
the same one.

## The NTU recording

The cart stands still for the first 90 seconds of the CSIE-1 bag. A quality report
taken there shows zero scatter and means nothing. Whether its Velodyne cloud covers
the full circle is an open question,
[#45](https://github.com/NEWSLabNTU/2026-ntu-lsa/issues/45).
