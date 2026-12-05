import hashlib
import os
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from scripts.deploiement.systeme import (
    archives_valides,
    identite,
    relier_persistance,
    attendre_sante
)


class SystemeTests(unittest.TestCase):

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def archive(self):
        for nom in ("database.dump", "uploads.tar.gz"):
            (self.root / nom).write_text(nom)

        lignes = []

        for nom in ("database.dump", "uploads.tar.gz"):
            sha = hashlib.sha256(
                (self.root / nom).read_bytes()
            ).hexdigest()

            lignes.append(sha + "  " + nom)

        (self.root / "SHA256SUMS").write_text(
            "\n".join(lignes) + "\n"
        )

        return self.root

    def test_archive_valide(self):
        self.assertTrue(archives_valides(self.archive()))

    def test_archive_alteree(self):
        self.archive()
        (self.root / "database.dump").write_text("bad")
        self.assertFalse(archives_valides(self.root))

    def test_archive_incomplete(self):
        self.archive()
        (self.root / "uploads.tar.gz").unlink()
        self.assertFalse(archives_valides(self.root))

    def test_archive_chemin_externe(self):
        self.archive()
        (self.root / "SHA256SUMS").write_text(
            "a" * 64 + "  ../../etc/passwd\n"
        )
        self.assertFalse(archives_valides(self.root))

    def test_identite_reelle(self):
        self.assertTrue(identite(
            os.getpid(),
            Path.cwd(),
            "/proc/self/exe"
        ))

    def test_identite_incorrecte(self):
        self.assertFalse(identite(
            os.getpid(),
            self.root,
            "/proc/self/exe"
        ))

    def test_pid_invalide(self):
        self.assertFalse(identite(
            0, self.root, "/proc/self/exe"
        ))

    def test_persistance(self):
        prod = self.root / "prod"
        version = self.root / "version"

        prod.mkdir()
        version.mkdir()

        (prod / ".env").write_text("FICTIF=1")
        (prod / "uploads").mkdir()

        relier_persistance(version, prod)
        relier_persistance(version, prod)

        self.assertTrue(
            (version / ".env").is_symlink()
        )

        self.assertEqual(
            (version / "uploads").resolve(),
            prod / "uploads"
        )

    def test_refus_ecrasement(self):
        prod = self.root / "prod"
        version = self.root / "version"

        prod.mkdir()
        version.mkdir()

        (prod / ".env").write_text("FICTIF=1")
        (version / ".env").write_text("AUTRE=1")

        with self.assertRaises(ValueError):
            relier_persistance(version, prod)

    @patch("scripts.deploiement.systeme.pid_service")
    @patch("scripts.deploiement.systeme.identite")
    @patch("scripts.deploiement.systeme.sante_http")
    def test_validation_combinee(self, http, ident, pid):
        pid.return_value = 42
        ident.return_value = True
        http.return_value = True

        self.assertTrue(attendre_sante(
            "test", ".", "/node",
            "http://local", "https://public",
            delai=1
        ))


if __name__ == "__main__":
    unittest.main()
