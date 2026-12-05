import subprocess
import unittest

from pathlib import Path
from unittest.mock import patch

from scripts.deploiement.confinement import Confinement


class ConfinementTests(unittest.TestCase):

    def setUp(self):
        self.c = object.__new__(Confinement)
        self.c.bwrap = "/usr/bin/bwrap"

        for nom in (
            "node", "espace", "source",
            "home", "cache", "etc"
        ):
            setattr(
                self.c, nom,
                Path("/laboratoire") / nom
            )

    def test_reseau_interdit_par_defaut(self):
        args = self.c.arguments()
        self.assertIn("--unshare-all", args)
        self.assertNotIn("--share-net", args)

    def test_reseau_explicite(self):
        self.assertIn(
            "--share-net",
            self.c.arguments(reseau=True)
        )

    def test_environnement_nettoye(self):
        args = self.c.arguments()
        self.assertIn("--clearenv", args)

        for nom in (
            "AUTH_SECRET",
            "GH_TOKEN",
            "SSH_AUTH_SOCK"
        ):
            self.assertNotIn(nom, args)

    def test_capacites_supprimees(self):
        args = self.c.arguments()
        i = args.index("--cap-drop")
        self.assertEqual(args[i + 1], "ALL")

    def test_absence_montages_sensibles(self):
        args = self.c.arguments()

        for nom in (
            "/run/docker.sock",
            "/var/run/docker.sock",
            str(Path.home())
        ):
            self.assertNotIn(nom, args)

    @patch("subprocess.run")
    def test_execution_stricte(self, run):
        self.c.executer(["test"], 12)
        args, kwargs = run.call_args

        self.assertEqual(args[0][-2:], ["--", "test"])
        self.assertTrue(kwargs["check"])
        self.assertEqual(kwargs["timeout"], 12)

    @patch("subprocess.run")
    def test_absence_repli(self, run):
        run.side_effect = subprocess.CalledProcessError(
            1, ["bwrap"]
        )

        with self.assertRaises(
            subprocess.CalledProcessError
        ):
            self.c.executer(["test"])

        self.assertEqual(run.call_count, 1)

    @patch.object(Confinement, "executer")
    def test_separation_phases(self, run):
        self.c.construire()

        appels = run.call_args_list

        reseau = [
            a for a in appels
            if a.kwargs.get("reseau", False)
        ]

        self.assertEqual(len(appels), 9)
        self.assertEqual(len(reseau), 2)
        self.assertIn(
            "--ignore-scripts",
            reseau[0].args[0]
        )
        self.assertIn(
            "postinstall.js",
            reseau[1].args[0][-1]
        )

    @patch.object(Confinement, "executer")
    def test_arret_sur_echec(self, run):
        run.side_effect = RuntimeError("Echec")

        with self.assertRaises(RuntimeError):
            self.c.construire()

        self.assertEqual(run.call_count, 1)

    @patch.object(Confinement, "executer")
    def test_installation_hors_ligne(self, run):
        self.c.construire()
        appel = run.call_args_list[2]

        self.assertIn("--offline", appel.args[0])
        self.assertFalse(appel.kwargs["reseau"])


if __name__ == "__main__":
    unittest.main()
