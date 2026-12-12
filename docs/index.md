# Welcome to the Cisco Live EMEA 27 Cisco IOS XE Programmability Lab

## Unlock the Foundation, Explore the Future!

This lab guide serves as the comprehensive resource for the Cisco Live EMEA (Amsterdam) 2027 **Programmability and Automation Lab with Catalyst IOS XE Platforms**.

## Lab Introduction

Welcome to the IOS XE Programmability Lab! This hands-on lab walks through three building blocks of a modern, intent-driven network automation practice:

1. **Atomic Operations** - make every change all-or-nothing, with preview, commit, and rollback.
2. **Network as Code (NetAsCode)** - describe the desired network in YAML and let Terraform render it into device configuration.
3. **Source of Truth (NetBox)** - keep intended state in NetBox and generate your NetAsCode data from it.

Together they form a closed loop: **NetBox** holds the intent → **NetAsCode** renders it → **atomic operations** apply it safely to IOS XE.

```mermaid
flowchart LR
  NB["NetBox<br/>(Source of Truth)"] -->|"export intent<br/>(pynetbox)"| NAC["NetAsCode YAML<br/>(data/*.nac.yaml)"]
  NAC -->|"terraform plan / apply"| TF["Terraform<br/>nac-iosxe module"]
  TF -->|"NETCONF candidate +<br/>atomic commit"| SW["Catalyst IOS XE"]
  SW -.->|"drift check"| NB
```

### Cisco Live Lecture Companion Slides

These slides were presented recently at Cisco Live in a lecture-style format and walk through the detailed concepts behind the same topics you will practice hands-on in this lab.

Open in a new tab and keep it side-by-side as you work through each module:

<a href="resources/slides/TECOPS-2314-Programmability-and-Automation-with-Cisco-IOS-XE.pdf" target="_blank" rel="noopener">TECOPS-2314: Programmability and Automation with Cisco IOS XE (PDF)</a>

### Lab Access

To access the lab, you will need to SSH to your assigned VM host. From the VM, you will have access to the switches, NetBox, and all required software dependencies.

**See lab environment access information provided by instructors.**

### Pod Topology

All lab switches share the `10.1.1.0/24` management network with your Ubuntu VM:

```mermaid
flowchart LR
  VM["Ubuntu VM<br/>10.1.1.3<br/>(automation host + NetBox)"]
  SW1["Catalyst 9350<br/>10.1.1.15"]
  SW2["Catalyst 9300<br/>10.1.1.55"]
  SW3["Catalyst 9300X<br/>10.1.1.5"]
  NET(("10.1.1.0/24<br/>management network"))
  VM --- NET
  SW1 --- NET
  SW2 --- NET
  SW3 --- NET
```

| Device | IP | Role in the lab |
|---|---|---|
| Ubuntu VM | `10.1.1.3` | SSH jump host, automation tooling, NetBox |
| Catalyst 9350 | `10.1.1.15` | Source of Truth (NetBox) drift-check target |
| Catalyst 9300 | `10.1.1.55` | NetAsCode / Terraform target |
| Catalyst 9300X | `10.1.1.5` | Atomic Config Replace (ACR) target |

---

## Lab Environment & Access

### Accessing Your Lab Pod

1. **Identify your pod number** (provided by instructors)

2. **Open two terminal windows** for SSH connections:

    - **Terminal 1**: VM configuration and automation
    - **Terminal 2**: Direct switch access via SSH

3. **SSH to the VM** (Terminal 1):
   ```bash
   ssh -p 443 auto@pod##-xelab.cisco.com
   ```
   Replace `##` with your pod number. Use the password provided by the facilitator.

   First-time login will prompt:
   ```
   Are you sure you want to continue connecting (yes/no/[fingerprint])?
   ```
   Type `yes` to continue.

4. **SSH to the VM** (Terminal 2) with the same credentials, then SSH to the switch used by the module you are working on:
   ```bash
   ssh admin@10.1.1.55
   ```
   Use the switch credentials provided by the facilitator.

5. **You're ready!** Once connected via SSH, you can proceed with the lab modules.

## Learning Path

### [Introduction](intro/index.md)
- YANG Model Innovations in IOS XE

### [Atomic Operations](atomic-operations/index.md)
**Safe, All-or-Nothing Configuration Changes**
- NETCONF candidate datastore
- Atomic Config Replace (ACR)
- Preview / diff before commit
- Automatic rollback on failure

### [Network as Code](netascode/index.md)
**Intent-Driven Configuration with YAML + Terraform**
- NetAsCode data model for IOS XE
- `nac-iosxe` Terraform module
- Schema validation and plan review
- Device transactions (single atomic commit per device)

### [Source of Truth](source-of-truth/index.md)
**NetBox as the Authoritative Intent**
- Modeling sites, devices, VLANs, and IPs in NetBox
- NetBox REST API and `pynetbox`
- Generating NetAsCode YAML from NetBox
- Drift detection: NetBox vs. the device

### [Resources](resources/index.md)
**Additional Tools & References**
- YANG Suite Labs
- DevNet Sandboxes
- Swagger API Documentation

---

## Lab Modules

Lab modules can be completed in **any order**, but they build on each other when done in sequence.

---

## Getting Started

### Recommended Learning Path

1. **[Introduction: YANG Model Innovations](intro/index.md)** (~15 min)
2. **[Atomic Operations: Atomic Config Replace](atomic-operations/atomic-config-replace.md)** (~45 min)
3. **[Network as Code: NetAsCode for IOS XE](netascode/netascode-iosxe.md)** (~45 min)
4. **[Source of Truth: NetBox](source-of-truth/netbox.md)** (~45 min)

### Choose Your Own Adventure

- **Safe changes**: [Atomic Config Replace](atomic-operations/atomic-config-replace.md)
- **Configuration as YAML**: [NetAsCode for IOS XE](netascode/netascode-iosxe.md)
- **Source of truth**: [NetBox as Source of Truth](source-of-truth/netbox.md)

---

## Technical Support

If you encounter issues during the lab:

1. Check the **Troubleshooting** sections in each module
2. Ask lab proctors for assistance
3. Visit the DevNet Zone for additional support

---

## Additional Resources

- [Cisco DevNet](https://developer.cisco.com)
- [IOS XE Programmability Documentation](https://developer.cisco.com/docs/ios-xe/)
- [YANG Models GitHub](https://github.com/YangModels/yang/tree/master/vendor/cisco/xe)
- [Network as Code](https://netascode.cisco.com/)
- [NetBox Documentation](https://netboxlabs.com/docs/netbox/)
- [DevNet Sandboxes](https://developer.cisco.com/site/sandbox/)

---

**Ready to begin?**

➡️ **[Start with the Introduction](intro/index.md)**

Or jump to a specific section:

- [Atomic Operations](atomic-operations/index.md)
- [Network as Code](netascode/index.md)
- [Source of Truth](source-of-truth/index.md)
