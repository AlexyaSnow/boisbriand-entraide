import tempfile
import unittest

from pathlib import Path

from scripts.deploiement.journal import lire, ecrire
from scripts.deploiement.recuperation import recuperer
from scripts.deploiement.livraison import basculer

class RecuperationTest(unittest.TestCase):

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)

        self.root = Path(tmp.name)
        self.releases = self.root / "releases"
        self.releases.mkdir()

        self.a = self.version("a")
        self.b = self.version("b")

        self.lien = self.root / "active"
        self.lien.symlink_to(self.a)

        self.journal = self.root / "transaction.json"
        self.restarts = 0

    def version(self, nom):
        p = self.releases / nom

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

    def enregistrer(self, etat):
        ecrire(self.journal, {
            "etat": etat,
            "ancienne": str(self.a),
            "candidate": str(self.b),
        })

    def restart(self):
        self.restarts += 1

    def executer(self, verifier=lambda: True):
        return recuperer(
            self.journal,
            self.lien,
            self.releases,
            self.restart,
            verifier
        )

    def test_absence_journal(self):
        self.assertEqual(
            self.executer(), "AUCUNE_TRANSACTION"
        )

    def test_ecriture_lecture(self):
        self.enregistrer("PREPARE")
        self.assertEqual(
            lire(self.journal)["etat"], "PREPARE"
        )

    def test_etat_invalide(self):
        with self.assertRaises(ValueError):
            self.enregistrer("INCONNU")

    def test_journal_corrompu(self):
        self.journal.write_text("{incomplet")

        with self.assertRaises(ValueError):
            self.executer()

        self.assertEqual(self.lien.resolve(), self.a)

    def test_interruption_avant_bascule(self):
        self.enregistrer("PREPARE")

        self.assertEqual(
            self.executer(), "ROLLBACK_OK"
        )
        self.assertEqual(self.lien.resolve(), self.a)

    def test_interruption_apres_bascule(self):
        self.enregistrer("PREPARE")
        basculer(self.lien, self.b)

        self.assertEqual(
            self.executer(), "ROLLBACK_OK"
        )
        self.assertEqual(self.lien.resolve(), self.a)

    def test_interruption_validation(self):
        self.enregistrer("VALIDATION")
        basculer(self.lien, self.b)

        self.assertEqual(
            self.executer(), "ROLLBACK_OK"
        )
        self.assertEqual(self.lien.resolve(), self.a)

    def test_transaction_confirmee(self):
        self.enregistrer("CONFIRME")
        basculer(self.lien, self.b)

        self.assertEqual(
            self.executer(), "TRANSACTION_TERMINEE"
        )
        self.assertEqual(self.restarts, 0)

    def test_recuperation_idempotente(self):
        self.enregistrer("BASCULE")
        basculer(self.lien, self.b)

        self.assertEqual(
            self.executer(), "ROLLBACK_OK"
        )
        self.assertEqual(
            self.executer(), "TRANSACTION_TERMINEE"
        )
        self.assertEqual(self.restarts, 1)

    def test_recuperation_critique(self):
        self.enregistrer("VALIDATION")
        basculer(self.lien, self.b)

        self.assertEqual(
            self.executer(lambda: False),
            "ROLLBACK_CRITIQUE"
        )
        self.assertEqual(
            lire(self.journal)["etat"],
            "ROLLBACK_CRITIQUE"
        )

    def test_recuperation_nouvelle_tentative(self):
        self.enregistrer("ROLLBACK_CRITIQUE")

        self.assertEqual(
            self.executer(), "ROLLBACK_OK"
        )

    def test_version_inattendue(self):
        self.enregistrer("PREPARE")
        c = self.version("c")
        basculer(self.lien, c)

        with self.assertRaises(ValueError):
            self.executer()

        self.assertEqual(self.lien.resolve(), c)

    def test_version_hors_perimetre(self):
        self.b = self.root
        self.enregistrer("PREPARE")

        with self.assertRaises(ValueError):
            self.executer()

    def test_sql_incompatible(self):
        self.enregistrer("BASCULE")

        (self.b / "prisma/schema.prisma").write_text(
            "schema modifie"
        )

        with self.assertRaises(ValueError):
            self.executer()

    def test_confirmation_incoherente(self):
        self.enregistrer("CONFIRME")

        with self.assertRaises(ValueError):
            self.executer()
