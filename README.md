# cloud-ota-reflash

English · **[Español](README.es.md)**

**Put your own firmware on a cloud IoT device by intercepting its over-the-air update —
no soldering, no opening the case.** Instead of fighting the vendor's cloud, you let
the cloud order the update and intercept only the download, serving the device your own
binary (e.g. [ESPHome](https://esphome.io)) in place of the vendor's. The device
reflashes itself and comes back 100% local.

![Diagram: the vendor cloud orders an update; the device asks to update and downloads its firmware over HTTP; your router redirects that download to your own OTA server while blocking the genuine firmware, so your image is what the device installs.](docs/method.svg)

Validated end-to-end on a **Levoit Core 300S** air purifier (VeSync cloud): turned into
an ESPHome node with 20 entities in Home Assistant, cloud-free, without ever opening it.
Full write-up in [`cases/levoit-core300s/`](cases/levoit-core300s/README.md).

> This is interoperability / right-to-repair tooling for **a device you own**. It works
> only where the firmware has **no code-signing or Secure Boot** to defeat — it relies
> on their absence, it does not break them. Read
> [`docs/preconditions-and-safety.md`](docs/preconditions-and-safety.md) first.

## Is this what you're looking for?

- You have a **Levoit / Etekcity air purifier** (sold through the **VeSync** app, e.g. the
  **Core 300S**, also written "Core 300 S" or "Core300S") and you want it to keep working
  **without the cloud and without the app** — in **Home Assistant** or on your own MQTT —
  **without opening it and soldering**.
- More generally: you have an **ESP32-based cloud IoT device** whose firmware comes down
  over plain HTTP and is not code-signed, and you want to put your own firmware on it.

**What this is NOT:** not a VeSync account hack; it does not work on signed firmware; and
it does not keep the stock firmware (keeping stock needs opening the device — see the
Levoit case for that alternative). "Core 300S" here is the Levoit air purifier, not any
other product with a similar name.

> **Status: beta.** Validated on exactly **one** unit (a Core 300S, US region) by the
> author. The other rows in the table below are reasoning, not results — treat them as
> untested.

## Why this exists

The maintained [`tuct/levoit`](https://github.com/tuct/levoit) ESPHome project already
frees these purifiers from the cloud — but its first flash needs you to **open the unit
and solder a serial header**. This project documents the route that avoids that: a
**no-solder first flash over the air**, by intercepting the cloud OTA download. It is to
the firmware OTA what [`tuya-convert`](https://github.com/ct-Open-Source/tuya-convert)
is to the provisioning flow.

## How it works (one picture)

```
   cloud  ──"update available"──▶  device
   device ──MQTT: "ok, updating"─▶ cloud
   device ──HTTP GET firmware────▶ [ YOUR router: redirect :80 ]
                                       │
                                       ▼
                                   your OTA server  ──your ESPHome image──▶ device
   device reflashes, reboots, drops the cloud, raises its own AP → you adopt it locally
```

The genuine firmware's download is the only thing you replace. The cloud still does the
ordering; you never touch signing (there is none to touch).

## Quick start

```bash
pip install pyvesync        # for the cloud query/trigger scripts
# 0. recon
export VESYNC_USERNAME='you@example.com' VESYNC_PASSWORD='...' VESYNC_COUNTRY='US'
./scripts/query_device_info.py
# 1. is there a pending update?
./scripts/query_firmware.py            # look for the plugin with isMainFw: true
# 2. download the genuine OTA (from OUTSIDE the trap) and wrap your image
curl -s -o genuine.bin "<latestVersionUrl from step 1>"
./scripts/wrap_with_genuine_header.py genuine.bin firmware.ota.bin output.bin
# 3. serve it + set up the router trap (see docs/router-trap.md)
./scripts/serve_ota.py --bind 0.0.0.0 --port 18080 --file output.bin
# 4. press "Update" in the official app  → device fetches YOUR image
```

Step by step, with the gotchas that cost us time:
[`docs/method.md`](docs/method.md).

## Documentation

| Doc | What |
|---|---|
| [`docs/method.md`](docs/method.md) | The full step-by-step and the hard-won lessons |
| [`docs/router-trap.md`](docs/router-trap.md) | The NAT trap (pfSense + nftables), scoped to one device |
| [`docs/preconditions-and-safety.md`](docs/preconditions-and-safety.md) | When it applies, what bricks it, legal/ethical framing |
| [`cases/levoit-core300s/`](cases/levoit-core300s/README.md) | The validated case, config, protocol notes |
| [`scripts/`](scripts/) | The cloud query/trigger + wrap + serve scripts |

## Tested and to-be-tested

Legend: ✅ tested in hand · ❓ needs testing (plausible, untried) · ❓ only indirect hints.

| Device | Cloud | MCU | Status | Basis |
|---|---|---|---|---|
| Levoit Core 300S (US) | VeSync | ESP32-SOLO-1C | ✅ tested in hand | [case write-up](cases/levoit-core300s/README.md) |
| Levoit Core 200S / 400S / 600S | VeSync | ESP32 variants | ❓ needs testing | same `tuct/levoit` family; OTA header/offsets unverified |
| Other VeSync / Etekcity ESP32 devices | VeSync | ESP32 | ❓ needs testing | only if they meet the preconditions |
| Other brands, plain-HTTP OTA, no signing | — | ESP32 | ❓ only hints | port the API + header; the structure is the same |

**Tried it on another device?** [Tell us with the report template →](REPORT.md) — whether
it worked or not, and whether or not your model is in the table. Please do **not** add any
copy of a vendor's firmware binary (see [Credits](CREDITS.md)).

## Credits & prior art

Built on others' work — see [`CREDITS.md`](CREDITS.md). In short: the device logic is
the [`tuct/levoit`](https://github.com/tuct/levoit) ESPHome component; several scripts
derive from [`nico202/levoit-core300s-ota-wifi-flash`](https://github.com/nico202/levoit-core300s-ota-wifi-flash)
(MIT); the "escape the IoT cloud without soldering" idea has precedent in
[`tuya-convert`](https://github.com/ct-Open-Source/tuya-convert) and
[`tuya-cloudcutter`](https://github.com/tuya-cloudcutter/tuya-cloudcutter). Our own
contribution is the byte-identical-header method (`wrap_with_genuine_header.py`) and the
"trigger from the app, not the API" / "measure the bytes" lessons.

## Who made this

> The purifier never needed the internet to clean the air. The cloud only decided who got
> to control it.

Who gets to control something you already own? That's one of the questions behind
**Techthropic**, a documentary channel, in Spanish, about how technology changes culture,
power, the economy and daily life. The first films are on the way:
**[subscribe on YouTube to catch the first one](https://www.youtube.com/@Techthropic)**.

Also on [Instagram](https://www.instagram.com/techthropic) ·
[TikTok](https://www.tiktok.com/@techthropic) · [X](https://x.com/techthropic).

## License

Code under [MIT](LICENSE). Documentation (the `docs/` and case write-ups) under
[CC BY-SA 4.0](docs/LICENSE-docs.md). Third-party scripts keep their own license
([`scripts/LICENSE-nico202`](scripts/LICENSE-nico202)). The vendor firmware is **not**
included and is not ours to license.

The reverse engineering and the write-up were done by a human operator working with the
help of an AI assistant (Claude).
