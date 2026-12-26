#!/usr/bin/env python3
"""
wrap_with_genuine_header.py — wrap an ESP application image (e.g. ESPHome) in a
vendor OTA container by COPYING the header of a genuine package byte-for-byte and
changing only the MD5 to match the new payload.

Why this method and not building the header from field offsets:
  A header builder (see make_ota.py) writes the 128-byte header from FIXED offsets,
  but those offsets are NOT universal across firmware builds. On the Levoit Core
  300S (US) the firmware validates the REGION at offset 76, while make_ota.py wrote
  it at offset 77 (off-by-one). The device read 0xFF where it expected "US" and
  ABORTED the download after ~9 KB (the classic "header rejected" symptom). Copying
  the genuine header removes every offset assumption: the result is byte-identical
  to what THAT firmware accepts, except the MD5 (which is the hash of the payload).

Flow:
  1. Get the genuine OTA URL (query_firmware.py / fetch_ota_info.py, field
     latestVersionUrl, plain HTTP) and download it from OUTSIDE any redirection:
        curl -s -o genuine.bin "http://<fw-host>/.../Core300s_US_ota_vX.Y.Z.rel.bin"
  2. Build your ESP application image (firmware.ota.bin, starts with 0xE9).
  3. Wrap:
        ./wrap_with_genuine_header.py genuine.bin firmware.ota.bin output.bin
  4. Serve output.bin with serve_ota.py and intercept the download (see README).

The genuine header MUST be of the same version/model/region you intend to pass off:
the firmware compares the header version against the version the cloud announced
for that update.
"""
from __future__ import annotations
import argparse, hashlib, sys

HEADER_SIZE = 128

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("genuine", help="genuine vendor OTA package (128B header + payload)")
    ap.add_argument("app_image", help="your ESP application image (firmware.ota.bin, starts with 0xE9)")
    ap.add_argument("output", help="output package to serve")
    ap.add_argument("--show", action="store_true", help="print the resulting header and exit")
    args = ap.parse_args()

    g = open(args.genuine, "rb").read()
    app = open(args.app_image, "rb").read()
    if len(g) < HEADER_SIZE:
        print("the genuine package is shorter than the header", file=sys.stderr); return 2
    if not app:
        print("empty app image", file=sys.stderr); return 2
    if app[0] != 0xE9:
        print(f"WARNING: the app does not start with 0xE9 (0x{app[0]:02x}); is it an ESP application image?",
              file=sys.stderr)

    md5 = hashlib.md5(app).hexdigest().upper().encode("ascii")   # MD5 of the NEW payload
    hdr = bytearray(g[:HEADER_SIZE])                             # REAL header from the genuine package
    hdr[0:32] = md5                                              # the only field that changes
    pkg = bytes(hdr) + app
    open(args.output, "wb").write(pkg)

    def field(a, b): return hdr[a:b].rstrip(b"\xff").decode("ascii", "replace")
    print(f"wrote {args.output}: 128 B header + {len(app)} B payload = {len(pkg)} B")
    print(f"  name    : {field(36,44)!r}")
    print(f"  version : {field(52,58)!r}")
    print(f"  region  : {hdr[76:78].decode('ascii','replace')!r} (offset 76)")
    print(f"  MD5     : {field(0,32)}  (of the new payload)")
    print(f"  header identical to genuine except MD5: {bool(pkg[32:128]==g[32:128])}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
