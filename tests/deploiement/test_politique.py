import unittest
from scripts.deploiement.politique import decision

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
        "conclusion": "success",
    }
    r.update(changes)
    return r

class PolitiqueTest(unittest.TestCase):
    def test_scenarios(self):
        cas = [
            ("CI valide", A, B,
             [execution()], "AUTORISE"),
            ("Version active", A, A,
             [], "DEJA_DEPLOYE"),
            ("CI absente", A, B,
             [], "ATTENTE_CI"),
            ("SHA invalide", "abc", B,
             [], "REFUS_SHA"),
            ("SHA absent", None, B,
             [], "REFUS_SHA"),
            ("CI autre commit", A, B,
             [execution(head_sha=B)], "ATTENTE_CI"),
            ("Autre branche", A, B,
             [execution(head_branch="dev")], "ATTENTE_CI"),
            ("Pull request", A, B,
             [execution(event="pull_request")], "ATTENTE_CI"),
            ("Autre workflow", A, B,
             [execution(path="autre.yml")], "ATTENTE_CI"),
            ("CI en cours", A, B,
             [execution(status="in_progress")], "ATTENTE_CI"),
            ("CI en attente", A, B,
             [execution(status="queued")], "ATTENTE_CI"),
            ("CI echouee", A, B,
             [execution(conclusion="failure")], "REFUS_CI"),
            ("CI annulee", A, B,
             [execution(conclusion="cancelled")], "REFUS_CI"),
            ("CI ignoree", A, B,
             [execution(conclusion="skipped")], "REFUS_CI"),
            ("CI neutre", A, B,
             [execution(conclusion="neutral")], "REFUS_CI"),
            ("CI sans conclusion", A, B,
             [execution(conclusion=None)], "REFUS_CI"),
            ("Donnees invalides", A, B,
             None, "REFUS_DONNEES"),
            ("Identifiant absent", A, B,
             [execution(id=None)], "REFUS_DONNEES"),
            ("Tentative absente", A, B,
             [execution(run_attempt=None)], "REFUS_DONNEES"),
            ("Echec plus recent", A, B,
             [execution(), execution(id=101,
              conclusion="failure")], "REFUS_CI"),
            ("Succes plus recent", A, B,
             [execution(conclusion="failure"),
              execution(id=101)], "AUTORISE"),
            ("Nouvelle tentative", A, B,
             [execution(), execution(run_attempt=2,
              status="queued")], "ATTENTE_CI"),
            ("Donnee parasite", A, B,
             [None, execution()], "AUTORISE"),
            ("Ordre inverse", A, B,
             [execution(id=101, conclusion="failure"),
              execution()], "REFUS_CI"),
        ]

        for nom, cible, active, runs, attendu in cas:
            with self.subTest(nom=nom):
                self.assertEqual(
                    decision(cible, active, runs), attendu
                )
                print("OK", nom)

        print("SCENARIOS=24/24")

if __name__ == "__main__":
    unittest.main()
