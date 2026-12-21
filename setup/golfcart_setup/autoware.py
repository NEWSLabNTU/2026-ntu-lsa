"""The Autoware release this project binds to (versions.yaml).

    python3 setup/golfcart_setup/autoware.py version
    python3 setup/golfcart_setup/autoware.py shell [--platform P]

`version` prints autoware.version, the one release, as scripts/autoware_version.sh
exports it for every shell.

`shell` prints the release's facts as shell assignments for
setup/scripts/install-autoware-debian.sh to eval:

    AW_VERSION=2.1.0 AW_RELEASE=2.1.0-1 AW_SUFFIX=2-1-0 AW_PLATFORM=jetpack62
    AW_DEB=... AW_SHA256=... AW_URL=https://github.com/.../2.1.0-1/<deb>

Standard library only, like the rest of setup: versions.yaml is read by a
small parser for the subset it uses (nested mappings of scalars, `#`
comments, quoted or bare values). Anything else in it is an error, not a
guess.
"""

from __future__ import annotations

import os
import platform as _platform
import re
import shlex
import sys
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
CATALOGUE = REPO_ROOT / "versions.yaml"
RELEASE_URL = "https://github.com/NEWSLabNTU/autoware-localrepo/releases/download"
_VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")


class CatalogueError(Exception):
    pass


def _scalar(text: str, where: str) -> str:
    text = text.strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "\"'":
        return text[1:-1]
    if text[:1] in "[{&*!|>":
        raise CatalogueError(f"{where}: only plain scalars are supported, got {text!r}")
    return text


def _strip_comment(line: str) -> str:
    """Drop a `#` comment that is not inside quotes."""
    quote = None
    for i, ch in enumerate(line):
        if quote:
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif ch == "#" and (i == 0 or line[i - 1].isspace()):
            return line[:i]
    return line


def parse(text: str, name: str = "versions.yaml") -> dict:
    """Parse the YAML subset versions.yaml is written in."""
    root: dict = {}
    stack: list[tuple[int, dict]] = [(-1, root)]
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = _strip_comment(raw).rstrip()
        if not line.strip():
            continue
        where = f"{name}:{lineno}"
        if "\t" in line[: len(line) - len(line.lstrip())]:
            raise CatalogueError(f"{where}: tab in indentation")
        indent = len(line) - len(line.lstrip(" "))
        body = line.strip()
        if body.startswith("- "):
            raise CatalogueError(f"{where}: lists are not supported")
        key, sep, value = body.partition(":")
        if not sep:
            raise CatalogueError(f"{where}: expected `key: value`")
        if key[:1] in "\"'" and key[-1:] == key[:1]:
            key = key[1:-1]
        while stack and indent <= stack[-1][0]:
            stack.pop()
        if not stack:
            raise CatalogueError(f"{where}: bad indentation")
        parent = stack[-1][1]
        if key in parent:
            raise CatalogueError(f"{where}: duplicate key {key!r}")
        if value.strip():
            parent[key] = _scalar(value, where)
        else:
            child: dict = {}
            parent[key] = child
            stack.append((indent, child))
    return root


@dataclass(frozen=True)
class Release:
    version: str        # 2.1.0
    release: str        # 1.5.0-humble-4 or 2.1.0-1, the GitHub tag
    suffix: str         # 2-1-0
    platform: str       # ubuntu2204 | jetpack62
    deb: str
    sha256: str

    @property
    def url(self) -> str:
        return f"{RELEASE_URL}/{self.release}/{self.deb}"

    @property
    def localrepo_package(self) -> str:
        return f"autoware-localrepo-{self.suffix}"

    @property
    def deb_release(self) -> str:
        """The deb's <version>-<revision>: the tag without its ROS distro.

        Tags name the distro from 1.5.0-humble-4 on; the Debian revision does
        not (1.5.0-humble-4 ships 1.5.0-4ubuntu2204). Older tags (2.1.0-1) are
        already the revision.
        """
        return re.sub(r"-(humble|jazzy)-(?=[0-9]+$)", "-", self.release)

    @property
    def localrepo_deb_version(self) -> str:
        """The Version: field of the localrepo deb, e.g. 1.5.0-4jetpack62."""
        return f"{self.deb_release}{self.platform}"

    def shell(self) -> str:
        pairs = {
            "AW_VERSION": self.version, "AW_RELEASE": self.release,
            "AW_DEB_RELEASE": self.deb_release,
            "AW_SUFFIX": self.suffix, "AW_PLATFORM": self.platform,
            "AW_DEB": self.deb, "AW_SHA256": self.sha256, "AW_URL": self.url,
            "AW_LOCALREPO_PACKAGE": self.localrepo_package,
            "AW_LOCALREPO_VERSION": self.localrepo_deb_version,
        }
        return "".join(f"{k}={shlex.quote(v)}\n" for k, v in pairs.items())


