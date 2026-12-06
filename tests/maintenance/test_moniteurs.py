import hashlib
import os
import subprocess
import tempfile
import time
import unittest

from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"


def archive_name(age):
    return datetime.fromtimestamp(
        time.time() - age,
        ZoneInfo("America/Toronto")
    ).strftime("%Y%m%d-%H%M%S")


class MonitorTests(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

        self.root = Path(self.tmp.name)
        self.bin = self.root / "bin"
        self.bin.mkdir()

        self.home = self.root / "home"
        self.home.mkdir()

        self.env = os.environ.copy()
        self.env.update({
            "PATH": f"{self.bin}:{os.environ['PATH']}",
            "HOME": str(self.home),
            "ENTRAIDE_TEST_MODE": "1",
            "MOCK_MOUNT": "0",
            "MOCK_UUID":
                "1f4b673d-576b-439d-b988-7a351a0718e5",
            "MOCK_RESULT": "success",
            "MOCK_USAGE": "10",
            "MOCK_INVENTORY": archive_name(60) + "/",
            "MOCK_RCLONE_RC": "0",
        })

        self.mock("mountpoint",
                  'exit "$MOCK_MOUNT"')

        self.mock("findmnt",
                  'echo "$MOCK_UUID"')

        self.mock("systemctl", '''
if [[ "$*" == *"is-active"* ]]; then
    exit 0
fi
echo "$MOCK_RESULT"
''')

        self.mock("df", '''
echo "Filesystem 1024-blocks Used Available Capacity Mounted"
echo "mock 100 10 90 ${MOCK_USAGE}% /"
''')

        self.mock("rclone", '''
printf '%s\\n' "$MOCK_INVENTORY"
exit "$MOCK_RCLONE_RC"
''')

        self.mock("curl", "exit 0")
        self.mock("docker", "exit 0")

    def mock(self, name, body):
        path = self.bin / name
        path.write_text(
            "#!/usr/bin/env bash\n" + body + "\n"
        )
        path.chmod(0o700)

    def run_monitor(self, script, expected, **env):
        result = subprocess.run(
            ["bash", str(SCRIPTS / script)],
            env={**self.env, **env},
            capture_output=True,
            text=True,
            timeout=20,
        )

        self.assertEqual(
            result.returncode,
            expected,
            result.stdout + result.stderr,
        )

        return result.stdout

    def usb(self, expected, **env):
        return self.run_monitor(
            "monitor-usb.sh", expected, **env
        )

    def test_usb_normal(self):
        self.usb(0)

    def test_usb_warning(self):
        self.usb(
            1,
            MOCK_INVENTORY=archive_name(2800) + "/",
        )

    def test_usb_critical(self):
        self.usb(
            2,
            MOCK_INVENTORY=archive_name(3700) + "/",
        )

    def test_usb_future(self):
        self.usb(
            2,
            MOCK_INVENTORY=archive_name(-600) + "/",
        )

    def test_usb_invalid_date(self):
        self.usb(
            2,
            MOCK_INVENTORY="20260230-120000/",
        )

    def test_usb_missing_mount(self):
        self.usb(2, MOCK_MOUNT="1")

    def test_usb_wrong_uuid(self):
        self.usb(2, MOCK_UUID="incorrect")

    def test_usb_disk_warning(self):
        self.usb(1, MOCK_USAGE="85")

    def test_usb_disk_critical(self):
        self.usb(2, MOCK_USAGE="95")

    def test_usb_inventory_failure(self):
        self.usb(2, MOCK_RCLONE_RC="1")

    def test_usb_service_failure(self):
        self.usb(2, MOCK_RESULT="failed")

    def test_usb_empty_inventory(self):
        self.usb(2, MOCK_INVENTORY="")

    def test_local_corrupt_manifest(self):
        archive = (
            self.home
            / "backups/entraide/automatiques"
            / archive_name(60)
        )

        archive.mkdir(parents=True)

        (archive / "database.dump").write_bytes(b"db")
        (archive / "uploads.tar.gz").write_bytes(b"files")

        digest = hashlib.sha256(b"wrong").hexdigest()

        (archive / "SHA256SUMS").write_text(
            f"{digest}  database.dump\n"
            f"{digest}  uploads.tar.gz\n"
        )

        state = self.home / ".local/state/entraide"
        state.mkdir(parents=True)

        (state / "drive-success").write_text(
            f"{archive.name}\n{int(time.time())}\n"
        )

        output = self.run_monitor("monitor.sh", 1)

        self.assertIn(
            "Integrite de la sauvegarde compromise",
            output,
        )


if __name__ == "__main__":
    unittest.main()
