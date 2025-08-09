Vector (Wire-Pod) – Home Assistant Custom Integration

Exposes your Vector robot through Wire-Pod inside Home Assistant.

Features:
- Battery sensor (polls `/api-sdk/get_battery`)
- Services: `say_text`, `move_wheels`, `move_head`, `move_lift`, `assume_control`, `release_control`
- Use HA’s MJPEG camera platform to display `/cam-stream?serial=<ESN>`

Install:
1. Copy this folder to `<config>/custom_components/vector_wirepod` in Home Assistant.
2. Restart Home Assistant.
3. Add Integration → Vector (Wire-Pod).
4. Enter Wire-Pod base URL (e.g. `http://<HA_IP>:8080`) and your Vector serial (ESN).

Camera (optional):

```yaml
camera:
  - platform: mjpeg
    name: Vector Camera
    mjpeg_url: http://<HA_IP>/cam-stream?serial=<ESN>
```

