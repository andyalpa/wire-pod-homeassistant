Wire-Pod (Vector) – Home Assistant Add-on

This add-on runs Wire-Pod in Home Assistant with ingress. Open the Web UI to complete setup and pair your Vector.

Camera in HA using MJPEG:

```yaml
camera:
  - platform: mjpeg
    name: Vector Camera
    mjpeg_url: http://<HA_HOST_IP>/cam-stream?serial=<ESN>
```

