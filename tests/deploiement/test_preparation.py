import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from scripts.deploiement.preparation import (
    environnement, preparer, commande
)


class PreparationTests(unittest.TestCase):

    def test_env_isole(self):
        env = environnement("/node", "/home-test")

        self.assertNotIn("AUTH_SECRET", env)
        self.assertNotIn("GH_TOKEN", env)
        self.assertNotIn("SSH_AUTH_SOCK", env)
        self.assertNotIn("NEXT_DIST_DIR", env)
        self.assertEqual(env["HOME"], "/home-test")
        self.assertIn("127.0.0.1:1", env["DATABASE_URL"])

    def test_sha_invalide(self):
        with self.assertRaises(ValueError):
            preparer(".", ".", ".", "../bad", ".")

    def test_node_absent(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                preparer(tmp, tmp, tmp, "a" * 40, tmp)

    @patch("subprocess.run")
    def test_commande_stricte(self, run):
        commande(["test"], ".", {}, 12)

        run.assert_called_once_with(
            ["test"],
            cwd=".",
            env={},
            timeout=12,
            check=True
        )


if __name__ == "__main__":
    unittest.main()
