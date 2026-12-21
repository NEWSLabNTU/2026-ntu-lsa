"""The Autoware version and model data on the launch path.

    python3 -m unittest discover -s setup/tests

Here rather than beside scripts/launch/args.py so the one discover command
covers it. Nothing touches a real unit, the orin or play_launch:

* scripts/launch/args.py: data_path:= injection.
* launch_unit_exec.sh: runs the checkout's release, whatever a stale
  .golfcart-launch.env says. Run in a scratch workspace of symlinks into this
  checkout, with a play_launch stub that prints what it was given.
* `just up`: hands the master's release to the orin's version check, and
  refuses before starting anything when the orin cannot run it. systemctl is a
  stub that records its calls, and GOLFCART_ON_ORIN replaces on_orin.sh with a
  fake orin. The repo's .golfcart-launch.args is saved and restored around each
  test.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
VER = subprocess.run(["python3", str(REPO / "setup" / "golfcart_setup" / "autoware.py"), "version"],
                     capture_output=True, text=True, check=True).stdout.strip()
DATA = f"{REPO}/data/autoware_data"


def workspace_ready() -> bool:
    """Autoware installed and install/ built against it (the build stamp)."""
    stamp = REPO / "install" / ".autoware-version"
    return (Path(f"/opt/autoware/{VER}/setup.bash").is_file()
            and (REPO / "install" / "local_setup.bash").is_file()
            and stamp.is_file() and stamp.read_text().strip() == VER)
ARGS_PY = REPO / "scripts" / "launch" / "args.py"
UNIT_EXEC = REPO / "scripts" / "multi_machine" / "launch_unit_exec.sh"


def clean_env(**extra: str) -> dict:
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("GOLFCART_", "AMENT_", "COLCON_", "ROS_", "CYCLONEDDS"))}
    env.update(extra)
    return env


def args_py(*argv: str, **env: str) -> list[str]:
    res = subprocess.run(["python3", str(ARGS_PY), "--quiet", *argv], capture_output=True,
                         text=True, env=clean_env(**env), check=True)
    return res.stdout.splitlines()


class ArgsDataPathTest(unittest.TestCase):
    def test_injected(self) -> None:
        out = args_py("a:=1")
        self.assertEqual(out, [f"data_path:={DATA}", "a:=1"])

    def test_a_stale_version_in_the_environment_changes_nothing(self) -> None:
        self.assertEqual(args_py("a:=1", GOLFCART_AUTOWARE_VERSION="1.5.0"),
                         [f"data_path:={DATA}", "a:=1"])

    def test_caller_wins(self) -> None:
        out = args_py("data_path:=/mine", "a:=1")
        self.assertEqual(out, ["data_path:=/mine", "a:=1"])

    def test_no_data_path(self) -> None:
        self.assertEqual(args_py("--no-data-path", "a:=1"), ["a:=1"])

    def test_hand_set_path_is_kept_but_stale_derived_one_is_not(self) -> None:
        self.assertEqual(args_py(GOLFCART_DATA_PATH="/by/hand"), ["data_path:=/by/hand"])
        out = args_py(GOLFCART_DATA_PATH="/old/1.5.0", GOLFCART_DATA_PATH_FOR="1.5.0")
        self.assertEqual(out, [f"data_path:={DATA}"])

    def test_with_host_and_arg_file(self) -> None:
        out = args_py("--host", "master", "--no-rviz", "@mingda-loop")
        keys = [a.split(":=", 1)[0] for a in out]
        self.assertEqual(keys[:3], ["host", "master_ip", "link_topics"])
        self.assertIn("rviz:=false", out)
        self.assertIn(f"data_path:={DATA}", out)
        self.assertEqual(keys.count("data_path"), 1)


class StubDir(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        self.log = self.tmp / "calls.log"

    def stub(self, name: str, body: str) -> Path:
        p = self.bin / name
        p.write_text("#!/bin/bash\n" + textwrap.dedent(body))
        p.chmod(0o755)
        return p

    def calls(self) -> list[str]:
        return self.log.read_text().splitlines() if self.log.exists() else []


@unittest.skipUnless(workspace_ready(), "needs the Autoware release and install/ built against it")
class UnitExecTest(StubDir):
    """launch_unit_exec.sh in a scratch workspace, play_launch stubbed."""

    def setUp(self) -> None:
        super().setUp()
        self.ws = self.tmp / "ws"
        self.ws.mkdir()
        for entry in REPO.iterdir():
            if not entry.name.startswith(".golfcart-launch"):
                (self.ws / entry.name).symlink_to(entry)
        self.stub("play_launch", f"""\
            echo "AW=$GOLFCART_AUTOWARE_VERSION" >> {self.log}
            printf 'ARG=%s\\n' "$@" >> {self.log}
            """)

    def run_unit(self, **env: str) -> subprocess.CompletedProcess:
        env = clean_env(PATH=f"{self.bin}:{os.environ['PATH']}", GOLFCART_WORKSPACE=str(self.ws),
                        GOLFCART_HOST="master", HOME=os.environ["HOME"], **env)
        return subprocess.run(["bash", str(UNIT_EXEC)], capture_output=True, text=True,
                              env=env, check=False, timeout=120)

    def test_runs_the_checkouts_release(self) -> None:
        # A stale env file and environment from the per-version scheme are ignored.
        (self.ws / ".golfcart-launch.env").write_text("GOLFCART_AUTOWARE_VERSION=1.5.0\n")
        (self.ws / ".golfcart-launch.args").write_text("a:=1\n")
        res = self.run_unit(GOLFCART_AUTOWARE_VERSION="1.5.0")
        self.assertEqual(res.returncode, 0, res.stderr[-2000:])
        calls = self.calls()
        self.assertIn(f"AW={VER}", calls)
        self.assertIn(f"ARG=data_path:={self.ws}/data/autoware_data", calls)
        self.assertIn("ARG=a:=1", calls)
        self.assertIn(f"Autoware {VER}", res.stdout + res.stderr)


@unittest.skipUnless(shutil.which("just") and workspace_ready(),
                     "needs just, the Autoware release and install/ built against it")
class UpTest(StubDir):
    """`just up` with a fake orin and a recording systemctl."""

    SAVED = (".golfcart-launch.args",)

    def setUp(self) -> None:
        super().setUp()
        for name in self.SAVED:
            src = REPO / name
            if src.exists():
                shutil.copy2(src, self.tmp / name)
            self.addCleanup(self._restore, name)
        self.stub("systemctl", f"""\
            echo "systemctl $*" >> {self.log}
            case "$*" in *is-active*) echo active ;; esac
            exit 0
            """)

    def _restore(self, name: str) -> None:
        saved, live = self.tmp / name, REPO / name
        if saved.exists():
            shutil.copy2(saved, live)
        elif live.exists():
            live.unlink()

    def fake_orin(self, check_rc: int) -> Path:
        return self.stub("fake_orin", f"""\
            echo "orin $*" >> {self.log}
            case "$1" in ./scripts/multi_machine/version_check.sh) exit {check_rc} ;; esac
            exit 0
            """)

    def up(self, orin: Path, *args: str) -> subprocess.CompletedProcess:
        env = clean_env(PATH=f"{self.bin}:{os.environ['PATH']}", GOLFCART_ON_ORIN=str(orin),
                        HOME=os.environ["HOME"])
        env.pop("DISPLAY", None)
        return subprocess.run(["just", "--justfile", str(REPO / "justfile"), "up", *args],
                              capture_output=True, text=True, env=env, check=False, timeout=120)

    def test_refuses_when_the_orin_cannot_run_the_release(self) -> None:
        res = self.up(self.fake_orin(1), "a:=1")
        self.assertEqual(res.returncode, 2, res.stderr[-2000:])
        self.assertIn(f"refusing: the orin cannot run Autoware {VER}", res.stderr)
        calls = self.calls()
        self.assertEqual(calls, [f"orin ./scripts/multi_machine/version_check.sh {VER}"])

    def test_old_orin_checkout_is_refused(self) -> None:
        res = self.up(self.fake_orin(127))
        self.assertEqual(res.returncode, 2)
        self.assertIn("pull it first", res.stderr)
        self.assertFalse(any(c.startswith("systemctl --user restart") for c in self.calls()))

    def test_starts_both_hosts(self) -> None:
        res = self.up(self.fake_orin(0), "a:=1")
        self.assertEqual(res.returncode, 0, res.stderr[-2000:])
        calls = self.calls()
        self.assertIn("systemctl --user restart golfcart-launch.service", calls)
        orin_start = [c for c in calls if "_up-local" in c]
        self.assertEqual(orin_start, ["orin just _up-local a:=1"])
        self.assertFalse((REPO / ".golfcart-launch.env").exists())
        # No host's data_path in the shared list: each unit adds its own.
        self.assertEqual((REPO / ".golfcart-launch.args").read_text(), "a:=1\n")

    def test_unreachable_orin_starts_this_host(self) -> None:
        res = self.up(self.fake_orin(255))
        self.assertEqual(res.returncode, 0, res.stderr[-2000:])
        self.assertIn("the orin did not answer", res.stderr)
        self.assertIn("systemctl --user restart golfcart-launch.service", self.calls())


if __name__ == "__main__":
    unittest.main()
