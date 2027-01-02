#!/usr/bin/env python3
"""OpenLauncher skin tool: pack a skin folder into a .zskin, check it, send it to the bike.

  zskin.py pack  <folder> [-o out.zskin]     build <id>.zskin (a plain ustar tar)
  zskin.py check <folder|file.zskin>         package rules (the launcher's --check does the full job)
  zskin.py push  <file.zskin|folder> --host 192.168.x.x [--port 8088] [--activate]
  zskin.py list  --host 192.168.x.x [--port 8088]

Only the Python standard library. Full reference: docs/SKINS.md.
"""
import argparse
import io
import json
import os
import re
import struct
import sys
import tarfile
import tempfile
import urllib.error
import urllib.request

# Same limits as skin_store.h / skin_engine.h on the bike.
MAX_PACKAGE = 16 << 20
MAX_ENTRIES = 256
MAX_JSON = 1 << 20
MAX_IMAGE_FILE = 8 << 20
MAX_IMAGE_SIDE = 4096
EXTENSIONS = {"json", "png", "jpg", "jpeg", "ttf", "otf", "txt", "md"}
JUNK = {".DS_Store", "Thumbs.db", "desktop.ini"}
ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,39}$")


def is_junk(rel):
    parts = rel.split("/")
    return parts[0] == "__MACOSX" or parts[-1] in JUNK or parts[-1].startswith("._")


def image_size(data):
    """(w, h) of a PNG or JPEG, None if unknown."""
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        return struct.unpack(">II", data[16:24])
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return w, h
            i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    return None


def read_folder(folder):
    files = {}
    for root, dirs, names in os.walk(folder):
        dirs.sort()
        for n in sorted(names):
            path = os.path.join(root, n)
            rel = os.path.relpath(path, folder).replace(os.sep, "/")
            if is_junk(rel) or rel.startswith("screens/"):  # catalog screenshots, not part of the skin
                continue
            if os.path.islink(path) or not os.path.isfile(path):
                raise SystemExit(f"error: {rel}: only regular files (no links)")
            with open(path, "rb") as f:
                files[rel] = f.read()
    return files


def read_package(path):
    files = {}
    with tarfile.open(path, "r:") as t:
        members = t.getmembers()
        if len(members) > MAX_ENTRIES:
            raise SystemExit(f"error: more than {MAX_ENTRIES} entries")
        for m in members:
            name = m.name
            while name.startswith("./"):
                name = name[2:]
            if m.isdir():
                continue
            if not m.isfile():
                raise SystemExit(f"error: {name}: only regular files and folders (no links or devices)")
            if not is_junk(name):
                files[name] = t.extractfile(m).read()
    # one wrapping folder is allowed: myskin/skin.json
    if "skin.json" not in files:
        tops = {n.split("/")[0] for n in files}
        if len(tops) == 1:
            prefix = tops.pop() + "/"
            files = {n[len(prefix):]: d for n, d in files.items() if n.startswith(prefix)}
    return files


