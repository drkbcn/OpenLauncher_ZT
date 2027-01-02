#!/usr/bin/env python3
"""Check every skin in the repository and build the catalog the website and the apps read.

  build_catalog.py --check            validate only (used on pull requests)
  build_catalog.py [--out dist]       validate, then write dist/index.json, dist/skins/*.zskin,
                                      dist/previews/*.png and copy site/ into dist/

Skins live in skins/<id>/ (community) and free-skins/<id>/ (official, signed: they work without PRO).
examples/skins/ come built into the dashboard, so they are not published. Each published folder needs a
skin.json (see docs) and a meta.json next to it:
  {"license": "CC-BY-4.0", "tags": ["dark", "sport"]}      # license is required for community skins
Standard library only; reuses zskin.py for the package rules.
"""
import argparse, hashlib, json, os, shutil, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zskin  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCES = [("official", "free-skins"), ("community", "skins")]
RESERVED = {"default"} | set(os.listdir(os.path.join(ROOT, "examples", "skins")))  # built into the binary
MAX_PREVIEW = 1_500_000
SCHEMA = 1


def load_json(path, errors, what):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return None
    except (ValueError, UnicodeDecodeError) as e:
        errors.append(f"{what}: invalid JSON ({e})")


def collect():
    entries, errors, seen = [], [], set(RESERVED)
    for origin, rel in SOURCES:
        base = os.path.join(ROOT, rel)
        if not os.path.isdir(base):
            continue
        for name in sorted(os.listdir(base)):
            folder = os.path.join(base, name)
            if not os.path.isdir(folder) or name.startswith((".", "_")):
                continue
            tag, errs = f"{rel}/{name}", []
            files = zskin.read_folder(folder)
            skin, e, warnings = zskin.check(files)
            errs += [f"{tag}: {m}" for m in e]
            if skin is None:
                errors += errs
                continue
            if skin["id"] != name:
                errs.append(f"{tag}: folder name must equal the skin id ({skin['id']})")
            if skin["id"] in seen:
                errs.append(f"{tag}: id '{skin['id']}' is already taken")
            seen.add(skin["id"])
            meta = load_json(os.path.join(folder, "meta.json"), errs, f"{tag}/meta.json") or {}
            lic = str(meta.get("license", "MIT" if origin == "official" else "")).strip()
            if not lic:
                errs.append(f"{tag}: meta.json needs a \"license\" (e.g. CC-BY-4.0, MIT)")
            tags = meta.get("tags", [])
            if not (isinstance(tags, list) and all(isinstance(t, str) for t in tags)):
                errs.append(f"{tag}: meta.json \"tags\" must be a list of strings")
                tags = []
            for k in ("author", "version", "description"):
                if not str(skin.get(k, "")).strip():
                    errs.append(f"{tag}: skin.json needs \"{k}\"")
            if origin == "official" and "signature.txt" not in files:
                errs.append(f"{tag}: signature.txt is missing (the dashboard would ask for PRO)")
            prev = files.get("preview.png")
            if prev is None:
                errs.append(f"{tag}: preview.png is missing")
            elif len(prev) > MAX_PREVIEW:
                errs.append(f"{tag}: preview.png is larger than {MAX_PREVIEW // 1000} KB")
            elif not prev.startswith(b"\x89PNG"):
                errs.append(f"{tag}: preview.png is not a PNG")
            # more than one dash page: "screens": [{"file": "preview.png", "label": "Sport"}, {"file": "screens/track.png", ...}]
            screens = []
            for sc in meta.get("screens", []):
                rel, label = str(sc.get("file", "")), str(sc.get("label", "")).strip()
                path = os.path.join(folder, rel)
                if not label or not (rel == "preview.png" or (rel.startswith("screens/") and ".." not in rel)) or os.path.islink(path) or not os.path.isfile(path):
                    errs.append(f"{tag}: meta.json screen '{rel}' needs a label and must be preview.png or a file in screens/")
                    continue
                with open(path, "rb") as f:
                    data = f.read()
                if len(data) > MAX_PREVIEW or not data.startswith(b"\x89PNG"):
                    errs.append(f"{tag}: {rel} must be a PNG of at most {MAX_PREVIEW // 1000} KB")
                screens.append((label, data))
            errors += errs
            if not errs:
                entries.append(dict(origin=origin, folder=folder, skin=skin, files=files,
                                    license=lic, tags=[t.lower() for t in tags], preview=prev, screens=screens))
    return entries, errors


def added(folder):
    """Day the skin entered the catalog (its first commit), or None outside a full git clone."""
    r = subprocess.run(["git", "log", "--diff-filter=A", "--format=%as", "--", "skin.json"], cwd=folder, capture_output=True, text=True)
    return r.stdout.split()[-1] if r.returncode == 0 and r.stdout.strip() else None


def build(entries, out):
    for sub in ("skins", "previews"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    items = []
    for e in sorted(entries, key=lambda e: (e["origin"] != "official", e["skin"]["name"].lower())):
        s = e["skin"]
        fname = f"{s['id']}-{s['version']}.zskin"
        path = os.path.join(out, "skins", fname)
        zskin.pack(e["folder"], path)
        with open(path, "rb") as f:
            data = f.read()
        with open(os.path.join(out, "previews", s["id"] + ".png"), "wb") as f:
            f.write(e["preview"])
        w, h = (s.get("size") or [1024, 600])[:2]
        items.append({
            "id": s["id"], "name": s["name"], "author": s["author"], "version": s["version"],
            "description": s["description"], "license": e["license"], "tags": e["tags"],
            "official": e["origin"] == "official", "free": e["origin"] == "official" and "signature.txt" in e["files"],
            "size": [w, h], "bytes": len(data), "added": added(e["folder"]),
            "sha256": hashlib.sha256(data).hexdigest(),
            "download": f"skins/{fname}", "preview": f"previews/{s['id']}.png"})
        if len(e["screens"]) > 1:
            items[-1]["screens"] = []
            for n, (label, data) in enumerate(e["screens"], 1):
                image = f"previews/{s['id']}-{n}.png"
                with open(os.path.join(out, image), "wb") as f:
                    f.write(data)
                items[-1]["screens"].append({"label": label, "image": image})
    with open(os.path.join(out, "index.json"), "w", encoding="utf-8") as f:
        json.dump({"schema": SCHEMA, "skins": items}, f, indent=1, ensure_ascii=False)
    site = os.path.join(ROOT, "site")
    if os.path.isdir(site):
        shutil.copytree(site, out, dirs_exist_ok=True)
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--out", default=os.path.join(ROOT, "dist"))
    a = ap.parse_args()
    entries, errors = collect()
    for m in errors:
        print("error:", m, file=sys.stderr)
    if errors:
        sys.exit(1)
    if a.check:
        print(f"ok: {len(entries)} skins")
        return
    items = build(entries, a.out)
    print(f"catalog: {len(items)} skins in {a.out}")


if __name__ == "__main__":
    main()
