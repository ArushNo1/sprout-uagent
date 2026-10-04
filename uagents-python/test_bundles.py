"""The standalone hosted agents are one file each, so every module shares a single namespace there.
A name one module binds (`time` the module vs `datetime.time` the class) can silently replace
another's. These tests run each standalone build's database helpers in its own namespace."""

import contextlib
import io
import unittest

import build_hosted


def namespace(package: str) -> dict:
    """The package's standalone build up to its agent wiring, executed as hosted Agentverse would."""
    source = build_hosted.bundle(package, inline_shared=True)
    ns = {"__name__": f"bundle_{package}"}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(source, f"<{package} bundle>", "exec"), ns)
    return ns


class BundleTest(unittest.TestCase):
    def test_timestamps_work_in_every_standalone_build(self):
        for package in build_hosted.PACKAGES:
            ns = namespace(package)
            self.assertEqual(ns["timestamp"]("1970-01-02"), {"__timestamp_micros_since_unix_epoch__": 86_400_000_000},
                             f"{package}: sprout_db.timestamp() is broken by a shadowed name")
            self.assertTrue(callable(ns["sql"]) and callable(ns["call"]), package)

    def test_every_standalone_build_defines_its_skill(self):
        for package in build_hosted.PACKAGES:
            self.assertTrue(callable(namespace(package)["on_chat"]), f"{package}: no on_chat in the bundle")


if __name__ == "__main__":
    unittest.main()
