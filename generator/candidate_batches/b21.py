"""Batch 21: C201-C210 (pure helpers in salt/states)."""

from generator.candidate_batches import HDR

CANDIDATES = [
    # ------------------------------------------------------------------ C201
    {
        "cid": "C201",
        "family": "salt.states.cabal::_parse_pkg_string",
        "source_file": "salt/states/cabal.py",
        "symbol": "_parse_pkg_string",
        "context_symbols": ["_parse_pkg_string"],
        "mutation_type": "missing_normalization",
        "find": "    return (pkg_name.strip(), separator, pkg_ver.strip())\n",
        "replace": "    return (pkg_name, separator, pkg_ver.strip())\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \(' foo', '-', '1\.0'\) == \('foo', '-', '1\.0'\)$",
        "regression_tests": ["test_regression_leading_whitespace"],
        "preservation_tests": ["test_preservation_plain_names"],
        "test_source": HDR + '''
from salt.states.cabal import _parse_pkg_string


def test_regression_leading_whitespace():
    assert _parse_pkg_string(" foo-1.0") == ("foo", "-", "1.0")


def test_preservation_plain_names():
    assert _parse_pkg_string("foo-1.0") == ("foo", "-", "1.0")
    assert _parse_pkg_string("foo") == ("foo", "", "")
    assert _parse_pkg_string("foo- 2.1 ") == ("foo", "-", "2.1")
''',
        "issue": {
            "title": "cabal.installed keeps leading spaces in package names",
            "description": (
                "`salt.states.cabal._parse_pkg_string(' foo-1.0')` splits a package "
                "spec into name, separator and version. The name keeps its leading "
                "space (`' foo'`), so the installed-package check does not match "
                "it. Surrounding whitespace in the version is removed correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.cabal import _parse_pkg_string",
                ">>> _parse_pkg_string(' foo-1.0')",
            ],
            "expected_behavior": "('foo', '-', '1.0')",
            "actual_behavior": "(' foo', '-', '1.0')",
        },
        "pr": {
            "title": "Strip the package name in _parse_pkg_string()",
            "description": "Trim both the name and the version.",
        },
    },
    # ------------------------------------------------------------------ C202
    {
        "cid": "C202",
        "family": "salt.states.firewalld::_parse_forward",
        "source_file": "salt/states/firewalld.py",
        "symbol": "_parse_forward",
        "context_symbols": ["_parse_forward"],
        "mutation_type": "boundary_condition",
        "find": '    if len(mapping.split(":")) > 3:\n',
        "replace": '    if len(mapping.split(":")) >= 3:\n',
        "expected_failure": r"ValueError: not enough values to unpack \(expected 4, got 3\)",
        "regression_tests": ["test_regression_three_part_mapping"],
        "preservation_tests": ["test_preservation_mapping_with_destination"],
        "test_source": HDR + '''
from salt.states.firewalld import _parse_forward


def _fields(m):
    return (m.srcport, m.destport, m.protocol, m.destaddr)


def test_regression_three_part_mapping():
    assert _fields(_parse_forward("80:8080:tcp")) == ("80", "8080", "tcp", "")


def test_preservation_mapping_with_destination():
    assert _fields(_parse_forward("80:8080:tcp:10.0.0.5")) == ("80", "8080", "tcp", "10.0.0.5")
''',
        "issue": {
            "title": "firewalld port_fwd without a destination address fails",
            "description": (
                "`salt.states.firewalld._parse_forward()` accepts "
                "`from_port:to_port:protocol[:destination]`. A mapping without the "
                "optional destination, such as `80:8080:tcp`, raises `ValueError: "
                "not enough values to unpack (expected 4, got 3)`. Mappings with a "
                "destination address are parsed correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.firewalld import _parse_forward",
                ">>> _parse_forward('80:8080:tcp')",
            ],
            "expected_behavior": "A mapping with srcport '80', destport '8080', protocol 'tcp' and an empty destaddr.",
            "actual_behavior": "ValueError: not enough values to unpack (expected 4, got 3)",
        },
        "pr": {
            "title": "Treat the destination as optional in _parse_forward()",
            "description": "Only four-part mappings carry a destination.",
        },
    },
    # ------------------------------------------------------------------ C203
    {
        "cid": "C203",
        "family": "salt.states.grains::make_hashable",
        "source_file": "salt/states/grains.py",
        "symbol": "make_hashable",
        "context_symbols": ["make_hashable"],
        "mutation_type": "missing_argument",
        "find": "            make_hashable(sublist, result)\n",
        "replace": "            make_hashable(sublist)\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \[\['a'\]\] == \[\['a'\], \['b'\]\]$",
        "regression_tests": ["test_regression_nested_lists"],
        "preservation_tests": ["test_preservation_flat_list"],
        "test_source": HDR + '''
from salt.states.grains import make_hashable


def test_regression_nested_lists():
    result = make_hashable([{"a": 1}, [{"b": 2}]])
    assert sorted(sorted(item) for item in result) == [["a"], ["b"]]


def test_preservation_flat_list():
    assert make_hashable([{"a": 1}, {"b": 2}]) == {frozenset({"a"}), frozenset({"b"})}
    assert make_hashable([]) == set()
''',
        "issue": {
            "title": "grains.list_present ignores items in nested list grains",
            "description": (
                "`salt.states.grains.make_hashable()` is documented as recursive so "
                "that list grains containing sublists can be compared. A grain like "
                "`[{'a': 1}, [{'b': 2}]]` loses the items of the sublist: the "
                "result only holds `frozenset({'a'})`. Flat lists of dicts work."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.grains import make_hashable",
                ">>> make_hashable([{'a': 1}, [{'b': 2}]])",
            ],
            "expected_behavior": "{frozenset({'a'}), frozenset({'b'})}",
            "actual_behavior": "{frozenset({'a'})}",
        },
        "pr": {
            "title": "Recurse into sublists in make_hashable()",
            "description": "Collect the items of sublists into the same result set.",
        },
    },
    # ------------------------------------------------------------------ C204
    {
        "cid": "C204",
        "family": "salt.states.influxdb_retention_policy::convert_duration",
        "source_file": "salt/states/influxdb_retention_policy.py",
        "symbol": "convert_duration",
        "context_symbols": ["convert_duration"],
        "mutation_type": "wrong_constant",
        "find": "        hours = int(days[0]) * 24\n",
        "replace": "        hours = int(days[0]) * 7\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert '14h0m0s' == '48h0m0s'$",
        "regression_tests": ["test_regression_days"],
        "preservation_tests": ["test_preservation_weeks"],
        "test_source": HDR + '''
from salt.states.influxdb_retention_policy import convert_duration


def test_regression_days():
    assert convert_duration("2d") == "48h0m0s"


def test_preservation_weeks():
    assert convert_duration("1w") == "168h0m0s"
    assert convert_duration("3w") == "504h0m0s"
''',
        "issue": {
            "title": "InfluxDB retention policy durations in days are too short",
            "description": (
                "`salt.states.influxdb_retention_policy.convert_duration('2d')` "
                "returns `'14h0m0s'`, so a two-day retention policy is compared "
                "against 14 hours and is recreated on each run. Durations in "
                "weeks are converted correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.influxdb_retention_policy import convert_duration",
                ">>> convert_duration('2d')",
            ],
            "expected_behavior": "'48h0m0s'",
            "actual_behavior": "'14h0m0s'",
        },
        "pr": {
            "title": "Use 24 hours per day in convert_duration()",
            "description": "Fix the day multiplier.",
        },
    },
    # ------------------------------------------------------------------ C205
    {
        "cid": "C205",
        "family": "salt.states.lvm::_convert_to_mb",
        "source_file": "salt/states/lvm.py",
        "symbol": "_convert_to_mb",
        "context_symbols": ["_convert_to_mb"],
        "mutation_type": "wrong_constant",
        "find": "        target_size = size * 1024\n",
        "replace": "        target_size = size * 1000\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 2000 == 2048$",
        "regression_tests": ["test_regression_gigabytes"],
        "preservation_tests": ["test_preservation_other_units"],
        "test_source": HDR + '''
import pytest

import salt.exceptions
from salt.states.lvm import _convert_to_mb


def test_regression_gigabytes():
    assert _convert_to_mb("2G") == 2048


def test_preservation_other_units():
    assert _convert_to_mb("100") == 100
    assert _convert_to_mb("512mb") == 512
    assert _convert_to_mb("1T") == 1048576
    assert _convert_to_mb("4096s") == 2
    with pytest.raises(salt.exceptions.ArgumentValueError):
        _convert_to_mb("10x")
''',
        "issue": {
            "title": "lvm.lv_present converts gigabytes with a factor of 1000",
            "description": (
                "`salt.states.lvm._convert_to_mb('2G')` returns 2000 MiB instead of "
                "2048, so a 2G logical volume is reported as needing a "
                "resize on each run. Megabytes, terabytes, sectors and invalid units are "
                "handled correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.lvm import _convert_to_mb",
                ">>> _convert_to_mb('2G')",
            ],
            "expected_behavior": "2048",
            "actual_behavior": "2000",
        },
        "pr": {
            "title": "Use 1024 MiB per GiB in _convert_to_mb()",
            "description": "LVM sizes are binary units.",
        },
    },
    # ------------------------------------------------------------------ C206
    {
        "cid": "C206",
        "family": "salt.states.makeconf::_make_set",
        "source_file": "salt/states/makeconf.py",
        "symbol": "_make_set",
        "context_symbols": ["_make_set"],
        "mutation_type": "wrong_call",
        "find": "            var = var.split()\n",
        "replace": "            var = [var]\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \['-O2 -pipe'\] == \['-O2', '-pipe'\]$",
        "regression_tests": ["test_regression_string_split_into_words"],
        "preservation_tests": ["test_preservation_none_lists_and_tuples"],
        "test_source": HDR + '''
from salt.states.makeconf import _make_set


def test_regression_string_split_into_words():
    assert sorted(_make_set("-O2 -pipe")) == ["-O2", "-pipe"]


def test_preservation_none_lists_and_tuples():
    assert _make_set(None) == set()
    assert sorted(_make_set(["b", "a", "a"])) == ["a", "b"]
    assert sorted(_make_set(("x", "y"))) == ["x", "y"]
''',
        "issue": {
            "title": "makeconf compares space-separated values as one item",
            "description": (
                "`salt.states.makeconf._make_set('-O2 -pipe')` returns a set with "
                "the single item `'-O2 -pipe'`, so `makeconf.present` reports "
                "changes when only the order of flags differs. Lists, tuples and "
                "None are converted correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.makeconf import _make_set",
                ">>> sorted(_make_set('-O2 -pipe'))",
            ],
            "expected_behavior": "['-O2', '-pipe']",
            "actual_behavior": "['-O2 -pipe']",
        },
        "pr": {
            "title": "Split strings into words in _make_set()",
            "description": "make.conf values are whitespace-separated lists.",
        },
    },
    # ------------------------------------------------------------------ C207
    {
        "cid": "C207",
        "family": "salt.states.mount::_size_convert",
        "source_file": "salt/states/mount.py",
        "symbol": "_size_convert",
        "context_symbols": ["_size_convert"],
        "mutation_type": "wrong_constant",
        "find": "        converted_size = int(converted_size) * 1024\n",
        "replace": "        converted_size = int(converted_size) * 1000\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 2000 == 2048$",
        "regression_tests": ["test_regression_megabytes"],
        "preservation_tests": ["test_preservation_kilobytes_and_gigabytes"],
        "test_source": HDR + '''
import re

from salt.states.mount import _size_convert

SIZE = re.compile(r"(?P<size_value>[0-9]+)(?P<size_unit>k|m|g)")


def test_regression_megabytes():
    assert _size_convert(SIZE.match("2m")) == 2048


def test_preservation_kilobytes_and_gigabytes():
    assert _size_convert(SIZE.match("512k")) == 512
    assert _size_convert(SIZE.match("1g")) == 1048576
''',
        "issue": {
            "title": "mount.mounted compares tmpfs sizes in megabytes wrongly",
            "description": (
                "`salt.states.mount._size_convert()` converts a mount option size "
                "to kilobytes. `size=2m` becomes 2000 instead of 2048, so a tmpfs "
                "mounted with `size=2m` is remounted on each run. Sizes in k and "
                "g are converted correctly."
            ),
            "steps_to_reproduce": [
                ">>> import re",
                ">>> from salt.states.mount import _size_convert",
                ">>> _size_convert(re.match(r'(?P<size_value>[0-9]+)(?P<size_unit>k|m|g)', '2m'))",
            ],
            "expected_behavior": "2048",
            "actual_behavior": "2000",
        },
        "pr": {
            "title": "Use 1024 KiB per MiB in _size_convert()",
            "description": "Mount sizes are binary units.",
        },
    },
    # ------------------------------------------------------------------ C208
    {
        "cid": "C208",
        "family": "salt.states.pkg::_get_comparison_spec",
        "source_file": "salt/states/pkg.py",
        "symbol": "_get_comparison_spec",
        "context_symbols": ["_get_comparison_spec"],
        "mutation_type": "missing_case",
        "find": '    if oper in ("=", ""):\n',
        "replace": '    if oper == "=":\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert \('', '1\.2\.3'\) == \('==', '1\.2\.3'\)$",
        "regression_tests": ["test_regression_bare_version_means_equals"],
        "preservation_tests": ["test_preservation_explicit_operators"],
        "test_source": HDR + '''
from salt.states.pkg import _get_comparison_spec


def test_regression_bare_version_means_equals():
    assert _get_comparison_spec("1.2.3") == ("==", "1.2.3")


def test_preservation_explicit_operators():
    assert _get_comparison_spec(">=1.0") == (">=", "1.0")
    assert _get_comparison_spec("=2.0") == ("==", "2.0")
    assert _get_comparison_spec(" <3 ") == ("<", "3")
''',
        "issue": {
            "title": "pkg.installed version without an operator gets an empty operator",
            "description": (
                "`salt.states.pkg._get_comparison_spec('1.2.3')` returns "
                "`('', '1.2.3')`, although its docstring says a version without a "
                "comparison operator is an equals comparison. Explicit operators, "
                "including a single `=`, are handled correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.pkg import _get_comparison_spec",
                ">>> _get_comparison_spec('1.2.3')",
            ],
            "expected_behavior": "('==', '1.2.3')",
            "actual_behavior": "('', '1.2.3')",
        },
        "pr": {
            "title": "Default to == when no operator is given",
            "description": "An empty operator means equality, like '='.",
        },
    },
    # ------------------------------------------------------------------ C209
    {
        "cid": "C209",
        "family": "salt.states.pkg::_parse_version_string",
        "source_file": "salt/states/pkg.py",
        "symbol": "_parse_version_string",
        "context_symbols": ["_parse_version_string"],
        "mutation_type": "wrong_constant",
        "find": '    for version_condition in version_conditions_string.split(","):\n',
        "replace": '    for version_condition in version_conditions_string.split(";"):\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert \[\('==', '>=1\.0,<2\.0'\)\] == \[\('>=', '1\.0'\), \('<', '2\.0'\)\]$",
        "regression_tests": ["test_regression_multiple_conditions"],
        "preservation_tests": ["test_preservation_single_and_empty"],
        "test_source": HDR + '''
from salt.states.pkg import _parse_version_string


def test_regression_multiple_conditions():
    assert _parse_version_string(">=1.0,<2.0") == [(">=", "1.0"), ("<", "2.0")]


def test_preservation_single_and_empty():
    assert _parse_version_string("") == []
    assert _parse_version_string("  ") == []
    assert _parse_version_string(">=1.0") == [(">=", "1.0")]
''',
        "issue": {
            "title": "pkg.installed treats '>=1.0,<2.0' as one condition",
            "description": (
                "`salt.states.pkg._parse_version_string('>=1.0,<2.0')` returns a "
                "single condition `('==', '>=1.0,<2.0')` instead of two, so version "
                "ranges are not honoured. Single conditions and empty strings are "
                "parsed correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.pkg import _parse_version_string",
                ">>> _parse_version_string('>=1.0,<2.0')",
            ],
            "expected_behavior": "[('>=', '1.0'), ('<', '2.0')]",
            "actual_behavior": "[('==', '>=1.0,<2.0')]",
        },
        "pr": {
            "title": "Split version conditions on commas",
            "description": "Conditions in a version string are comma-separated.",
        },
    },
    # ------------------------------------------------------------------ C210
    {
        "cid": "C210",
        "family": "salt.states.git::_revs_equal",
        "source_file": "salt/states/git.py",
        "symbol": "_revs_equal",
        "context_symbols": ["_revs_equal"],
        "mutation_type": "swapped_operands",
        "find": "        return rev1.startswith(rev2)\n",
        "replace": "        return rev2.startswith(rev1)\n",
        "expected_failure": r"where False = _revs_equal\('a1b2c3d4e5f60718293a4b5c6d7e8f9012345678', 'a1b2c3d', 'sha1'\)",
        "regression_tests": ["test_regression_short_sha_matches"],
        "preservation_tests": ["test_preservation_none_and_branch_names"],
        "test_source": HDR + '''
from salt.states.git import _revs_equal


def test_regression_short_sha_matches():
    assert _revs_equal("a1b2c3d4e5f60718293a4b5c6d7e8f9012345678", "a1b2c3d", "sha1")


def test_preservation_none_and_branch_names():
    assert _revs_equal(None, None, "sha1")
    assert not _revs_equal(None, "a1b2c3d", "sha1")
    assert _revs_equal("main", "main", "branch")
    assert not _revs_equal("main", "dev", "branch")
''',
        "issue": {
            "title": "git.latest does not match a short SHA against the full SHA",
            "description": (
                "`salt.states.git._revs_equal(full_sha, short_sha, 'sha1')` should "
                "accept a short SHA1 that is a prefix of the full one, as its "
                "docstring explains. It returns False, so `git.latest` with a short "
                "`rev` reports changes on each run. None handling and non-SHA "
                "comparisons are correct."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.git import _revs_equal",
                ">>> _revs_equal('a1b2c3d4e5f60718293a4b5c6d7e8f9012345678', 'a1b2c3d', 'sha1')",
            ],
            "expected_behavior": "True",
            "actual_behavior": "False",
        },
        "pr": {
            "title": "Compare the full SHA against the short SHA prefix",
            "description": "The second argument is the short revision.",
        },
    },
]