def check(files):
    """Returns (skin json or None, errors, warnings)."""
    errors, warnings = [], []
    if "skin.json" not in files:
        return None, ["no skin.json at the top of the package"], warnings
    total = 0
    for rel, data in files.items():
        total += len(data)
        if rel.startswith("/") or ".." in rel.split("/") or "\\" in rel:
            errors.append(f"{rel}: paths must be relative, without '..'")
        ext = rel.rsplit(".", 1)[-1].lower() if "." in rel else ""
        if ext not in EXTENSIONS:
            errors.append(f"{rel}: only .json .png .jpg .ttf .otf .txt .md files")
        if ext in ("png", "jpg", "jpeg"):
            if len(data) > MAX_IMAGE_FILE:
                errors.append(f"{rel}: images up to 8 MB")
            size = image_size(data)
            if size is None:
                errors.append(f"{rel}: not a PNG/JPEG Qt can read")
            elif max(size) > MAX_IMAGE_SIDE:
                errors.append(f"{rel}: {size[0]}x{size[1]} px, the limit is {MAX_IMAGE_SIDE} px per side")
    if total > MAX_PACKAGE:
        errors.append("more than 16 MB once unpacked")
    if len(files["skin.json"]) > MAX_JSON:
        errors.append("skin.json larger than 1 MB")
    try:
        skin = json.loads(files["skin.json"].decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        return None, errors + [f"skin.json: {e}"], warnings
    if not isinstance(skin, dict):
        return None, errors + ["skin.json must be an object"], warnings
    if skin.get("format") != 1:
        errors.append('"format" must be 1')
    sid = skin.get("id", "")
    if not isinstance(sid, str) or not ID_RE.match(sid):
        errors.append('"id" must be 1-40 chars of a-z, 0-9, \'-\' or \'_\', starting with a letter or digit')
    elif sid == "default":
        errors.append('the id "default" is reserved for the built-in skin')
    if not str(skin.get("name", "")).strip():
        errors.append('"name" is required')
    if not isinstance(skin.get("elements"), list):
        errors.append('"elements" must be an array')
    langs = {"zh", "en", "fr", "es", "pt", "it", "de", "tr", "th"}
    for rel, data in files.items():
        if not rel.startswith("i18n/"):
            continue
        code = rel[5:-5] if rel.endswith(".json") else ""
        if code not in langs:
            warnings.append(f"{rel}: not a language file (i18n/<{'|'.join(sorted(langs))}>.json): ignored")
            continue
        try:
            texts = json.loads(data.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as e:
            warnings.append(f"{rel}: {e}: ignored")
            continue
        if not isinstance(texts, dict) or not all(isinstance(v, str) for v in texts.values()):
            warnings.append(f"{rel}: must be an object of texts (\"English text\": \"translation\"): ignored")
    if "preview.png" not in files:
        warnings.append("no preview.png: the web manager will draw one with demo values")
    return skin, errors, warnings


def pack(folder, out=None):
    files = read_folder(folder)
    skin, errors, warnings = check(files)
    for w in warnings:
        print(f"warning: {w}", file=sys.stderr)
    if errors:
        for e in errors:
            print(f"error: {e}", file=sys.stderr)
        raise SystemExit(1)
    sid = skin["id"]
    out = out or f"{sid}.zskin"
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as t:
        dirs = sorted({"/".join(rel.split("/")[:i]) for rel in files for i in range(1, rel.count("/") + 1)})
        for d in [""] + dirs:
            info = tarfile.TarInfo(f"{sid}/{d}".rstrip("/"))
            info.type, info.mode, info.mtime = tarfile.DIRTYPE, 0o755, 0
            t.addfile(info)
        for rel in sorted(files):
            info = tarfile.TarInfo(f"{sid}/{rel}")
            info.size, info.mode, info.mtime = len(files[rel]), 0o644, 0  # reproducible
            t.addfile(info, io.BytesIO(files[rel]))
    data = buf.getvalue()
    if len(data) > MAX_PACKAGE:
        raise SystemExit("error: package larger than 16 MB")
    with open(out, "wb") as f:
        f.write(data)
    print(f"{out}: \"{skin['name']}\" ({sid}), {len(files)} files, {len(data) / 1024:.1f} KB")
    return out


def http(method, url, body=None):
    req = urllib.request.Request(url, data=body, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read())
        except ValueError:
            return {"ok": False, "errors": [f"HTTP {e.code}"]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pack"); p.add_argument("folder"); p.add_argument("-o", "--output")
    p = sub.add_parser("check"); p.add_argument("path")
    for name in ("push", "list"):
        p = sub.add_parser(name)
        if name == "push":
            p.add_argument("path")
            p.add_argument("--activate", action="store_true", help="use it right away")
        p.add_argument("--host", required=True, help="the dashboard's IP on its Wi-Fi")
        p.add_argument("--port", type=int, default=8088)
    a = ap.parse_args()

    if a.cmd == "pack":
        pack(a.folder, a.output)
    elif a.cmd == "check":
        files = read_folder(a.path) if os.path.isdir(a.path) else read_package(a.path)
        skin, errors, warnings = check(files)
        for w in warnings:
            print(f"warning: {w}")
        for e in errors:
            print(f"error: {e}")
        if errors:
            raise SystemExit(1)
        print(f"ok: \"{skin['name']}\" ({skin['id']}). For expressions and elements run: Launcher_dash --check {a.path}")
    elif a.cmd == "push":
        if os.path.isdir(a.path):
            fd, path = tempfile.mkstemp(suffix=".zskin")
            os.close(fd)
            try:
                pack(a.path, path)
                with open(path, "rb") as f:
                    data = f.read()
            finally:
                os.remove(path)
        else:
            with open(a.path, "rb") as f:
                data = f.read()
        r = http("PUT", f"http://{a.host}:{a.port}/api/skins" + ("?activate=1" if a.activate else ""), data)
        for w in r.get("warnings", []):
            print(f"warning: {w}")
        if not r.get("ok"):
            for e in r.get("errors", []):
                print(f"error: {e}")
            raise SystemExit(1)
        print(f"installed {r['id']}" + (" and active" if r.get("active") else ""))
    elif a.cmd == "list":
        r = http("GET", f"http://{a.host}:{a.port}/api/skins")
        for s in r.get("skins", []):
            print(f"{'*' if s['active'] else ' '} {s['id']:<24} {s['name']}  {s.get('version', '')}")


if __name__ == "__main__":
    main()
