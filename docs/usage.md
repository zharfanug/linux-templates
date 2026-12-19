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

## Patch

```sh
ansible-playbook -i inventories/mine/hosts.yml -K playbooks/patch.yml --check   # same as check.yml
ansible-playbook -i inventories/mine/hosts.yml -K playbooks/patch.yml
```

Brings a VM of release 1.6.0 or later to the release of this checkout. Order:

1. **Preflight:** the release can be patched, and AIDE has no unaccepted
   changes. Otherwise the patch stops before changing anything and shows the
   AIDE report. Review it, then run again with `-e zn_accept_dirty=true`.
2. Files, packages (`apt`: needs the VM's repositories), lines in Debian's
   files, PAM profiles, units, generated audit rules, missing tools.
3. **Apply:** each needed action once (systemd reload, sshd reload after
   `sshd -t`, firewall `nft -f` after `nft -c`, fail2ban, sysctl, chrony,
   journald, auditd settings, audit rules compiled, `update-grub`).
4. **Finish:** a new AIDE baseline (only when something changed), then the
   release file (`ZN_PATCHED` records each patch).

It never reboots. What only takes effect after a restart (locked audit
rules, kernel command line, a new kernel, a loaded module that is now
blocked) is listed at the end, written to `/run/zn-reboot-pending` and
`/run/reboot-required`, and shown by the check as `pending reboot` until
the VM restarts.

Run it again any time: a second run changes nothing. If a run stops
halfway, the next one sees `/var/lib/zn-patch/in-progress`, reports
that AIDE's changes are probably its own, and applies every action
again.

Not changed: what each VM sets at first boot (users, passwords, host
name, network). Existing password hashes stay as they are until the
password is next changed (new ones use yescrypt).
