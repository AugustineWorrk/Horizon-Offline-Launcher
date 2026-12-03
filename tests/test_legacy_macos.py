"""Exercise the installer and portable launch wrapper with isolated directories."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import zipfile


ROOT = Path(__file__).resolve().parents[1]


class LegacyMacOS(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.home = self.root / "home"
        self.home.mkdir()
        self.env = {
            "HOME": str(self.home),
            "PATH": f"{self.bin}:{os.defpath}",
            "ARCH": "x86_64",
            "MACOS_VERSION": "11.7.10",
            "REQUEST": str(self.root / "request"),
        }
        self.tool("uname", 'case "$1" in -s) echo Darwin ;; -m) echo "$ARCH" ;; esac')
        self.tool("sw_vers", 'echo "$MACOS_VERSION"')
        self.tool("sysctl", 'echo "${TRANSLATED:-0}"')
        self.tool("curl", 'printf "%s" "$3" > "$REQUEST"; touch "$5"')
        self.tool("unzip", 'touch horizon-launcher')

    def tool(self, name, script):
        path = self.bin / name
        path.write_text(f"#!/bin/sh\n{script}\n")
        path.chmod(0o755)
        return path

    def test_installer_selects_the_native_archive(self):
        for arch, translated, asset in (
            ("x86_64", "0", "x64"),
            ("arm64", "0", "arm64"),
            ("x86_64", "1", "arm64"),
        ):
            with self.subTest(arch=arch, translated=translated):
                subprocess.run(["sh", ROOT / "install.sh"],
                               env=dict(self.env, ARCH=arch, TRANSLATED=translated),
                               capture_output=True, check=True)
                url = Path(self.env["REQUEST"]).read_text()
                self.assertTrue(url.endswith(f"/horizon-launcher-macos-{asset}.zip"), url)
                self.assertTrue((self.home / ".local/bin/horizon-offline-launcher").is_file())

    def test_wrapper_checks_os_before_launching_and_keeps_java_home(self):
        bundle = self.root / "Legacy Bundle"
        bundle.mkdir()
        wrapper = bundle / "Launch.command"
        shutil.copyfile(ROOT / "packaging/macos/legacy-launch.sh", wrapper)
        stub = self.tool(
            "horizon-launcher",
            """printf '%s\n' "$JAVA_HOME" "${PATH%%:*}" "$HORIZON_LAUNCHER_HOME" "$1" """,
        )
        shutil.copy2(stub, bundle / stub.name)
        java = self.root / "Liberica JDK/Contents/Home"
        env = dict(self.env, JAVA_HOME=str(java))
        for version in ("10.15.7", "unknown"):
            result = subprocess.run(["sh", wrapper, "--version"],
                                    env=dict(env, MACOS_VERSION=version),
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")
        result = subprocess.run(["sh", wrapper, "--version"], env=env,
                                capture_output=True, text=True, check=True)
        lines = result.stdout.splitlines()
        self.assertEqual(len(lines), 4)
        self.assertEqual([Path(value).resolve() for value in lines[:3]],
                         [path.resolve() for path in (java, java / "bin", bundle / "data")])
        self.assertEqual(lines[3], "--version")


    @unittest.skipUnless(shutil.which("zip"), "zip is required for packaging")
    def test_packaging_checks_deployment_target_and_excludes_build_inputs(self):
        target = "target/x86_64-apple-darwin/release"
        for name in ("launcher/" + target + "/horizon-launcher",
                     *(target + "/" + name for name in ("horizon-client", "horizon-prepare", "horizon-ctl"))):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"fixture executable")
        for name in ("packaging", "docs"):
            (self.root / name).symlink_to(ROOT / name, target_is_directory=True)
        self.tool("git", f'exec "{shutil.which("git")}" -C "$SOURCE_ROOT" "$@"')
        self.tool("lipo", 'echo x86_64')
        self.tool("xcrun", 'printf "   platform MACOS\n     minos %s\n" "$MIN_OS"')
        self.tool("codesign", 'exit 0')
        exporters = self.root / "exporters"
        classes = {}
        for side in ("server", "client"):
            entry = f"{side}/dev/horizonlab/parity/PrepareWorker.class"
            path = exporters / entry
            path.parent.mkdir(parents=True)
            path.write_bytes(side.encode())
            classes[entry] = hashlib.sha256(path.read_bytes()).hexdigest()
        (exporters / "manifest.json").write_text(json.dumps({"classes": classes}))
        (exporters / "client.jar").touch()
        (exporters / "server.log").touch()
        command = ["bash", ROOT / "tools/ci/package_legacy_macos.sh", exporters, "dist"]
        env = dict(self.env, SOURCE_ROOT=str(ROOT))
        refused = subprocess.run(command, cwd=self.root, env=dict(env, MIN_OS="12.0"),
                                 capture_output=True)
        self.assertNotEqual(refused.returncode, 0)
        archive = self.root / "dist/Horizon-Legacy-macOS-x64.zip"
        self.assertFalse(archive.exists())
        subprocess.run(command, cwd=self.root, env=dict(env, MIN_OS="11.0"),
                       capture_output=True, check=True)
        with zipfile.ZipFile(archive) as package:
            names = package.namelist()
            self.assertTrue(any(name.endswith("/Launch.command") for name in names))
            self.assertTrue(any(name.endswith("/.installed") for name in names))
            settings = json.loads(package.read("Horizon-Legacy-macOS-x64/data/settings.json"))
            self.assertEqual(settings["selected"], "legacy-macos-x64")
            self.assertFalse(settings["install_new_versions"])
            self.assertEqual(sum(name.endswith(".class") for name in names), 2)
            self.assertFalse(any(name.endswith((".jar", ".log")) for name in names))


if __name__ == "__main__":
    unittest.main()
