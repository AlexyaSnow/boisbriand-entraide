import os
import pathlib
import sqlite3
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/supervision.py"

class SupervisionTests(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.state = pathlib.Path(self.tmp.name)
        self.env = dict(os.environ)
        self.env["ENTRAIDE_STATE_DIR"] = str(self.state)

    def tearDown(self):
        self.tmp.cleanup()

    def run_command(self, *args, data=""):
        return subprocess.check_output(
            ["python3", str(SCRIPT), *args],
            input=data,
            text=True,
            env=self.env
        ).strip()

    def test_default_disabled(self):
        self.assertEqual(
            self.run_command("enabled"), "0"
        )

    def test_preferences_persist(self):
        self.run_command("configure", "admin-test", "1")
        self.assertEqual(
            self.run_command("enabled"), "1"
        )

    def test_disable_again(self):
        self.run_command("configure", "admin-test", "1")
        self.run_command("configure", "admin-test", "0")
        self.assertEqual(
            self.run_command("enabled"), "0"
        )

    def test_audit(self):
        self.run_command("configure", "admin-test", "1")
        self.run_command("configure", "admin-test", "1")

        with sqlite3.connect(
            self.state / "supervision.sqlite3"
        ) as db:
            self.assertEqual(
                db.execute(
                    "SELECT count(*) FROM preference_audit"
                ).fetchone()[0], 1
            )

    def test_aggregation(self):
        for value in (90, 91, 92):
            self.run_command(
                "record", "CRITIQUE",
                data=f"CRITICAL: Disque utilise a {value}%"
            )

        import json
        journal = json.loads(
            self.run_command("list", "1", "TOUS")
        )

        self.assertEqual(journal["total"], 1)
        self.assertEqual(
            journal["events"][0]["occurrences"], 3
        )

    def test_secret_not_persisted(self):
        self.run_command(
            "record", "CRITIQUE",
            data="CRITICAL: token=SECRET-TEST-123"
        )

        result = self.run_command("list", "1", "TOUS")
        self.assertNotIn("SECRET-TEST-123", result)

    def test_severity_filter(self):
        self.run_command(
            "record", "CRITIQUE",
            data="CRITICAL: PostgreSQL indisponible"
        )

        self.run_command(
            "record", "AVERTISSEMENT",
            data="WARNING: Temperature CPU"
        )

        import json
        result = json.loads(
            self.run_command("list", "1", "CRITIQUE")
        )
        self.assertEqual(result["total"], 1)

    def test_stable_signature(self):
        a = self.run_command(
            "signature", "CRITIQUE",
            data="CRITICAL: Disque utilise a 90%"
        )

        b = self.run_command(
            "signature", "CRITIQUE",
            data="CRITICAL: Disque utilise a 99%"
        )

        self.assertEqual(a, b)

    def test_monitor_failure(self):
        self.run_command(
            "record", "CRITIQUE",
            data="unexpected failure"
        )

        result = self.run_command("list", "1", "TOUS")
        self.assertIn("Echec du moniteur", result)

if __name__ == "__main__":
    unittest.main()
