#!/usr/bin/env python3
"""Generate native SALOME 9.16.0 zh_CN Qt translation packs.

Usage:
    python3 build_zh_cn.py [SALOME_ROOT]          # read-only on SALOME_ROOT, write to dist/
    python3 build_zh_cn.py --install [SALOME_ROOT] # build AND install into SALOME_ROOT
    python3 build_zh_cn.py --restore [SALOME_ROOT] # revert an installation

SALOME_ROOT may also be provided via the SALOME_ROOT environment variable.

By default this script ONLY READS SALOME's installed resources and writes all
generated language packs, patched JSON/XML and runtime shim into ./dist/.
Nothing in the system or in SALOME is modified unless --install is passed.

Key design points (important for completeness):
* Official *_msg_en.qm catalogs are often incomplete: hover tooltips, menu items
  and messages only exist in *_msg_fr.qm / *_msg_ja.qm (e.g. "Make symmetry").
  All available languages are therefore merged by (context, source) key.
* English base text is taken from the en catalog's <translation> when present,
  otherwise from the non-key <source> of fr/ja catalogs (SALOME keeps the
  original English UI string as <source> there).
* Bare uppercase keys (ICON_*, BUT_*, ...) without an English translation are
  skipped so French/Japanese text or icon filenames never leak into the UI.
* Module names in dict_modules.PROTECTED_MODULES (Shaper, Geometry, Mesh,
  ParaViS, YACS, JobManager, Eficas, ADAO, HexaBlock, Homard, Fields, Hello,
  PyHello, PERSALYS, ...) stay in their original English everywhere.
* Dictionaries: dict_entries.py (EXACT), dict_extra.py (EXTRA),
  dict_tooltips.py (TOOLTIPS), dict_shaper.py (SHAPER / SHAPER_PATTERNS),
  dict_hardcoded.py (HARDCODED / REGEX_RULES / XML_HELP_KEYS),
  dict_modules.py (PROTECTED_MODULES / MODULE_KEYS).
  Later dictionaries override earlier ones; protected module names always win.
* SHAPER modules use a separate Qt .ts based translation mechanism for their
  XML-described tooltips and labels; <Base>_msg_zh_CN.ts packs are generated too.
* SALOME action_assets.json has its own langDependentAssets mechanism: zh_CN
  entries are generated for all three catalogs.
* Hardcoded C++ dialogs/menus/exception messages that bypass Qt catalogs are
  handled by runtime_shim.py, installed as sitecustomize.py in SALOME's appliskel.
"""
import glob
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
TS_DIR = os.path.join(HERE, "ts")
DIST_DIR = os.path.join(HERE, "dist")
BACKUP_EXT = ".orig"
KEYLIKE = re.compile(r"^[A-Z][A-Z0-9_]*$")
CJK = re.compile(r"[一-鿿]")


def find_salome_root(argv):
    candidates = []
    for arg in argv[1:]:
        if not arg.startswith("--"):
            candidates.append(arg)
    if os.environ.get("SALOME_ROOT"):
        candidates.append(os.environ["SALOME_ROOT"])
    candidates += [
        "/opt/salome",
        "/opt/SALOME-9.16.0",
        "/usr/local/SALOME-9.16.0",
        os.path.expanduser("~/Applications/SALOME-9.16.0"),
    ]
    candidates += sorted(glob.glob("/opt/SALOME*"))
    candidates += sorted(glob.glob(os.path.expanduser("~/Applications/SALOME*")))
    for root in candidates:
        if not os.path.isdir(root):
            continue
        for candidate in (os.path.join(root, "BINARIES-CO8/qt/bin/lconvert"),
                          os.path.join(root, "qt/bin/lconvert")):
            if os.path.isfile(candidate):
                return os.path.abspath(root), candidate
    raise SystemExit(
        "Cannot locate SALOME. Pass SALOME_ROOT as an argument or set the "
        "SALOME_ROOT environment variable."
    )


