# -*- coding: utf-8 -*-
import os
import subprocess
import sys
import textwrap
from pathlib import Path
from shutil import copyfile

import pytest

import manimpango

from . import FONT_DIR, FONT_FAMILIES
from ._manim import MarkupText

# Platforms other than Windows and macOS register fonts through fontconfig.
FONTCONFIG = not sys.platform.startswith(("win32", "darwin"))


def test_unicode_font_name(tmpdir):
    final_font = str(Path(tmpdir, "庞门正.ttf").absolute())
    copyfile(FONT_DIR / "AdobeVFPrototype.ttf", final_font)
    assert manimpango.register_font(final_font)
    assert manimpango.unregister_font(final_font)


def _check_registration(font_file, register, unregister):
    initial = manimpango.list_fonts()
    assert register(str(font_file)), "Invalid Font possibly."
    try:
        # An already installed family need not change the list of names.
        assert str(font_file) in {f.path for f in manimpango.registered_fonts}
        assert set(FONT_FAMILIES[font_file]).intersection(manimpango.list_fonts())
    finally:
        assert unregister(str(font_file)), "Can't unregister font."
    assert initial == manimpango.list_fonts()


@pytest.mark.parametrize("font_file", FONT_FAMILIES)
def test_register_and_unregister_font(font_file):
    _check_registration(font_file, manimpango.register_font, manimpango.unregister_font)


@pytest.mark.skipif(
    sys.platform.startswith("linux"), reason="no warning are raised for linux"
)
@pytest.mark.parametrize("font_file", FONT_FAMILIES)
def test_warning(font_file):
    # this tests need to be run in a separate subprocess because
    # of fontmap cache in Pango.
    command = textwrap.dedent(
        f"""\
            from tests import set_dll_search_path
            set_dll_search_path() # this is needed on Windows to run
            import manimpango
            import os
            from tests._manim import Text
            font_file = r'{os.fspath(font_file)}'
            assert manimpango.register_font(font_file)
            families = manimpango.list_fonts()
            font_name = next(n for n in {FONT_FAMILIES[font_file]!r} if n in families)
            Text("Testing", font=font_name)
            manimpango.unregister_font(os.fspath(font_file))
        """
    )
    a = subprocess.run(
        [sys.executable, "-c", command],
        check=True,
        stderr=subprocess.PIPE,
        cwd=Path(__file__).parent.parent,
    )
    captured = a.stderr.decode()
    assert "Pango-WARNING **" not in captured, "Looks like Pango raised a warning?"


@pytest.mark.skipif(FONTCONFIG, reason="unsupported api for fontconfig")
@pytest.mark.parametrize("font_name", FONT_FAMILIES)
@pytest.mark.skipif(sys.platform.startswith("darwin"), reason="always returns true")
def test_fail_just_unregister(font_name):
    assert not manimpango.unregister_font(
        str(font_name)
    ), "Failed to unregister the font"


@pytest.mark.skipif(
    sys.platform.startswith("win32"), reason="unsupported api for win32"
)
@pytest.mark.skipif(sys.platform.startswith("darwin"), reason="unsupported api for mac")
def test_unregister_not_fail_linux():
    assert manimpango.unregister_font("random")


@pytest.mark.skipif(
    sys.platform.startswith("linux"), reason="unsupported api for linux"
)
def test_adding_dummy_font(tmpdir):
    dummy = tmpdir / "font.ttf"
    with open(dummy, "wb") as f:
        f.write(b"dummy")

    assert not manimpango.register_font(str(dummy)), "Registered a dummy font?"


def test_simple_fonts_render(tmpdir):
    filename = str(Path(tmpdir) / "hello.svg")
    MarkupText("Hello World", filename=filename)
    assert Path(filename).exists()


@pytest.mark.skipif(not FONTCONFIG, reason="unsupported api other than fontconfig")
def test_both_fc_and_register_font_are_same():
    assert (
        manimpango._register_font._fc_register_font
        == manimpango._register_font._register_font
    )
    assert (
        manimpango._register_font._fc_unregister_font
        == manimpango._register_font._unregister_font
    )


@pytest.mark.parametrize("font_file", FONT_FAMILIES)
def test_fc_font_register(setup_fontconfig, font_file):
    _check_registration(
        font_file, manimpango.fc_register_font, manimpango.fc_unregister_font
    )


def test_fc_font_unregister(setup_fontconfig):
    # Clearing application fonts must leave system fonts intact.
    initial = manimpango.list_fonts()
    try:
        for font_file in FONT_FAMILIES:
            assert manimpango.fc_register_font(str(font_file))
    finally:
        assert manimpango.fc_unregister_font("clear")
    assert not any(f.type == "fontconfig" for f in manimpango.registered_fonts)
    assert initial == manimpango.list_fonts()
