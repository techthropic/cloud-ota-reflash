#!/usr/bin/env python3
"""Draw the method diagram as an SVG, so it can be edited and regenerated.

Usage:  ./diagram.py            # writes method.svg next to this script
        ./diagram.py OUT.svg

The SVG carries its own light card background and dark text, so it reads the same on
GitHub's light and dark themes. No external fonts or network. Numbered steps 1-5 read
the flow in order.
"""
import sys, pathlib

W, H = 980, 470
BG, CARD, INK, SUB, ACC, FW = "#ffffff", "#eef1f5", "#1f2328", "#59636e", "#0969da", "#cf222e"
FONT = "-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif"


def box(x, y, w, h, title, sub, stroke=INK, title_fill=INK):
    t = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{CARD}" stroke="{stroke}" stroke-width="2.5"/>'
    t += f'<text x="{x+w/2}" y="{y+(h/2-6 if sub else h/2+6)}" text-anchor="middle" font-size="19" font-weight="700" fill="{title_fill}">{title}</text>'
    if sub:
        t += f'<text x="{x+w/2}" y="{y+h/2+16}" text-anchor="middle" font-size="13.5" fill="{SUB}">{sub}</text>'
    return t


def step(n, x, y):
    return (f'<circle cx="{x}" cy="{y}" r="14" fill="{ACC}"/>'
            f'<text x="{x}" y="{y+5}" text-anchor="middle" font-size="15" font-weight="700" fill="#fff">{n}</text>')


def arrow(x1, y1, x2, y2, color=INK, dash=False, marker="a"):
    d = ' stroke-dasharray="7 5"' if dash else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="2.5"{d} marker-end="url(#{marker})"/>'


def label(x, y, text, color=INK, anchor="middle", weight="400"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="14" font-weight="{weight}" fill="{color}">{text}</text>'


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "method.svg")
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}">']
    s.append(f'<defs>'
             f'<marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7.5" markerHeight="7.5" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{INK}"/></marker>'
             f'<marker id="b" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7.5" markerHeight="7.5" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{ACC}"/></marker>'
             f'<marker id="r" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7.5" markerHeight="7.5" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{FW}"/></marker>'
             f'</defs>')
    s.append(f'<rect x="0" y="0" width="{W}" height="{H}" rx="16" fill="{BG}"/>')
    s.append(f'<text x="{W/2}" y="40" text-anchor="middle" font-size="22" font-weight="700" fill="{INK}">Reflash by intercepting the cloud OTA — no soldering</text>')

    # --- boxes ---
    s.append(box(60, 90, 230, 78, "Vendor cloud", "orders the update"))
    s.append(box(375, 90, 230, 78, "Device (ESP32)", "downloads its firmware"))
    s.append(box(690, 90, 230, 78, "Your OTA server", "holds YOUR firmware", ACC, ACC))
    # router box, taller, with two sub lines (the trap)
    s.append(f'<rect x="375" y="296" width="230" height="92" rx="12" fill="{CARD}" stroke="{ACC}" stroke-width="2.5"/>')
    s.append(f'<text x="490" y="324" text-anchor="middle" font-size="19" font-weight="700" fill="{ACC}">Your router — the trap</text>')
    s.append(f'<text x="490" y="348" text-anchor="middle" font-size="13.5" fill="{SUB}">redirect :80 to your server</text>')
    s.append(f'<text x="490" y="368" text-anchor="middle" font-size="13.5" fill="{FW}" font-weight="700">block genuine firmware :443</text>')

    # --- cloud <-> device ---
    s.append(arrow(290, 118, 375, 118))
    s.append(step(1, 332, 102))
    s.append(label(332, 140, '"update available"', SUB))
    s.append(arrow(375, 150, 290, 150, SUB))
    s.append(step(2, 332, 164))
    s.append(label(332, 186, 'device: "ok, updating" (MQTT)', SUB))

    # --- device -> router (download) ---
    s.append(arrow(460, 168, 460, 296))
    s.append(step(3, 460, 232))
    s.append(label(475, 236, "GET firmware (HTTP)", INK, "start"))

    # --- router -> OTA server (redirect) ---
    s.append(arrow(605, 342, 805, 168, ACC, marker="b"))
    s.append(step(4, 712, 262))
    s.append(label(728, 266, "redirected", ACC, "start", "700"))

    # --- OTA server -> device (your image) ---
    s.append(arrow(690, 120, 605, 120, ACC, marker="b"))
    s.append(step(5, 648, 104))
    s.append(label(648, 92, "your image", ACC, "middle", "700"))

    # --- closing notes ---
    s.append(f'<text x="{W/2}" y="424" text-anchor="middle" font-size="14.5" fill="{FW}" font-weight="700">The genuine firmware over :443 is blocked, so only your image ever reaches the device.</text>')
    s.append(f'<text x="{W/2}" y="450" text-anchor="middle" font-size="14" fill="{SUB}">Works only where the firmware is unsigned and downloads over plain HTTP. For a device you own.</text>')
    s.append("</svg>")
    out.write_text("\n".join(s))
    print("wrote", out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
