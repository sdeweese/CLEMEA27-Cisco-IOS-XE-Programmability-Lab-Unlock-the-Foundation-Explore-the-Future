# Atomic Operations

## Overview

Atomic operations make every configuration change **all-or-nothing**. Instead of pushing CLI line by line and hoping nothing fails halfway, IOS XE stages the change in the NETCONF **candidate datastore**, validates it, lets you preview the diff, and then commits it to running config in a single transaction. If any part fails, nothing is applied.

### What You'll Learn

- How the NETCONF candidate datastore works on IOS XE
- Atomic Config Replace (ACR) with Ansible over NETCONF
- Previewing a change (diff) before committing
- Automatic rollback when a transaction fails

### Key Concepts

- **Candidate datastore**: A scratch copy of the config where changes are staged and validated
- **Atomic commit**: All changes succeed together, or none are applied
- **Config replace**: Replace the whole config with a desired state, not just add lines
- **Preview / diff**: See exactly what will change before it changes
- **Rollback**: Return to the last known-good config automatically or on demand

### Enable on the Device

```
conf t
  netconf-yang
  netconf-yang feature candidate-datastore
  yang-interfaces feature atomic-config
end
write memory
```

!!! note
    NETCONF restarts after you enable the candidate datastore. Wait about 60 seconds before you connect.

---

## Lab Modules

### [Atomic Config Replace](atomic-config-replace.md)
Replace device configuration safely with NETCONF atomic operations, using the CLI-RPC workflow driven by Ansible.

**Topics:**

- ACR fundamentals and workflow
- Day 0 → Day 1 → Day 2 configuration lifecycle
- Syntax and dependency error isolation
- Automatic rollback without confirm commit

### Supporting Scripts

The [`atomic-operations/`](https://github.com/sdeweese/CLEMEA27-Cisco-IOS-XE-Programmability-Lab-Unlock-the-Foundation-Explore-the-Future/tree/main/atomic-operations) folder in this repo contains Python helpers for reading the candidate and running datastores and previewing a candidate change before commit.

---

## How This Connects

Atomic operations are the safety net under the rest of this lab:

- **[Network as Code](../netascode/index.md)** uses the same candidate datastore when you enable `device_transaction`, so a Terraform apply becomes one atomic commit per device.
- **[Source of Truth](../source-of-truth/index.md)** generates the intent that is ultimately applied atomically.

---

## Next Steps

➡️ [Atomic Config Replace](atomic-config-replace.md)

**Or navigate to:**

- [Network as Code](../netascode/index.md)
- [Source of Truth](../source-of-truth/index.md)
