"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import xml.etree.ElementTree as ET

from salt.utils.xmlutil import to_dict


def test_regression_attr_false_omits_attributes():
    tree = ET.fromstring('<root a="1"><child>text</child></root>')
    assert to_dict(tree, attr=False).get("a") is None


def test_preservation_attr_true_and_plain():
    tree = ET.fromstring('<root a="1"><child>text</child></root>')
    assert to_dict(tree, attr=True).get("a") == "1"
    plain = ET.fromstring("<root><child>text</child></root>")
    assert to_dict(plain, attr=False) == {"child": "text"}
