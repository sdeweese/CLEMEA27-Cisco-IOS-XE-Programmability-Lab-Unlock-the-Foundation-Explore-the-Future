terraform {
  required_version = ">= 1.9.0"
}

# Credentials come from the IOSXE_USERNAME and IOSXE_PASSWORD environment variables.
module "iosxe" {
  source  = "netascode/nac-iosxe/iosxe"
  version = ">= 0.1.0"

  yaml_directories = ["data"]

  # Stage every change in the candidate datastore and commit once per device.
  device_transaction = true
  save_config        = true
}
