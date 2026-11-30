"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import xml.etree.ElementTree as ET

from salt.utils.xmlutil import strip_spaces


def test_regression_newlines_removed():
    node = ET.fromstring("<root>\n  <child>  text  </child>\n</root>")
    strip_spaces(node)
    child = node.find("child")
    assert child.tail == ""
    assert child.text == "text"


def test_preservation_spaces_and_tabs():
    node = ET.fromstring("<root>  <child>\ttext\t</child>  </root>")
    strip_spaces(node)
    child = node.find("child")
    assert child.tail == ""
    assert child.text == "text"
