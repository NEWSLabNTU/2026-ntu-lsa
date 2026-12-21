# Camera image pipeline

Why the GMSL cameras publish JPEG, what `CompressedImage.format` has to say, and
what can be tested without cameras. The driver is `gmslcam` (sensor kit
`config/gmslcam.md`); the Rust side that reads the images is
`rclrs_image_transport`.

## JPEG in `sensor_msgs/CompressedImage`

Images go out on `<camera>/image_raw/compressed`. No raw `Image` topics between
processes, and no H.264 or H.265 in `CompressedImage`. Three constraints force
this:

1. **The DDS profiles cannot carry raw.** They set `MaxMessageSize 65500B` and
   `WhcHigh 500kB`, with no shared memory. One `rgb8` frame at 1920x1280 is
   7.37 MB, about 113 fragments. Three raw cameras are 663 MB/s.
2. **Every message must decode alone.** Seeking in a bag, joining late and losing
   one frame all depend on it. Codecs that work across frames give that up.
3. **JPEG is hardware at both ends on the Orin**, and `cv::imdecode`,
   `image_transport`, RViz, Foxglove and the rosbag tools read it as is.

Quality is 90 with 4:2:0, about 250 to 400 kB per frame. Do not go below 85 for
cameras used for localization: ringing at marker edges moves the corners that
subpixel refinement measures. Detection reads luma, which 4:2:0 keeps whole.

Video, when wanted, needs its own message type (as the ZED's H.264 topics have).
`compressedDepth` is a separate transport too, not a variant of the format string.

## `CompressedImage.format` is the interface

The message definition does not specify the field; the convention is what
`compressed_image_transport` does. Its publisher writes
`<encoding>; jpeg compressed <target>`, for example:

| Source `Image.encoding` | `CompressedImage.format` |
|---|---|
| `bgr8` | `bgr8; jpeg compressed bgr8` |
| `rgb8` | `rgb8; jpeg compressed bgr8` |
| `mono8` | `mono8; jpeg compressed mono8` |

`gmslcam` writes the bare form, `jpeg`, as `gscam` did before it, so every
recorded bag has it. A reader has to handle both. The rules, read from the Humble
sources and confirmed by running the plugin:

- **The first field decides the encoding**, and is copied as is into
  `Image.encoding`. `rgb8; jpeg compressed bgr8` is a BGR payload that must come
  back as RGB.
- **The target must be the literal `bgr8` for colour.** Subscribers look for
  `compressed bgr` to decide whether to swap channels. `rgb8; jpeg compressed rgb8`
  looks more honest and silently transposes red and blue.
- **The JPEG decides how many channels there are**, not the string: the subscriber
  decodes unchanged.
- **Without a `;`**, guess from the channel count: one is `mono8`, three is `bgr8`.
- `camera_info` is the sibling of the base topic, and `CameraSubscriber` pairs the
  two by **exact** time.

## Encoder capacity

The Orin has one JPEG block. Measured on an AGX Orin at 1920x1280, quality 90
(2026-08-20): three live 30 fps streams, 216 megapixels per second, with no
dropped frame; the ceiling with three free-running processes is 899. A single
process tops out near 103 fps, which is a limit of the process, not the hardware.
`just sim cameras-bench` measures it and needs no cameras.

## Testing without cameras

- `capture_profile:=videotestsrc` runs the node with no devices.
- `just sim cameras` puts three v4l2loopback devices with the real geometry in
  front of the stack. It covers topics, formats, the detector and replay.
- **Neither tests the real capture path.** `nvv4l2camerasrc` imports DMA buffers
  only, which v4l2loopback does not have. An x86 machine cannot stand in either:
  the elements exist only for Jetson, and the memory model differs.

## Trade-offs already weighed

- **Grayscale at the source** would save bytes, but the encoder takes `GRAY8` only
  from system memory, which brings back a copy. Decoding luma from a colour JPEG
  already costs 5.3 ms against 9.1 ms, so it does not pay.
- **`nvv4l2camerasrc` does not enforce the frame rate in its caps.** The sensor
  mode sets it.
- **A second consumer of one camera** should get one decode and a fan-out inside a
  container, not a second decode.
