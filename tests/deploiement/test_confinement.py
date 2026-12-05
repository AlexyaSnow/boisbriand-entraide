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
        with self.assertRaises(ValueError):
            self.c.arguments(reseau=True)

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

    def montages(self, args):
        return [
            (args[i], args[i + 1], args[i + 2])
            for i in range(len(args) - 2)
            if args[i] in ("--bind", "--ro-bind")
        ]

    def test_absence_montages_sensibles(self):
        args = self.c.arguments()
        montages = self.montages(args)

        for mode, source, destination in montages:
            self.assertFalse(
                source == "/home"
                or source.startswith("/home/")
            )

            for nom in (
                "/run/docker.sock",
                "/var/run/docker.sock"
            ):
                self.assertNotEqual(source, nom)
                self.assertNotEqual(destination, nom)

        self.assertIn(
            ("--bind", "/laboratoire/home", "/build-home"),
            montages
        )

    def test_home_independant_du_contexte(self):
        for home in ("/home/akatsuki", "/build-home"):
            with self.subTest(home=home):
                with patch(
                    "pathlib.Path.home",
                    return_value=Path(home)
                ):
                    self.test_absence_montages_sensibles()

    def test_montages_ecriture_limites(self):
        montages = self.montages(self.c.arguments())

        destinations = {
            destination
            for mode, source, destination in montages
            if mode == "--bind"
        }

        self.assertEqual(
            destinations,
            {"/workspace", "/build-home", "/npm-cache"}
        )

    def test_distribution_node_lecture_seule(self):
        self.assertIn(
            (
                "--ro-bind",
                "/laboratoire/node",
                "/opt/node"
            ),
            self.montages(self.c.arguments())
        )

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


    @patch(
        "scripts.deploiement.confinement.moteurs"
    )
    @patch(
        "scripts.deploiement.confinement.approvisionner"
    )
    @patch("subprocess.run")
    def test_construction_hors_ligne(
        self, run, approvisionner, moteurs
    ):
        approvisionner.return_value = ["test.tgz"]
        moteurs.return_value = {"moteurs": {}}

        run.return_value.stdout = "OK"

        self.c.construire()

        self.assertEqual(run.call_count, 8)

        copies = [
            appel.args[0]
            for appel in run.call_args_list
            if any(
                "/workspace/node_modules/@prisma/engines" in str(arg)
                and "shutil.copy2" in str(arg)
                for arg in appel.args[0]
            )
        ]

        self.assertEqual(len(copies), 1)
        self.assertIn("--unshare-all", copies[0])
        self.assertNotIn("--share-net", copies[0])
        self.assertIn("/moteurs", copies[0])


        for appel in run.call_args_list:
            args = appel.args[0]
            self.assertNotIn("--share-net", args)
            self.assertNotIn("postinstall.js", args)

        self.assertIn(
            "--offline", run.call_args_list[1].args[0]
        )

    @patch(
        "scripts.deploiement.confinement.moteurs"
    )
    @patch(
        "scripts.deploiement.confinement.approvisionner"
    )
    @patch("subprocess.run")
    def test_arret_sur_echec(
        self, run, approvisionner, moteurs
    ):
        approvisionner.return_value = ["test.tgz"]
        moteurs.return_value = {"moteurs": {}}

        run.side_effect = RuntimeError("Echec")

        with self.assertRaises(RuntimeError):
            self.c.construire()

        self.assertEqual(run.call_count, 1)


if __name__ == "__main__":
    unittest.main()
