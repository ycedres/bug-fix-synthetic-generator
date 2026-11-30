"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import xml.etree.ElementTree as ET

from salt.utils.xmlutil import get_xml_node


def test_regression_attribute_filter():
    root = ET.fromstring("<root/>")
    node = get_xml_node(root, "child[@id='1']")
    assert node.get("id") == "1"


def test_preservation_plain_path():
    root = ET.fromstring("<root/>")
    node = get_xml_node(root, "child")
    assert node.tag == "child"
