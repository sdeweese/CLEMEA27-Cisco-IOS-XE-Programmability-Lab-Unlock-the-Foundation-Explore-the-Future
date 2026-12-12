# CLEMEA27 Cisco IOS XE Programmability Lab: Unlock the Foundation, Explore the Future

Lab guide and supporting code for the Cisco Live EMEA 2027 **Programmability and Automation Lab with Catalyst IOS XE Platforms**.

The lab is built around three building blocks that form a closed loop:

```text
NetBox (Source of Truth) ──► NetAsCode YAML ──► Terraform ──► IOS XE (atomic commit)
        ▲                                                            │
        └──────────────────── drift check (terraform plan) ◄─────────┘
```

| Section | What you'll do | Lab guide | Code |
|---|---|---|---|
| **Atomic Operations** | Stage, preview, and commit config changes atomically with NETCONF candidate datastore and Atomic Config Replace (ACR) | [docs/atomic-operations](docs/atomic-operations/index.md) | [atomic-operations/](atomic-operations/) |
| **Network as Code** | Describe a Catalyst 9300 in YAML and apply it with the `nac-iosxe` Terraform module as one transaction | [docs/netascode](docs/netascode/index.md) | [netascode/](netascode/) |
| **Source of Truth (NetBox)** | Model the pod in NetBox, generate NetAsCode YAML from it, and detect drift | [docs/source-of-truth](docs/source-of-truth/index.md) | [source-of-truth/](source-of-truth/) |

## Repository Layout

```text
.
├── docs/                    # MkDocs lab guide
│   ├── intro/               # YANG model innovations
│   ├── atomic-operations/   # Atomic Config Replace
│   ├── netascode/           # NetAsCode for IOS XE
│   ├── source-of-truth/     # NetBox as Source of Truth
│   └── resources/           # YANG Suite, sandboxes, Swagger, slides
├── atomic-operations/       # Python helpers for candidate datastore / ACR
├── netascode/               # Terraform project (main.tf + data/*.nac.yaml)
├── source-of-truth/         # NetBox seed + NetBox → NetAsCode scripts
└── mkdocs.yml
```

## View the Lab Guide Locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install mkdocs-material
mkdocs serve
```

Then open <http://127.0.0.1:8000>.

## Quick Start

```bash
# Network as Code
cd netascode
export IOSXE_USERNAME=<user> IOSXE_PASSWORD=<password>
terraform init && terraform plan

# Source of Truth
cd ../source-of-truth
pip install -r requirements.txt
export NETBOX_URL=http://10.1.1.3:8000 NETBOX_TOKEN=<token>
python seed_netbox.py
python netbox_to_nac.py --site clemea27-lab-pod --out ../netascode/data
```

## References

- [Cisco IOS XE Programmability](https://developer.cisco.com/docs/ios-xe/)
- [Network as Code](https://netascode.cisco.com/)
- [NetBox](https://netboxlabs.com/docs/netbox/)
- [iosxe-atomic-netconf-ansible](https://github.com/jeremycohoe/iosxe-atomic-netconf-ansible)
