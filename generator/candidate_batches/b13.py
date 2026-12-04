"""Batch 13: C121-C130 (dns, namecheap, zfs)."""

from generator.candidate_batches import HDR

CANDIDATES = [
    # ------------------------------------------------------------------ C121
    {
        "cid": "C121",
        "family": "salt.utils.dns::_to_port",
        "source_file": "salt/utils/dns.py",
        "symbol": "_to_port",
        "context_symbols": ["_to_port"],
        "mutation_type": "boundary_condition",
        "find": "        assert 1 <= port <= 65535\n",
        "replace": "        assert 0 <= port <= 65535\n",
        "expected_failure": r"Failed: DID NOT RAISE <class 'ValueError'>",
        "regression_tests": ["test_regression_port_zero_rejected"],
        "preservation_tests": ["test_preservation_valid_and_invalid_ports"],
        "test_source": HDR + '''
import pytest

from salt.utils.dns import _to_port


def test_regression_port_zero_rejected():
    with pytest.raises(ValueError):
        _to_port(0)


def test_preservation_valid_and_invalid_ports():
    assert _to_port("443") == 443
    assert _to_port(1) == 1
    assert _to_port(65535) == 65535
    for bad in (65536, -1, "abc"):
        with pytest.raises(ValueError):
            _to_port(bad)
''',
        "issue": {
            "title": "DNS helpers accept port 0",
            "description": (
                "`salt.utils.dns._to_port()` validates port numbers for SRV records. "
                "Port `0` is accepted and returned instead of raising ValueError, so an "
                "SRV record for port 0 can be generated. Ports 1-65535 are accepted and "
                "65536, negative numbers and non-numbers are rejected as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.dns import _to_port",
                ">>> _to_port(0)",
            ],
            "expected_behavior": "ValueError: Invalid port 0",
            "actual_behavior": "The call returns 0.",
        },
        "pr": {
            "title": "Reject port 0 in _to_port()",
            "description": "Valid ports start at 1.",
        },
    },
    # ------------------------------------------------------------------ C122
    {
        "cid": "C122",
        "family": "salt.utils.dns::_tree",
        "source_file": "salt/utils/dns.py",
        "symbol": "_tree",
        "context_symbols": ["_tree"],
        "mutation_type": "wrong_initial_value",
        "find": "    res = [domain]\n",
        "replace": "    res = []\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \['ams2\.example\.com', 'example\.com'\] == \['dc2\.ams2\.example\.com', 'ams2\.example\.com', 'example\.com'\]$",
        "regression_tests": ["test_regression_domain_itself_listed_first"],
        "preservation_tests": ["test_preservation_parents_and_errors"],
        "test_source": HDR + '''
import pytest

from salt.utils.dns import _tree


def test_regression_domain_itself_listed_first():
    assert _tree("dc2.ams2.example.com", "com") == [
        "dc2.ams2.example.com",
        "ams2.example.com",
        "example.com",
    ]


def test_preservation_parents_and_errors():
    assert _tree("a.example.com.", "com")[-1] == "example.com"
    assert "ams2.example.com" in _tree("dc2.ams2.example.com", "com")
    with pytest.raises(AssertionError):
        _tree("localhost", "com")
''',
        "issue": {
            "title": "dns _tree() omits the domain itself",
            "description": (
                "`salt.utils.dns._tree('dc2.ams2.example.com', 'com')` lists the domain "
                "and its parents down to the registrable domain. The result is missing "
                "the domain itself and starts at `ams2.example.com`, so lookups that "
                "walk the tree skip the most specific name. Parent names are listed "
                "correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.dns import _tree",
                ">>> _tree('dc2.ams2.example.com', 'com')",
            ],
            "expected_behavior": "['dc2.ams2.example.com', 'ams2.example.com', 'example.com']",
            "actual_behavior": "['ams2.example.com', 'example.com']",
        },
        "pr": {
            "title": "Include the domain itself in _tree()",
            "description": "Start the result with the full domain before walking up.",
        },
    },
    # ------------------------------------------------------------------ C123
    {
        "cid": "C123",
        "family": "salt.utils.dns::_data2rec",
        "source_file": "salt/utils/dns.py",
        "symbol": "_data2rec",
        "context_symbols": ["_data2rec"],
        "mutation_type": "off_by_one",
        "find": "            cutoff = len(schema) - 1\n",
        "replace": "            cutoff = len(schema)\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \{'keytag': 2371, 'digest': 'AB'\} == \{'keytag': 2371, 'digest': 'ABCD'\}$",
        "regression_tests": ["test_regression_last_field_keeps_spaces"],
        "preservation_tests": ["test_preservation_exact_and_single_fields"],
        "test_source": HDR + '''
from collections import OrderedDict

import pytest

from salt.utils.dns import _data2rec


def test_regression_last_field_keeps_spaces():
    schema = OrderedDict([("keytag", int), ("digest", str)])
    assert _data2rec(schema, "2371 AB CD") == {"keytag": 2371, "digest": "ABCD"}


def test_preservation_exact_and_single_fields():
    schema = OrderedDict([("prio", int), ("weight", int), ("name", str)])
    assert _data2rec(schema, "10 20 mail.example.com") == {
        "prio": 10, "weight": 20, "name": "mail.example.com",
    }
    assert _data2rec(OrderedDict([("name", str)]), "example.com") == "example.com"
    with pytest.raises(ValueError):
        _data2rec(schema, "10 20")
''',
        "issue": {
            "title": "DNS record parsing truncates digests that contain spaces",
            "description": (
                "`salt.utils.dns._data2rec()` turns record data into a dict. When the "
                "last field contains spaces (for example a DS digest split into "
                "groups), only the first group is kept: `2371 AB CD` yields digest "
                "`AB`. Records whose field count matches the schema are parsed "
                "correctly."
            ),
            "steps_to_reproduce": [
                ">>> from collections import OrderedDict",
                ">>> from salt.utils.dns import _data2rec",
                ">>> _data2rec(OrderedDict([('keytag', int), ('digest', str)]), '2371 AB CD')",
            ],
            "expected_behavior": "{'keytag': 2371, 'digest': 'ABCD'}",
            "actual_behavior": "{'keytag': 2371, 'digest': 'AB'}",
        },
        "pr": {
            "title": "Join extra fields into the last field in _data2rec()",
            "description": "Fields beyond the schema belong to the last field.",
        },
    },
    # ------------------------------------------------------------------ C124
    {
        "cid": "C124",
        "family": "salt.utils.dns::_data_clean",
        "source_file": "salt/utils/dns.py",
        "symbol": "_data_clean",
        "context_symbols": ["_data_clean"],
        "mutation_type": "off_by_one",
        "find": "        return data[1:-1]\n",
        "replace": "        return data[1:]\n",
        "expected_failure": r"""^E\s+(AssertionError: )?assert 'v=spf1 -all"' == 'v=spf1 -all'$""",
        "regression_tests": ["test_regression_quotes_removed_both_sides"],
        "preservation_tests": ["test_preservation_unquoted_values"],
        "test_source": HDR + '''
from salt.utils.dns import _data_clean


def test_regression_quotes_removed_both_sides():
    assert _data_clean('"v=spf1 -all"') == "v=spf1 -all"


def test_preservation_unquoted_values():
    assert _data_clean("mail.example.com") == "mail.example.com"
    assert _data_clean("  10 mail.example.com\\n") == "10 mail.example.com"
''',
        "issue": {
            "title": "Quoted TXT data keeps a trailing quote",
            "description": (
                "`salt.utils.dns._data_clean()` strips surrounding quotes from record "
                "data returned by lookups. For `\"v=spf1 -all\"` the leading quote is "
                "removed but the trailing one stays, so SPF parsing fails. Unquoted "
                "data is only stripped of whitespace, as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.dns import _data_clean",
                ">>> _data_clean('\"v=spf1 -all\"')",
            ],
            "expected_behavior": "'v=spf1 -all'",
            "actual_behavior": "'v=spf1 -all\"'",
        },
        "pr": {
            "title": "Strip the closing quote in _data_clean()",
            "description": "Remove both surrounding quote characters.",
        },
    },
    # ------------------------------------------------------------------ C125
    {
        "cid": "C125",
        "family": "salt.utils.dns::srv_name",
        "source_file": "salt/utils/dns.py",
        "symbol": "srv_name",
        "context_symbols": ["srv_name"],
        "mutation_type": "wrong_operator",
        "find": "    if isinstance(svc, int) or svc.isdigit():\n",
        "replace": "    if isinstance(svc, int) and svc.isdigit():\n",
        "expected_failure": r"Failed: DID NOT RAISE <class 'ValueError'>",
        "regression_tests": ["test_regression_numeric_service_port_validated"],
        "preservation_tests": ["test_preservation_names"],
        "test_source": HDR + '''
import pytest

from salt.utils.dns import srv_name


def test_regression_numeric_service_port_validated():
    with pytest.raises(ValueError):
        srv_name("70000", "tcp", "example.com")


def test_preservation_names():
    assert srv_name("ldap", "tcp", "example.com") == "_ldap._tcp.example.com"
    assert srv_name("389", "udp", "example.com") == "_389._udp.example.com"
''',
        "issue": {
            "title": "srv_name() accepts an out-of-range numeric service",
            "description": (
                "When the service is given as a number, `salt.utils.dns.srv_name()` "
                "validates it as a port. A numeric string such as `'70000'` is accepted "
                "and produces `_70000._tcp.example.com` instead of raising ValueError. "
                "Named services and valid numeric ones produce the right record name."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.dns import srv_name",
                ">>> srv_name('70000', 'tcp', 'example.com')",
            ],
            "expected_behavior": "ValueError: Invalid port 70000",
            "actual_behavior": "'_70000._tcp.example.com'",
        },
        "pr": {
            "title": "Validate numeric string services in srv_name()",
            "description": "Integers and digit-only strings are both ports.",
        },
    },
    # ------------------------------------------------------------------ C126
    {
        "cid": "C126",
        "family": "salt.utils.namecheap::string_to_value",
        "source_file": "salt/utils/namecheap.py",
        "symbol": "string_to_value",
        "context_symbols": ["string_to_value"],
        "mutation_type": "wrong_call",
        "find": "            result = int(value)\n",
        "replace": "            result = float(value)\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert <class 'float'> is int$",
        "regression_tests": ["test_regression_integer_strings_stay_int"],
        "preservation_tests": ["test_preservation_bools_floats_strings"],
        "test_source": HDR + '''
from salt.utils.namecheap import string_to_value


def test_regression_integer_strings_stay_int():
    assert type(string_to_value("42")) is int


def test_preservation_bools_floats_strings():
    assert string_to_value("TRUE") is True
    assert string_to_value("false") is False
    assert string_to_value("1.5") == 1.5
    assert string_to_value("abc") == "abc"
    assert string_to_value("42") == 42
''',
        "issue": {
            "title": "Namecheap integer attributes come back as floats",
            "description": (
                "`salt.utils.namecheap.string_to_value('42')` returns `42.0` instead of "
                "the integer 42. Domain counts and ids from API responses become floats, "
                "which breaks formatting and use as ids. Booleans, real floats and "
                "plain strings are converted correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.namecheap import string_to_value",
                ">>> string_to_value('42')",
            ],
            "expected_behavior": "42",
            "actual_behavior": "42.0",
        },
        "pr": {
            "title": "Try int before float in string_to_value()",
            "description": "Integer strings convert to int; other numbers to float.",
        },
    },
    # ------------------------------------------------------------------ C127
    {
        "cid": "C127",
        "family": "salt.utils.namecheap::atts_to_dict",
        "source_file": "salt/utils/namecheap.py",
        "symbol": "atts_to_dict",
        "context_symbols": ["atts_to_dict"],
        "mutation_type": "missing_normalization",
        "find": "            result[key.lower()] = string_to_value(value)\n",
        "replace": "            result[key] = string_to_value(value)\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \{'IsSuccess': True, 'Count': 3\} == \{'count': 3, 'issuccess': True\}$",
        "regression_tests": ["test_regression_attribute_names_lowercased"],
        "preservation_tests": ["test_preservation_lowercase_and_empty"],
        "test_source": HDR + '''
import xml.dom.minidom

from salt.utils.namecheap import atts_to_dict


def _el(text):
    return xml.dom.minidom.parseString(text).documentElement


def test_regression_attribute_names_lowercased():
    assert atts_to_dict(_el('<r IsSuccess="true" Count="3"/>')) == {"count": 3, "issuccess": True}


def test_preservation_lowercase_and_empty():
    assert atts_to_dict(_el('<r name="example.com"/>')) == {"name": "example.com"}
    assert atts_to_dict(_el("<r/>")) == {}
''',
        "issue": {
            "title": "Namecheap response attributes keep their original case",
            "description": (
                "`salt.utils.namecheap.atts_to_dict()` converts XML attributes into a "
                "dict with lower-case keys, which the namecheap modules look up (for "
                "example `issuccess`). Attributes such as `IsSuccess` keep their "
                "original case, so those lookups fail. Values are still converted to "
                "bools and numbers."
            ),
            "steps_to_reproduce": [
                ">>> import xml.dom.minidom",
                ">>> from salt.utils.namecheap import atts_to_dict",
                ">>> atts_to_dict(xml.dom.minidom.parseString('<r IsSuccess=\"true\" Count=\"3\"/>').documentElement)",
            ],
            "expected_behavior": "{'issuccess': True, 'count': 3}",
            "actual_behavior": "{'IsSuccess': True, 'Count': 3}",
        },
        "pr": {
            "title": "Lower-case attribute names in atts_to_dict()",
            "description": "Callers look attributes up by lower-case name.",
        },
    },
    # ------------------------------------------------------------------ C128
    {
        "cid": "C128",
        "family": "salt.utils.zfs::_property_normalize_name",
        "source_file": "salt/utils/zfs.py",
        "symbol": "_property_normalize_name",
        "context_symbols": ["_property_normalize_name"],
        "mutation_type": "off_by_one",
        "find": '        name = name[: name.index("@") + 1]\n',
        "replace": '        name = name[: name.index("@")]\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert 'userquota' == 'userquota@'$",
        "regression_tests": ["test_regression_user_property_keeps_at_sign"],
        "preservation_tests": ["test_preservation_plain_names"],
        "test_source": HDR + '''
from salt.utils.zfs import _property_normalize_name


def test_regression_user_property_keeps_at_sign():
    assert _property_normalize_name("userquota@bob") == "userquota@"


def test_preservation_plain_names():
    assert _property_normalize_name("compression") == "compression"
    assert _property_normalize_name("used") == "used"
''',
        "issue": {
            "title": "zfs per-user property names lose their '@'",
            "description": (
                "`salt.utils.zfs._property_normalize_name('userquota@bob')` "
                "normalizes per-user properties to their generic name, which in the "
                "property table is `userquota@`. The result is `userquota`, which is "
                "not found, so the property's type is unknown. Plain property names "
                "are returned unchanged."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.zfs import _property_normalize_name",
                ">>> _property_normalize_name('userquota@bob')",
            ],
            "expected_behavior": "'userquota@'",
            "actual_behavior": "'userquota'",
        },
        "pr": {
            "title": "Keep the '@' in normalized zfs property names",
            "description": "Generic per-user property names end in '@'.",
        },
    },
    # ------------------------------------------------------------------ C129
    {
        "cid": "C129",
        "family": "salt.utils.zfs::to_bool",
        "source_file": "salt/utils/zfs.py",
        "symbol": "to_bool",
        "context_symbols": ["to_bool"],
        "mutation_type": "swapped_operands",
        "find": '        value = "on" if value else "off"\n',
        "replace": '        value = "off" if value else "on"\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert 'off' == 'on'$",
        "regression_tests": ["test_regression_true_is_on"],
        "preservation_tests": ["test_preservation_none_and_other_values"],
        "test_source": HDR + '''
from salt.utils.zfs import to_bool


def test_regression_true_is_on():
    assert to_bool(True) == "on"
    assert to_bool("yes") == "on"
    assert to_bool(False) == "off"


def test_preservation_none_and_other_values():
    assert to_bool(None) == "none"
    assert to_bool("none") == "none"
    assert to_bool("lz4") == "lz4"
''',
        "issue": {
            "title": "zfs to_bool() maps True to 'off'",
            "description": (
                "`salt.utils.zfs.to_bool(True)` returns `'off'` and `to_bool(False)` "
                "returns `'on'`, so enabling a boolean zfs property disables it. "
                "`None` and non-boolean values are passed through as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.zfs import to_bool",
                ">>> to_bool(True), to_bool(False)",
            ],
            "expected_behavior": "('on', 'off')",
            "actual_behavior": "('off', 'on')",
        },
        "pr": {
            "title": "Fix on/off mapping in zfs to_bool()",
            "description": "True maps to 'on' and False to 'off'.",
        },
    },
    # ------------------------------------------------------------------ C130
    {
        "cid": "C130",
        "family": "salt.utils.zfs::_property_detect_type",
        "source_file": "salt/utils/zfs.py",
        "symbol": "_property_detect_type",
        "context_symbols": ["_property_detect_type"],
        "mutation_type": "wrong_return",
        "find": '        value_type = "bool_alt"\n',
        "replace": '        value_type = "bool"\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert 'bool' == 'bool_alt'$",
        "regression_tests": ["test_regression_yes_no_properties"],
        "preservation_tests": ["test_preservation_other_types"],
        "test_source": HDR + '''
from salt.utils.zfs import _property_detect_type


def test_regression_yes_no_properties():
    assert _property_detect_type("readonly", "yes | no") == "bool_alt"


def test_preservation_other_types():
    assert _property_detect_type("atime", "on | off") == "bool"
    assert _property_detect_type("quota", "<size> | none") == "size"
    assert _property_detect_type("copies", "1 | 2 | 3") == "numeric"
    assert _property_detect_type("mountpoint", "<path> | legacy | none") == "str"
''',
        "issue": {
            "title": "zfs yes/no properties are treated as on/off",
            "description": (
                "`salt.utils.zfs._property_detect_type()` classifies a property from "
                "the value list printed by `zfs get`. Properties listed as `yes | no` "
                "are classified as on/off booleans, so they are written back as "
                "`on`/`off`, which zfs rejects. Other types are detected correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.zfs import _property_detect_type",
                ">>> _property_detect_type('readonly', 'yes | no')",
            ],
            "expected_behavior": "'bool_alt'",
            "actual_behavior": "'bool'",
        },
        "pr": {
            "title": "Detect yes/no zfs properties as bool_alt",
            "description": "yes/no and on/off booleans are serialized differently.",
        },
    },
]
