# Usage

Requirements on the control host: Ansible (ansible-core 2.18 or newer)
and OpenSSH 10.6 or newer, because the VMs accept only post-quantum
`ssh-mldsa44-ed25519` keys on port 10022.

```sh
cp -r inventories/example inventories/mine   # edit hosts and group_vars
ansible-playbook -i inventories/mine/hosts.yml playbooks/info.yml
```

`playbooks/info.yml` shows the template and release of each VM (read
from `/etc/zn-release`).

## Check

```sh
ansible-playbook -i inventories/mine/hosts.yml -K playbooks/check.yml
```

Compares each VM with the release this checkout is for (`zn_target_version`
in `roles/zn_release/defaults/main.yml`) and changes nothing. It works on
a VM of any release. At the end, `ZN REPORT` lists every item that is not
ok:

| Status | Meaning |
|---|---|
| differs | the item is there but not as in the release |
| missing | the file, package or unit is not there |
| pending reboot | configured, but only in effect after a restart (e.g. a blocked kernel module that is loaded) |
| failed | the item could not be checked |

What is checked: the release file, packages (and the ones the release
removed), the template's files (content, owner, mode), the lines it sets
in Debian's own files, PAM profiles, units, sysctl values and blocked
modules in effect now, the downloaded tools, and the generated audit
rules for setuid / setgid programs. Not checked: what each VM sets at
first boot (users, host name, network, time zone, passwords), and files
meant for you to edit (`/etc/nftables.d/custom-*.nft`, only their
presence).

Set `ZN_REPORT_JSON=<file>` to also get the report as JSON.

The patch playbook follows.
