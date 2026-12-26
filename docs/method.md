# The method, step by step

The idea in one line: **don't fight the cloud — let the cloud order the update, and
intercept only the download**, serving the device your own binary instead of the
vendor's. The device reflashes itself over the air; you never open it.

This is the generic recipe. For a worked example with real numbers, see
[`cases/levoit-core300s/`](../cases/levoit-core300s/README.md). Read
[`preconditions-and-safety.md`](preconditions-and-safety.md) **first** — if your unit
doesn't meet the preconditions, this route does not apply and can brick the device.

## 0. Recon and build

- Get your cloud credentials and list the device:
  [`scripts/query_device_info.py`](../scripts/query_device_info.py) → `cid`, `uuid`,
  `mac`, `configModule`, region.
- Build your firmware (e.g. ESPHome) **minimal**, so it fits in the stock OTA slot
  (on the Core 300S the slot is ~1.2 MB; a minimal image was ~0.82 MB). Leave WiFi as
  a **placeholder** — the device will raise a fallback AP after flashing and you set
  the network through its captive portal. Put your API/OTA keys **inline** and keep
  them **out of version control**; without them there is no future update and no
  adoption into your home-automation stack.

## 1. Is there an update? (this decides whether the route even starts)

- [`scripts/query_firmware.py`](../scripts/query_firmware.py) /
  [`scripts/fetch_ota_info.py`](../scripts/fetch_ota_info.py) →
  `getFirmwareUpdateInfoList`. The device must be **online** on the cloud for this.
- Look at the plugin with `isMainFw: true` (that's the reflashable application MCU):
  `currentVersion` → `latestVersion` and its `latestVersionUrl` (plain HTTP).
- **No pending update → no download to hijack → the route does not start.** A device
  that is already on the latest version has nothing to trigger; your only route is
  then opening it and flashing over serial.

## 2. Prepare the package with a header byte-identical to the genuine one

- Download the **genuine** OTA over HTTP, from a machine **outside** the trap:
  ```
  curl -s -o genuine.bin "<latestVersionUrl>"
  ```
- Wrap your image by copying the real header:
  ```
  ./scripts/wrap_with_genuine_header.py genuine.bin firmware.ota.bin output.bin
  ```
  **Do not build the header blindly** from fixed offsets — they are not universal
  (see Lesson 1 below and the warning in `make_ota.py`).

## 3. Set up the trap and the server

- Serve your package:
  ```
  ./scripts/serve_ota.py --bind 0.0.0.0 --port 18080 --file output.bin
  ```
  It answers `200` with the package for **any** path and logs every request.
- Redirect **all TCP/80 originating from the device** to your server, and **block its
  TCP/443** to the firmware host, while letting MQTT / registration out (that is the
  channel the cloud uses to order the OTA). Do this on **your router** (DNS override +
  NAT/redirect), not by ARP spoofing — it is cleaner and auditable. Scope it to the
  device's address or to an empty DHCP pool so collateral is zero. The broker IP can
  rotate, so open the MQTT **port**, not a single IP.
  Full recipe: [`router-trap.md`](router-trap.md).

## 4. Trigger the update

- **From the official app** (the device's firmware-update screen), not from the API.
  See Lesson 2. The order travels over the device's live MQTT session; if the device
  rebooted, re-trigger on the fresh session (see Lesson 3).

## 5. Verify and close

- Confirm in the server log a `GET` with the ESP user-agent (e.g. `ESP32 HTTP
  Client/1.0`) **and**, at the TCP level, that it transferred the **full** size (not
  ~9 KB — see Lesson 1).
- Success signals, each on a channel different from the one that sent the command:
  full download **+** the cloud MQTT connection drops **+** the device disappears from
  the network (it raised its own AP).
- Set WiFi through the fallback AP → the device returns running your firmware → adopt
  it → **revert the trap** and fix its IP.

## Lessons (what it cost)

1. **The wrapper's header must be byte-identical to the genuine one.** A field-offset
   builder put the REGION at offset 77, but the Core 300S US firmware validates it at
   **76**. The device read `0xFF` where it expected `US` and **aborted the download
   after ~9 KB**. An early cutoff = header rejected. Robust fix:
   `wrap_with_genuine_header.py` (copy the real header, change only the MD5). Always
   measure the bytes transferred: ~9 KB = rejected; full size = accepted.
2. **The API trigger is not enough.** `updateFirmwareV2` (via `trigger_update.py`)
   returns `code 0` but did **not** make the device fetch — it never even tried the
   `:80`. What worked was pressing **"Update" in the official app** (the full MQTT
   handshake the firmware expects). On the Core 300S that button is not on the device
   settings screen; it is on a separate firmware screen.
3. **The OTA order rides the live MQTT session; a reboot loses it.** If you restart the
   device, re-trigger AFTER it reconnects (fresh session). A power-cycle is also a way
   to force it to take a new IP / session.
4. **A router trap beats ARP spoofing** when you own the router: NAT `:80` + block
   `fw:443`, scoped to an empty DHCP pool → zero collateral on the other IoT devices.
   Leave MQTT (e.g. 1883) and the registration API (443 to the app endpoint) open;
   block the rest.
5. **There is no stock-firmware backup via this route** (a dump is only possible over
   serial, by opening the device). The trigger is the point of no return.
6. **Separate "accepted" from "applied".** `code 0` from the cloud ≠ the device
   updated; the app showing the device "offline" does not prove success. Verify on a
   different channel (TCP bytes, MQTT drop, the device leaving the network, the new
   firmware's hostname).

## Porting to another cloud / brand

What changes: the cloud API (list / trigger / OTA-info endpoints), the OTA container
format (the header), and the firmware host. What stays the same: **intercept the
download, let the cloud order it, use a byte-identical header, trigger from the app.**
