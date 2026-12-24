"""GitHub Releases updater. Downloads only release assets, never Torii data."""
from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import zipfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from urllib.parse import urlparse

import requests

from studio_version import VERSION

# Editable by the user. No credentials are needed or sent to GitHub.
DEFAULT_REPO = "padlizsanfansub-design/Padlizsan_Studio"
APP_NAME = "PadlizsanStudio"
ASSET_NAME = "PadlizsanStudio-windows-x64.zip"
READY_MARKER = ".studio-app-ready"
MANIFEST_NAME = "studio_release.json"
RESULT_NAME = ".studio-update-result.json"
MAX_ZIP = 500 * 1024**2
MAX_UNPACKED = 1200 * 1024**2
MAX_FILES = 18000
HEADERS = {"Accept": "application/vnd.github+json",
           "User-Agent": "PadlizsanStudio-Updater/" + VERSION,
           "X-GitHub-Api-Version": "2022-11-28"}
_VERSION = re.compile(r"v?(\d{1,5})\.(\d{1,5})(?:\.(\d{1,5}))?(?:[-.](alpha|beta|rc)[.-](\d{1,6}))?", re.I)
_REPO = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,100}")
_SHA256 = re.compile(r"[0-9a-f]{64}",re.I)
_DEVICE = re.compile(r"(?:CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])(?:\..*)?",re.I)


class UpdateError(Exception):
    pass


def version_key(value: str):
    """Stable > RC > beta > alpha for the same numeric version."""
    m = _VERSION.fullmatch(str(value).strip())
    if not m:
        return None
    major, minor, patch, phase, seq = m.groups()
    return int(major), int(minor), int(patch or 0), {"alpha": 0, "beta": 1, "rc": 2, None: 3}[phase.lower() if phase else None], int(seq or 0)


def normalize_repo(value: str) -> str:
    value = value.strip()
    if value.startswith("https://"):
        u = urlparse(value)
        if u.netloc.lower() != "github.com" or u.query or u.fragment or u.params:
            raise UpdateError("Csak nyilvános github.com tulajdonos/repository cím használható.")
        value = u.path.strip("/")
    value = value.rstrip("/").removesuffix(".git")
    if not _REPO.fullmatch(value) or value.split("/")[1] in (".", ".."):
        raise UpdateError("Add meg a GitHub tárolót tulajdonos/repository formában.")
    return value


def validate_asset_url(url, repo, tag, name):
    """The asset must belong to the selected repository and release."""
    u = urlparse(str(url))
    expected = f"/{repo}/releases/download/{tag}/{name}"
    if u.scheme != "https" or u.netloc.lower() != "github.com" or u.query or u.fragment or u.params:
        raise UpdateError("Nem megfelelő GitHub letöltési cím.")
    if u.path.lower() != expected.lower():
        raise UpdateError("A letöltési fájl nem a kiválasztott GitHub-kiadáshoz tartozik.")
    return url


@dataclass(frozen=True)
class Release:
    repo: str
    tag: str
    title: str
    notes: str
    published: str
    url: str
    size: int
    digest: str
    web_url: str


def _release_from_json(repo, item):
    tag = item.get("tag_name", "")
    if not version_key(tag) or item.get("draft"):
        return None
    assets = item.get("assets", [])
    matches = [a for a in assets if isinstance(a, dict) and a.get("name") == ASSET_NAME and a.get("state") == "uploaded"]
    if len(matches) != 1:
        return None
    asset = matches[0]
    size = asset.get("size")
    digest = str(asset.get("digest") or "").lower()
    if not isinstance(size,int) or isinstance(size,bool) or not 0 < size <= MAX_ZIP:
        return None
    # GitHub's published release-asset digest is required; don't install unverifiable files.
    if not digest.startswith("sha256:") or not _SHA256.fullmatch(digest[7:]):
        return None
    url = validate_asset_url(asset.get("browser_download_url"), repo, tag, ASSET_NAME)
    return Release(repo,tag,str(item.get("name") or tag)[:200],str(item.get("body") or "")[:20000],
                   str(item.get("published_at") or "")[:30],url,size,digest[7:],
                   f"https://github.com/{repo}/releases/tag/{tag}")


