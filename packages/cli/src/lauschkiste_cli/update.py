"""`lauschctl update`: `git pull` (source checkout), the newest release from PyPI, or the wheels of a GitHub release.

How Lauschkiste was installed decides where the update comes from: a source checkout pulls its branch;
packages installed from an index (PyPI, the install script's default) are upgraded from PyPI; packages installed
from wheel files (``--from github``, ``--wheels``) get the wheels of the newest GitHub release.
"""

import re
import shutil
import subprocess
import tempfile
from importlib.metadata import PackageNotFoundError, distribution, distributions, version as installed_version
from pathlib import Path
from typing import Dict, List, Optional

import typer
from packaging.utils import canonicalize_name
from packaging.version import Version

import lauschkiste.common.paths
from lauschkiste.framework.plugins import find_uv
from lauschkiste_cli import plugin
from lauschkiste_cli.environment import DEFAULT_REPO, checkout, executable
from lauschkiste_cli.setup.base import Context
from lauschkiste_cli.setup.system import System

SERVICE = 'lauschkiste.service'

#: Packages that no longer exist, and what took their place (None: nothing); an update swaps them
OBSOLETE_PACKAGES: Dict[str, Optional[str]] = {
    'lauschkiste-plugin-mpd': None,
    'lauschkiste-plugin-board-raspberry-pi': 'lauschkiste-plugins-raspberry-pi',
    'lauschkiste-plugin-devices': 'lauschkiste-plugins-raspberry-pi',
    'lauschkiste-plugin-device-raspberry-pi': 'lauschkiste-plugins-raspberry-pi',
    'lauschkiste-plugin-peripherals': 'lauschkiste-plugins-raspberry-pi',
    'lauschkiste-plugin-device-pc': 'lauschkiste-plugins',
    'lauschkiste-plugin-rfid-readers': 'lauschkiste-plugins',
    'lauschkiste-plugin-samba': 'lauschkiste-plugins',
    'lauschkiste-plugin-audiobookshelf': 'lauschkiste-plugins',
    'lauschkiste-plugin-directories': 'lauschkiste-plugins',
}


class UpdateError(Exception):
    pass


def run(*args: str, cwd: Optional[Path] = None, capture: bool = False) -> str:
    if not capture:
        typer.echo(f"  $ {' '.join(args)}")
    result = subprocess.run(list(args), cwd=cwd, text=True, capture_output=capture)
    if result.returncode != 0:
        raise UpdateError(f"'{' '.join(args)}' failed{': ' + result.stderr.strip() if capture else ''}")
    return (result.stdout or '').strip()


# --- source checkout ---------------------------------------------------------------------------

def update_source(root: Path, check_only: bool = False) -> bool:
    """Pull, sync the environment, rebuild the web app if it changed. True if something changed."""
    try:
        upstream = run('git', 'rev-parse', '--abbrev-ref', '@{u}', cwd=root, capture=True)
    except UpdateError:
        raise UpdateError(f"the current branch of {root} has no upstream branch; update it with git") from None
    run('git', 'fetch', '--quiet', cwd=root)
    behind = int(run('git', 'rev-list', '--count', 'HEAD..@{u}', cwd=root, capture=True) or 0)
    if not behind:
        typer.echo(f"{root} is up to date.")
        return False
    typer.echo(f"{root} is {behind} commit(s) behind {upstream}.")
    if check_only:
        return True
    before = run('git', 'rev-parse', 'HEAD', cwd=root, capture=True)
    run('git', 'pull', '--ff-only', cwd=root)
    uv = find_uv()
    if uv is None:
        raise UpdateError("uv was not found; run 'uv sync --no-dev --frozen' in the checkout yourself")
    run(uv, 'sync', '--no-dev', '--frozen', cwd=root)
    webapp_changed = run('git', 'diff', '--name-only', before, 'HEAD', '--', 'packages/webapp', cwd=root,
                         capture=True)
    if webapp_changed:
        npm = shutil.which('npm')
        if npm:
            run(npm, 'ci', cwd=root / 'packages' / 'webapp')
            run(npm, 'run', 'build', cwd=root / 'packages' / 'webapp')
        else:
            typer.echo("The web app changed, but npm is not installed: rebuild it elsewhere "
                       "or download a release build (see install.sh).")
    return True


