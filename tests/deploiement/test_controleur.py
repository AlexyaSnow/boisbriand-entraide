import tempfile
import unittest
from pathlib import Path

from scripts.deploiement.controleur import (
    evaluer, sous_verrou
)

A = "a" * 40
B = "b" * 40

def execution(**changes):
    r = {
        "id": 100,
        "run_attempt": 1,
        "head_sha": A,
        "head_branch": "main",
        "event": "push",
        "path": ".github/workflows/ci.yml",
        "status": "completed",
        "conclusion": "success"
    }
    r.update(changes)
    return r

def api(runs, revisions=None):
    revisions = iter(revisions or [A, A])

    def lire(url):
        if "/commits/main" in url:
            return {"sha": next(revisions)}
        return {
            "workflow_runs": runs,
            "total_count": len(runs)
        }
    return lire

class ControleurTest(unittest.TestCase):
    def test_autorisation(self):
        self.assertEqual(
            evaluer(B, api([execution()])),
            (A, "AUTORISE")
        )

    def test_idempotence(self):
        self.assertEqual(
            evaluer(A, api([])),
            (A, "DEJA_DEPLOYE")
        )

    def test_ci_absente(self):
        self.assertEqual(
            evaluer(B, api([])),
            (A, "ATTENTE_CI")
        )

    def test_ci_echec(self):
        self.assertEqual(
            evaluer(B, api([
                execution(conclusion="failure")
            ])),
            (A, "REFUS_CI")
        )

    def test_revision_changeante(self):
        self.assertEqual(
            evaluer(B, api([execution()], [A, B])),
            (A, "ATTENTE_REVISION")
        )

    def test_sha_invalide(self):
        with self.assertRaises(ValueError):
            evaluer(B, lambda _: {"sha": "invalide"})

    def test_reseau_indisponible(self):
        def lire(_):
            raise OSError("Reseau indisponible")
        with self.assertRaises(OSError):
            evaluer(B, lire)

    def test_json_incomplet(self):
        with self.assertRaises(KeyError):
            evaluer(B, lambda _: {})

    def test_historique_tronque(self):
        def lire(url):
            if "/commits/main" in url:
                return {"sha": A}
            return {
                "workflow_runs": [execution()],
                "total_count": 101
            }
        with self.assertRaises(ValueError):
            evaluer(B, lire)

    def test_exclusion_mutuelle(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "agent.lock"
            resultat = sous_verrou(
                p, lambda: sous_verrou(
                    p, lambda: "INTERDIT"
                )
            )
            self.assertEqual(resultat, "OCCUPE")

    def test_liberation_verrou(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "agent.lock"
            self.assertEqual(
                sous_verrou(p, lambda: "OK"), "OK"
            )
            self.assertEqual(
                sous_verrou(p, lambda: "OK"), "OK"
            )

    def test_liberation_apres_erreur(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "agent.lock"

            def erreur():
                raise RuntimeError("Simulation")

            with self.assertRaises(RuntimeError):
                sous_verrou(p, erreur)

            self.assertEqual(
                sous_verrou(p, lambda: "OK"), "OK"
            )

if __name__ == "__main__":
    unittest.main()
