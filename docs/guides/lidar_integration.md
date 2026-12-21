# LiDAR Integration Guide

This guide covers LiDAR sensor integration for Golf Cart.

## Supported LiDAR Models

| Model            | Type     | Configuration         |
|------------------|----------|-----------------------|
| Velodyne VLP-32C | Spinning | `lidar_model:=vlp32c` |

Configuration location: `src/param/autoware_individual_params/individual_params/config/default/golfcart_sensor_kit/`

### No point cloud, but the LiDAR answers ping

The driver logs `Missed pointcloud output deadline` while `tcpdump` shows packets
arriving. The VLP-32C is sending to `255.255.255.255`, and the driver listens only on
the host's own address. Open `http://192.168.7.10`, set the destination IP under
*Network* to `192.168.7.1`, press *Set* and *Save Configuration*, and power-cycle the
sensor.

## TensorRT Model Compilation

### First Run Behavior

On first launch, TensorRT compiles ONNX models to CUDA engines:
- Duration: 10-30 minutes
- Cache location: `./data/` directory

Key models:
- `lidar_centerpoint/pts_voxel_encoder_centerpoint_tiny.engine`
- `lidar_centerpoint/pts_backbone_neck_head_centerpoint_tiny.engine`

### LiDAR-Only Perception

For faster startup, configure in `golfcart.launch.yaml`:
```yaml
perception_mode: "lidar"
use_traffic_light_recognition: "false"
use_detection_by_tracker: "false"
use_image_segmentation_based_filter: "false"
```
