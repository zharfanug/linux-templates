# Report of the check / patch: one line per item of the tasks tagged
# zn_item, and a summary per host at the end.
#   check mode: ok | differs | missing | pending reboot | failed
#   patch:      ok | changed | created | failed
# An item is "missing" / "created" when it is a dict with zn_exists: false,
# "pending reboot" with zn_pending: true.
# ZN_REPORT_JSON=<file>: also write the report there (host -> items).
from __future__ import annotations

import json
import os

from ansible.plugins.callback import CallbackBase

DOCUMENTATION = """
name: zn_report
type: aggregate
short_description: per-item report of linux-templates check / patch
description: Lists every item of the tasks tagged zn_item that is not ok, with a summary per host.
requirements: [enable in ansible.cfg (callbacks_enabled)]
"""


class CallbackModule(CallbackBase):
    CALLBACK_VERSION = 2.0
    CALLBACK_TYPE = "aggregate"
    CALLBACK_NAME = "zn_report"
    CALLBACK_NEEDS_ENABLED = True

    def __init__(self):
        super().__init__()
        self.rows = {}   # host -> list of (status, task, label)
        self.check = False

    def v2_playbook_on_play_start(self, play):
        self.check = bool(play.check_mode)

    def _add(self, result, status):
        task = result._task
        if "zn_item" not in (task.tags or []):
            return
        r = result._result
        item = r.get("item")
        label = r.get("_ansible_item_label", item)
        if isinstance(label, dict):
            label = label.get("path") or label.get("name") or str(label)
        if status == "changed" and isinstance(item, dict) and item.get("zn_pending"):
            status = "pending reboot"
        elif status == "changed" and isinstance(item, dict) and item.get("zn_exists") is False:
            status = "missing" if self.check else "created"
        elif status == "changed":
            status = "differs" if self.check else "changed"
        name = task.get_name().split(" : ")[-1]
        self.rows.setdefault(result._host.get_name(), []).append((status, name, str(label if label is not None else "")))

    def _status(self, result):
        return "changed" if result._result.get("changed") else "ok"

    def v2_runner_item_on_ok(self, result):
        self._add(result, self._status(result))

    def v2_runner_item_on_failed(self, result):
        self._add(result, "failed")

    def v2_runner_on_ok(self, result):
        if "results" not in result._result:
            self._add(result, self._status(result))

    def v2_runner_on_failed(self, result, ignore_errors=False):
        if "results" not in result._result:
            self._add(result, "failed")

    def v2_playbook_on_stats(self, stats):
        mode = "check" if self.check else "patch"
        self._display.banner(f"ZN REPORT ({mode})")
        for host in sorted(self.rows):
            rows = self.rows[host]
            counts = {}
            for s, _, _ in rows:
                counts[s] = counts.get(s, 0) + 1
            summary = ", ".join(f"{n} {s}" for s, n in sorted(counts.items()))
            self._display.display(f"{host}: {len(rows)} items: {summary}")
            for s, name, label in rows:
                if s != "ok":
                    self._display.display(f"  {s:<14} {name:<20} {label}")
        path = os.environ.get("ZN_REPORT_JSON")
        if path:
            with open(path, "w") as f:
                json.dump({"mode": mode, "hosts": {h: [{"status": s, "task": n, "item": l} for s, n, l in r]
                                                   for h, r in self.rows.items()}}, f, indent=1)
