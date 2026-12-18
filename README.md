# linux-templates

Ansible playbooks for VMs deployed from
[ova-templates](https://github.com/zharfanug/ova-templates) images.

- **Patch:** bring a running VM up to a newer ova-templates release
  without redeploying it (for example v1.6.0 → v1.7.0).
- **Check:** report whether a VM is fully configured as a given release:
  every item ok, different, missing, or waiting for a reboot. Changes
  nothing.

Release numbers follow ova-templates: linux-templates v1.7.0 patches and
checks against ova-templates v1.7.0.

## Limits

- Patching starts from v1.6.0; older VMs are redeployed from a current
  image (the check works on any version).
- Nothing that needs the disk layout or the bootloader changes. Changes
  that only take effect after a restart are applied and listed; the VM
  is never rebooted for you.

Work in progress: the playbooks are not released yet. Usage: [docs/usage.md](docs/usage.md).

## License

[GNU AGPL-3.0](LICENSE)
