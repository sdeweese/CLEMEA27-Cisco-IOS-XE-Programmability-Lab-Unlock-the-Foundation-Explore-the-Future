# NetBox as Source of Truth

## Drive IOS XE Configuration from NetBox

!!! info "Tested with"
    - **NetBox:** 4.x
    - **pynetbox:** 7.4+
    - **Device:** Cisco Catalyst C9300 running IOS XE 26.x
    - **Terraform module:** `netascode/nac-iosxe/iosxe`

## Student Quick Path

1. **Demo 1 - Explore NetBox.** Find your pod's site, switch, VLANs, and IPs in the UI and API.
2. **Demo 2 - Read intent with pynetbox.** Query NetBox from Python.
3. **Demo 3 - NetBox → NetAsCode.** Generate `*.nac.yaml` from NetBox and apply it atomically.
4. **Demo 4 - Change intent in NetBox.** Add a VLAN in NetBox and watch it land on the switch.

---

## Why a Source of Truth?

Without a source of truth, intent lives in spreadsheets, tickets, and people's heads, and the running config becomes the only record of what the network "should" be. A source of truth flips that:

| Without a SoT | With NetBox |
|---|---|
| Running config is the record | NetBox is the record; the device is checked against it |
| VLAN and IP data spread across files | One API for sites, devices, VLANs, prefixes, and IPs |
| Hand-edited automation inputs | Automation inputs generated from NetBox |
| Drift is found by accident | Drift is found by a routine `terraform plan` |

```mermaid
flowchart LR
  OP["Operator"] -->|"edit intent"| NB["NetBox"]
  NB -->|"netbox_to_nac.py"| NAC["netascode/data/*.nac.yaml"]
  NAC -->|"terraform apply<br/>(atomic commit)"| SW["Catalyst 9300"]
  SW -.->|"terraform plan<br/>(drift check)"| NAC
```

---

## Prerequisites

- NetBox URL and an API token (provided by instructors)
- Python 3.10+ on the VM
- The [NetAsCode for IOS XE](../netascode/netascode-iosxe.md) project initialized (`terraform init`)

Set up the environment:

```bash
cd ~/CLEMEA27-Cisco-IOS-XE-Programmability-Lab-Unlock-the-Foundation-Explore-the-Future/source-of-truth
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export NETBOX_URL=http://10.1.1.3:8000
export NETBOX_TOKEN=<your-api-token>
```

!!! note "Instructor setup"
    The pod's NetBox is pre-seeded with `seed_netbox.py`. If your NetBox is empty, run `python seed_netbox.py`. It is safe to re-run.

---

## Demo 1: Explore NetBox

### Objective
Find the pod's intended state in the NetBox UI and REST API.

### Steps

1. Open NetBox in a browser (use the VS Code **PORTS** tab to forward port `8000` if needed) and log in.

2. Browse to **Organization → Sites → CLEMEA27 Lab Pod**. Note the device `c9300-pod` and the site VLANs `110 DEV`, `120 PROD`, and `130 IOT`.

3. Open **Devices → c9300-pod → Interfaces** and find `Loopback100` with `10.100.100.1/32`, and the management interface with the primary IP `10.1.1.55/24`.

4. Query the same data with the REST API:

    ```bash
    curl -s -H "Authorization: Token $NETBOX_TOKEN" \
      "$NETBOX_URL/api/dcim/devices/?name=c9300-pod" | python3 -m json.tool | head -40

    curl -s -H "Authorization: Token $NETBOX_TOKEN" \
      "$NETBOX_URL/api/ipam/vlans/?site=clemea27-lab-pod" \
      | python3 -c 'import json,sys; [print(v["vid"], v["name"]) for v in json.load(sys.stdin)["results"]]'
    ```

    Everything in the UI is available through the API. That is what makes NetBox usable as an automation source.

---

## Demo 2: Read Intent with pynetbox

### Objective
Use the `pynetbox` client library to query NetBox from Python.

### Steps

1. Start a Python shell:

    ```bash
    python3
    ```

2. Run:

    ```python
    import os, pynetbox
    nb = pynetbox.api(os.environ["NETBOX_URL"], token=os.environ["NETBOX_TOKEN"])

    site = nb.dcim.sites.get(slug="clemea27-lab-pod")
    for d in nb.dcim.devices.filter(site_id=site.id):
        print(d.name, d.device_type.model, d.primary_ip4)

    for v in nb.ipam.vlans.filter(site_id=site.id):
        print(v.vid, v.name)

    for ip in nb.ipam.ip_addresses.filter(device="c9300-pod"):
        print(ip.assigned_object.name, ip.address)
    ```

