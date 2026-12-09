# SPDX-License-Identifier: MIT OR Apache-2.0
"""Plan P3.6: the orchestrator reads back what loaded, and any difference stops the
session before the first turn. The fake harness is a real pipeline whose
`manifest()` reports something the config did not ask for."""

from __future__ import annotations

import dataclasses
import os
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from overmind import task_executor as te                                # noqa: E402
from overmind.harness.manifest import LoadedManifest, PluginRecord      # noqa: E402
from overmind.harness.pipeline import Pipeline                          # noqa: E402
from overmind.lanework import Task                                      # noqa: E402


def _drop_gate(m):
    return dataclasses.replace(m, plugins=tuple(r for r in m.plugins if r.name != "gate"))


def _extra_plugin(m):
    return dataclasses.replace(m, plugins=m.plugins + (PluginRecord("rogue", "1", 1, "0" * 64),))


def _extra_tool(m):
    return dataclasses.replace(m, tools=m.tools + ("shell",))


def _missing_tool(m):
    return dataclasses.replace(m, tools=m.tools[1:])


def _extra_service(m):
    return dataclasses.replace(m, services=("network",))


class ManifestIsReadBack(unittest.TestCase):
    def build(self, change):
        real = Pipeline.manifest
        started = []

        def start(pipeline):
            started.append(True)
            return real_start(pipeline)

        real_start = Pipeline.start
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(Pipeline, "manifest", lambda p: change(real(p))), \
                mock.patch.object(Pipeline, "start", start):
            task = Task(id="t", repo=d, goal="g", check=["x"], writable=["*"], trusted_author=True)
            try:
                te.build_task_executor(pathlib.Path(d), task, ())
            finally:
                self.started = bool(started)

    def test_a_matching_manifest_starts_the_session(self):
        self.build(lambda m: m)
        self.assertTrue(self.started)

    def test_every_difference_stops_before_the_session_starts(self):
        cases = {_drop_gate: "gate", _extra_plugin: "rogue", _extra_tool: "shell",
                 _missing_tool: "tools", _extra_service: "network"}
        for change, named in cases.items():
            with self.subTest(change.__name__):
                with self.assertRaisesRegex(RuntimeError, f"does not match.*{named}"):
                    self.build(change)
                self.assertFalse(self.started)


if __name__ == "__main__":
    unittest.main()
