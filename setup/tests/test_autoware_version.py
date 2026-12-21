"""The Autoware release (versions.yaml), how scripts read it, and the
install script.

    python3 -m unittest discover -s setup/tests

The install script runs only with --dry-run, against stub dpkg-query,
apt-get and sudo on PATH; a real sudo or apt is never reached (the sudo stub
fails the test if it is called).
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

SETUP = Path(__file__).resolve().parents[1]
REPO = SETUP.parent
sys.path.insert(0, str(SETUP))

from golfcart_setup import autoware  # noqa: E402

INSTALL = SETUP / "scripts" / "install-autoware-debian.sh"


class ParseTest(unittest.TestCase):
    def test_nested_scalars_comments_quotes(self) -> None:
        data = autoware.parse(textwrap.dedent("""\
            # head
            a:
              "1.5.0":            # trailing comment
                release: "1.5.0-3"
                url: 'x#y'
              plain: bare value
            b: 1
            """))
        self.assertEqual(data, {"a": {"1.5.0": {"release": "1.5.0-3", "url": "x#y"},
                                      "plain": "bare value"}, "b": "1"})

    def test_rejects_lists_and_duplicates(self) -> None:
        with self.assertRaises(autoware.CatalogueError):
            autoware.parse("a:\n  - x\n")
        with self.assertRaises(autoware.CatalogueError):
            autoware.parse("a: 1\na: 2\n")
        with self.assertRaises(autoware.CatalogueError):
            autoware.parse("a: [1, 2]\n")

    def test_agrees_with_pyyaml(self) -> None:
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML not installed")
        text = autoware.CATALOGUE.read_text()
        self.assertEqual(autoware.parse(text), yaml.safe_load(text))


VERSION_SH = REPO / "scripts" / "autoware_version.sh"


class CatalogueTest(unittest.TestCase):
    def test_repo_release(self) -> None:
        ver = autoware.version()
        self.assertRegex(ver, r"^\d+\.\d+\.\d+$")
        for plat in ("ubuntu2204", "jetpack62"):
            r = autoware.release(plat)
            self.assertEqual(r.version, ver)
            self.assertEqual(r.suffix, ver.replace(".", "-"))
            self.assertTrue(r.release.startswith(ver + "-"))
            self.assertEqual(r.deb, f"autoware-localrepo-{r.suffix}_{r.deb_release}{plat}_all.deb")
            self.assertRegex(r.sha256, r"^[0-9a-f]{64}$")
            self.assertTrue(r.url.endswith(f"/{r.release}/{r.deb}"))

    def test_unknown_platform(self) -> None:
        with self.assertRaisesRegex(autoware.CatalogueError, "no sbsa deb"):
            autoware.release("sbsa")

    def _load(self, text: str) -> dict:
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as f:
            f.write(text)
        self.addCleanup(os.unlink, f.name)
        return autoware.load(Path(f.name))

    def test_bad_entry(self) -> None:
        with self.assertRaisesRegex(autoware.CatalogueError, "not a 2.1.0 release"):
            self._load('autoware:\n  version: "2.1.0"\n  release: "1.5.0-3"\n'
                       '  platforms:\n    x: y\n')
        with self.assertRaisesRegex(autoware.CatalogueError, "not X.Y.Z"):
            self._load('autoware:\n  version: "latest"\n  release: "x"\n'
                       '  platforms:\n    x: y\n')

    def test_shell_output(self) -> None:
        r = autoware.release("jetpack62")
        env = subprocess.run(["bash", "-c", r.shell() + 'printf "%s|%s" "$AW_LOCALREPO_VERSION" "$AW_URL"'],
                             capture_output=True, text=True, check=True).stdout
        ver, url = env.split("|")
        self.assertEqual(ver, f"{r.deb_release}jetpack62")
        self.assertIn(f"/releases/download/{r.release}/", url)

    def test_distro_tag_is_not_the_deb_revision(self) -> None:
        r = autoware.Release(version="1.5.0", release="1.5.0-humble-5", suffix="1-5-0",
                             platform="jetpack62", deb="x.deb", sha256="0" * 64)
        self.assertEqual(r.deb_release, "1.5.0-5")
        self.assertEqual(r.localrepo_deb_version, "1.5.0-5jetpack62")
        self.assertIn("/releases/download/1.5.0-humble-5/", r.url)


def _resolve(script: str, **env: str) -> str:
    """Run `script` after sourcing autoware_version.sh in a clean bash."""
    base = {k: v for k, v in os.environ.items() if not k.startswith("GOLFCART_")}
    base.update(env)
    return subprocess.run(["bash", "-c", f'. "$1" && {script}', "_", str(VERSION_SH)],
                          capture_output=True, text=True, env=base, check=True).stdout


class VersionShellTest(unittest.TestCase):
    """scripts/autoware_version.sh, the one shell reader of versions.yaml."""

    def test_agrees_with_the_python_reader(self) -> None:
        ver = autoware.version()
        out = _resolve('printf "%s|%s|%s|%s|%s" "$GOLFCART_AUTOWARE_VERSION" '
                       '"$GOLFCART_AUTOWARE_PREFIX" "$GOLFCART_AUTOWARE_SUFFIX" '
                       '"$GOLFCART_INSTALL_DIR" "$GOLFCART_DATA_PATH"')
        self.assertEqual(out.split("|"), [ver, f"/opt/autoware/{ver}", ver.replace(".", "-"),
                                          f"{REPO}/install", f"{REPO}/data/autoware_data"])

    def test_no_override(self) -> None:
        out = _resolve('printf %s "$GOLFCART_AUTOWARE_VERSION"', GOLFCART_AUTOWARE_VERSION="1.5.0")
        self.assertEqual(out, autoware.version())

    def test_hand_set_data_path_kept_derived_one_dropped(self) -> None:
        out = _resolve('printf %s "$GOLFCART_DATA_PATH"', GOLFCART_DATA_PATH="/by/hand")
        self.assertEqual(out, "/by/hand")
        out = _resolve('printf %s "$GOLFCART_DATA_PATH"', GOLFCART_DATA_PATH="/old/1.5.0",
                       GOLFCART_DATA_PATH_FOR="1.5.0")
        self.assertEqual(out, f"{REPO}/data/autoware_data")

    def test_workspace_stamp(self) -> None:
        ver = autoware.version()
        with tempfile.TemporaryDirectory() as root:
            shutil.copy2(REPO / "versions.yaml", root)
            check = 'golfcart_workspace_stale && echo stale || echo ok'
            run = lambda: subprocess.run(  # noqa: E731
                ["bash", "-c", f'. "$1" && {check}', "_", str(VERSION_SH)],
                capture_output=True, text=True, check=True,
                env={"PATH": os.environ["PATH"], "GOLFCART_REPO_ROOT": root}).stdout
            self.assertTrue(run().endswith("ok\n"))               # no install/ yet
            (Path(root) / "install").mkdir()
            self.assertIn("(unrecorded)", run())                   # pre-stamp workspace
            (Path(root) / "install" / ".autoware-version").write_text("1.5.0\n")
            self.assertIn("against Autoware 1.5.0", run())
            (Path(root) / "install" / ".autoware-version").write_text(ver + "\n")
            self.assertTrue(run().endswith("ok\n"))


class InstallScriptDryRunTest(unittest.TestCase):
    """install-autoware-debian.sh --dry-run against stubbed package tools."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.bin = Path(self.tmp.name) / "bin"
        self.bin.mkdir()
        self.sudo_log = Path(self.tmp.name) / "sudo.log"
        # dpkg-query: STUB_PKGS="pkg=version pkg=version"
        self._stub("dpkg-query", """\
            pkg="${@: -1}"
            for kv in ${STUB_PKGS:-}; do
                [ "${kv%%=*}" = "$pkg" ] && { echo "ii  ${kv#*=}"; exit 0; }
            done
            exit 1
            """)
        self._stub("apt-get", 'echo "Inst something"; exit 0\n')
        self._stub("sudo", f'echo "$@" >> {self.sudo_log}; exit 99\n')

    def _stub(self, name: str, body: str) -> None:
        p = self.bin / name
        p.write_text("#!/bin/bash\n" + textwrap.dedent(body))
        p.chmod(0o755)

    def run_script(self, *args: str, pkgs: str = "",
                   platform: str = "ubuntu2204") -> subprocess.CompletedProcess:
        env = dict(os.environ, PATH=f"{self.bin}:{os.environ['PATH']}",
                   STUB_PKGS=pkgs, AUTOWARE_PLATFORM=platform,
                   DATA_DIR=self.tmp.name)
        res = subprocess.run(["bash", str(INSTALL), *args], capture_output=True,
                             text=True, env=env, check=False)
        self.assertFalse(self.sudo_log.exists(), f"sudo was called: {self.sudo_log.read_text()}"
                         if self.sudo_log.exists() else "")
        return res

    @property
    def r(self) -> "autoware.Release":
        return autoware.release("ubuntu2204")

    def test_fresh_install_plan_follows_the_release_and_platform(self) -> None:
        j = autoware.release("jetpack62")
        res = self.run_script("--dry-run", platform="jetpack62")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn(f"localrepo {j.release} (jetpack62)", res.stdout)
        self.assertIn(f"releases/download/{j.release}/{j.deb}", res.stdout)
        self.assertIn(f"/usr/share/autoware/{j.version}/setup-prerequisites.sh", res.stdout)
        self.assertIn(f"sudo apt install autoware-full-{j.suffix}", res.stdout)

    def test_version_argument_is_refused(self) -> None:
        res = self.run_script("1.5.0", "--dry-run")
        self.assertEqual(res.returncode, 2)
        self.assertIn("unknown argument", res.stderr)

    def _older(self) -> str:
        r = self.r
        return (f"{r.localrepo_package}={r.version}-0ubuntu2204 "
                f"autoware-full-{r.suffix}={r.version}-0")

    def test_older_revision_is_seen_and_needs_reinstall(self) -> None:
        res = self.run_script("--dry-run", pkgs=self._older())
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("(older)", res.stdout)
        self.assertIn("--reinstall", res.stderr)
        self.assertNotIn("already installed", res.stdout)
        res = self.run_script("--dry-run", "--reinstall", pkgs=self._older())
        self.assertIn("uninstall-autoware.sh -y", res.stdout)
        self.assertIn("sudo apt install", res.stdout)

    def test_older_revision_refused_without_reinstall(self) -> None:
        res = self.run_script(pkgs=self._older())
        self.assertEqual(res.returncode, 1)
        self.assertIn("--reinstall", res.stderr)

    def test_newer_revision_is_kept(self) -> None:
        r = self.r
        pkgs = f"{r.localrepo_package}={r.version}-99ubuntu2204"
        res = self.run_script("--dry-run", pkgs=pkgs)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("(newer)", res.stdout)
        self.assertIn(f"keep {r.localrepo_package} {r.version}-99ubuntu2204", res.stdout)

    def test_current_and_installed_is_skipped(self) -> None:
        r = self.r
        if not Path(f"/opt/autoware/{r.version}/setup.bash").is_file():
            self.skipTest(f"needs /opt/autoware/{r.version}/setup.bash")
        pkgs = f"{r.localrepo_package}={r.localrepo_deb_version} autoware-full-{r.suffix}={r.deb_release}"
        res = self.run_script("--dry-run", pkgs=pkgs)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("already installed; nothing to do", res.stdout)

    def test_refuses_a_plan_that_removes_another_version(self) -> None:
        self._stub("apt-get", 'echo "Remv ros-humble-autoware-core-1-5-0 [0.48.0]"; exit 0\n')
        r = self.r
        pkgs = f"{r.localrepo_package}={r.localrepo_deb_version}"
        res = self.run_script("--dry-run", pkgs=pkgs)
        self.assertIn("would remove packages of another Autoware version", res.stderr)


class RegistryTest(unittest.TestCase):
    def test_version_bound_steps_follow_versions_yaml(self) -> None:
        ver = autoware.version()
        env = dict(os.environ, GOLFCART_AUTOWARE_VERSION="1.5.0")  # ignored
        code = textwrap.dedent("""\
            import sys; sys.path.insert(0, sys.argv[1])
            from golfcart_setup.registry import BY_ID
            for i in ("autoware-debian", "autoware-data", "tensorrt-engines", "rviz-theme"):
                s = BY_ID[i]
                print(i, s.label, "|", " ".join(s.run), "|", " ".join(s.inputs))
            """)
        out = subprocess.run([sys.executable, "-c", code, str(SETUP)], env=env,
                             capture_output=True, text=True, check=True).stdout
        self.assertIn(f"Autoware {ver} Debian packages", out)
        self.assertIn(f"/opt/autoware/{ver}/setup.bash", out)
        self.assertNotIn("1.5.0", out)
        for i in ("autoware-debian", "autoware-data", "rviz-theme"):
            line = next(ln for ln in out.splitlines() if ln.startswith(i + " "))
            self.assertIn(str(REPO / "versions.yaml"), line, i)


if __name__ == "__main__":
    unittest.main()
