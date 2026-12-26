# The router trap

The trap has one job: when the device tries to download its firmware over plain HTTP,
send that request to **your** OTA server instead of the vendor's, while still letting
the device talk to the cloud so the cloud will order the update in the first place.

Do it on a router you own. It is cleaner and more auditable than ARP spoofing, and you
can scope it so it touches only the one device.

> All addresses below are **placeholders** (documentation ranges from RFC 5737 and
> RFC 1918). Substitute your own. Nothing here describes any real network.

## What to allow and what to redirect

For the device's traffic only:

| Traffic | Action | Why |
|---|---|---|
| TCP **80** → anywhere | **redirect** to your OTA server | this is the firmware download; you want to serve your own binary |
| TCP **443** → firmware host | **block** | stops the device fetching the genuine firmware over HTTPS if it ever tries |
| MQTT (e.g. TCP **1883**) → anywhere | **allow** | the channel the cloud uses to order the OTA; the broker IP can rotate, so allow the port, not one IP |
| Registration API (TCP **443** → app endpoint) | **allow** | the device must stay registered for the cloud to offer an update |
| everything else out | **block** | zero collateral, and the device cannot phone home by another path |

Two rules do the real work: **NAT/redirect :80 → your server** and **block :443 to the
firmware host**. Put the redirect rule **above** any general "allow" rule, or it won't
match.

### Scope it tightly

Point the trap at the **device's address only**, or — better — park the device in an
otherwise **empty DHCP pool** and scope the rules to that pool. Then even if you get an
address wrong, nothing else is affected. Back up your router config before you start,
and have a one-command revert ready; you will undo all of this as soon as the flash
succeeds.

## pfSense (web UI / rules)

On the interface the device sits on, with its source = the device IP or the empty pool,
ordered **above** the general pass rule:

1. **Port forward (NAT):** redirect `TCP 80` from the device to
   `OTA_SERVER_IP:18080` (your `serve_ota.py`). pfSense auto-creates the matching pass
   rule; keep it above the IoT-blocking rules.
2. **Pass** `TCP 1883` from the device to any destination (the broker).
3. **Pass** `TCP 443` from the device to the registration endpoint
   (`smartapi.example-cloud.com`). Use an FQDN alias; note that these are usually AWS
   load balancers whose IPs rotate, so the alias may lag — give it a moment to resolve.
4. **Block** `TCP 443` from the device to the firmware host (`fw.example-cloud.com`)
   and block the rest of the device's outbound.

Before: save a copy of `config.xml`. After a successful flash: delete the rules and the
aliases and reload the ruleset, then confirm nothing is left.

### Gotcha: cached broker IP

Some firmware ignores DHCP-provided DNS and connects to a **hard-coded/cached broker
IP** from a previous pairing, bypassing DNS entirely. If your block-all drops that IP,
MQTT never connects and the device never registers — so the cloud never offers an
update. Fix: allow the MQTT **port** to any destination (as in rule 2), not just the
resolved broker IP.

## nftables (a Linux box acting as the gateway)

Same logic, if your router is a Linux box. `DEVICE_IP` is the device,
`OTA_SERVER_IP:18080` is your `serve_ota.py`, `FW_HOST_IP` is the firmware host.

```nft
table ip ota_trap {
    chain prerouting {
        type nat hook prerouting priority dstnat;
        # firmware download: send the device's HTTP to our server
        ip saddr DEVICE_IP tcp dport 80 dnat to OTA_SERVER_IP:18080
    }
    chain forward {
        type filter hook forward priority filter; policy accept;
        # let the device register and receive the OTA order
        ip saddr DEVICE_IP tcp dport 1883 accept
        # block the genuine firmware over HTTPS
        ip saddr DEVICE_IP ip daddr FW_HOST_IP tcp dport 443 drop
    }
}
```

Keep it minimal and remove the table (`nft delete table ip ota_trap`) the moment the
flash is done.

## The "one shot" principle

While the trap (NAT 80 + block 443) is active **before** you expose the device, the
device **cannot** fetch the genuine firmware no matter what — a failed attempt leaves
the stock firmware intact and is retriable. The only real risk is connecting the device
to the cloud **without** the trap in place (for example on some other network). So:
**keep the device unplugged until the trap is up and verified.**
