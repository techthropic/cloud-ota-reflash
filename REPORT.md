# Report template — "I tried it on a device"

Thanks for reporting back. **It helps whether it worked or not**, and whether or not your
model is already in the table. Open an issue (or a PR adding a table row) and fill in what
you can. Copy the block below.

> **Do not paste** your account credentials, API/OTA keys, `cid`/`uuid`, MAC addresses,
> or a copy of the vendor's firmware. Device identifiers are not needed to confirm a
> result. Redact them if they appear in any log you quote.

```
### Device
- Model and region (as on the label):
- Cloud / app:
- MCU, if known (ESP32 variant):
- Firmware version the cloud announced (e.g. 1.1.x):

### Preconditions (what you checked)
- OTA downloads over plain HTTP?            yes / no / didn't check
- Secure Boot / signature absent?           yes / no / didn't check (how you checked)
- A pending update was offered?             yes / no

### What you did
- Firmware you flashed (ESPHome component / version):
- Wrapped with wrap_with_genuine_header.py or make_ota.py?
- Triggered from the app or the API?

### Result
- [ ] Worked end-to-end
- [ ] Partially (describe)
- [ ] Failed (describe)
- Bytes transferred before any abort (full size vs ~a few KB):
- Anything the docs got wrong or didn't cover:

### Notes for the table
- Suggested status: ✅ tested in hand / ❓ needs testing / ❓ only hints
```

If you found the method or the docs wrong, say so plainly — a correction is as valuable
as a success.
