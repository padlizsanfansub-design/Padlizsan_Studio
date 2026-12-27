"""A Padli Képösszefűző v2.3.2 BETA helyi motorja, Tk és hálózat nélkül.

A korábbi állapotadatbázis és az aláírás formátuma kompatibilis. A forrásfájlok
csak olvashatók; a fejezet kimenete előbb ideiglenes mappában készül el.
"""
import hashlib
import json
import os
import re
import shutil
import sqlite3
import stat
import tempfile
import time
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageOps

SUPPORTED = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}
OUTPUT_FOLDER = "Padli_osszefuzott"
MODES = ("max", "fixed", "ashura", "four")
DEFAULT_MAX_HEIGHT = 40000
MAX_HEIGHT_LIMIT = 1000000
DEFAULT_SETTINGS = {
    "folder": "", "destination": "", "mode": "fixed", "max_outputs": 11,
    "per_group": 9, "max_height": DEFAULT_MAX_HEIGHT,
    "process_subfolders": True, "skip_existing": True,
}


def data_dir():
    return Path(os.environ.get("LOCALAPPDATA") or Path.home() / ".local/share") / "PadliKeposszefu"


def normalize_settings(data):
    result = DEFAULT_SETTINGS.copy()
    if not isinstance(data, dict):
        return result
    for name in ("folder", "destination"):
        if isinstance(data.get(name), str):
            result[name] = data[name]
    if data.get("mode") in MODES:
        result["mode"] = data["mode"]
    for name, limit in (("max_outputs", 50), ("per_group", 20), ("max_height", MAX_HEIGHT_LIMIT)):
        if type(data.get(name)) is int:
            result[name] = max(1, min(limit, data[name]))
    for name in ("process_subfolders", "skip_existing"):
        if type(data.get(name)) is bool:
            result[name] = data[name]
    return result


