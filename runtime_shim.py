"""Runtime Chinese translation shim for SALOME hardcoded English strings.

Installed by build_zh_cn.py as ``sitecustomize.py`` in SALOME's appliskel
directory (first entry of SALOME's PYTHONPATH). It is loaded automatically
whenever SALOME starts an embedded Python interpreter and requires no manual
environment configuration.

It only touches Qt objects whose text matches the translation dictionary or
explicit regex rules; everything else is left untouched. Any import error is
silently ignored so SALOME startup is never broken by the shim.
"""
import os
import re

# Filled in by build_zh_cn.py at install time.
ZH_CN_DIR = "__ZH_CN_DIR__"

CJK = re.compile(r"[一-鿿]")


def _load_dictionaries():
    import importlib.util

    exact = {}

    def load(name, attr):
        path = os.path.join(ZH_CN_DIR, name)
        if not os.path.isfile(path):
            return
        spec = importlib.util.spec_from_file_location("_zhcn_" + name[:-3], path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        exact.update(getattr(mod, attr, {}))

    load("dict_entries.py", "EXACT")
    load("dict_extra.py", "EXTRA")
    load("dict_tooltips.py", "TOOLTIPS")
    load("dict_shaper.py", "SHAPER")
    load("dict_hardcoded.py", "HARDCODED")
    rules = []
    if os.path.isfile(os.path.join(ZH_CN_DIR, "dict_hardcoded.py")):
        spec = importlib.util.spec_from_file_location(
            "_zhcn_hardcoded", os.path.join(ZH_CN_DIR, "dict_hardcoded.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        rules = getattr(mod, "REGEX_RULES", [])
    protected = set()
    mod_path = os.path.join(ZH_CN_DIR, "dict_modules.py")
    if os.path.isfile(mod_path):
        spec = importlib.util.spec_from_file_location("_zhcn_modules", mod_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        protected = set(getattr(mod, "PROTECTED_MODULES", set()))
    for name in protected:
        exact.pop(name, None)
    return exact, rules, protected


def _strip_accel(text):
    return text.replace("&&", "\x00").replace("&", "").replace("\x00", "&")


def _install():
    if not os.environ.get("DISPLAY"):
        return
    try:
        from PyQt5 import QtCore, QtWidgets
    except Exception:
        return

    exact, rules, protected = _load_dictionaries()
    if not exact and not rules:
        return

    def translate(text):
        if not text or not isinstance(text, str) or not text.strip():
            return text
        if CJK.search(text):
            return text
        s = text.strip()
        if s in protected or _strip_accel(s) in protected:
            return text
        for candidate in (s, _strip_accel(s)):
            if candidate in exact:
                zh = exact[candidate]
                if "&" in text and "&" not in zh and text.lstrip().startswith("&"):
                    return "&" + zh
                return zh
        result = s
        for pat, repl in rules:
            result = re.sub(pat, repl, result)
        return result if result != text else text

    def translate_message(box):
        for meth, arg in (("setWindowTitle", "windowTitle"),
                          ("setText", "text"),
                          ("setInformativeText", "informativeText"),
                          ("setDetailedText", "detailedText")):
            try:
                val = getattr(box, arg)()
                zh = translate(val)
                if zh != val:
                    getattr(box, meth)(zh)
            except Exception:
                pass
        for btn in box.buttons():
            try:
                val = btn.text()
                zh = translate(val)
                if zh != val:
                    btn.setText(zh)
            except Exception:
                pass

    def translate_action(action):
        for getter, setter in (("text", "setText"), ("toolTip", "setToolTip"),
                               ("statusTip", "setStatusTip")):
            try:
                val = getattr(action, getter)()
                zh = translate(val)
                if zh != val:
                    getattr(action, setter)(zh)
            except Exception:
                pass

    class _ZhFilter(QtCore.QObject):
        def eventFilter(self, obj, event):
            try:
                et = event.type()
                if et == QtCore.QEvent.ChildAdded:
                    child = obj.children()[-1] if obj.children() else None
                    # ChildAdded event provides the child directly via QChildEvent
                    if isinstance(event, QtCore.QChildEvent):
                        child = event.child()
                    if isinstance(child, QtWidgets.QMessageBox):
                        translate_message(child)
                    elif isinstance(child, QtWidgets.QAction):
                        translate_action(child)
                    elif isinstance(child, QtWidgets.QMenu):
                        for act in child.actions():
                            translate_action(act)
                elif et == QtCore.QEvent.Show:
                    if isinstance(obj, QtWidgets.QMessageBox):
                        translate_message(obj)
                    elif isinstance(obj, QtWidgets.QMenu):
                        for act in obj.actions():
                            translate_action(act)
                    elif isinstance(obj, QtWidgets.QDialog):
                        title = obj.windowTitle()
                        zh = translate(title)
                        if zh != title:
                            obj.setWindowTitle(zh)
            except Exception:
                pass
            return False

    _filter = _ZhFilter()

    # Patch QMessageBox static helpers so even modal dialogs created and shown
    # in a single call are translated before they are displayed.
    _orig = {}
    for name in ("critical", "information", "warning", "question"):
        fn = getattr(QtWidgets.QMessageBox, name)
        _orig[name] = fn

        def make_wrapper(orig, fname):
            def wrapper(parent, title, text, *args, **kwargs):
                return orig(parent, translate(title), translate(text), *args, **kwargs)
            return wrapper

        setattr(QtWidgets.QMessageBox, name, make_wrapper(fn, name))

    _orig_init = QtWidgets.QApplication.__init__

    def app_init(self, *args, **kwargs):
        _orig_init(self, *args, **kwargs)
        try:
            self.installEventFilter(_filter)
        except Exception:
            pass

    QtWidgets.QApplication.__init__ = app_init

    # If QApplication already exists (embedded interpreter), install now.
    try:
        app = QtWidgets.QApplication.instance()
        if app is not None:
            app.installEventFilter(_filter)
    except Exception:
        pass


try:
    _install()
except Exception:
    pass
