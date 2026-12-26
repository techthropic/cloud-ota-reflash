# Case: Levoit Core 300S (VeSync cloud)

The validated case. A Levoit Core 300S air purifier — a WiFi device that depends on the
VeSync cloud — was turned into a **100% local ESPHome node (20 entities), no cloud, and
without ever opening it**, by the OTA-interception method in
[`../../docs/method.md`](../../docs/method.md).

## The device

- **Model:** Core 300S, US region. Control board seen in teardowns: `CORE300S Ctrl
  Board V1.4.1`.
- **Transport:** WiFi, joins your home network. Cloud over VeSync MQTT, over TLS on
  **TCP/1883** (not 8883). Initial onboarding is over BLE from the app.
- **Internals** (from third-party teardowns, not all verified in hand):
  - WiFi/MCU bridge: **ESP32-SOLO-1C** (single core) — the part that gets reflashed.
  - Second MCU ("U2"): fan, modes, UI, sensor. **Not touched.**
  - Particle sensor: Cubic **PM2008MS**.
  - ESP32 ↔ U2 over **UART TTL 115200 8N1**; ESP32 `GPIO17`=TX, `GPIO16`=RX.
  - On the units that others opened, **Secure Boot was NOT enabled and the flash was
    unencrypted**. Not guaranteed for every revision — verify your unit before trusting
    it (see [`../../docs/preconditions-and-safety.md`](../../docs/preconditions-and-safety.md)).

## What worked (the short version)

1. Minimal ESPHome image built with the [`tuct/levoit`](https://github.com/tuct/levoit)
   component (pinned commit), ~0.82 MiB so it fits the stock OTA slot (~1.2 MB).
   → [`levoit-core300s.min.yaml`](levoit-core300s.min.yaml)
2. The cloud announced two pending updates: `mainFw` (the ESP32), `1.1.08 → 1.1.12`, and
   `mcuFw-C2` (the U2 MCU). **Only `mainFw` was triggered**; the MCU was never touched.
3. The genuine `mainFw` package (`.rel.bin`, 128-byte header + ESP-IDF image) was
   downloaded over HTTP, and the ESPHome image was wrapped with its header using
   [`wrap_with_genuine_header.py`](../../scripts/wrap_with_genuine_header.py).
4. Router trap (NAT `:80` → local OTA server, block the firmware host's `:443`, MQTT
   left open), scoped to an empty DHCP pool.
5. The OTA was triggered by pressing **"Update" in the VeSync app** (the headless API
   trigger did not make the device fetch — see Lesson 2 in the method).
6. The device downloaded the full image from the trap (one GET, UA `ESP32 HTTP
   Client/1.0`), rebooted into ESPHome, dropped its cloud MQTT, and raised its fallback
   AP `Levoit-Core300S`. WiFi was set through the captive portal; the node came back on
   the LAN speaking the ESPHome native API.
7. Adopted into Home Assistant over the ESPHome native API (`:6053` + API key). Then a
   normal ESPHome OTA flashed the **full** entity set.
   → [`levoit-core300s.full.yaml`](levoit-core300s.full.yaml)

### The bug that cost the first attempt

The first wrapped package was built from fixed field offsets. The device downloaded
only ~9 KB and aborted: the region was written at offset **77**, but this firmware
validates it at **76** (off-by-one). It read `0xFF` where it expected `US`. The fix was
to copy the genuine 128-byte header byte-for-byte and change only the MD5 — which is
exactly what `wrap_with_genuine_header.py` does. **Measure the bytes transferred: ~9 KB
means the header was rejected; full size means accepted.**

## Entities (full image)

Fan (3 speeds, presets), Display, Child Lock, Timer, Auto Mode + Room Size, Fan
Operating Mode, PM2.5, AQI, Current CADR, Filter %/Low/Months/Reset, MCU/ESP version,
Error, Timer Duration/Remaining — 20 in all, verified bidirectionally (command and
state).

## Version lock

The `tuct/levoit` component at the pinned commit requires **ESPHome 2026.9.1+**; older
releases fail to compile (`set_supported_preset_modes` on the fan). For future OTAs,
compile with an ephemeral `esphome/esphome:2026.9.1` container (see the header of
[`levoit-core300s.full.yaml`](levoit-core300s.full.yaml)). Keep the same API key and OTA
password or Home Assistant loses the node.

## Routes we did NOT take (and why)

- **Keep stock firmware + local DNS/MQTT broker.** Feasible on some units
  (`epicRE`/`skrilla0` local-control forks), but whether the firmware accepts a
  self-signed broker is **not universal** — it depends on the firmware version, and
  some units pin the certificate. There is a non-destructive 5-minute TLS acceptance
  test worth running first if you go this way. We skipped it because it also required
  opening a DNS path we preferred not to open.
- **Flash over serial (open + solder).** The only 100% cloud-free route and the one
  [`tuct/levoit`](https://github.com/tuct/levoit) documents, but it needs opening the
  unit and soldering 5 wires. We kept it as the fallback and never needed it.

## Protocol appendix (for the other routes; not needed for the OTA reflash)

Reference only; verify against a live device before trusting it.

**MQTT (stock firmware, the "keep firmware" route):** the device publishes/subscribes
under `mqtt/<ID>/v2/`. Commands are JSON on `.../v2/bypass`, replies on
`.../v2/bypass/rsp`, state on `.../v2/req`. Command envelope:
`{"traceId":"<n>","method":"bypassV2","debugMode":false,"payload":{"data":{...},"method":"<action>","source":"APP"}}`.
Known actions (reported on the 300S, verify in hand): `setSwitch`
`{"enabled":true,"id":0}`, `setLevel` `{"id":0,"level":N,"type":"wind"}`,
`setPurifierMode` `{"mode":"sleep|manual|auto"}`, `addTimer`/`getTimer`/`delTimer`,
`setDisplay` `{"state":false}` (reported accepted but with no effect — verify). The form
`{"powerSwitch":1}` returns error `11000000`; use `setSwitch`.

**Internal UART `0xA5` (ESP32 ↔ U2, only for the ESPHome/serial route):** frame is
`A5` | type (`0x22` send / `0x12` ack) | counter (starts `0x10`, the MCU mirrors it) |
length (total − 6) | checksum (byte 5 = `0xFF − sum(all bytes except byte 5)`) | command
(3 bytes) | reserved | payload. Status command `01 30 40` (older fw) or `01 B0 40`
(MCU FW ≥ 3.x). This is exactly what the `tuct/levoit` component speaks, so you don't
need to implement it yourself.

**OTA container:** plain HTTP from the firmware host, UA `ESP32 HTTP Client/1.0`. The
`.rel.bin` is a 128-byte header (ASCII MD5 of the payload at offset 0, device name at
36, version at 52, region at **76**) followed by an ESP-IDF image (magic `0xE9`). No
Secure Boot, no signature. The header version must equal the version the cloud
announced or the device aborts.
