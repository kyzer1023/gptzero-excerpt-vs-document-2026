"""Expansion-2 adapter: reuse the first-wave univ_press_criticism recipe from extract.py unchanged."""
import importlib.util
from pathlib import Path

HOSTS = {"journals.openedition.org"}
USER_AGENT = "curl"

_spec = importlib.util.spec_from_file_location("_first_wave_extract", Path(__file__).resolve().parent / "extract.py")
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)


def extract(html, row):
    if row["domain"] != "univ_press_criticism":
        raise ValueError("domain mismatch")
    return _mod.extract_html(html, row)