def legacy_settings():
    """Az önálló alkalmazás beállításait csak olvassuk, nem módosítjuk."""
    try:
        return normalize_settings(json.loads((data_dir() / "settings.json").read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return DEFAULT_SETTINGS.copy()


class ProcessingStopped(Exception):
    pass


def check_stop(stop):
    if stop is not None and stop.is_set():
        raise ProcessingStopped()


def is_link(path):
    info = path.lstat()
    return path.is_symlink() or bool(getattr(info, "st_file_attributes", 0) &
                                    getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))


def natural_key(path):
    # A név számai valódi számként rendeződnek; azonos kulcsnál determinisztikus.
    parts = tuple((1, int(x)) if x.isdigit() else (0, x.casefold())
                  for x in re.split(r"(\d+)", path.name))
    return parts, path.name.casefold(), path.name


def image_dimensions(path, stop=None):
    """A ténylegesen beillesztett, EXIF szerint tájolt kép mérete."""
    check_stop(stop)
    with Image.open(path) as src:
        w, h = src.size
        if src.getexif().get(274) in (5, 6, 7, 8):
            w, h = h, w
        return w, h


def scaled_height(dimension, width):
    w, h = dimension
    return max(1, round(h * width / w))


def canvas_geometry(dimensions):
    width = max(w for w, _ in dimensions)
    return width, [scaled_height(dim, width) for dim in dimensions]


def group_height(dimensions):
    return sum(canvas_geometry(dimensions)[1]) if dimensions else 0


def partition_max_outputs(items, dimensions, max_outputs, max_height, stop=None):
    """Sorrendtartó csoportosítás a kész kép valódi pixelmagassága szerint.

    A magasságkorlát elsőbbséget élvez a kért darabszámmal szemben. Egy
    önmagában túl magas eredeti kép csak önálló kimenetként szerepelhet.
    A többi kimenet lehető legkisebb maximális magasságát keressük, majd
    szükség esetén a megfelelő darabszámig osztjuk tovább a csoportokat.
    """
    if not items:
        return []
    count = len(items)
    wanted = max(1, min(int(max_outputs), count))

    def greedy(limit):
        result = []
        start, width, height = 0, 0, 0
        for i, dim in enumerate(dimensions):
            check_stop(stop)
            w, h = dim
            if h > max_height:
                if i > start:
                    result.append((start, i))
                result.append((i, i+1))
                start, width, height = i+1, 0, 0
                continue
            new_width = max(width, w)
            # Szélesebb következő képnél az előző képek is magasabbak lesznek.
            new_height = (height if new_width == width else
                          sum(scaled_height(d, new_width) for d in dimensions[start:i]))
            new_height += scaled_height(dim, new_width)
            if i > start and new_height > limit:
                result.append((start, i))
                start, width, height = i, w, h
            else:
                width, height = new_width, new_height
        if start < count:
            result.append((start, count))
        return result

    # A legnagyobb megengedett határ adja a minimálisan szükséges darabszámot.
    capped = greedy(max_height)
    target = max(wanted, len(capped))
    if target == count:
        return [[item] for item in items]

    # A magasságok nem csökkennek, ha új képet teszünk egy csoportba;
    # ezért bináris kereséssel megkereshető a legjobb megengedett felső határ.
    lo = max((h for _, h in dimensions if h <= max_height), default=1)
    hi = max_height
    while lo < hi:
        check_stop(stop)
        mid = (lo + hi) // 2
        if len(greedy(mid)) <= target:
            hi = mid
        else:
            lo = mid + 1
    groups = greedy(lo)

    # Amennyiben a fenti optimális magasságnál még kevés a csoport,
    # a leghosszabb többképes csoportot két lehetőleg hasonló részre osztjuk.
    while len(groups) < target:
        check_stop(stop)
        index = max((i for i, (a, b) in enumerate(groups) if b-a > 1),
                    key=lambda i: group_height(dimensions[groups[i][0]:groups[i][1]]))
        a, b = groups[index]
        left, right = a+1, b-1
        while left < right:
            check_stop(stop)
            middle = (left + right) // 2
            if group_height(dimensions[a:middle]) < group_height(dimensions[middle:b]):
                left = middle + 1
            else:
                right = middle
        candidates = [left] + ([left-1] if left > a+1 else [])
        cut = min(candidates, key=lambda i: max(group_height(dimensions[a:i]),
                                                group_height(dimensions[i:b])))
        groups[index:index+1] = [(a, cut), (cut, b)]
    return [items[a:b] for a, b in groups]


def partition_fixed(items, size):
    size = max(1, int(size))
    return [items[i:i+size] for i in range(0, len(items), size)]


def groups_for(files, settings, stop=None):
    mode = settings["mode"]
    if mode == "max":
        limit = settings["max_outputs"]
        height = settings["max_height"]
        dimensions = [image_dimensions(path, stop) for path in files]
        groups = partition_max_outputs(files, dimensions, limit, height, stop)
        warnings = []
        if len(groups) > limit:
            warnings.append(f"A {height:,} px magassághatár miatt {limit} helyett {len(groups)} kép készül.".replace(",", " "))
        for path, (_, h) in zip(files, dimensions):
            if h > height:
                warnings.append(f"{path.name}: " + f"önmagában {h:,} px magas, meghaladja a {height:,} px határt; külön, teljes méretben marad.".replace(",", " "))
        return groups, f"Max. kimeneti fájlok ({limit}; max. {height} px)", warnings
    if mode == "fixed":
        n = settings["per_group"]
        return partition_fixed(files, n), f"Képenkénti összeillesztés ({n} kép/csoport)", []
    if mode == "ashura":
        return partition_fixed(files, 2), "Ashura (2 kép/csoport)", []
    return partition_fixed(files, 4), "4-es (Vortex / Elftoon / Thunderscan)", []


def image_files(folder):
    return sorted((p for p in folder.iterdir()
                   if p.suffix.lower() in SUPPORTED and p.is_file() and not is_link(p)),
                  key=natural_key)


@dataclass(frozen=True)
class Job:
    source: Path
    relative: Path
    output: Path
    groups: tuple
    mode: str
    max_height: int | None = None
    warnings: tuple = ()
    planning_error: str | None = None


@dataclass(frozen=True)
class Plan:
    source: Path
    output: Path
    jobs: tuple

    @property
    def input_count(self):
        return sum(len(group) for job in self.jobs for group in job.groups)

    @property
    def output_count(self):
        return sum(len(job.groups) for job in self.jobs)


def selected_paths(settings):
    value = settings["folder"].strip()
    if not value:
        raise ValueError("Válassz ki egy forrásmappát.")
    source = Path(value).expanduser().resolve(strict=True)
    if not source.is_dir():
        raise ValueError("A forrás nem mappa.")
    if any(p.casefold() == OUTPUT_FOLDER.casefold() or p.startswith(".padli-") for p in source.parts):
        raise ValueError("Az összefűzött kimenet helyett válaszd az eredeti képek mappáját.")
    dest = settings["destination"].strip()
    output = Path(dest).expanduser().resolve() if dest else source / OUTPUT_FOLDER
    if output == source or output in source.parents:
        raise ValueError("A kimenet nem lehet a forrás vagy annak szülőmappája.")
    if output.exists():
        if not output.is_dir():
            raise ValueError("A kimeneti útvonal nem mappa.")
        if image_files(output):
            raise ValueError("A kimeneti gyökér már közvetlen képfájlokat tartalmaz. Válassz külön kimeneti mappát.")
    return source, output


def safe_output(root, target):
    """Ne járjunk át a célfa szimbolikus linkjein/junctionjein."""
    relative = target.relative_to(root)
    if target.resolve() == root or not target.resolve().is_relative_to(root):
        raise ValueError("A kimenet a kijelölt célmappán kívülre mutat.")
    current = root
    for part in relative.parts:
        current /= part
        if current.exists() or current.is_symlink():
            if is_link(current) or not current.is_dir():
                raise ValueError(f"Nem biztonságos célmappa: {current}")
    return target


def plan_jobs(settings, stop=None):
    settings = normalize_settings(settings)
    source, output = selected_paths(settings)
    jobs = []

    def add(folder):
        check_stop(stop)
        files = image_files(folder)
        if not files:
            return
        relative = folder.relative_to(source)
        if relative == Path("."):
            relative = Path(source.name)
        target = safe_output(output, output / relative)
        height = settings["max_height"] if settings["mode"] == "max" else None
        try:
            groups, mode, warnings = groups_for(files, settings, stop)
        except ProcessingStopped:
            raise
        except Exception as error:
            # Egy sérült kép ne állítsa le a többi fejezet felmérését.
            jobs.append(Job(folder, relative, target, (tuple(files),), "Magasság felmérése",
                            height, (), f"Nem olvasható a képméret: {error}"))
            return
        jobs.append(Job(folder, relative, target, tuple(tuple(g) for g in groups), mode,
                        height, tuple(warnings)))

    if settings["process_subfolders"]:
        def raise_walk(error):
            raise error
        for current, dirs, _ in os.walk(source, followlinks=False, onerror=raise_walk):
            check_stop(stop)
            folder = Path(current)
            dirs[:] = sorted((name for name in dirs
                              if name.casefold() != OUTPUT_FOLDER.casefold()
                              and not name.startswith(".padli-")
                              and not is_link(folder / name)
                              and (folder / name).resolve() != output),
                             key=lambda name: natural_key(Path(name)))
            add(folder)
    else:
        add(source)
    if not jobs:
        raise ValueError("A kiválasztott mappában nem található támogatott kép.")

    # Az egyes fejezetek kimenete külön, nem egymásba ágyazott mappa.
    destinations = {os.path.normcase(str(j.output)): j for j in jobs}
    if len(destinations) != len(jobs):
        raise ValueError("Két fejezet ugyanabba a célmappába kerülne. Válassz külön forrást.")
    sources = {os.path.normcase(str(j.source)) for j in jobs}
    source_ancestors = {os.path.normcase(str(p)) for j in jobs for p in j.source.parents}
    for job in jobs:
        check_stop(stop)
        key = os.path.normcase(str(job.output))
        if key in sources or key in source_ancestors:
            raise ValueError(f"A kimenet forrásmappát fedne le: {job.output}")
        if any(os.path.normcase(str(p)) in destinations for p in job.output.parents):
            raise ValueError("Egymásba ágyazott képmappák kimenete ütközik. Dolgozd fel őket külön.")
    return Plan(source, output, tuple(jobs))


def merge_vertical(paths, out_path, stop=None, max_height=None):
    """A legszélesebb képhez igazítás, eredeti oldalarány, fehér háttér, PNG."""
    dimensions = [image_dimensions(path, stop) for path in paths]
    width, heights = canvas_geometry(dimensions)
    if max_height is not None and len(paths) > 1 and sum(heights) > max_height:
        raise ValueError(f"A képek időközben változtak: a {sum(heights)} px magasság túllépi a {max_height} px határt. Indítsd újra az összefűzést.")
    check_stop(stop)
    # Nem tartunk minden forrásképet és a vásznat egyszerre a memóriában.
    with Image.new("RGB", (width, sum(heights)), "white") as canvas:
        y = 0
        for path, height in zip(paths, heights):
            check_stop(stop)
            with Image.open(path) as src:
                with ImageOps.exif_transpose(src) as oriented:
                    with oriented.convert("RGBA") as rgba:
                        if rgba.size != (width, height):
                            with rgba.resize((width, height), Image.Resampling.LANCZOS) as scaled:
                                canvas.paste(scaled, (0, y), scaled.getchannel("A"))
                        else:
                            canvas.paste(rgba, (0, y), rgba.getchannel("A"))
            y += height
        check_stop(stop)
        canvas.save(out_path, format="PNG", optimize=False)


def state_db():
    root = data_dir()
    root.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(root / "state.sqlite3", timeout=15)
    try:
        db.execute("CREATE TABLE IF NOT EXISTS chapters (path TEXT PRIMARY KEY, data TEXT NOT NULL)")
        return db
    except Exception:
        db.close()
        raise


def load_state(out):
    with closing(state_db()) as db:
        row = db.execute("SELECT data FROM chapters WHERE path=?",
                         (os.path.normcase(str(out.resolve())),)).fetchone()
    return json.loads(row[0]) if row else None


def save_state(out, data):
    with closing(state_db()) as db, db:
        db.execute("INSERT OR REPLACE INTO chapters VALUES (?,?)",
                   (os.path.normcase(str(out.resolve())), json.dumps(data, ensure_ascii=False)))


def digest(path, stop=None):
    check_stop(stop)
    value = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024*1024), b""):
            check_stop(stop)
            value.update(block)
    return value.hexdigest()


