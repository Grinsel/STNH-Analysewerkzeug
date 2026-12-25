"""
Rechtschreibprüfung von Windows (ab Windows 8), ohne Internet und ohne zusätzliche Installation.

Benutzt die Wörterbücher der in Windows eingerichteten Sprachen. Gelesen wird nur: Gemerkte Wörter stehen in den Einstellungen des Werkzeugs,
nicht im Wörterbuch von Windows. Auf anderen Systemen gibt es sie nicht, open() liefert dann None.
"""
from __future__ import annotations

import ctypes
import sys
from ctypes import POINTER, byref, c_int, c_long, c_ulong, c_void_p, c_wchar_p


class _Guid(ctypes.Structure):
    _fields_ = [("a", c_ulong), ("b", ctypes.c_ushort), ("c", ctypes.c_ushort), ("d", ctypes.c_ubyte * 8)]


def _guid(text: str) -> _Guid:
    a, b, c, d, e = text.split("-")
    return _Guid(int(a, 16), int(b, 16), int(c, 16), (ctypes.c_ubyte * 8)(*bytes.fromhex(d + e)))


FACTORY, IFACTORY = "7AB36653-1796-484B-BDFA-E74F1DB7C1DC", "8E018A9D-2415-4677-BF08-794EA61F94BB"


def _call(obj, slot: int, *args, types=()) -> int:
    """Methode Nummer slot eines COM-Objekts."""
    table = ctypes.cast(obj, POINTER(POINTER(c_void_p))).contents
    return ctypes.WINFUNCTYPE(c_long, c_void_p, *types)(table[slot])(obj, *args)


def _release(obj) -> None:
    if obj:
        _call(obj, 2)


class Checker:
    """Ein Wörterbuch. Nur im Thread benutzen, in dem es entstand."""

    def __init__(self, obj, language: str):
        self._obj, self.language = obj, language

    def wrong(self, word: str) -> bool:
        errors, one = c_void_p(), c_void_p()
        if _call(self._obj, 4, word, byref(errors), types=(c_wchar_p, POINTER(c_void_p))) < 0:
            return False
        try:
            found = _call(errors, 3, byref(one), types=(POINTER(c_void_p),)) == 0 and bool(one)
            _release(one)
            return found
        finally:
            _release(errors)

    def suggest(self, word: str, limit: int = 5) -> list[str]:
        words, out = c_void_p(), []
        if _call(self._obj, 5, word, byref(words), types=(c_wchar_p, POINTER(c_void_p))) < 0:
            return []
        try:
            while len(out) < limit:
                text, n = c_void_p(), c_ulong()
                if _call(words, 3, 1, byref(text), byref(n), types=(c_ulong, POINTER(c_void_p), POINTER(c_ulong))) != 0 or not n.value:
                    break
                out.append(ctypes.wstring_at(text))
                ctypes.windll.ole32.CoTaskMemFree(text)
        finally:
            _release(words)
        return [w for w in out if w != word]


def open(languages: list[str]) -> dict[str, Checker] | None:      # noqa: A001 – winspell.open
    """Sprache -> Wörterbuch, nur die vorhandenen. None: Dieses System hat keine Prüfung."""
    if sys.platform != "win32":
        return None
    try:
        ole = ctypes.windll.ole32
        ole.CoInitializeEx(None, 2)
        factory = c_void_p()
        if ole.CoCreateInstance(byref(_guid(FACTORY)), None, 1, byref(_guid(IFACTORY)), byref(factory)) < 0:
            return None
        out = {}
        for lang in languages:
            yes, obj = c_int(), c_void_p()
            if _call(factory, 4, lang, byref(yes), types=(c_wchar_p, POINTER(c_int))) >= 0 and yes.value and _call(factory, 5, lang, byref(obj), types=(c_wchar_p, POINTER(c_void_p))) >= 0 and obj:
                out[lang] = Checker(obj, lang)
        _release(factory)
        return out
    except (OSError, AttributeError, ValueError):
        return None