3. Exit with `exit()`.

---

## Demo 3: NetBox → NetAsCode → Device

### Objective
Generate NetAsCode YAML from NetBox and apply it as one atomic transaction.

### Steps

1. Render the YAML. This overwrites the hand-written file from the NetAsCode module:

    ```bash
    python netbox_to_nac.py --site clemea27-lab-pod --out ../netascode/data
    cat ../netascode/data/c9300-pod.nac.yaml
    ```

    ```yaml
    # Generated from NetBox by netbox_to_nac.py - do not edit
    iosxe:
      devices:
      - name: c9300-pod
        host: 10.1.1.55
        configuration:
          system:
            hostname: c9300-pod
          vlan:
            vlans:
            - id: 110
              name: DEV
            - id: 120
              name: PROD
            - id: 130
              name: IOT
          interfaces:
            loopbacks:
            - id: 100
              description: Managed by NetBox
              ipv4:
                address: 10.100.100.1
                address_mask: 255.255.255.255
    ```

    The script maps NetBox objects to the NetAsCode data model:

    | NetBox | NetAsCode YAML |
    |---|---|
    | Device name | `name`, `configuration.system.hostname` |
    | Device primary IPv4 | `host` |
    | Site VLANs | `configuration.vlan.vlans` |
    | `LoopbackN` interfaces + IPv4 | `configuration.interfaces.loopbacks` |

2. Preview and apply:

    ```bash
    cd ../netascode
    terraform plan
    terraform apply
    ```

    The plan shows only the differences between NetBox intent and what Terraform last applied (for example VLAN `130 IOT` and the new loopback description).

3. Verify on the switch:

    ```
    show vlan brief
    show run interface Loopback100
    ```

---

## Demo 4: Change Intent in NetBox

### Objective
Make a network change **only in NetBox** and let the pipeline carry it to the device.

### Steps

1. In the NetBox UI, go to **IPAM → VLANs → Add** and create VLAN `140` named `GUEST` at site **CLEMEA27 Lab Pod**.

2. Regenerate and plan:

    ```bash
    cd ../source-of-truth
    python netbox_to_nac.py --site clemea27-lab-pod --out ../netascode/data
    cd ../netascode
    terraform plan -detailed-exitcode; echo "exit code: $?"
    ```

    Exit code `2` means NetBox intent and the device differ. The plan creates VLAN 140.

3. Apply:

    ```bash
    terraform apply
    ```

4. **Drift the other way**: on the switch, run `no vlan 140`. Run `terraform plan` again. Terraform sees the device no longer matches NetBox and plans to restore VLAN 140.

---

## Production Patterns

- **Run the pipeline in CI**: NetBox webhook or event rule → CI job → `netbox_to_nac.py` → `terraform plan` (posted for review) → approval → `terraform apply`.
- **Scope with tags or roles**: Filter NetBox devices by tag, role, or status so only production-ready devices are rendered.
- **Use config contexts** for settings that don't have a first-class NetBox model (NTP servers, banners, SNMP).
- **Schedule drift checks**: a nightly `terraform plan -detailed-exitcode` flags any device that no longer matches NetBox.

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| `KeyError: 'NETBOX_URL'` | Export `NETBOX_URL` and `NETBOX_TOKEN` in the current shell |
| `403 Forbidden` from NetBox | Check the token and that it has read (and write, for seeding) permissions |
| `Site '...' not found` | Check the site slug in NetBox (**Organization → Sites**) |
| `has no primary IPv4 address` | Assign a primary IPv4 to the device in NetBox |
| Plan shows unexpected removals | Something in NetBox was deleted or renamed. NetBox is the intent; fix it there |

---

## Additional Resources

- [NetBox documentation](https://netboxlabs.com/docs/netbox/)
- [pynetbox](https://github.com/netbox-community/pynetbox)
- [NetBox REST API](https://netboxlabs.com/docs/netbox/integrations/rest-api/)
- [Network as Code](https://netascode.cisco.com/)

## Summary

- NetBox holds the intended state of the network and exposes it through a full API.
- `netbox_to_nac.py` turns NetBox intent into NetAsCode YAML, so nobody edits YAML by hand.
- Terraform applies that intent as a single atomic transaction and detects drift on every plan.

---

## Next Steps

✅ Completed: NetBox as Source of Truth

**Explore more:**

- [Source of Truth Overview](index.md)
- [Atomic Operations](../atomic-operations/index.md)
- [Network as Code](../netascode/index.md)
- [Resources](../resources/index.md)
