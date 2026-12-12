#!/usr/bin/env python3
"""Render NetAsCode IOS XE YAML from NetBox intent.

Reads every device at a NetBox site and writes one `<device>.nac.yaml`
file per device with hostname, site VLANs, and loopback interfaces.

Usage:
    export NETBOX_URL=http://10.1.1.3:8000
    export NETBOX_TOKEN=<api-token>
    python netbox_to_nac.py --site clemea27-lab-pod --out ../netascode/data
"""
import argparse
import ipaddress
import os
import re
from pathlib import Path

import pynetbox
import yaml

LOOPBACK_RE = re.compile(r"^Loopback(\d+)$")


def loopbacks_for(nb, device):
    loopbacks = []
    for intf in nb.dcim.interfaces.filter(device_id=device.id):
        match = LOOPBACK_RE.match(intf.name)
        if not match:
            continue
        entry = {"id": int(match.group(1))}
        if intf.description:
            entry["description"] = intf.description
        ips = [ip for ip in nb.ipam.ip_addresses.filter(interface_id=intf.id) if ip.family.value == 4]
        if ips:
            iface = ipaddress.ip_interface(ips[0].address)
            entry["ipv4"] = {"address": str(iface.ip), "address_mask": str(iface.netmask)}
        loopbacks.append(entry)
    return sorted(loopbacks, key=lambda l: l["id"])


def device_intent(nb, device, vlans):
    if not device.primary_ip4:
        raise SystemExit(f"Device {device.name} has no primary IPv4 address in NetBox")
    config = {"system": {"hostname": device.name}}
    if vlans:
        config["vlan"] = {"vlans": vlans}
    loopbacks = loopbacks_for(nb, device)
    if loopbacks:
        config["interfaces"] = {"loopbacks": loopbacks}
    return {
        "name": device.name,
        "host": str(ipaddress.ip_interface(device.primary_ip4.address).ip),
        "configuration": config,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--site", required=True, help="NetBox site slug")
    parser.add_argument("--out", default="../netascode/data", help="Output directory for *.nac.yaml files")
    args = parser.parse_args()

    nb = pynetbox.api(os.environ["NETBOX_URL"], token=os.environ["NETBOX_TOKEN"])
    site = nb.dcim.sites.get(slug=args.site)
    if site is None:
        raise SystemExit(f"Site '{args.site}' not found in NetBox")

    vlans = sorted(
        ({"id": v.vid, "name": v.name} for v in nb.ipam.vlans.filter(site_id=site.id)),
        key=lambda v: v["id"],
    )

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for device in nb.dcim.devices.filter(site_id=site.id):
        path = out / f"{device.name}.nac.yaml"
        data = {"iosxe": {"devices": [device_intent(nb, device, vlans)]}}
        path.write_text("# Generated from NetBox by netbox_to_nac.py - do not edit\n" + yaml.safe_dump(data, sort_keys=False))
        print(f"Wrote {path}")


if __name__ == "__main__":
    main()
