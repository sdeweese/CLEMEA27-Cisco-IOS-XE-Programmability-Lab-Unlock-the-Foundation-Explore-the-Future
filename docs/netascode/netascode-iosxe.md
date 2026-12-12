# NetAsCode for IOS XE

## Intent-Driven Configuration with YAML and Terraform

!!! info "Tested with"
    - **Device:** Cisco Catalyst C9300 running IOS XE 26.x
    - **Terraform:** 1.9.0+
    - **Module:** [`netascode/nac-iosxe/iosxe`](https://registry.terraform.io/modules/netascode/nac-iosxe/iosxe/latest)
    - **Provider:** [`CiscoDevNet/iosxe`](https://registry.terraform.io/providers/CiscoDevNet/iosxe/latest/docs) 1.2.0+ (NETCONF)

## Student Quick Path

1. **Demo 1 - Explore the project.** Read `main.tf` and the YAML intent file. No device changes.
2. **Demo 2 - Plan and apply.** Push hostname, VLANs, and a loopback as **one atomic transaction**.
3. **Demo 3 - Change intent.** Edit YAML, then plan and apply only the delta.
4. **Demo 4 - Detect drift.** Change the switch by hand and let Terraform find it.

---

## Why NetAsCode?

With the raw Terraform provider you write one HCL resource per object:

```hcl
resource "iosxe_vlan" "dev" {
  vlan_id = 110
  name    = "DEV"
}

resource "iosxe_vlan" "prod" {
  vlan_id = 120
  name    = "PROD"
}
```

With NetAsCode you describe the switch once, in YAML, and the module creates the right resources:

```yaml
iosxe:
  devices:
    - name: c9300-pod
      host: 10.1.1.55
      configuration:
        vlan:
          vlans:
            - id: 110
              name: DEV
            - id: 120
              name: PROD
```

| Use raw `iosxe_*` resources when... | Use NetAsCode when... |
|---|---|
| You're learning or debugging a single resource | You manage many devices with similar config |
| You need a feature not yet in the data model | You want operators to edit YAML, not HCL |
| You're doing a one-off proof of concept | You want schema validation and review in CI |
| | Your intent comes from a source of truth such as NetBox |

---

## Prerequisites

- Terraform 1.9.0+ on the VM (`terraform version`)
- NETCONF and candidate datastore enabled on the C9300 (`10.1.1.55`):

```
conf t
  netconf-yang
  netconf-yang feature candidate-datastore
end
```

- Device credentials exported as environment variables (the IOS XE provider reads them automatically):

```bash
export IOSXE_USERNAME=<switch-username>
export IOSXE_PASSWORD=<switch-password>
```

---

## Demo 1: Explore the Project

### Objective
Understand how a NetAsCode project is laid out before touching the device.

### Steps

1. Change into the NetAsCode folder of this repo:

    ```bash
    cd ~/CLEMEA27-Cisco-IOS-XE-Programmability-Lab-Unlock-the-Foundation-Explore-the-Future/netascode
    tree .
    ```

    ```text
    .
    ├── data
    │   └── c9300-pod.nac.yaml
    └── main.tf
    ```

2. Review `main.tf`. It is the only Terraform you need:

    ```hcl
    module "iosxe" {
      source  = "netascode/nac-iosxe/iosxe"
      version = ">= 0.1.0"

      yaml_directories = ["data"]

      # Stage every change in the candidate datastore and commit once per device.
      device_transaction = true
      save_config        = true
    }
    ```

    - `yaml_directories` loads every `*.yaml` file under `data/`.
    - `device_transaction = true` turns off per-resource auto-commit. All changes are staged in the **candidate datastore** and committed in a single atomic transaction. This is the same mechanism you used in [Atomic Operations](../atomic-operations/index.md).
    - `save_config = true` writes running config to startup after a successful commit.

3. Review the intent in `data/c9300-pod.nac.yaml`:

    ```yaml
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
            interfaces:
              loopbacks:
                - id: 100
                  description: Managed by NetAsCode
                  ipv4:
                    address: 10.100.100.1
                    address_mask: 255.255.255.255
    ```

---

## Demo 2: Plan and Apply

### Objective
Render the YAML into device configuration and apply it atomically.

### Steps

1. Initialize the project. This downloads the module and the `iosxe`, `utils`, and `local` providers:

    ```bash
    terraform init
    ```

2. Review the plan:

    ```bash
    terraform plan
    ```

    You should see resources such as `module.iosxe.iosxe_system.system["c9300-pod"]`, `module.iosxe.iosxe_vlan.vlan["c9300-pod/110"]`, and `module.iosxe.iosxe_interface_loopback.loopback["c9300-pod/Loopback100"]` marked to be created, plus a commit/save resource for the transaction.

    !!! tip
        The module also writes the fully rendered data model to `model.yaml`. Open it to see your intent merged with the module defaults.

3. Apply:

    ```bash
    terraform apply
    ```

    Type `yes` when prompted.

4. Verify on the switch (Terminal 2):

    ```
    show vlan brief | include DEV|PROD
    show run interface Loopback100
    show archive config differences
    ```

5. Run `terraform plan` again. It should report **No changes**. NetAsCode is idempotent.

---

## Demo 3: Change Intent

### Objective
Make a change by editing YAML only, and watch Terraform apply just the delta.

### Steps

1. Add a VLAN to `data/c9300-pod.nac.yaml`:

    ```yaml
            vlan:
              vlans:
                - id: 110
                  name: DEV
                - id: 120
                  name: PROD
                - id: 130
                  name: IOT
    ```

2. Plan and apply:

    ```bash
    terraform plan
    terraform apply
    ```

    Only `iosxe_vlan.vlan["c9300-pod/130"]` is created.

3. Remove VLAN 130 from the YAML and apply again. Terraform removes it from the device. **The YAML is the intent.**

---

## Demo 4: Detect Drift

### Objective
Show that Terraform finds out-of-band changes made directly on the device.

### Steps

1. On the switch, make a manual change:

    ```
    conf t
     vlan 120
      name CHANGED-BY-HAND
    end
    ```

2. On the VM, check for drift:

    ```bash
    terraform plan -detailed-exitcode
    echo "exit code: $?"
    ```

    Exit code `2` means drift was found. The plan shows VLAN 120's name changing back to `PROD`.

3. Fix the drift:

    ```bash
    terraform apply
    ```

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| `Error: Unsupported Terraform Core version` | Upgrade Terraform to 1.9.0 or later |
| Authentication errors | Check that `IOSXE_USERNAME` and `IOSXE_PASSWORD` are exported in the current shell |
| Commit fails with candidate datastore errors | Enable `netconf-yang feature candidate-datastore` and wait about 60 seconds |
| Unexpected attributes in plan | Open `model.yaml` to see the rendered intent, including module defaults |
| A YAML key is ignored | Check the key name against the [NetAsCode IOS XE data model](https://netascode.cisco.com/docs/data_models/iosxe/overview/) |

---

## Cleanup

```bash
terraform destroy
```

---

## Additional Resources

- [Network as Code](https://netascode.cisco.com/)
- [`terraform-iosxe-nac-iosxe` on GitHub](https://github.com/netascode/terraform-iosxe-nac-iosxe)
- [Cisco IOS XE Terraform provider](https://registry.terraform.io/providers/CiscoDevNet/iosxe/latest/docs)

## Summary

- NetAsCode turns compact YAML intent into IOS XE configuration through Terraform.
- `device_transaction = true` makes each apply a single atomic commit per device.
- `terraform plan` is both your change preview and your drift detector.

---

## Next Steps

✅ Completed: NetAsCode for IOS XE

➡️ [Source of Truth: NetBox](../source-of-truth/netbox.md) - generate this YAML from NetBox instead of writing it by hand

**Or navigate to:**

- [Network as Code Overview](index.md)
- [Atomic Operations](../atomic-operations/index.md)
