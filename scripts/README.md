# scripts

Small, single-purpose tools. Each explains its use in its header. Credentials come from
the environment (`VESYNC_USERNAME`, `VESYNC_PASSWORD`, `VESYNC_COUNTRY`), never from the
repo — see [`../env.example`](../env.example).

```
pip install pyvesync        # needed by the cloud query/trigger scripts
```

| Script | What it does | Origin |
|---|---|---|
| `query_device_info.py` | List your account's devices (cid, uuid, mac, configModule, region) | this project |
| `query_firmware.py` | `getFirmwareUpdateInfoList`: current/latest version and OTA URL (redacts ids) | this project |
| `fetch_ota_info.py` | Same query, nico202's original (no redaction) | nico202 (MIT) |
| `wrap_with_genuine_header.py` | **Wrap your image by copying the genuine header** (the robust method) | this project |
| `make_ota.py` | Build the header from fixed offsets — offsets are NOT universal, read its warning | nico202 (MIT) |
| `serve_ota.py` | HTTP server that serves the package on any path and logs every hit | nico202 (MIT) |
| `trigger_update.py` | Fire `updateFirmwareV2` via the API (necessary context, not sufficient — see method, Lesson 2) | nico202 (MIT) |

The scripts marked "nico202" come from
[`nico202/levoit-core300s-ota-wifi-flash`](https://github.com/nico202/levoit-core300s-ota-wifi-flash);
their license is at [`LICENSE-nico202`](LICENSE-nico202).

> The query scripts print whatever is in **your** account. That output contains device
> identifiers — do not paste it into issues or commits.
