import json
import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]


class SupervisionTest(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

        self.root = pathlib.Path(self.tmp.name)
        self.state = self.root / "state"
        self.state.mkdir(mode=0o700)

        self.env = {
            **os.environ,
            "ENTRAIDE_STATE_DIR": str(self.state),
        }

        for name in (
            "supervision-journal.py",
            "notify-monitor.sh",
        ):
            shutil.copy(ROOT / "scripts" / name, self.root)

    def run_journal(self, arg, report=""):
        return subprocess.run(
            [
                "python3",
                str(self.root / "supervision-journal.py"),
                arg,
            ],
            input=report,
            text=True,
            capture_output=True,
            check=True,
            env=self.env,
        ).stdout.strip()

    def events(self):
        return json.loads(
            (self.state / "supervision-journal.json")
            .read_text()
        )

    def preference(self, enabled):
        path = self.state / "supervision-preference.json"
        path.write_text(json.dumps({
            "emailEnabled": enabled,
        }))
        path.chmod(0o600)

    def test_default_disabled(self):
        self.assertEqual(self.run_journal("enabled"), "0")

    def test_enabled(self):
        self.preference(True)
        self.assertEqual(self.run_journal("enabled"), "1")

    def test_disabled(self):
        self.preference(False)
        self.assertEqual(self.run_journal("enabled"), "0")

    def test_nominal(self):
        self.run_journal("0", "Everything OK")
        self.assertEqual(self.events()[0]["severity"], "OK")

    def test_monitor_failure(self):
        self.run_journal("1", "unexpected error")
        self.assertEqual(
            self.events()[0]["title"],
            "Echec du moniteur",
        )

    def test_no_raw_secrets(self):
        self.run_journal(
            "1",
            "CRITICAL: PostgreSQL password=SECRET123",
        )

        raw = (
            self.state / "supervision-journal.json"
        ).read_text()

        self.assertNotIn("SECRET123", raw)
        self.assertEqual(
            self.events()[0]["title"],
            "PostgreSQL",
        )

    def test_aggregation(self):
        for _ in range(3):
            self.run_journal("1", "CRITICAL: PostgreSQL")

        self.assertEqual(len(self.events()), 1)
        self.assertEqual(
            self.events()[0]["occurrences"], 3,
        )

    def test_private_permissions(self):
        self.run_journal("0")

        mode = (
            self.state / "supervision-journal.json"
        ).stat().st_mode

        self.assertEqual(mode & 0o777, 0o600)

    def test_symlink_rejected(self):
        target = self.root / "target"
        target.write_text("[]")
        target.chmod(0o600)

        (
            self.state / "supervision-journal.json"
        ).symlink_to(target)

        with self.assertRaises(
            subprocess.CalledProcessError
        ):
            self.run_journal("0")

        self.assertEqual(target.read_text(), "[]")

    def test_smtp_policy(self):
        monitor = self.root / "monitor.sh"

        monitor.write_text(
            'echo "CRITICAL: PostgreSQL secret=HIDDEN"\n'
            'exit 1\n'
        )

        sender = self.root / "send-alert.sh"

        sender.write_text(
            'cat >> "$ENTRAIDE_STATE_DIR/fake-mail"\n'
            'echo SENT >> "$ENTRAIDE_STATE_DIR/fake-mail"\n'
        )

        def notify():
            subprocess.run(
                ["bash", str(self.root / "notify-monitor.sh")],
                env=self.env,
                check=True,
                capture_output=True,
            )

        mail = self.state / "fake-mail"

        notify()
        self.assertFalse(mail.exists())

        self.preference(True)

        notify()
        notify()

        self.assertEqual(
            mail.read_text().count("SENT"), 1,
        )
        self.assertNotIn("HIDDEN", mail.read_text())

        self.preference(False)
        notify()

        self.assertEqual(
            mail.read_text().count("SENT"), 1,
        )


if __name__ == "__main__":
    unittest.main()
