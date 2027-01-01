# -*- coding: utf-8 -*-
import sys

import pytest

import manimpango

from . import FONT_FAMILIES


def test_whether_list():
    a = manimpango.list_fonts()
    assert type(a) is list
    assert len(a) > 0


@pytest.mark.skipif(
    sys.platform.startswith("linux") or sys.platform.startswith("darwin"),
    reason="names don't match for some reason.",
)
@pytest.mark.parametrize("font_file", FONT_FAMILIES)
def test_resgister_font_with_list(font_file):
    assert manimpango.register_font(str(font_file))
    try:
        assert set(FONT_FAMILIES[font_file]).intersection(manimpango.list_fonts())
    finally:
        assert manimpango.unregister_font(str(font_file))
