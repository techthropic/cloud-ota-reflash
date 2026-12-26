# Changelog

All notable changes to this project are documented here. The format is loosely based on
[Keep a Changelog](https://keepachangelog.com/), and this project follows
[semantic versioning](https://semver.org/).

## 0.1.0 - 2026-12-26

First public release of **cloud-ota-reflash**: documentation and scripts for a no-solder
way to put your own firmware on a cloud IoT device, by letting the vendor cloud order an
over-the-air update and intercepting only the download. The device reflashes itself and
comes back fully local — no case opened, no serial header soldered.

### Added

- End-to-end method with the byte-identical OTA header technique
  (`wrap_with_genuine_header.py`) and the off-by-one lesson that cost us time —
  [`docs/method.md`](docs/method.md).
- The router trap (redirect the firmware download over HTTP, block the genuine firmware),
  generic and scoped to one device — [`docs/router-trap.md`](docs/router-trap.md).
- Preconditions and safety: when it applies and what bricks it —
  [`docs/preconditions-and-safety.md`](docs/preconditions-and-safety.md).
- Cloud recon / trigger scripts (`pyvesync`), the OTA server and the image wrapper —
  [`scripts/`](scripts/).
- Fully validated Levoit Core 300S case → ESPHome in Home Assistant, 20 entities,
  cloud-free — [`cases/levoit-core300s/`](cases/levoit-core300s/README.md).
- Report template to tell us about other devices — [`REPORT.md`](REPORT.md).

### Status

Beta. Validated end to end on exactly **one** unit, a Levoit Core 300S (US region). Every
other device in the compatibility table is reasoning, not a result — treat it as untested.
This works only where the firmware is not code-signed and has no Secure Boot; it relies on
their absence, it does not defeat them.

This is interoperability / right-to-repair tooling for a device you own. It does not keep
the stock firmware and it is not a VeSync account hack.
