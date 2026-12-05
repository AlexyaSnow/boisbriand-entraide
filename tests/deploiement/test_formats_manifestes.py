import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from scripts.deploiement.integrite import (
    construire, verifier, inventaire_moteurs
)


class FormatsManifestesTests(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

        self.version = Path(self.tmp.name)
        self.sha = "a" * 40

        (self.version / ".revision").write_text(self.sha)

        self.base = {"package.json": "historique"}
        self.moteurs = {"moteur": "nouveau"}

    def test_formats(self):
        with patch(
            "scripts.deploiement.integrite.inventaire",
            return_value=self.base
        ), patch(
            "scripts.deploiement.integrite.inventaire_moteurs",
            return_value=self.moteurs
        ):
            ancien = construire(self.version, self.sha, 1)
            nouveau = construire(self.version, self.sha)

            self.assertEqual(ancien["format"], 1)
            self.assertEqual(nouveau["format"], 2)

            self.assertEqual(ancien["fichiers"], self.base)
            self.assertIn("moteur", nouveau["fichiers"])

            self.assertTrue(
                verifier(self.version, ancien, self.sha)
            )

            self.assertTrue(
                verifier(self.version, nouveau, self.sha)
            )

            nouveau["fichiers"].pop("moteur")

            self.assertFalse(
                verifier(self.version, nouveau, self.sha)
            )

    def test_format_inconnu(self):
        for format_manifeste in (None, True, 0, 3, "2"):
            with self.subTest(format=format_manifeste):
                with self.assertRaises(ValueError):
                    construire(
                        self.version,
                        self.sha,
                        format_manifeste
                    )

    def test_dossier_moteur_symbolique(self):
        cible = self.version / "temoin"
        cible.mkdir()

        lien = self.version / "node_modules"
        lien.symlink_to(cible, target_is_directory=True)

        with self.assertRaises(ValueError):
            inventaire_moteurs(self.version)


if __name__ == "__main__":
    unittest.main()
