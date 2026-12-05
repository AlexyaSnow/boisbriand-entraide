"""Construction confinee des versions applicatives."""

import os
import shutil
import subprocess
from pathlib import Path


NPM = [
    "/opt/node/bin/node",
    "/opt/node/lib/node_modules/npm/bin/npm-cli.js"
]


class Confinement:

    def __init__(self, node, espace, source, home):
        self.node = Path(node).resolve(strict=True).parent
        self.espace = Path(espace).resolve(strict=True)
        self.source = Path(source).resolve(strict=True)
        self.home = Path(home).resolve(strict=True)

        self.bwrap = shutil.which("bwrap")

        if not self.bwrap:
            raise RuntimeError("Bubblewrap obligatoire")

        if not (self.node / "bin/node").is_file():
            raise ValueError("Node absent")

        if not (
            self.node /
            "lib/node_modules/npm/bin/npm-cli.js"
        ).is_file():
            raise ValueError("npm incomplet")

        for chemin in (self.source, self.home):
            if chemin.parent != self.espace:
                raise ValueError("Perimetre invalide")

        if self.source == self.home:
            raise ValueError("Perimetres confondus")

        self.cache = self.espace / "npm-cache"
        self.cache.mkdir(mode=0o700)

        self.etc = self.espace / "etc"
        self.etc.mkdir(mode=0o700)

        for nom in (
            "resolv.conf",
            "hosts",
            "nsswitch.conf"
        ):
            origine = Path("/etc") / nom
            if origine.is_file():
                shutil.copyfile(
                    origine, self.etc / nom
                )

        certificats = self.etc / "ssl/certs"
        certificats.mkdir(parents=True)

        shutil.copyfile(
            "/etc/ssl/certs/ca-certificates.crt",
            certificats / "ca-certificates.crt"
        )

    def arguments(self, reseau=False):
        args = [
            self.bwrap,
            "--unshare-all",
            "--die-with-parent",
            "--new-session",
            "--cap-drop", "ALL",
            "--clearenv",
            "--ro-bind", "/usr", "/usr",
            "--proc", "/proc",
            "--dev", "/dev",
            "--tmpfs", "/tmp",
            "--tmpfs", "/run",
            "--tmpfs", "/home",
            "--ro-bind", str(self.etc), "/etc",
            "--ro-bind", str(self.node), "/opt/node",
            "--bind", str(self.source), "/workspace",
            "--bind", str(self.home), "/build-home",
            "--bind", str(self.cache), "/npm-cache",
            "--setenv", "HOME", "/build-home",
            "--setenv", "PATH",
            "/opt/node/bin:/usr/bin:/bin",
            "--setenv", "LANG", "C.UTF-8",
            "--setenv", "CI", "true",
            "--setenv", "NEXT_TELEMETRY_DISABLED", "1",
            "--setenv", "PYTHONDONTWRITEBYTECODE", "1",
            "--setenv", "npm_config_cache", "/npm-cache",
            "--setenv", "DATABASE_URL",
            "postgresql://test:test@127.0.0.1:1/test",
            "--chdir", "/workspace"
        ]

        for nom in ("/bin", "/sbin", "/lib", "/lib64"):
            p = Path(nom)

            if p.is_symlink():
                args.extend([
                    "--symlink", os.readlink(p), nom
                ])
            elif p.is_dir():
                args.extend(["--ro-bind", nom, nom])

        if reseau:
            args.append("--share-net")

        return args

    def executer(self, args, timeout=600, reseau=False):
        subprocess.run(
            self.arguments(reseau) + ["--"] + args,
            cwd=self.espace,
            env={
                "PATH": "/usr/bin:/bin",
                "LANG": "C.UTF-8"
            },
            timeout=timeout,
            check=True
        )

    def construire(self):
        phases = [
            (
                "VERIFICATION",
                NPM + ["--version"],
                30, False
            ),
            (
                "APPROVISIONNEMENT_NPM",
                NPM + [
                    "ci", "--ignore-scripts",
                    "--no-audit", "--no-fund"
                ],
                900, True
            ),
            (
                "INSTALLATION_HORS_LIGNE",
                NPM + [
                    "ci", "--offline",
                    "--ignore-scripts",
                    "--no-audit", "--no-fund"
                ],
                900, False
            ),
            (
                "APPROVISIONNEMENT_PRISMA",
                [
                    "/opt/node/bin/node",
                    "node_modules/@prisma/engines/"
                    "scripts/postinstall.js"
                ],
                300, True
            ),
            (
                "GENERATION_PRISMA",
                [
                    "/opt/node/bin/node",
                    "node_modules/prisma/build/index.js",
                    "generate"
                ],
                180, False
            ),
            (
                "TESTS_JAVASCRIPT",
                NPM + ["test"],
                300, False
            ),
            (
                "TESTS_PYTHON",
                [
                    "/usr/bin/python3",
                    "-m", "unittest", "discover",
                    "-s", "tests/deploiement", "-v"
                ],
                180, False
            ),
            (
                "COMPILATION",
                NPM + ["run", "build"],
                600, False
            ),
            (
                "TYPESCRIPT",
                [
                    "/opt/node/bin/node",
                    "node_modules/typescript/bin/tsc",
                    "--noEmit"
                ],
                300, False
            )
        ]

        for nom, args, delai, reseau in phases:
            print("CD_" + nom, flush=True)
            self.executer(
                args, delai, reseau=reseau
            )
