# Source of Truth

## Overview

A **source of truth (SoT)** is the single, authoritative record of how the network is *supposed* to look. Automation reads intent from the SoT instead of from spreadsheets, wiki pages, or the running config of the device itself.

This section uses **[NetBox](https://netboxlabs.com/docs/netbox/)**, the open-source network source of truth, to model the lab pod and drive configuration.

### What You'll Learn

- Modeling sites, devices, interfaces, VLANs, and IP addresses in NetBox
- Querying NetBox with the REST API and `pynetbox`
- Generating NetAsCode YAML from NetBox data
- Detecting drift between NetBox intent and the live device

### Key Concepts

- **Intended vs. operational state**: NetBox holds what *should* be; the device reports what *is*
- **Single source of truth**: One place to change intent, many consumers
- **API-first**: Everything in the NetBox UI is available through the REST and GraphQL APIs
- **Drift detection**: Compare SoT intent with device state and close the gap

---

## Lab Modules

### [NetBox as Source of Truth](netbox.md)
Use NetBox to drive the configuration of an IOS XE switch end to end.

**Topics:**

- Exploring the pod in the NetBox UI and API
- Reading intent with `pynetbox`
- Rendering NetAsCode YAML from NetBox
- Applying the rendered intent with Terraform
- Checking the device for drift against NetBox

---

## How This Connects

```mermaid
flowchart LR
  NB["NetBox"] -->|netbox_to_nac.py| NAC["data/*.nac.yaml"]
  NAC -->|terraform apply| SW["IOS XE<br/>(atomic commit)"]
  SW -.->|"terraform plan<br/>(drift check)"| NB
```

- **[Network as Code](../netascode/index.md)** consumes the YAML that NetBox generates.
- **[Atomic Operations](../atomic-operations/index.md)** keeps each apply all-or-nothing.

---

## Next Steps

➡️ [NetBox as Source of Truth](netbox.md)

**Or navigate to:**

- [Atomic Operations](../atomic-operations/index.md)
- [Network as Code](../netascode/index.md)
