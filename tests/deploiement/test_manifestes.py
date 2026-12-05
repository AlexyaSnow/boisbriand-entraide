import tempfile
import unittest

from pathlib import Path

from scripts.deploiement.integrite import construire
from scripts.deploiement.manifestes import (
    enregistrer,
    verifier_version_persistante
)


class ManifestesTests(unittest.TestCase):

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)

        self.root = Path(tmp.name)
        self.sha = "a" * 40
        self.version = self.root / "releases" / self.sha

        for d in (
            ".next", "node_modules",
            "prisma/migrations"
        ):
            (self.version / d).mkdir(parents=True)

        for nom, contenu in {
            ".revision": self.sha,
            ".next/BUILD_ID": "build",
            "package.json": "{}",
            "package-lock.json": "{}",
            "prisma/schema.prisma": "schema",
            "prisma/migrations/init.sql": "sql"
        }.items():
            (self.version / nom).write_text(contenu)

        self.manifeste = construire(
            self.version, self.sha
        )

    def save(self):
        return enregistrer(
            self.root, self.version, self.manifeste
        )

    def verify(self):
        return verifier_version_persistante(
            self.root, self.version
        )

    def test_persistence(self):
        self.save()
        self.assertTrue(self.verify())

    def test_absence(self):
        self.assertFalse(self.verify())

    def test_idempotence(self):
        self.assertEqual(self.save(), self.save())

    def test_alteration_artefact(self):
        self.save()
        (self.version / ".next/BUILD_ID").write_text("bad")
        self.assertFalse(self.verify())

    def test_alteration_manifeste(self):
        self.save().write_text("{}")
        self.assertFalse(self.verify())

    def test_refus_remplacement(self):
        self.save().write_text("{}")

        with self.assertRaises(ValueError):
            self.save()

    def test_manifeste_invalide(self):
        with self.assertRaises(ValueError):
            enregistrer(self.root, self.version, {})

    def test_lien_interdit(self):
        p = self.save()
        contenu = p.read_text()
        p.unlink()

        autre = self.root / "autre.json"
        autre.write_text(contenu)
        p.symlink_to(autre)

        self.assertFalse(self.verify())