# --- package install ---------------------------------------------------------------------------

def fetch_release(repo: str, tag: str = 'latest') -> dict:
    """``latest``: the newest stable release, else (only pre-releases yet) the newest pre-release."""
    import requests
    base = f'https://api.github.com/repos/{repo}/releases'
    response = requests.get(f'{base}/latest' if tag == 'latest' else f'{base}/tags/{tag}', timeout=30)
    if response.status_code == 404 and tag == 'latest':
        response = requests.get(base, params={'per_page': 20}, timeout=30)
        response.raise_for_status()
        for release in response.json():
            if not release.get('draft') and any(a['name'].endswith('.whl') for a in release.get('assets', [])):
                return release
    if response.status_code == 404:
        raise UpdateError(f"no release '{tag}' in {repo}")
    response.raise_for_status()
    return response.json()


def release_version(release: dict) -> Version:
    return Version(release['tag_name'].lstrip('v'))


def _dist_name(wheel: str) -> str:
    return re.sub(r'[-_.]+', '-', wheel.split('-', 1)[0]).lower()


def wheel_requirements(wheels: List[Path], extras: Dict[str, List[str]]) -> List[str]:
    """``name[extras] @ file://...`` for each wheel, keeping the extras enabled plugins need."""
    requirements = []
    for wheel in wheels:
        name = _dist_name(wheel.name)
        suffix = f"[{','.join(sorted(extras[name]))}]" if extras.get(name) else ''
        requirements.append(f"{name}{suffix} @ {wheel.resolve().as_uri()}")
    return requirements


def enabled_extras(config_path: Path) -> Dict[str, List[str]]:
    """Distribution -> extras, for the plugins enabled in the configuration."""
    extras: Dict[str, List[str]] = {}
    if not config_path.exists():
        return extras
    for name in Context(System(), config_path).enabled_plugins():
        for requirement in plugin.plugin_extras(name):
            dist, _, rest = requirement.partition('[')
            dist = _dist_name(dist)
            if OBSOLETE_PACKAGES.get(dist, dist):
                extras.setdefault(OBSOLETE_PACKAGES.get(dist, dist), []).extend(rest.rstrip(']').split(','))
    return extras


def update_package(repo: str, tag: str, config_path: Path, check_only: bool = False) -> bool:
    try:
        current = Version(installed_version('lauschkiste-core'))
    except PackageNotFoundError:
        current = Version('0')
    release = fetch_release(repo, tag)
    target = release_version(release)
    if tag == 'latest' and target <= current:
        typer.echo(f"Lauschkiste {current} is up to date (latest release: {target}).")
        return False
    typer.echo(f"Updating Lauschkiste {current} -> {target}")
    if check_only:
        return True
    assets = [asset for asset in release.get('assets', []) if asset['name'].endswith('.whl')]
    if not assets:
        raise UpdateError(f"release {release['tag_name']} has no wheels")
    with tempfile.TemporaryDirectory() as tmp:
        wheels = []
        for asset in assets:
            path = Path(tmp) / asset['name']
            import requests
            response = requests.get(asset['browser_download_url'], timeout=120)
            response.raise_for_status()
            path.write_bytes(response.content)
            wheels.append(path)
        requirements = wheel_requirements(wheels, enabled_extras(config_path))
        remove_obsolete()
        plugin.install_requirements(requirements)
    rename_plugins(config_path)
    return True


# --- packages from an index (PyPI) -----------------------------------------------------------------

PYPI_PROJECT = 'https://pypi.org/pypi/{name}/json'


def installed_from_wheel_files() -> bool:
    """True if the packages were installed from wheel files (``direct_url.json``), not from an index."""
    try:
        return bool(distribution('lauschkiste-core').read_text('direct_url.json'))
    except PackageNotFoundError:
        return False


def latest_index_version(name: str = 'lauschkiste') -> Version:
    """The newest stable version on PyPI, else (only pre-releases yet) the newest pre-release."""
    import requests
    response = requests.get(PYPI_PROJECT.format(name=name), timeout=30)
    if response.status_code == 404:
        raise UpdateError(f"'{name}' is not on PyPI")
    response.raise_for_status()
    versions = [Version(version) for version, files in response.json().get('releases', {}).items()
                if files and not all(file.get('yanked') for file in files)]
    if not versions:
        raise UpdateError(f"'{name}' has no releases on PyPI")
    stable = [version for version in versions if not version.is_prerelease]
    return max(stable or versions)


