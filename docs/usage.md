# Usage

Requirements on the control host: Ansible (ansible-core 2.18 or newer)
and OpenSSH 10.6 or newer, because the VMs accept only post-quantum
`ssh-mldsa44-ed25519` keys on port 10022.

```sh
cp -r inventories/example inventories/mine   # edit hosts and group_vars
ansible-playbook -i inventories/mine/hosts.yml playbooks/info.yml
```

`playbooks/info.yml` shows the template and release of each VM (read
from `/etc/zn-release`). The check and patch playbooks follow.