def read_previous(out, marker):
    previous = load_state(out)
    if previous is None and marker.is_file() and not is_link(marker):
        try:
            previous = json.loads(marker.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
    outputs = previous.get("outputs") if isinstance(previous, dict) else None
    if not isinstance(outputs, dict) or not all(
        isinstance(name, str) and re.fullmatch(r"\d{3,}\.png", name)
        and isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value)
        for name, value in outputs.items()
    ):
        return None
    return previous


def protect_existing(out, marker, previous):
    if not out.exists():
        return
    if is_link(out) or not out.is_dir():
        raise RuntimeError("A cél nem biztonságos mappa.")
    known = set(previous["outputs"]) if previous else set()
    for path in out.iterdir():
        if is_link(path) or not path.is_file():
            raise RuntimeError("A célmappa almappát vagy hivatkozást tartalmaz; érintetlen marad.")
        if path.name == marker.name and previous:
            continue
        if path.name not in known:
            raise RuntimeError("A célmappa nem azonosított fájlokat tartalmaz; érintetlen marad. Válassz másik kimenetet.")


def process_chapter(job, root, skip, progress=lambda n: None, stop=None):
    check_stop(stop)
    if job.planning_error:
        raise ValueError(job.planning_error)
    out = safe_output(root, job.output)
    marker = out / ".padli_complete.json"
    previous = read_previous(out, marker)
    protect_existing(out, marker, previous)
    signature = {"mode": job.mode,
                 "groups": [[[p.name, digest(p, stop)] for p in group] for group in job.groups]}
    width = max(3, len(str(len(job.groups))))
    names = [f"{i:0{width}d}.png" for i in range(1, len(job.groups)+1)]
    if skip and previous and previous.get("source") == signature and set(previous["outputs"]) == set(names):
        try:
            verified = all(digest(out / name, stop) == previous["outputs"][name] for name in names)
        except OSError:
            verified = False
        if verified:
            check_stop(stop)
            save_state(out, previous)
            marker.unlink(missing_ok=True)
            return "skip", 0

    out.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".padli-stage-", dir=out.parent))
    backup = None
    try:
        for idx, (group, name) in enumerate(zip(job.groups, names), 1):
            check_stop(stop)
            try:
                merge_vertical(group, stage / name, stop, job.max_height)
            except ProcessingStopped:
                raise
            except Exception as error:
                raise RuntimeError(f"{name} (forrás: {', '.join(p.name for p in group)}): {error}") from error
            progress(idx)
        state = {"source": signature, "outputs": {name: digest(stage / name, stop) for name in names}}
        check_stop(stop)
        safe_output(root, out)
        protect_existing(out, marker, previous)
        # A csere és az állapot mentése csak a teljes fejezet elkészülte után történik.
        if out.exists():
            backup = Path(tempfile.mkdtemp(prefix=".padli-backup-", dir=out.parent))
            backup.rmdir()
            out.rename(backup)
        try:
            stage.rename(out)
            try:
                save_state(out, state)
            except Exception:
                out.rename(stage)
                raise
        except Exception:
            if backup is not None and backup.exists() and not out.exists():
                backup.rename(out)
            raise
        if backup is not None:
            shutil.rmtree(backup, ignore_errors=True)
        return "ok", len(names)
    finally:
        if stage.exists():
            shutil.rmtree(stage, ignore_errors=True)