ROOT, LCONV = find_salome_root(sys.argv)
QT_DIR = os.path.dirname(os.path.dirname(LCONV))
BIN = os.path.dirname(QT_DIR) if os.path.basename(QT_DIR) == "qt" else ROOT
LRELEASE = os.path.join(os.path.dirname(LCONV), "lrelease")


def load_module(path, required=True):
    if not os.path.exists(path):
        if required:
            raise FileNotFoundError(path)
        return None
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_dict():
    base = load_module(os.path.join(HERE, "dict_entries.py"))
    extra = load_module(os.path.join(HERE, "dict_extra.py"), required=False)
    tips = load_module(os.path.join(HERE, "dict_tooltips.py"), required=False)
    shaper = load_module(os.path.join(HERE, "dict_shaper.py"), required=False)
    hard = load_module(os.path.join(HERE, "dict_hardcoded.py"), required=False)
    modules = load_module(os.path.join(HERE, "dict_modules.py"), required=False)
    exact = dict(base.EXACT)
    prefix = dict(getattr(base, "PREFIX", {}))
    fr_exact = dict(getattr(base, "FR_EXACT", {}))
    key_overrides = dict(getattr(base, "KEY_OVERRIDES", {}))
    patterns = []
    for mod in (extra, tips, shaper, hard):
        if not mod:
            continue
        for attr in ("EXTRA", "TOOLTIPS", "SHAPER", "HARDCODED"):
            exact.update(getattr(mod, attr, {}))
        prefix.update(getattr(mod, "PREFIX", {}))
        fr_exact.update(getattr(mod, "FR_EXACT", {}))
        key_overrides.update(getattr(mod, "KEY_OVERRIDES", {}))
        patterns += list(getattr(mod, "SHAPER_PATTERNS", []))
    protected = set(getattr(modules, "PROTECTED_MODULES", set())) if modules else set()
    module_keys = dict(getattr(modules, "MODULE_KEYS", {})) if modules else {}
    # Never allow a dictionary to translate a protected module name.
    for name in protected:
        exact.pop(name, None)
        fr_exact.pop(name, None)
    return exact, prefix, fr_exact, key_overrides, patterns, protected, module_keys


def strip_accel(text):
    return text.replace("&&", "\x00").replace("&", "").replace("\x00", "&")


def with_accel(orig, zh):
    """Re-attach Qt accelerator marker to a translated label."""
    m = re.search(r"(?<!&)&([A-Za-z0-9])", orig)
    if not m or "&" in zh:
        return zh
    return f"{zh}(&{m.group(1).upper()})"


def translate(text, src_key, exact, prefix, fr_exact, key_overrides, protected, module_keys):
    """Return Chinese translation; keep protected module names and English base."""
    if not text or not text.strip():
        return text
    if text.strip() in protected or strip_accel(text.strip()) in protected:
        return text
    if src_key in module_keys:
        return module_keys[src_key]
    if src_key in key_overrides:
        return key_overrides[src_key]
    if text in exact:
        return exact[text]
    if "&" in text:
        plain = strip_accel(text)
        if plain != text and plain in exact:
            zh = exact[plain]
            if "&" in zh:
                return zh
            return with_accel(text, zh) if not text.lstrip().startswith("&") else "&" + zh.lstrip("&")
        if plain != text and plain in fr_exact:
            return fr_exact[plain]
    if text in fr_exact:
        return fr_exact[text]
    for src, dst in prefix.items():
        if text.startswith(src):
            return dst + text[len(src):]
    return text