def load(path: Path = CATALOGUE) -> dict:
    """The `autoware:` entry, checked."""
    try:
        data = parse(path.read_text(), path.name)
    except OSError as e:
        raise CatalogueError(f"cannot read {path}: {e}") from e
    entry = data.get("autoware")
    if not isinstance(entry, dict) or not entry:
        raise CatalogueError(f"{path.name}: no `autoware:` entry")
    for k in ("version", "release", "platforms"):
        if k not in entry:
            raise CatalogueError(f"{path.name}: autoware has no {k}")
    ver = entry["version"]
    if not isinstance(ver, str) or not _VERSION_RE.match(ver):
        raise CatalogueError(f"{path.name}: autoware.version {ver!r} is not X.Y.Z")
    if not entry["release"].startswith(ver + "-"):
        raise CatalogueError(f"{path.name}: autoware.release "
                             f"{entry['release']} is not a {ver} release")
    return entry


def version(path: Path = CATALOGUE) -> str:
    """autoware.version: the release every script and step uses."""
    return load(path)["version"]


def detect_platform() -> str:
    """The catalogue platform of this machine; AUTOWARE_PLATFORM overrides."""
    forced = os.environ.get("AUTOWARE_PLATFORM", "").strip()
    if forced:
        return forced
    machine = _platform.machine()
    if machine == "x86_64":
        return "ubuntu2204"
    if machine == "aarch64":
        if Path("/etc/nv_tegra_release").is_file():
            return "jetpack62"
        raise CatalogueError("aarch64 without /etc/nv_tegra_release: not a Jetson. "
                             "The catalogue lists only ubuntu2204 and jetpack62; "
                             "set AUTOWARE_PLATFORM to choose one.")
    raise CatalogueError(f"unsupported architecture {machine}")


def release(platform: str | None = None, path: Path = CATALOGUE) -> Release:
    entry = load(path)
    ver = entry["version"]
    plat = platform or detect_platform()
    asset = entry["platforms"].get(plat) if isinstance(entry["platforms"], dict) else None
    if not isinstance(asset, dict) or "deb" not in asset or "sha256" not in asset:
        have = ", ".join(entry["platforms"]) if isinstance(entry["platforms"], dict) else "-"
        raise CatalogueError(f"Autoware {ver} has no {plat} deb in {path.name} (have: {have})")
    if not re.fullmatch(r"[0-9a-f]{64}", asset["sha256"]):
        raise CatalogueError(f"autoware.platforms.{plat}.sha256 is not a sha256")
    return Release(version=ver, release=entry["release"], suffix=ver.replace(".", "-"),
                   platform=plat, deb=asset["deb"], sha256=asset["sha256"])


def main(argv: list[str]) -> int:
    import argparse
    p = argparse.ArgumentParser(prog="autoware.py", description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("version", help="the Autoware release this project runs")
    sh = sub.add_parser("shell", help="the release as shell assignments")
    sh.add_argument("--platform", help="ubuntu2204 | jetpack62 (default: this machine)")
    args = p.parse_args(argv)
    try:
        if args.cmd == "version":
            print(version())
        else:
            print(release(args.platform).shell(), end="")
    except CatalogueError as e:
        print(f"autoware.py: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
