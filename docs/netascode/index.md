# Network as Code

## Overview

[Network as Code (NetAsCode)](https://netascode.cisco.com/) is Cisco's intent abstraction on top of Terraform. You describe **what** the network should look like in compact YAML, and the Cisco-published `nac-iosxe` Terraform module renders that intent into `iosxe_*` provider resources and pushes them to the device over NETCONF.

You stop writing HCL for every VLAN, ACL, and interface. You edit YAML, validate it, and review a `terraform plan`.

### What You'll Learn

- The NetAsCode YAML data model for IOS XE
- Using the `netascode/nac-iosxe/iosxe` Terraform module
- Validating intent before it reaches the device
- Turning a Terraform apply into a single atomic transaction per device

### Key Concepts

- **Intent, not instructions**: YAML describes desired state; the module works out the resources
- **Declarative and idempotent**: Re-running `apply` with no YAML changes makes no device changes
- **Schema validation**: Catch typos and structural errors before `plan`
- **Version control**: Every network change is a reviewed Git commit
- **Device transactions**: Stage all changes in the candidate datastore and commit once

---

## Lab Modules

### [NetAsCode for IOS XE](netascode-iosxe.md)
Configure a Catalyst 9300 entirely from YAML using the `nac-iosxe` Terraform module.

**Topics:**

- Project layout (`main.tf` + `data/*.nac.yaml`)
- System, VLAN, and loopback intent
- `terraform plan` / `apply` and idempotency
- Enabling `device_transaction` for atomic commits
- Detecting and fixing drift

---

## How This Connects

- **[Atomic Operations](../atomic-operations/index.md)** gives you the all-or-nothing commit that NetAsCode uses when `device_transaction = true`.
- **[Source of Truth](../source-of-truth/index.md)** generates the `data/*.nac.yaml` files from NetBox, so the YAML is not hand-edited.

---

## Next Steps

➡️ [NetAsCode for IOS XE](netascode-iosxe.md)

**Or navigate to:**

- [Atomic Operations](../atomic-operations/index.md)
- [Source of Truth](../source-of-truth/index.md)