def find_update(repo, include_prerelease, current=VERSION, session=None):
    if session is None:
        # Never inherit local .netrc credentials for the public release API.
        with requests.Session() as client:
            client.trust_env=False
            return find_update(repo,include_prerelease,current,client)
    repo = normalize_repo(repo)
    current_key = version_key(current)
    if current_key is None:
        raise UpdateError("A Studio jelenlegi verziója nem érvényes.")
    candidates = []
    # Public releases; the latest endpoint omits prereleases, so inspect the release list.
    for page in range(1,4):
        url = f"https://api.github.com/repos/{repo}/releases"
        with session.get(url, params={"per_page": 30, "page": page}, headers=HEADERS, timeout=(5,25),
                         allow_redirects=False) as response:
            if response.status_code == 404:
                raise UpdateError("A GitHub-tároló nem található vagy nem nyilvános. Ellenőrizd a címet.")
            if response.status_code == 403 or response.status_code == 429:
                raise UpdateError("A GitHub átmenetileg korlátozza az ellenőrzést. Próbáld később.")
            if response.status_code != 200:
                raise UpdateError(f"GitHub válasz: HTTP {response.status_code}.")
            records = response.json()
        if not isinstance(records,list):
            raise UpdateError("A GitHub válasza nem kiadási lista.")
        for item in records:
            if not isinstance(item,dict):
                continue
            key = version_key(item.get("tag_name",""))
            if key is None or key <= current_key:
                continue
            if not include_prerelease and (item.get("prerelease") or key[3]!=3):
                continue
            release = _release_from_json(repo,item)
            if release:
                candidates.append(release)
        if len(records)<30:
            break
    if candidates:
        return max(candidates,key=lambda x:version_key(x.tag))
    return None


def installed_root():
    """Only update a verified installed, frozen Windows application, never Python source."""
    if sys.platform != "win32" or not getattr(sys,"frozen",False):
        return None
    if platform.machine().lower() not in ("amd64","x86_64"):
        return None
    exe = Path(sys.executable).absolute()
    root = exe.parent
    if (exe.name.lower() != (APP_NAME+".exe").lower() or root.name.lower()!=APP_NAME.lower()
            or root.is_symlink() or root.resolve()!=root
            or not (root/READY_MARKER).is_file()
            or not (root/MANIFEST_NAME).is_file()):
        return None
    try:
        meta=json.loads((root/MANIFEST_NAME).read_text(encoding="utf-8-sig"))
        if meta!={"schema":1,"version":VERSION,"platform":"windows-x64","entry":APP_NAME+".exe"}:
            return None
    except (OSError,ValueError):
        return None
    return root


def _validate_zip(z, version):
    infos=z.infolist()
    if not infos or len(infos)>MAX_FILES:
        raise UpdateError("A frissítési csomag fájlszáma érvénytelen.")
    names=set()
    total=0
    files=set()
    dirs=set()
    for info in infos:
        raw=info.filename
        if not raw or "\\" in raw or raw.startswith("/") or "\x00" in info.orig_filename or info.flag_bits & 1:
            raise UpdateError("Nem biztonságos ZIP bejegyzés.")
        # Disallow traversal, NTFS streams, reserved Windows device names and ambiguous filenames.
        parts=raw.rstrip("/").split("/")
        if parts[0]!=APP_NAME or any(not p or p in (".","..") or p.endswith((" ","."))
          or any(ord(c)<32 or c in '<>:"|?*' for c in p) or _DEVICE.fullmatch(p) for p in parts):
            raise UpdateError("Nem biztonságos fájlútvonal a frissítési csomagban.")
        key="/".join(parts).casefold()
        if key in names:
            raise UpdateError("Duplikált fájlnév a csomagban.")
        names.add(key)
        mode=stat.S_IFMT(info.external_attr>>16)
        if mode not in (0,stat.S_IFREG,stat.S_IFDIR) or info.external_attr & 0x400:
            raise UpdateError("A csomag hivatkozást vagy különleges fájlt tartalmaz.")
        for i in range(1,len(parts)):
            dirs.add("/".join(parts[:i]).casefold())
        if info.is_dir():
            dirs.add(key)
        else:
            if len(parts)<2:
                raise UpdateError("Hibás alkalmazásmappa.")
            files.add(key)
            total+=info.file_size
            if total>MAX_UNPACKED:
                raise UpdateError("A kibontott frissítés túl nagy.")
    if dirs & files:
        raise UpdateError("Fájl- és mappanév ütközik.")
    required={f"{APP_NAME}/{p}".casefold() for p in
              (APP_NAME+".exe",READY_MARKER,MANIFEST_NAME)}
    if not required<=files or not any(p.startswith(f"{APP_NAME}/_internal/".casefold()) for p in files):
        raise UpdateError("A csomag nem teljes Windows alkalmazás (EXE, futtatókörnyezet vagy manifest hiányzik).")
    mf=z.getinfo(f"{APP_NAME}/{MANIFEST_NAME}")
    if mf.file_size>4096:
        raise UpdateError("A frissítési manifest túl nagy.")
    meta=json.loads(z.read(mf).decode("utf-8-sig"))
    expected={"schema":1,"version":version.removeprefix("v"),"platform":"windows-x64","entry":APP_NAME+".exe"}
    if meta!=expected:
        raise UpdateError("A csomag verziója vagy platformja nem egyezik a GitHub-kiadással.")
    return infos,total


