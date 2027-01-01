# -*- coding: utf-8 -*-
import os
import platform
import shutil
from pathlib import Path


def set_dll_search_path():
    # Python 3.8 no longer searches for DLLs in PATH, so we have to add
    # everything in PATH manually.
    if (
        os.name != "nt"
        or "GCC" in platform.python_compiler()
        or not hasattr(os, "add_dll_directory")
    ):
        return
    for p in os.environ.get("PATH", "").split(os.pathsep):
        try:
            os.add_dll_directory(p)
        except OSError:
            pass


def delete_media_dir():
    a = Path("media")  # absolute to the running dir
    if a.exists():
        shutil.rmtree(a)


set_dll_search_path()
delete_media_dir()
CASES_DIR = Path(Path(__file__).parent, "cases").absolute()
FONT_DIR = Path(__file__).parent / "fonts"

# Family names in the bundled fonts' name tables. Pango may expose either
# the typographic or the legacy family name for Bungee Color.
FONT_FAMILIES = {
    FONT_DIR.joinpath("AdobeVFPrototype.ttf"): ("Adobe Variable Font Prototype",),
    FONT_DIR.joinpath("BungeeColor-Regular_colr_Windows.ttf"): (
        "Bungee Color",
        "Bungee Color Regular",
    ),
    FONT_DIR.joinpath("MaShanZheng-Regular.ttf"): ("Ma Shan Zheng",),
}
