"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import xml.dom.minidom

from salt.utils.namecheap import atts_to_dict


def _el(text):
    return xml.dom.minidom.parseString(text).documentElement


def test_regression_attribute_names_lowercased():
    assert atts_to_dict(_el('<r IsSuccess="true" Count="3"/>')) == {"count": 3, "issuccess": True}


def test_preservation_lowercase_and_empty():
    assert atts_to_dict(_el('<r name="example.com"/>')) == {"name": "example.com"}
    assert atts_to_dict(_el("<r/>")) == {}