def unpack_release(path: Path, stage: Path, release: Release, progress=lambda *_:None):
    with zipfile.ZipFile(path) as z:
        infos,total=_validate_zip(z,release.tag)
        if shutil.disk_usage(stage).free < total+50*1024**2:
            raise UpdateError("Nincs elegendő szabad hely a frissítés kibontásához.")
        done=0
        for info in infos:
            output=stage.joinpath(*info.filename.rstrip("/").split("/"))
            if info.is_dir():
                output.mkdir(parents=True,exist_ok=True)
            else:
                output.parent.mkdir(parents=True,exist_ok=True)
                with z.open(info) as inp, output.open("xb") as out:
                    shutil.copyfileobj(inp,out,1024*1024)
                done+=info.file_size
                progress("Kibontás és ellenőrzés",done,total)
        # Reject a non-PE payload before the Windows loader smoke-tests it.
        with (stage/APP_NAME/(APP_NAME+".exe")).open("rb") as f:
            if f.read(2)!=b"MZ":
                raise UpdateError("A letöltött főprogram nem Windows EXE.")
    return stage/APP_NAME


def download_release(release: Release, root: Path, progress=lambda *_:None, session=None):
    """Download, hash-check and extract beside the installation, never over live files."""
    if session is None:
        with requests.Session() as client:
            client.trust_env=False
            return download_release(release,root,progress,client)
    if version_key(release.tag) is None or version_key(release.tag)<=version_key(VERSION):
        raise UpdateError("A kiválasztott verzió nem újabb.")
    url=validate_asset_url(release.url,release.repo,release.tag,ASSET_NAME)
    if not _SHA256.fullmatch(release.digest) or not 0<release.size<=MAX_ZIP:
        raise UpdateError("Nem ellenőrizhető kiadás.")
    if shutil.disk_usage(root.parent).free < release.size+50*1024**2:
        raise UpdateError("Nincs elég szabad hely a letöltéshez.")
    stage=Path(tempfile.mkdtemp(prefix=".padlizsan-update-",dir=root.parent))
    archive=stage/"release.zip"
    try:
        digest=hashlib.sha256()
        received=0
        # Asset requests never include Torii/BYOK/GitHub credentials.
        with session.get(url, headers={"User-Agent":HEADERS["User-Agent"]},stream=True,timeout=(8,45)) as response:
            if response.status_code!=200:
                raise UpdateError(f"A letöltés nem sikerült (HTTP {response.status_code}).")
            final=urlparse(response.url)
            if final.scheme!="https" or final.hostname not in ("github.com","release-assets.githubusercontent.com","objects.githubusercontent.com","github-releases.githubusercontent.com"):
                raise UpdateError("Ismeretlen letöltési kiszolgáló.")
            with archive.open("xb") as out:
                for chunk in response.iter_content(chunk_size=256*1024):
                    if not chunk:
                        continue
                    received+=len(chunk)
                    if received>release.size or received>MAX_ZIP:
                        raise UpdateError("A letöltött fájl mérete nem egyezik a kiadással.")
                    out.write(chunk)
                    digest.update(chunk)
                    progress("Letöltés",received,release.size)
        if received!=release.size or digest.hexdigest()!=release.digest.lower():
            raise UpdateError("A letöltés SHA-256 ellenőrzése sikertelen.")
        unpack_release(archive,stage,release,progress)
        archive.unlink()
        shutil.copyfile(Path(__file__).with_name("studio_apply_update.ps1"),stage/"apply.ps1")
        return stage
    except BaseException:
        shutil.rmtree(stage,ignore_errors=True)
        raise


def begin_install(root: Path, stage: Path):
    """Start an external updater, which waits for this process to exit before swapping."""
    root=root.resolve()
    stage=stage.resolve()
    if installed_root()!=root or stage.parent!=root.parent or not stage.name.startswith(".padlizsan-update-") or not (stage/"apply.ps1").is_file():
        raise UpdateError("A telepítési mappa vagy a letöltött frissítés érvénytelen.")
    powershell=Path(os.environ.get("SystemRoot",r"C:\Windows"))/"System32"/"WindowsPowerShell"/"v1.0"/"powershell.exe"
    if not powershell.is_file():
        raise UpdateError("A Windows PowerShell nem található.")
    env=os.environ.copy()
    for key in list(env):
        if key.startswith("_PYI_"):
            env.pop(key,None)
    env["PYINSTALLER_RESET_ENVIRONMENT"]="1"
    import ctypes
    # The frozen app supplies its own DLL search path; external Windows programs need the normal one.
    dll=ctypes.windll.kernel32.SetDllDirectoryW
    dll.argtypes=[ctypes.c_wchar_p]
    dll.restype=ctypes.c_int
    dll(None)
    try:
        subprocess.Popen([str(powershell),"-NoProfile","-NonInteractive","-ExecutionPolicy","Bypass",
                          "-WindowStyle","Hidden","-File",str(stage/"apply.ps1"),
                          "-AppRoot",str(root),"-Stage",str(stage),"-StudioPid",str(os.getpid())],
                         cwd=str(root.parent),env=env,creationflags=subprocess.CREATE_NO_WINDOW)
    finally:
        dll(str(getattr(sys,"_MEIPASS","")) or None)


def update_result():
    root=installed_root()
    if root is None:
        return None
    path=root.parent/RESULT_NAME
    try:
        result=json.loads(path.read_text(encoding="utf-8-sig"))
        if isinstance(result,dict):
            return result
    except (OSError,ValueError):
        pass
    return None
