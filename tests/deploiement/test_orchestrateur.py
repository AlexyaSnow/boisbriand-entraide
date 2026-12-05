import tempfile
import unittest

from pathlib import Path

from scripts.deploiement.orchestrateur import orchestrer
from scripts.deploiement.journal import lire, ecrire
from scripts.deploiement.livraison import basculer
from scripts.deploiement.controleur import sous_verrou

class OrchestrateurTest(unittest.TestCase):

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
        self.verrou = self.root / "livraison.lock"
        self.restarts = 0
        self.backups = 0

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

    def backup(self):
        self.backups += 1
        return True

    def restart(self):
        self.restarts += 1

    def executer(self, backup=None,
                 restart=None, verifier=None,
                 candidate=None):

        return orchestrer(
            self.verrou,
            self.journal,
            self.lien,
            self.releases,
            candidate or self.b,
            backup or self.backup,
            restart or self.restart,
            verifier or (lambda: True)
        )

    def test_livraison_complete(self):
        self.assertEqual(self.executer(), "DEPLOYE")
        self.assertEqual(self.lien.resolve(), self.b)
        self.assertEqual(
            lire(self.journal)["etat"], "CONFIRME"
        )
        self.assertEqual(self.backups, 1)
        self.assertEqual(self.restarts, 1)

    def test_idempotence(self):
        self.executer()

        self.assertEqual(
            self.executer(), "DEJA_DEPLOYE"
        )
        self.assertEqual(self.backups, 1)
        self.assertEqual(self.restarts, 1)

    def test_refus_sauvegarde(self):
        self.assertEqual(
            self.executer(backup=lambda: False),
            "REFUS_SAUVEGARDE"
        )
        self.assertFalse(self.journal.exists())
        self.assertEqual(self.lien.resolve(), self.a)

    def test_refus_sql(self):
        (self.b / "prisma/schema.prisma").write_text(
            "modification"
        )

        self.assertEqual(self.executer(), "REFUS_SQL")
        self.assertEqual(self.backups, 0)
        self.assertEqual(self.lien.resolve(), self.a)

    def test_refus_build(self):
        (self.b / ".next/BUILD_ID").unlink()

        with self.assertRaises(ValueError):
            self.executer()

        self.assertEqual(self.backups, 0)

    def test_verrou_occupe(self):
        resultat = sous_verrou(
            self.verrou, self.executer
        )

        self.assertEqual(resultat, "OCCUPE")
        self.assertEqual(self.backups, 0)
        self.assertEqual(self.restarts, 0)

    def test_intention_avant_redemarrage(self):
        def restart():
            self.assertEqual(
                lire(self.journal)["etat"], "BASCULE"
            )
            self.assertEqual(self.lien.resolve(), self.b)

        self.assertEqual(
            self.executer(restart=restart), "DEPLOYE"
        )

    def test_validation_avant_confirmation(self):
        def verifier():
            self.assertEqual(
                lire(self.journal)["etat"], "VALIDATION"
            )
            return True

        self.assertEqual(
            self.executer(verifier=verifier), "DEPLOYE"
        )

    def test_rollback_sante(self):
        self.assertEqual(
            self.executer(
                verifier=lambda:
                    self.lien.resolve() == self.a
            ),
            "ROLLBACK_OK"
        )
        self.assertEqual(self.lien.resolve(), self.a)
        self.assertEqual(self.restarts, 2)

    def test_rollback_critique(self):
        self.assertEqual(
            self.executer(verifier=lambda: False),
            "ROLLBACK_CRITIQUE"
        )

        self.assertEqual(
            lire(self.journal)["etat"],
            "ROLLBACK_CRITIQUE"
        )

    def test_reprise_interruption(self):
        ecrire(self.journal, {
            "ancienne": str(self.a),
            "candidate": str(self.b),
            "etat": "PREPARE",
        })

        basculer(self.lien, self.b)

        self.assertEqual(self.executer(), "DEPLOYE")
        self.assertEqual(self.restarts, 2)
        self.assertEqual(self.lien.resolve(), self.b)

    def test_interruption_non_interceptee(self):
        def interruption():
            raise KeyboardInterrupt()

        with self.assertRaises(KeyboardInterrupt):
            self.executer(restart=interruption)

        self.assertEqual(
            lire(self.journal)["etat"], "BASCULE"
        )

        self.assertEqual(self.executer(), "DEPLOYE")
        self.assertEqual(
            lire(self.journal)["etat"], "CONFIRME"
        )

    def test_journal_corrompu(self):
        self.journal.write_text("{incomplet")

        with self.assertRaises(ValueError):
            self.executer()

        self.assertEqual(self.backups, 0)
        self.assertEqual(self.lien.resolve(), self.a)

    def test_deux_livraisons_successives(self):
        c = self.version("c")

        self.assertEqual(self.executer(), "DEPLOYE")
        self.assertEqual(
            self.executer(candidate=c), "DEPLOYE"
        )

        self.assertEqual(self.lien.resolve(), c)
        self.assertEqual(self.backups, 2)

    def test_recuperation_critique_bloquante(self):
        ecrire(self.journal, {
            "ancienne": str(self.a),
            "candidate": str(self.b),
            "etat": "ROLLBACK_CRITIQUE",
        })

        self.assertEqual(
            self.executer(verifier=lambda: False),
            "ROLLBACK_CRITIQUE"
        )
        self.assertEqual(self.backups, 0)
