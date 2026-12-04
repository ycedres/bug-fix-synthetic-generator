"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

import xml.etree.ElementTree as ET

from salt.states.jenkins import _elements_equal


def test_regression_attribute_values_compared():
    a = ET.fromstring('<project><scm class="hudson.scm.NullSCM"/></project>')
    b = ET.fromstring('<project><scm class="hudson.plugins.git.GitSCM"/></project>')
    result = _elements_equal(a, b)
    assert result is False


def test_preservation_equal_and_tag_difference():
    xml = '<project><scm class="hudson.scm.NullSCM"/><disabled>false</disabled></project>'
    assert _elements_equal(ET.fromstring(xml), ET.fromstring(xml)) is True
    assert _elements_equal(ET.fromstring("<a/>"), ET.fromstring("<b/>")) is False
    assert _elements_equal(ET.fromstring("<a>1</a>"), ET.fromstring("<a>2</a>")) is False
