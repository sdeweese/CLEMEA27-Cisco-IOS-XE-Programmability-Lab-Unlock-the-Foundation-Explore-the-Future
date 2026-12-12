#!/usr/bin/env python3
"""Seed NetBox with the lab pod intent (site, switch, VLANs, loopback).

Safe to re-run: existing objects are reused, not duplicated.

Usage:
    export NETBOX_URL=http://10.1.1.3:8000
    export NETBOX_TOKEN=<api-token>
    python seed_netbox.py
"""
import os

import pynetbox

SITE = {"name": "CLEMEA27 Lab Pod", "slug": "clemea27-lab-pod"}
MANUFACTURER = {"name": "Cisco", "slug": "cisco"}
DEVICE_TYPE = {"model": "C9300-24P", "slug": "c9300-24p"}
ROLE = {"name": "Access Switch", "slug": "access-switch", "color": "2196f3"}
DEVICE_NAME = "c9300-pod"
MGMT = {"name": "GigabitEthernet0/0", "address": "10.1.1.55/24"}
LOOPBACK = {"name": "Loopback100", "description": "Managed by NetBox", "address": "10.100.100.1/32"}
VLANS = [(110, "DEV"), (120, "PROD"), (130, "IOT")]


def get_or_create(endpoint, lookup, **extra):
    obj = endpoint.get(**lookup)
    return obj or endpoint.create(**lookup, **extra)


def assign_ip(nb, interface, address):
    ip = nb.ipam.ip_addresses.get(address=address)
    if ip is None:
        ip = nb.ipam.ip_addresses.create(
            address=address,
            assigned_object_type="dcim.interface",
            assigned_object_id=interface.id,
        )
    return ip


def main():
    nb = pynetbox.api(os.environ["NETBOX_URL"], token=os.environ["NETBOX_TOKEN"])

    site = get_or_create(nb.dcim.sites, {"slug": SITE["slug"]}, name=SITE["name"])
    mfr = get_or_create(nb.dcim.manufacturers, {"slug": MANUFACTURER["slug"]}, name=MANUFACTURER["name"])
    dtype = get_or_create(nb.dcim.device_types, {"slug": DEVICE_TYPE["slug"]}, model=DEVICE_TYPE["model"], manufacturer=mfr.id)
    role = get_or_create(nb.dcim.device_roles, {"slug": ROLE["slug"]}, name=ROLE["name"], color=ROLE["color"])
    device = get_or_create(nb.dcim.devices, {"name": DEVICE_NAME, "site_id": site.id}, device_type=dtype.id, role=role.id, site=site.id)

    mgmt = get_or_create(nb.dcim.interfaces, {"device_id": device.id, "name": MGMT["name"]}, device=device.id, type="1000base-t", mgmt_only=True)
    mgmt_ip = assign_ip(nb, mgmt, MGMT["address"])
    if not device.primary_ip4 or device.primary_ip4.id != mgmt_ip.id:
        device.primary_ip4 = mgmt_ip.id
        device.save()

    loop = get_or_create(nb.dcim.interfaces, {"device_id": device.id, "name": LOOPBACK["name"]}, device=device.id, type="virtual", description=LOOPBACK["description"])
    assign_ip(nb, loop, LOOPBACK["address"])

    for vid, name in VLANS:
        get_or_create(nb.ipam.vlans, {"vid": vid, "site_id": site.id}, name=name, site=site.id)

    print(f"Seeded NetBox site '{site.name}' with device '{device.name}', {len(VLANS)} VLANs, and {LOOPBACK['name']}.")


if __name__ == "__main__":
    main()