def installed_packages() -> List[str]:
    return sorted({canonicalize_name(dist.metadata['Name']) for dist in distributions()
                   if canonicalize_name(dist.metadata['Name']).startswith('lauschkiste')})


def remove_obsolete() -> None:
    """Before the new packages are installed: the packages they replace go. Their files must not be removed after the
    new ones are in, because a plugin may have moved to another package under the same module name."""
    obsolete = [name for name in installed_packages() if name in OBSOLETE_PACKAGES]
    if obsolete:
        plugin.uninstall_packages(obsolete)


def rename_plugins(config_path: Path) -> None:
    """Plugins that were renamed are renamed in the configuration."""
    if config_path.exists():
        plugin.rename_in_config(config_path, plugin.RENAMED_PLUGINS)


def index_requirements(config_path: Path, version: Version) -> List[str]:
    """Every installed Lauschkiste package pinned to ``version``, with the extras enabled plugins need."""
    extras = enabled_extras(config_path)
    names = sorted({OBSOLETE_PACKAGES.get(name, name) for name in installed_packages()} - {None})
    return [f"{name}{f'[{chr(44).join(sorted(extras[name]))}]' if extras.get(name) else ''}=={version}"
            for name in names]


def update_from_index(release: str, config_path: Path, check_only: bool = False) -> bool:
    try:
        current = Version(installed_version('lauschkiste-core'))
    except PackageNotFoundError:
        current = Version('0')
    target = latest_index_version() if release == 'latest' else Version(release.lstrip('v'))
    if release == 'latest' and target <= current:
        typer.echo(f"Lauschkiste {current} is up to date (latest on PyPI: {target}).")
        return False
    typer.echo(f"Updating Lauschkiste {current} -> {target}")
    if check_only:
        return True
    requirements = index_requirements(config_path, target)
    remove_obsolete()
    plugin.install_requirements(requirements)
    rename_plugins(config_path)
    return True


# --- command -----------------------------------------------------------------------------------

def restart_service() -> None:
    if subprocess.run(['systemctl', '--user', 'is-active', '--quiet', SERVICE], check=False).returncode == 0:
        run('systemctl', '--user', 'restart', SERVICE)


def update(release: str = typer.Option('latest', "--version", help="Version or release tag to install (package installs)"),
           repo: str = typer.Option(DEFAULT_REPO, "--repo", envvar=lauschkiste.common.paths.env_name("REPO"),
                                    help="GitHub repository"),
           check: bool = typer.Option(False, "--check", help="Only report whether an update is available"),
           setup: bool = typer.Option(True, "--setup/--no-setup",
                                      help="Re-apply `lauschctl setup` with the stored answers afterwards"),
           conf: Optional[Path] = typer.Option(None, "-c", "--conf", envvar=lauschkiste.common.paths.env_name("CONF"),
                                               help="Configuration file")) -> None:
    """Update Lauschkiste: newer release, or `git pull` + `uv sync` in a source checkout."""
    config_path = conf or lauschkiste.common.paths.config_file()
    root = checkout()
    try:
        if root:
            changed = update_source(root, check)
        elif installed_from_wheel_files():
            changed = update_package(repo, release, config_path, check)
        else:
            changed = update_from_index(release, config_path, check)
    except (UpdateError, OSError) as error:
        typer.echo(f"Update failed: {error}", err=True)
        raise typer.Exit(1)
    except subprocess.CalledProcessError:
        typer.echo("Update failed: the packages could not be installed, see above.", err=True)
        raise typer.Exit(1)
    if check or not changed:
        return
    if setup:
        # In a new process: the updated setup steps, not the ones already imported here
        result = subprocess.run([executable('lauschctl'), 'setup', '--yes', *(['--conf', str(conf)] if conf else [])],
                                check=False)
        if result.returncode != 0:
            typer.echo("Some setup steps are not complete, see above ('lauschctl setup --check').", err=True)
    restart_service()
    typer.echo("Update complete.")

