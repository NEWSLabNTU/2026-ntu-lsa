# golfcart_tools

The golf cart's command-line tools that need ROS or the workspace. Run them
with `ros2 run golfcart_tools <name>` from a shell that sourced
`scripts/env.sh`; most have a `just` recipe (`pose`, `diag`, `ntu-test`,
`indoor-test`, `bag`). They read and write the checkout (`config/`, `data/`),
found through `GOLFCART_REPO_ROOT`.

Shell scripts that start and stop a stack, and anything needed when the
workspace is not built (CAN, hardware, setup), stay in `scripts/`.

## map

| Tool | |
|---|---|
| `centerline_to_lanelet` | Turn a driven centreline into a drivable lanelet2 map in a Local frame. |
| `check_lane_clearance` | Check built lanelets against an obstacle grid: what is inside, what is nearest. |
| `downsample_pcd` | Shrink a point cloud map by voxel-centroid downsampling, for NDT. |
| `fit_lane_corridor` | Fit a closed lane into the free corridor of an obstacle grid: centre and width. |
| `merge_maps` | Merge two Autoware maps that share a projection into one. |
| `obstacle_grid` | Obstacle grid of a point-cloud map, with hand edits, for fitting a lane. |
| `pcd_floor_plan` | Top-down floor plan of a point-cloud map, for choosing a drivable route. |

## localization

| Tool | |
|---|---|
| `board_range_report` | Board detection rate against range and bearing, from a drive and its NDT track. |
| `capture_initial_pose` | Capture a localization pose so a replay can be re-initialised without a human. |
| `check_imu_velocity` | Audit the two inputs the EKF prior is built from: IMU and VelocityReport. |
| `check_ndt_activated` | Report whether ndt_scan_matcher is ACTIVATED, not merely alive. |
| `listen_pose` | Save the initial pose and goal pose you click in RViz, as a spot on a map. |
| `ndt_alignment_report` | Measure how well the live scan actually sits on the map. |
| `ndt_quality_report` | Score an NDT replay on pose quality, deliberately not on NVTL. |
| `ndt_timeseries` | Record NDT's internal signals against time and plot them. |
| `pose_maps` (library) | Per-map initial poses: where they live, and whether one fits the map. |
| `route_subscriber` (library) | Wait for the lane departure checker to subscribe to the route before setting one. |
| `set_goal_pose` | Set the route to a saved goal pose, instead of a "2D Goal Pose" click. |
| `set_initial_pose` | Re-apply a captured initial pose, so a run starts without a click in RViz. |

## rosbag

| Tool | |
|---|---|
| `aruco_bag_report` | Phase 3D-7: turn a recorded bag into the numbers the design is waiting on. |
| `indoor_loop_report` | Summarise NDT tracking over a replayed drive, and draw the path on the map. |
| `indoor_sim_plot_timeline` | Draw the indoor replay's localization timeline from recorded events. |
| `indoor_sim_profile` | Profile the indoor logging simulation: where the time and the bytes go. |
| `indoor_sim_record_events` | Record the indoor replay's localization events, with both clocks. |
| `wait_for_message` | Wait for one message on a topic. Exit 0 if it arrives, 1 if it does not. |

## diagnostics

| Tool | |
|---|---|
| `aruco_smoke_test` | Phase 3D-6 stage 1: run the ArUco stack against synthetic detections and grade it. |
| `diag_inject` | Force diagnostic leaves to a chosen level, to exercise the fault path. |
