"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import xml.etree.ElementTree as ET

from salt.utils.xmlutil import to_dict


def test_regression_attr_true_includes_attributes():
    tree = ET.fromstring('<root a="1"><child b="2">text</child></root>')
    full = to_dict(tree, attr=True)
    assert full.get("a") == "1"
    assert full["child"].get("b") == "2"


def test_preservation_attr_false_ignores_attributes():
    tree = ET.fromstring('<root a="1"><child b="2">text</child></root>')
    assert to_dict(tree, attr=False) == {"child": "text"}