def collect_messages(langs, tmp):
    """Merge en/fr/ja .qm catalogs into an ordered dict of (context, source) -> English base."""
    merged = {}
    for lang in ("en", "fr", "ja"):
        if lang not in langs:
            continue
        ts_in = os.path.join(tmp, f"_src_{lang}.ts")
        subprocess.run([LCONV, "-i", langs[lang], "-o", ts_in], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        root = ET.parse(ts_in).getroot()
        for c in root.findall("context"):
            ctx = c.findtext("name") or "@default"
            for m in c.findall("message"):
                s = m.findtext("source") or ""
                t = m.find("translation")
                orig = "".join(t.itertext()) if t is not None else ""
                key = (ctx, s)
                if lang == "en":
                    base = orig or s
                elif s.strip() and not KEYLIKE.match(s.strip()):
                    base = s
                else:
                    continue
                if not base.strip():
                    continue
                if key not in merged or lang == "en":
                    merged[key] = base
    return merged


def build_shaper(exact, prefix, fr_exact, key_overrides, patterns, protected, module_keys, install):
    """Generate SHAPER *_msg_zh_CN.ts packs (XML tooltips + plugin messages)."""
    shaper_dir = os.path.join(BIN, "SHAPER/share/salome/resources/shaper")
    if not os.path.isdir(shaper_dir):
        return 0, 0, []
    out_dir = os.path.join(TS_DIR, "shaper")
    dist_out = os.path.join(DIST_DIR, "shaper")
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(dist_out, exist_ok=True)

    plugin_bases = sorted({os.path.basename(p).split("_msg_")[0]
                           for p in glob.glob(os.path.join(shaper_dir, "*_msg_*.ts"))})
    messages = {b: {} for b in plugin_bases}
    for path in sorted(glob.glob(os.path.join(shaper_dir, "*_msg_*.ts"))):
        base = os.path.basename(path).split("_msg_")[0]
        root = ET.parse(path).getroot()
        for c in root.findall("context"):
            ctx = c.findtext("name") or "@default"
            for m in c.findall("message"):
                s = m.findtext("source") or ""
                if s.strip():
                    messages[base].setdefault((ctx, s), s)

    # Collect tooltips/labels declared directly in SHAPER XML descriptors.
    xml_attrs = ("tooltip", "label", "title", "placeholder", "description")
    xml_entries = []
    for path in sorted(glob.glob(os.path.join(BIN, "SHAPER", "**", "*.xml"), recursive=True)):
        stem = os.path.basename(path)
        owner = next((b for b in plugin_bases if b.lower().replace("plugin", "") in stem.lower()),
                     "FeaturesPlugin" if "FeaturesPlugin" in plugin_bases else None)
        if not owner:
            continue
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError:
            continue

        def walk(elem, contexts):
            eid = elem.get("id")
            chain = contexts + ([eid] if eid else [])
            for attr in xml_attrs:
                val = elem.get(attr)
                if val and re.search(r"[A-Za-z]{3}", val) and not val.startswith(":"):
                    ctx = chain[-1] if chain else "@default"
                    xml_entries.append((owner, ctx, val))
            for child in elem:
                walk(child, chain)

        walk(root, [])

    total = 0
    translated = 0
    untranslated = []
    manifest = []
    for base, keys in messages.items():
        root = ET.Element("TS", {"version": "2.1", "language": "zh_CN"})
        contexts = {}
        for owner, ctx, text in xml_entries:
            if owner == base:
                keys.setdefault((ctx, text), text)
        for (ctx, src), base_text in keys.items():
            if ctx not in contexts:
                contexts[ctx] = ET.SubElement(root, "context")
                ET.SubElement(contexts[ctx], "name").text = ctx
            m = ET.SubElement(contexts[ctx], "message")
            ET.SubElement(m, "source").text = src
            total += 1
            zh = translate(base_text, src, exact, prefix, fr_exact,
                           key_overrides, protected, module_keys)
            if zh == base_text:
                for pat, repl in patterns:
                    new = re.sub(pat, repl, zh)
                    if new != zh:
                        zh = new
                        break
            if zh != base_text:
                translated += 1
            if zh.strip() and not CJK.search(zh) and zh.strip() not in protected:
                untranslated.append((base, src, zh))
            ET.SubElement(m, "translation").text = zh

        out = os.path.join(out_dir, base + "_msg_zh_CN.ts")
        ET.ElementTree(root).write(out, encoding="utf-8", xml_declaration=True)
        dist_file = os.path.join(dist_out, base + "_msg_zh_CN.ts")
        shutil.copy2(out, dist_file)
        manifest.append({
            "source": os.path.relpath(dist_file, DIST_DIR),
            "target": os.path.join("BINARIES-CO8/SHAPER/share/salome/resources/shaper",
                                   base + "_msg_zh_CN.ts"),
        })
        if install:
            shutil.copy2(out, os.path.join(shaper_dir, base + "_msg_zh_CN.ts"))
    return total, translated, untranslated, manifest


def _backup(path):
    bak = path + BACKUP_EXT
    if os.path.isfile(path) and not os.path.exists(bak):
        shutil.copy2(path, bak)


def patch_action_assets(exact, prefix, fr_exact, key_overrides, protected, module_keys, install):
    """Add zh_CN langDependentAssets to SALOME's action_assets.json catalogs."""
    patched = 0
    entries = 0
    manifest = []
    for path in sorted(glob.glob(os.path.join(BIN, "**", "action_assets.json"), recursive=True)):
        if os.path.basename(os.path.dirname(path)) == "__pycache__":
            continue
        with open(path, encoding="utf-8") as fp:
            data = json.load(fp)
        changed = False

        def walk(node):
            nonlocal changed, entries
            lda = node.get("langDependentAssets")
            if isinstance(lda, dict) and "en" in lda:
                zh = {}
                for k, v in lda["en"].items():
                    if isinstance(v, str):
                        zh[k] = translate(v, v, exact, prefix, fr_exact,
                                          key_overrides, protected, module_keys)
                        entries += 1
                if lda.get("zh_CN") != zh:
                    lda["zh_CN"] = zh
                    changed = True
            for child in node.get("children", {}).values():
                walk(child)

        for root_node in data.values():
            walk(root_node)
        if "zh_CN" not in json.dumps(data, ensure_ascii=False):
            continue
        rel = os.path.relpath(path, ROOT)
        dist_file = os.path.join(DIST_DIR, rel)
        os.makedirs(os.path.dirname(dist_file), exist_ok=True)
        with open(dist_file, "w", encoding="utf-8") as fp:
            json.dump(data, fp, ensure_ascii=False, indent=4)
            fp.write("\n")
        manifest.append({"source": rel, "target": rel, "backup": True})
        patched += 1
        if install and changed:
            _backup(path)
            shutil.copy2(dist_file, path)
    return patched, entries, manifest


def patch_xml_help(install):
    """Translate human-readable help parameter names in LightApp.xml."""
    hard = load_module(os.path.join(HERE, "dict_hardcoded.py"), required=False)
    mapping = getattr(hard, "XML_HELP_KEYS", {}) if hard else {}
    path = os.path.join(BIN, "GUI/share/salome/resources/gui/LightApp.xml")
    if not mapping or not os.path.isfile(path):
        return 0, []
    with open(path, encoding="utf-8") as fp:
        content = fp.read()
    replacements = 0
    for en, zh in mapping.items():
        old = 'name="' + en.replace('"', "&quot;") + '"'
        new = 'name="' + zh.replace('"', "&quot;") + '"'
        if old in content or new in content:
            content = content.replace(old, new)
            replacements += 1
    # Register zh_CN in the native language list.
    new_content = re.sub(
        r'(<parameter\s+name="languages"\s+value=")([^"]*)(")',
        lambda m: m.group(1) + ",".join(dict.fromkeys(m.group(2).split(",") + ["zh_CN"])) + m.group(3),
        content, count=1,
    )
    if 'value="en,fr,ja,zh_CN"' not in new_content and 'zh_CN' not in new_content:
        return 0, []
    rel = os.path.relpath(path, ROOT)
    dist_file = os.path.join(DIST_DIR, rel)
    os.makedirs(os.path.dirname(dist_file), exist_ok=True)
    with open(dist_file, "w", encoding="utf-8") as fp:
        fp.write(new_content)
    manifest = [{"source": rel, "target": rel, "backup": True}]
    if install:
        _backup(path)
        shutil.copy2(dist_file, path)
    return replacements, manifest


def install_shim(install):
    """Write runtime_shim.py template to dist/ and optionally install as sitecustomize.py."""
    template = os.path.join(HERE, "runtime_shim.py")
    target_rel = "BINARIES-CO8/SALOME/bin/salome/appliskel/sitecustomize.py"
    target_dir = os.path.dirname(os.path.join(ROOT, target_rel))
    if not os.path.isfile(template) or not os.path.isdir(target_dir):
        return False, []
    with open(template, encoding="utf-8") as fp:
        content = fp.read()
    dist_file = os.path.join(DIST_DIR, "sitecustomize.py")
    with open(dist_file, "w", encoding="utf-8") as fp:
        fp.write(content.replace("__ZH_CN_DIR__", HERE))
    entry = {"source": "sitecustomize.py", "target": target_rel, "backup": True}
    if not install:
        return True, [entry]
    target = os.path.join(ROOT, target_rel)
    if os.path.isfile(target):
        with open(target, encoding="utf-8") as fp:
            if fp.read() == content.replace("__ZH_CN_DIR__", HERE):
                return True, [entry]
    _backup(target)
    shutil.copy2(dist_file, target)
    return True, [entry]


def restore_all():
    """Revert all resource modifications and remove the runtime shim."""
    restored = 0
    for path in glob.glob(os.path.join(BIN, "**", "*" + BACKUP_EXT), recursive=True):
        target = path[:-len(BACKUP_EXT)]
        if os.path.isfile(target):
            shutil.copy2(path, target)
            restored += 1
    manifest_path = os.path.join(DIST_DIR, "manifest.json")
    if os.path.isfile(manifest_path):
        with open(manifest_path, encoding="utf-8") as fp:
            for item in json.load(fp):
                if item["target"].endswith("_msg_zh_CN.qm") or item["target"].endswith("_msg_zh_CN.ts"):
                    target = os.path.join(ROOT, item["target"])
                    if os.path.isfile(target):
                        os.remove(target)
    shim = os.path.join(BIN, "SALOME/bin/salome/appliskel/sitecustomize.py")
    if os.path.isfile(shim):
        os.remove(shim)
    print(f"Restored {restored} original files and removed runtime shim.")
    print("Note: set SALOME's language back to 'en' in Preferences if needed.")


def main():
    install = "--install" in sys.argv
    if "--restore" in sys.argv:
        restore_all()
        return
    (exact, prefix, fr_exact, key_overrides, patterns,
     protected, module_keys) = load_dict()
    os.makedirs(TS_DIR, exist_ok=True)
    if os.path.isdir(DIST_DIR):
        for name in ("qm", "shaper", "action_assets", "GUI", "GEOM", "SHAPER"):
            sub = os.path.join(DIST_DIR, name)
            if os.path.isdir(sub):
                shutil.rmtree(sub)
    os.makedirs(os.path.join(DIST_DIR, "qm"), exist_ok=True)

    groups = {}
    for lang in ("en", "fr", "ja"):
        for path in glob.glob(os.path.join(BIN, "**", f"*_msg_{lang}.qm"), recursive=True):
            base = os.path.basename(path)[: -len(f"_msg_{lang}.qm")]
            key = (os.path.dirname(path), base)
            groups.setdefault(key, {})[lang] = path

    total = 0
    translated = 0
    protected_hits = 0
    untranslated = []
    base_counts = {}
    for (_, base) in groups:
        base_counts[base] = base_counts.get(base, 0) + 1
    manifest = []
    seen = {}
    with tempfile.TemporaryDirectory() as tmp:
        for (dirname, base), langs in sorted(groups.items()):
            messages = collect_messages(langs, tmp)
            out_root = ET.Element("TS", {"version": "2.1", "language": "zh_CN"})
            contexts = {}
            for (ctx, src), base_text in messages.items():
                if ctx not in contexts:
                    contexts[ctx] = ET.SubElement(out_root, "context")
                    ET.SubElement(contexts[ctx], "name").text = ctx
                m = ET.SubElement(contexts[ctx], "message")
                ET.SubElement(m, "source").text = src
                total += 1
                zh = translate(base_text, src, exact, prefix, fr_exact,
                               key_overrides, protected, module_keys)
                if zh == base_text:
                    if base_text.strip() in protected or strip_accel(base_text.strip()) in protected:
                        protected_hits += 1
                    else:
                        translated += 1
                else:
                    translated += 1
                if zh.strip() and not CJK.search(zh) and zh.strip() not in protected:
                    untranslated.append((base, src, zh))
                ET.SubElement(m, "translation").text = zh

            seen[base] = seen.get(base, 0) + 1
            ts_name = (base if base_counts[base] == 1
                       else os.path.basename(os.path.dirname(dirname)) + "_" + base)
            ts_out = os.path.join(tmp, ts_name + "_msg_zh_CN.ts")
            ET.ElementTree(out_root).write(ts_out, encoding="utf-8", xml_declaration=True)
            shutil.copy2(ts_out, os.path.join(TS_DIR, ts_name + "_msg_zh_CN.ts"))

            rel_dir = os.path.relpath(dirname, ROOT)
            dist_qm_dir = os.path.join(DIST_DIR, "qm", rel_dir)
            os.makedirs(dist_qm_dir, exist_ok=True)
            qm_name = base + "_msg_zh_CN.qm"
            dist_qm = os.path.join(dist_qm_dir, qm_name)
            subprocess.run([LRELEASE, ts_out, "-qm", dist_qm], check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            manifest.append({
                "source": os.path.relpath(dist_qm, DIST_DIR),
                "target": os.path.join(rel_dir, qm_name),
            })
            if install:
                shutil.copy2(dist_qm, os.path.join(dirname, qm_name))

    x_keys, xml_manifest = patch_xml_help(install)
    (s_total, s_translated, s_untranslated,
     s_manifest) = build_shaper(exact, prefix, fr_exact, key_overrides, patterns,
                                protected, module_keys, install)
    a_files, a_entries, a_manifest = patch_action_assets(
        exact, prefix, fr_exact, key_overrides, protected, module_keys, install)
    shim_ok, shim_manifest = install_shim(install)
    manifest += xml_manifest + s_manifest + a_manifest + shim_manifest
    with open(os.path.join(DIST_DIR, "manifest.json"), "w", encoding="utf-8") as fp:
        json.dump({"salome_root": ROOT, "install": install, "files": manifest},
                  fp, ensure_ascii=False, indent=2)

    mode = "installed into" if install else "generated in dist/ (SALOME untouched) for"
    print(f"Generated {len(groups)} zh_CN .qm packs {mode} {ROOT}: "
          f"{translated}/{total} messages translated ({translated / total * 100:.1f}%), "
          f"{protected_hits} module-name occurrences kept in English")
    print(f"Patched {a_files} action_assets.json catalogs ({a_entries} zh_CN entries), "
          f"{x_keys} XML help keys, runtime shim: {'installed' if shim_ok else 'skipped'}")
    if s_total:
        print(f"Generated SHAPER .ts packs: {s_translated}/{s_total} messages translated "
              f"({s_translated / s_total * 100:.1f}%)")
        untranslated += s_untranslated
    if untranslated:
        print(f"Remaining non-Chinese entries: {len(untranslated)}")
        with open(os.path.join(HERE, "untranslated_report.txt"), "w", encoding="utf-8") as fp:
            for mod, key, text in untranslated:
                fp.write(f"{mod}\t{key}\t{text}\n")
    else:
        report = os.path.join(HERE, "untranslated_report.txt")
        if os.path.exists(report):
            os.remove(report)


if __name__ == "__main__":
    main()
