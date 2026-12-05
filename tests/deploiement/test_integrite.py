import tempfile
import unittest

from pathlib import Path

from scripts.deploiement.integrite import (
    construire, verifier
)

class IntegriteTest(unittest.TestCase):

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)

        self.root = Path(tmp.name)
        self.sha = "a" * 40

        for d in (
            ".next/static",
            ".next/cache",
            "node_modules",
            "prisma/migrations/0001"
        ):
            (self.root / d).mkdir(parents=True)

        for f, contenu in {
            "package.json": "{}",
            "package-lock.json": "{}",
            ".revision": self.sha,
            ".next/BUILD_ID": "build",
            ".next/static/app.js": "code",
            "prisma/schema.prisma": "schema",
            "prisma/migrations/0001/migration.sql":
                "SELECT 1;"
        }.items():
            (self.root / f).write_text(contenu)

        self.manifeste = construire(
            self.root, self.sha
        )

    def valide(self):
        return verifier(
            self.root, self.manifeste, self.sha
        )

    def test_version_intacte(self):
        self.assertTrue(self.valide())

    def test_revision_invalide(self):
        with self.assertRaises(ValueError):
            construire(self.root, "incorrect")

    def test_revision_modifiee(self):
        (self.root / ".revision").write_text("b" * 40)
        self.assertFalse(self.valide())

    def test_build_modifie(self):
        (self.root / ".next/BUILD_ID").write_text("autre")
        self.assertFalse(self.valide())

    def test_javascript_modifie(self):
        (self.root / ".next/static/app.js").write_text(
            "autre code"
        )
        self.assertFalse(self.valide())

    def test_fichier_supprime(self):
        (self.root / ".next/static/app.js").unlink()
        self.assertFalse(self.valide())

    def test_fichier_ajoute(self):
        (self.root / ".next/static/autre.js").write_text(
            "nouveau"
        )
        self.assertFalse(self.valide())

    def test_lockfile_modifie(self):
        (self.root / "package-lock.json").write_text(
            '{"modifie":true}'
        )
        self.assertFalse(self.valide())

    def test_schema_modifie(self):
        (self.root / "prisma/schema.prisma").write_text(
            "autre"
        )
        self.assertFalse(self.valide())

    def test_migration_modifiee(self):
        (self.root /
         "prisma/migrations/0001/migration.sql"
         ).write_text("SELECT 2;")

        self.assertFalse(self.valide())

    def test_cache_variable(self):
        (self.root / ".next/cache/cache.txt").write_text(
            "cache"
        )
        self.assertTrue(self.valide())

    def test_lien_inattendu(self):
        (self.root / ".next/static/lien.js").symlink_to(
            self.root / "package.json"
        )
        self.assertFalse(self.valide())

    def test_manifeste_invalide(self):
        self.assertFalse(
            verifier(self.root, [], self.sha)
        )

    def test_manifeste_modifie(self):
        self.manifeste["revision"] = "b" * 40
        self.assertFalse(self.valide())

    def test_determinisme(self):
        self.assertEqual(
            construire(self.root, self.sha),
            self.manifeste
        )
