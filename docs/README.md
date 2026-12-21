# Golf Cart Documentation

This directory holds guides, designs and research. Plans, open work and known
problems are [GitHub issues](https://github.com/NEWSLabNTU/2026-ntu-lsa/issues):
start from the [tracking issues](https://github.com/NEWSLabNTU/2026-ntu-lsa/issues?q=is%3Aissue+label%3Atracking)
or the [milestones](https://github.com/NEWSLabNTU/2026-ntu-lsa/milestones).
[CONTRIBUTING.md](../CONTRIBUTING.md) explains how they are used.

## Using the cart

- [Hardware](hardware.md): both machines, sensors, addresses, the CAN path to the VCU
- [Setup](setup.md): installing a machine, once
- [Operating](operating.md): start and stop, argument files, map and initial pose, RViz, logs, troubleshooting
- [Recording](recording.md): recording sessions on both machines, opening and replaying them, damaged bags
- [Maps](maps.md): download, layout, checking a new map
- [Control testing](guides/control_testing.md): supervised autonomous driving, checks and engage order

## Guides

- [Multi-machine operation](multi-machine.md): the link between the hosts, services, time sync, updating the orin
- [Emergency stop configuration](guides/mrm_configuration.md) and [troubleshooting](guides/mrm_troubleshooting.md)
- [LiDAR integration](guides/lidar_integration.md)
- [Sphere sensor view](guides/sphere_sensor_view.md): checking sensor mounting on one sphere
- [Measuring performance](guides/measuring.md): how to get CPU, GPU and rate figures that are true
- [Isaac twin demo](guides/isaac_twin_demo.md): the cart in the NTU twin on Isaac Sim
- [Map anchoring tutorial](guides/glim/map-anchoring-tutorial.md): a map whose origin is the reflective board

## Design

- [Camera image pipeline](design/camera_image_pipeline.md) and [ZED X integration](design/zed_camera_integration.md)
- [CUDA pipeline data flow](design/cuda-pipeline-data-flow.md) and [upstreaming the CUDA filters](design/upstreaming-cuda-preprocessor.md)
- [Localization divergence](design/localization-divergence.md): when localization is lost, and what happens then
- [Diagnostics and emergency-stop views](design/diagnostics-and-mrm-visualization.md)
- [ArUco indoor localizer](design/aruco-indoor-localizer.md), which replaces most of the [first AR-tag design](design/indoor-artag-localization.md)
- [Anchoring indoor maps to the reflector](design/indoor_pcd_mapping_reflector_anchor.md)
- [Standalone vehicle interface](design/vehicle_interface_standalone.md)
- [Sphere sensor view](design/sphere_sensor_view.md)
- [Two-host deployment](design/multi_machine_deployment.md), [services](design/orin_provisioning_and_systemd_promotion.md) and [orin provisioning](design/orin_provisioning_implementation_plan.md)
- [Setup tool](design/setup-experience.md)
- [Tuning driving with a language model](design/lm_driving_tuning_workflow.md)

## Research

Measurements and surveys, by topic in [research/](research/). Often needed:

- [NDT tuning on the NTU campus](research/localization/ndt_tuning_ntu_campus.md)
- [What changed from Autoware 1.5.0 to 2.1.0](research/system/autoware-1.5.0-to-2.1.0-changes.md) and [its validation](research/system/autoware-2.1.0-validation.md)
- [What crosses the link between the hosts](research/system/domain-split-link-pressure.md)
- [What the VCU speed report means](research/system/vcu-speed-report.md)

Developers: see also [DEVELOPMENT.md](../DEVELOPMENT.md).
