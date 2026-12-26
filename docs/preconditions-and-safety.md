# Preconditions and safety

Read this before you touch the device. If your unit does not meet the preconditions,
this route does not apply, and pushing it anyway can brick the device.

## Preconditions (all must hold)

1. **The device carries an ESP32 (or another reflashable MCU) that the cloud updates
   as its "application".** On the Levoit Core 300S the ESP32 is the WiFi bridge; a
   second MCU runs the fan and sensor and is **not** touched.
2. **The OTA downloads over plain HTTP**, not only HTTPS with a validated certificate.
   If it only ever comes down over verified HTTPS, simple interception will not work.
3. **No Secure Boot and no signature check** — the bootloader accepts any valid image
   inside the vendor's container. Verify this before you commit (see the check below).
4. **There is a pending update** the cloud will offer: the header version must equal
   the version the cloud announces. No announced update, nothing to hijack.
5. **You control the device's network** (your own router: DNS/NAT) or can sit on its
   L2 segment. And you control where your own firmware will live afterward.

## Check for Secure Boot / flash encryption first

This route does not write over serial, but the same caution applies: **before trusting
it, confirm the module is not locked.** If you ever do open the unit and go the serial
route, read the full flash and verify it **before** any `erase`/`write`, and read the
security state without modifying anything:

```
esptool.py --no-stub get_security_info
espefuse.py -p <PORT> summary
```

Do **not** use `--force`. If Secure Boot or flash encryption is enabled, do not erase —
leave the original module intact and add a separate ESP32 on the UART instead.

## There is no stock-firmware backup via the OTA route

The over-the-air route cannot dump the existing firmware; a backup is only possible
over serial, by opening the device. **The trigger is the point of no return.** Decide
you are comfortable with that before you fire it. The "one-shot" safeguard in
[`router-trap.md`](router-trap.md) means a *failed* attempt leaves the stock firmware
intact — but a *successful* one overwrites it with no way back to stock.

## Electrical

If you ever cable the UART or the bootloader: **3.3 V, never 5 V.** Back up the full
flash first if you can reach it.

## Scope, legality and ethics

- **This is for a device you own.** The purpose is interoperability and local control:
  running your own firmware on your own hardware so it keeps working without a vendor
  cloud. It is the same ground as projects like `tuya-convert` / `tuya-cloudcutter`,
  framed as "here are the means to back up the original and flash an alternative".
- **It only works where there is no code-signing to defeat** (precondition 3). It does
  not break or circumvent a signature or Secure Boot; it relies on their **absence**.
  If a firmware is signed, this route simply does not apply — do not try to force it.
- **Do not redistribute the vendor's firmware.** The genuine binary is the vendor's
  copyrighted work. You download it directly from the vendor for the one step that
  needs its header; this project does **not** ship it, and neither should any fork.
  Point to the vendor's URL, not to a copy.
- **Report safety-affecting bugs to the vendor first.** This project is about control
  and longevity, not about weakening a product people are still using.
- **Check your local rules.** Anti-circumvention law (e.g. DMCA §1201 in the US and its
  repair/interoperability exemptions) varies by country and over time. You are
  responsible for your own use.
