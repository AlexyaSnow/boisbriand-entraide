import tempfile
import unittest

from pathlib import Path

from scripts.deploiement.livraison import (
    livrer, sql_identique
)

class LivraisonTest(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

        self.root = Path(self.tmp.name)
        self.a = self.version("a")
        self.b = self.version("b")
        self.lien = self.root / "active"
        self.lien.symlink_to(self.a)
        self.redemarrages = 0

    def version(self, nom):
        p = self.root / nom

        for d in (
            ".next",
            "node_modules",
            "prisma/migrations/0001"
        ):
            (p / d).mkdir(parents=True)

        for f, contenu in {
            "package.json": "{}",
            "package-lock.json": "{}",
            ".next/BUILD_ID": nom,
            "prisma/schema.prisma": "schema",
            "prisma/migrations/0001/migration.sql":
                "SELECT 1;"
        }.items():
            (p / f).write_text(contenu)

        return p

    def restart(self):
        self.redemarrages += 1

    def executer(self, backup=lambda: True,
                 verifier=lambda: True, restart=None):
        return livrer(
            self.lien, self.b, backup,
            restart or self.restart, verifier
        )

    def test_succes(self):
        self.assertEqual(self.executer(), "DEPLOYE")
        self.assertEqual(self.lien.resolve(), self.b)
        self.assertEqual(self.redemarrages, 1)

    def test_idempotence(self):
        self.executer()
        self.assertEqual(self.executer(), "DEJA_DEPLOYE")
        self.assertEqual(self.redemarrages, 1)

    def test_sauvegarde_echec(self):
        self.assertEqual(
            self.executer(backup=lambda: False),
            "REFUS_SAUVEGARDE"
        )
        self.assertEqual(self.lien.resolve(), self.a)
        self.assertEqual(self.redemarrages, 0)

    def test_sauvegarde_exception(self):
        def erreur():
            raise OSError("Simulation")

        with self.assertRaises(OSError):
            self.executer(backup=erreur)

        self.assertEqual(self.lien.resolve(), self.a)

    def test_schema_modifie(self):
        (self.b / "prisma/schema.prisma").write_text(
            "autre schema"
        )
        self.assertEqual(self.executer(), "REFUS_SQL")
        self.assertEqual(self.lien.resolve(), self.a)

    def test_migration_modifiee(self):
        (self.b / "prisma/migrations/0001/migration.sql"
         ).write_text("SELECT 2;")

        self.assertEqual(self.executer(), "REFUS_SQL")

    def test_migration_ajoutee(self):
        p = self.b / "prisma/migrations/0002"
        p.mkdir()
        (p / "migration.sql").write_text("SELECT 2;")

        self.assertEqual(self.executer(), "REFUS_SQL")

    def test_migration_supprimee(self):
        (self.b / "prisma/migrations/0001/migration.sql"
         ).unlink()

        with self.assertRaises(ValueError):
            self.executer()

        self.assertEqual(self.lien.resolve(), self.a)

    def test_build_absent(self):
        (self.b / ".next/BUILD_ID").unlink()

        with self.assertRaises(ValueError):
            self.executer()

        self.assertEqual(self.lien.resolve(), self.a)

    def test_dependances_absentes(self):
        (self.b / "node_modules").rmdir()

        with self.assertRaises(ValueError):
            self.executer()

    def test_rollback_sante(self):
        self.assertEqual(
            self.executer(
                verifier=lambda:
                    self.lien.resolve() == self.a
            ),
            "ROLLBACK_OK"
        )
        self.assertEqual(self.lien.resolve(), self.a)
        self.assertEqual(self.redemarrages, 2)

    def test_rollback_redemarrage(self):
        def restart():
            self.restart()
            if self.lien.resolve() == self.b:
                raise OSError("Demarrage impossible")

        self.assertEqual(
            self.executer(restart=restart),
            "ROLLBACK_OK"
        )
        self.assertEqual(self.lien.resolve(), self.a)

    def test_rollback_critique(self):
        self.assertEqual(
            self.executer(verifier=lambda: False),
            "ROLLBACK_CRITIQUE"
        )
        self.assertEqual(self.lien.resolve(), self.a)

    def test_persistance(self):
        uploads = self.root / "uploads"
        uploads.mkdir()

        photo = uploads / "photo.txt"
        photo.write_text("donnee persistante")

        for version in (self.a, self.b):
            (version / "uploads").symlink_to(uploads)

        self.executer()

        self.assertEqual(
            (self.lien / "uploads/photo.txt").read_text(),
            "donnee persistante"
        )

    def test_sql_identique(self):
        self.assertTrue(sql_identique(self.a, self.b))
