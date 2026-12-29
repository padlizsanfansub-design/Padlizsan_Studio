"""Write build metadata and create the exact update ZIP used by GitHub Releases."""
import argparse
import json
import platform
import subprocess
import sys
import zipfile
from pathlib import Path
from studio_version import VERSION, DISPLAY_VERSION, RELEASE_NOTE
from studio_update import version_key, APP_NAME, ASSET_NAME, READY_MARKER, MANIFEST_NAME, _validate_zip


def write_release_notes(path):
    """Preserve the tagged commit's GitHub Desktop Description in the release body.

    Actions checks out the tag's commit as HEAD. Git's %b is the commit
    message body, not the subject (Summary) or an annotated tag message.
    """
    raw = subprocess.run(
        ["git", "show", "-s", "--format=%b", "--encoding=UTF-8", "HEAD"],
        check=True, stdout=subprocess.PIPE,
    ).stdout
    description = raw.decode("utf-8").strip()
    summary = RELEASE_NOTE.strip()
    notes = summary
    if description and description != summary:
        notes = "\n\n".join(part for part in (summary, description) if part)
    path.write_text(notes + "\n", encoding="utf-8")


def write_version_file(path):
    key=version_key(VERSION)
    if not key or any(i>65535 for i in (key[0],key[1],key[2],key[4])):
        raise ValueError("Invalid Windows resource version")
    v=(key[0],key[1],key[2],key[4])
    content=f"""VSVersionInfo(
    ffi=FixedFileInfo(filevers={v!r}, prodvers={v!r}, mask=0x3f,
        flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)),
    kids=[StringFileInfo([StringTable("040904B0", [
        StringStruct("CompanyName", "Padlizsanfansub"),
        StringStruct("FileDescription", "Padlizsan Studio"),
        StringStruct("FileVersion", {VERSION!r}),
        StringStruct("InternalName", "PadlizsanStudio"),
        StringStruct("OriginalFilename", "PadlizsanStudio.exe"),
        StringStruct("ProductName", "Padlizsan Studio"),
        StringStruct("ProductVersion", {DISPLAY_VERSION!r})
    ])]), VarFileInfo([VarStruct("Translation", [1033, 1200])])]
)
"""
    path.write_text(content,encoding="utf-8")


def prepare(root):
    root=root.resolve()
    exe=root/(APP_NAME+".exe")
    if root.name!=APP_NAME or not exe.is_file() or not (root/"_internal").is_dir():
        raise ValueError("Incomplete PyInstaller application")
    arch=platform.machine().lower()
    target="windows-x64" if arch in ("amd64","x86_64") and sys.maxsize>2**32 else "windows-other"
    data={"schema":1,"version":VERSION,"platform":target,"entry":exe.name}
    (root/MANIFEST_NAME).write_text(json.dumps(data,ensure_ascii=True,indent=2),encoding="utf-8")
    (root/READY_MARKER).write_text(VERSION+"\n",encoding="ascii")


def package(root,output,tag):
    if tag!="v"+VERSION:
        raise ValueError(f"Git tag {tag!r} does not match studio_version.VERSION {VERSION!r}")
    root=root.resolve()
    meta=json.loads((root/MANIFEST_NAME).read_text(encoding="utf-8"))
    if meta!={"schema":1,"version":VERSION,"platform":"windows-x64","entry":APP_NAME+".exe"}:
        raise ValueError("The release asset must be the Windows x64 build")
    output=output.resolve()
    if output.name!=ASSET_NAME or root in output.parents:
        raise ValueError("Unexpected release ZIP filename")
    with zipfile.ZipFile(output,"w",zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for path in sorted(root.rglob("*")):
            if path.is_symlink():raise ValueError("Bundle contains a symlink")
            if path.is_file():
                z.write(path,Path(APP_NAME)/path.relative_to(root))
    with zipfile.ZipFile(output) as z:
        _validate_zip(z,VERSION)
        if z.testzip() is not None:raise ValueError("ZIP integrity failure")
    print(output,output.stat().st_size,"bytes")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    sub=parser.add_subparsers(dest="command",required=True)
    p=sub.add_parser("version-file");p.add_argument("path",type=Path)
    p=sub.add_parser("notes-file");p.add_argument("path",type=Path)
    p=sub.add_parser("prepare");p.add_argument("root",type=Path)
    p=sub.add_parser("package");p.add_argument("root",type=Path);p.add_argument("output",type=Path);p.add_argument("tag")
    args=parser.parse_args()
    if args.command=="version-file":write_version_file(args.path)
    elif args.command=="notes-file":write_release_notes(args.path)
    elif args.command=="prepare":prepare(args.root)
    else:package(args.root,args.output,args.tag)