@dataclass
class Summary:
    plan: Plan
    good: list
    skipped: list
    errors: list
    pending: list
    inputs: int
    outputs: int
    elapsed: int

    @property
    def stopped(self):
        return bool(self.pending)

    def lines(self):
        title = "Feldolgozás megszakítva" if self.stopped else "Feldolgozás befejeződött"
        if self.errors:
            title += " – hibákkal"
        result = [title,
                  f"Összes mappa: {len(self.plan.jobs)} | Sikeres: {len(self.good)} | Kihagyott: {len(self.skipped)} | Hibás: {len(self.errors)} | Hátralévő: {len(self.pending)}",
                  f"Forrásképek: {self.inputs} | Elkészült képek: {self.outputs} | Idő: {self.elapsed//60:02d}:{self.elapsed%60:02d}",
                  f"Kimenet: {self.plan.output}"]
        for title, items in (("Sikeres fejezetek", self.good), ("Kihagyott fejezetek", self.skipped),
                             ("Hibás fejezetek", self.errors), ("Megszakított vagy el nem indított fejezetek", self.pending)):
            result.extend(["", title + ":", *(items or ["Nincs"])])
        return "\n".join(result)


def run_plan(plan, skip, stop, emit):
    start = time.monotonic()
    good, skipped, errors, pending = [], [], [], []
    inputs = outputs = completed = 0
    total = plan.output_count
    for index, job in enumerate(plan.jobs, 1):
        if stop.is_set():
            pending = [str(j.relative) for j in plan.jobs[index-1:]]
            break
        label = f"{index}/{len(plan.jobs)} | {job.relative}"
        emit("log", (f"[{label}] {job.mode}", "info"))
        for warning in job.warnings:
            emit("log", ("Figyelem: " + warning, "skip"))
        def progress(n):
            emit("progress", (completed+n, total, f"{label} | {n}/{len(job.groups)} kép"))
        try:
            status, n = process_chapter(job, plan.output, skip, progress, stop)
            if status == "skip":
                skipped.append(str(job.relative))
                emit("log", ("Kihagyva: már elkészült.", "skip"))
            else:
                good.append(str(job.relative))
                inputs += sum(map(len, job.groups))
                outputs += n
                emit("log", (f"Kész: {n} kép", "ok"))
        except ProcessingStopped:
            pending = [str(j.relative) for j in plan.jobs[index-1:]]
            emit("log", (f"Megszakítva: {job.relative}", "skip"))
            break
        except Exception as error:
            errors.append(f"{job.relative}: {error}")
            emit("log", (f"HIBA: {error}", "error"))
        completed += len(job.groups)
        emit("progress", (completed, total, f"{label} | Sikeres: {len(good)} | Kihagyott: {len(skipped)} | Hibás: {len(errors)}"))
        emit("counts", (len(good), len(skipped), len(errors), outputs))
    return Summary(plan, good, skipped, errors, pending, inputs, outputs, int(time.monotonic()-start))
