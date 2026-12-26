# Credits and prior art

This project stands on a lot of other people's work. None of it would exist without the
reverse engineering below.

## Firmware

- **[`tuct/levoit`](https://github.com/tuct/levoit)** — the maintained ESPHome external
  component that actually runs the purifier (Core 200S/300S/400S/600S). It speaks the
  internal `0xA5` UART protocol to the second MCU. The images in
  `cases/levoit-core300s/` are thin wrappers around this component, pinned to a specific
  commit. Its own flashing guide covers the serial route and backing up stock firmware.
  Also published as "Free Levoit Air Purifiers".
- **[`acvigue/esphome-levoit-air-purifier`](https://github.com/acvigue/esphome-levoit-air-purifier)**
  and **[`mulcmu/esphome-levoit-core300s`](https://github.com/mulcmu/esphome-levoit-core300s)**
  — earlier ESPHome components; `mulcmu` did much of the original UART protocol reversing.

## OTA scripts

- **[`nico202/levoit-core300s-ota-wifi-flash`](https://github.com/nico202/levoit-core300s-ota-wifi-flash)**
  (MIT) — the original no-solder OTA approach for the Core 300S. `serve_ota.py`,
  `make_ota.py`, `trigger_update.py` and `fetch_ota_info.py` derive from it; its license
  is preserved at [`scripts/LICENSE-nico202`](scripts/LICENSE-nico202).

## Local-control (keep-stock-firmware) route

- **[`epicRE/levoit-local-control`](https://github.com/epicRE/levoit-local-control)** and
  the 300S-adapted fork **[`skrilla0/levoit-local-control`](https://github.com/skrilla0/levoit-local-control)**
  — redirect the cloud MQTT to a local broker instead of reflashing. `skrilla0` carries a
  non-destructive 5-minute TLS acceptance test worth running before you commit to that
  route.

## Prior art for the idea

- **[`tuya-convert`](https://github.com/ct-Open-Source/tuya-convert)** (MIT) and
  **[`tuya-cloudcutter`](https://github.com/tuya-cloudcutter/tuya-cloudcutter)** — the
  canonical "escape the IoT cloud without soldering" projects. They exploit the
  **provisioning / pairing** flow; this project intercepts the **firmware OTA download**
  instead, but the framing and the responsible-use stance are the same.
- **[`pyvesync`](https://github.com/webdjoe/pyvesync)** — the Python library the query /
  trigger scripts use to talk to the VeSync cloud.
- The ESPHome and Home Assistant projects, which are where the freed device ends up.

## What is ours

The byte-identical-header wrapping method
([`scripts/wrap_with_genuine_header.py`](scripts/wrap_with_genuine_header.py)) and the
lessons in [`docs/method.md`](docs/method.md): the off-by-one region offset that aborts
the download after ~9 KB, trigger-from-the-app-not-the-API, and verifying success on a
channel other than the one that sent the command.

## Not included

The vendor's firmware binary is **not** in this repository. It is downloaded directly
from the vendor at the one step that needs its header. Please keep it that way in any
fork.
