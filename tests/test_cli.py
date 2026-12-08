"""Verify exhibit-equipment-checks through its installed CLI."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
import time


def command(*args, expected=0, input=None, cwd=None):
    """Run the installed command and require the expected exit status."""
    result = subprocess.run(["exhibit-equipment-checks", *args], input=input, text=True, cwd=cwd,
                            capture_output=True, timeout=12)
    if result.returncode != expected:
        raise AssertionError(f"status {result.returncode}: {result.stderr}")
    return result


class CommandTests(unittest.TestCase):
    """Exercise the external command and its resulting state."""


    def test_independent_results(self):
        """Observe all passes and isolate an exception from a stalled plugin."""
        with tempfile.TemporaryDirectory() as work:
            for setup, ready, expected in [
                ({"light_seconds": 0}, True, ["ok", "ok", "ok"]),
                ({"light_seconds": 6, "sound_broken": True}, False, ["timeout", "ok", "error"]),
            ]:
                config = Path(work) / "equipment.json"
                config.write_text(json.dumps(setup))
                started = time.monotonic()
                report = json.loads(command(config, "--timeout", "1.5").stdout)
                self.assertLess(time.monotonic() - started, 5)
                self.assertEqual(report["ready"], ready)
                self.assertEqual([item["name"] for item in report["checks"]],
                                 ["lighting", "projector", "sound"])
                self.assertEqual([item["status"] for item in report["checks"]], expected)
                self.assertEqual(report["checks"][1]["detail"], "image present")
                if not ready:
                    self.assertIn("amplifier", report["checks"][2]["detail"])


if __name__ == "__main__":
    unittest.main()
