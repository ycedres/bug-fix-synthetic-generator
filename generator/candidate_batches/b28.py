"""Batch 28: C271-C280, second mutations of functions from batches 21-27.

Same family as the first mutation, so each record lands in that family's split.
"""

from generator.candidate_batches import HDR

CANDIDATES = [
    # ------------------------------------------------------------------ C271
    {
        "cid": "C271",
        "family": "salt.states.lvm::_convert_to_mb",
        "source_file": "salt/states/lvm.py",
        "symbol": "_convert_to_mb",
        "context_symbols": ["_convert_to_mb"],
        "mutation_type": "wrong_constant",
        "find": "        target_size = size / 2048\n",
        "replace": "        target_size = size / 1024\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 4\.0 == 2\.0$",
        "regression_tests": ["test_regression_sectors"],
        "preservation_tests": ["test_preservation_other_units"],
        "test_source": HDR + '''
from salt.states.lvm import _convert_to_mb


def test_regression_sectors():
    assert _convert_to_mb("4096s") == 2.0


def test_preservation_other_units():
    assert _convert_to_mb("10g") == 10240
    assert _convert_to_mb(500) == 500
    assert _convert_to_mb("1t") == 1048576
''',
        "issue": {
            "title": "lvm.lv_present doubles sizes given in sectors",
            "description": (
                "`salt.states.lvm._convert_to_mb('4096s')` returns 4.0. 4096 "
                "sectors of 512 bytes are 2 MiB, so the state compares against "
                "the wrong size and tries to resize the volume. Sizes in M, G and "
                "T, and plain numbers, are converted correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.lvm import _convert_to_mb",
                ">>> _convert_to_mb('4096s')",
            ],
            "expected_behavior": "2.0",
            "actual_behavior": "4.0",
        },
        "pr": {
            "title": "Fix sector conversion in lvm._convert_to_mb()",
            "description": "A sector is 512 bytes.",
        },
    },
    # ------------------------------------------------------------------ C272
    {
        "cid": "C272",
        "family": "salt.states.mount::_size_convert",
        "source_file": "salt/states/mount.py",
        "symbol": "_size_convert",
        "context_symbols": ["_size_convert"],
        "mutation_type": "wrong_constant",
        "find": "        converted_size = int(converted_size) * 1024 * 1024\n",
        "replace": "        converted_size = int(converted_size) * 1024\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 2048 == 2097152$",
        "regression_tests": ["test_regression_gigabytes"],
        "preservation_tests": ["test_preservation_k_and_m"],
        "test_source": HDR + '''
import re

from salt.states.mount import _size_convert

SIZE = re.compile(r"(?P<size_value>[0-9]+)(?P<size_unit>k|m|g)")


def test_regression_gigabytes():
    assert _size_convert(SIZE.match("2g")) == 2097152


def test_preservation_k_and_m():
    assert _size_convert(SIZE.match("512k")) == 512
    assert _size_convert(SIZE.match("2m")) == 2048
''',
        "issue": {
            "title": "mount.mounted treats a 2g tmpfs size as 2m",
            "description": (
                "`salt.states.mount._size_convert()` converts mount size options to "
                "kilobytes. `2g` becomes 2048, the same as `2m`, so a tmpfs mounted "
                "with `size=2g` is seen as different from the configured size and "
                "remounted. `k` and `m` sizes are converted correctly."
            ),
            "steps_to_reproduce": [
                ">>> import re",
                ">>> from salt.states.mount import _size_convert",
                ">>> _size_convert(re.match(r'(?P<size_value>[0-9]+)(?P<size_unit>k|m|g)', '2g'))",
            ],
            "expected_behavior": "2097152",
            "actual_behavior": "2048",
        },
        "pr": {
            "title": "Convert gigabytes to kilobytes correctly",
            "description": "A gigabyte is 1024 * 1024 kilobytes.",
        },
    },
    # ------------------------------------------------------------------ C273
    {
        "cid": "C273",
        "family": "salt.returners.elasticsearch_return::_convert_keys",
        "source_file": "salt/returners/elasticsearch_return.py",
        "symbol": "_convert_keys",
        "context_symbols": ["_convert_keys"],
        "mutation_type": "missing_recursion",
        "find": "            new_data.append(_convert_keys(item))\n",
        "replace": "            new_data.append(item)\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \{'changes': \[\{'pkg\.installed': 'nginx'\}\]\} == \{'changes': \[\{'_orig_key': 'pkg\.installed', 'pkg_installed': 'nginx'\}\]\}$",
        "regression_tests": ["test_regression_dicts_in_lists"],
        "preservation_tests": ["test_preservation_nested_dicts_and_scalars"],
        "test_source": HDR + '''
from salt.returners.elasticsearch_return import _convert_keys


def test_regression_dicts_in_lists():
    assert _convert_keys({"changes": [{"pkg.installed": "nginx"}]}) == {
        "changes": [{"_orig_key": "pkg.installed", "pkg_installed": "nginx"}]
    }


def test_preservation_nested_dicts_and_scalars():
    assert _convert_keys({"a": {"b.c": 1}}) == {"a": {"_orig_key": "b.c", "b_c": 1}}
    assert _convert_keys([1, "x"]) == [1, "x"]
    assert _convert_keys(5) == 5
''',
        "issue": {
            "title": "Elasticsearch returner rejects dotted keys inside lists",
            "description": (
                "`salt.returners.elasticsearch_return._convert_keys()` replaces "
                "dots in keys because Elasticsearch interprets them as object "
                "paths. Keys in dicts that are elements of a list keep their dots, "
                "so documents such as `{'changes': [{'pkg.installed': 'nginx'}]}` "
                "are rejected by the index mapping. Nested dicts are converted "
                "correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.returners.elasticsearch_return import _convert_keys",
                ">>> _convert_keys({'changes': [{'pkg.installed': 'nginx'}]})",
            ],
            "expected_behavior": "{'changes': [{'_orig_key': 'pkg.installed', 'pkg_installed': 'nginx'}]}",
            "actual_behavior": "{'changes': [{'pkg.installed': 'nginx'}]}",
        },
        "pr": {
            "title": "Convert keys of dicts inside lists",
            "description": "Process list items recursively.",
        },
    },
    # ------------------------------------------------------------------ C274
    {
        "cid": "C274",
        "family": "salt.returners.highstate_return::_dict_to_name_value",
        "source_file": "salt/returners/highstate_return.py",
        "symbol": "_dict_to_name_value",
        "context_symbols": ["_dict_to_name_value"],
        "mutation_type": "missing_recursion",
        "find": "                result.append({name: _dict_to_name_value(value)})\n",
        "replace": "                result.append({name: value})\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \[\{'pkg': \{'z': 1, 'a': 2\}\}\] == \[\{'pkg': \[\{'a': 2\}, \{'z': 1\}\]\}\]$",
        "regression_tests": ["test_regression_nested_dict_converted"],
        "preservation_tests": ["test_preservation_flat_and_scalar"],
        "test_source": HDR + '''
from salt.returners.highstate_return import _dict_to_name_value


def test_regression_nested_dict_converted():
    assert _dict_to_name_value({"pkg": {"z": 1, "a": 2}}) == [{"pkg": [{"a": 2}, {"z": 1}]}]


def test_preservation_flat_and_scalar():
    assert _dict_to_name_value({"b": 1, "a": 2}) == [{"a": 2}, {"b": 1}]
    assert _dict_to_name_value("text") == "text"
''',
        "issue": {
            "title": "highstate returner leaves nested results unordered",
            "description": (
                "`salt.returners.highstate_return._dict_to_name_value()` converts a "
                "dict into a list of single-item dicts sorted by name, so the HTML "
                "report has a stable order. Nested dicts are returned unchanged "
                "instead of being converted, so their keys appear in arbitrary "
                "order. Flat dicts and scalars are handled correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.returners.highstate_return import _dict_to_name_value",
                ">>> _dict_to_name_value({'pkg': {'z': 1, 'a': 2}})",
            ],
            "expected_behavior": "[{'pkg': [{'a': 2}, {'z': 1}]}]",
            "actual_behavior": "[{'pkg': {'z': 1, 'a': 2}}]",
        },
        "pr": {
            "title": "Convert nested dicts in _dict_to_name_value()",
            "description": "Apply the conversion to nested values too.",
        },
    },
    # ------------------------------------------------------------------ C275
    {
        "cid": "C275",
        "family": "salt.states.firewalld::_parse_forward",
        "source_file": "salt/states/firewalld.py",
        "symbol": "_parse_forward",
        "context_symbols": ["_parse_forward"],
        "mutation_type": "wrong_order",
        "find": "    return ForwardingMapping(srcport, destport, protocol, destaddr)\n",
        "replace": "    return ForwardingMapping(destport, srcport, protocol, destaddr)\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \('2222', '22'\) == \('22', '2222'\)$",
        "regression_tests": ["test_regression_port_order"],
        "preservation_tests": ["test_preservation_same_ports"],
        "test_source": HDR + '''
from salt.states.firewalld import _parse_forward


def test_regression_port_order():
    fwd = _parse_forward("22:2222:tcp")
    assert (fwd.srcport, fwd.destport) == ("22", "2222")


def test_preservation_same_ports():
    fwd = _parse_forward("80:80:tcp:10.0.0.5")
    assert (fwd.srcport, fwd.destport, fwd.protocol, fwd.destaddr) == ("80", "80", "tcp", "10.0.0.5")
    assert _parse_forward("53:53:udp").destaddr == ""
''',
        "issue": {
            "title": "firewalld.present swaps source and destination ports",
            "description": (
                "Port forwards are written as `from_port:to_port:protocol[:destination]`. "
                "`salt.states.firewalld._parse_forward('22:2222:tcp')` returns a "
                "mapping with source port 2222 and destination port 22, so the "
                "forward goes the wrong way. Mappings with equal ports, protocols "
                "and destination addresses are parsed correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.firewalld import _parse_forward",
                ">>> f = _parse_forward('22:2222:tcp')",
                ">>> f.srcport, f.destport",
            ],
            "expected_behavior": "('22', '2222')",
            "actual_behavior": "('2222', '22')",
        },
        "pr": {
            "title": "Keep port order in _parse_forward()",
            "description": "The first field is the source port.",
        },
    },
    # ------------------------------------------------------------------ C276
    {
        "cid": "C276",
        "family": "salt.modules.zonecfg::_parse_value",
        "source_file": "salt/modules/zonecfg.py",
        "symbol": "_parse_value",
        "context_symbols": ["_parse_value"],
        "mutation_type": "missing_statement",
        "max_changed_lines": 2,
        "find": (
            "                if '\"' in pair[1]:\n"
            "                    pair[1] = pair[1].replace('\"', \"\")\n"
        ),
        "replace": "",
        "expected_failure": r"""^E\s+(AssertionError: )?assert \{'comment': '"web tier"', 'name': 'net0'\} == \{'comment': 'web tier', 'name': 'net0'\}$""",
        "regression_tests": ["test_regression_quoted_value_in_dict"],
        "preservation_tests": ["test_preservation_unquoted_and_scalar"],
        "test_source": HDR + '''
from salt.modules.zonecfg import _parse_value


def test_regression_quoted_value_in_dict():
    assert _parse_value('(comment="web tier",name=net0)') == {"comment": "web tier", "name": "net0"}


def test_preservation_unquoted_and_scalar():
    assert _parse_value("(name=net0,mtu=1500)") == {"name": "net0", "mtu": 1500}
    assert _parse_value('"web tier"') == "web tier"
''',
        "issue": {
            "title": "zonecfg resource values keep their quotes",
            "description": (
                "`salt.modules.zonecfg._parse_value('(comment=\"web tier\",name=net0)')` "
                "returns the comment as `'\"web tier\"'`, with the quotes, so the "
                "value does not match the state data. Quoted scalar values and "
                "unquoted resource values are parsed correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.zonecfg import _parse_value",
                ">>> _parse_value('(comment=\"web tier\",name=net0)')",
            ],
            "expected_behavior": "{'comment': 'web tier', 'name': 'net0'}",
            "actual_behavior": "{'comment': '\"web tier\"', 'name': 'net0'}",
        },
        "pr": {
            "title": "Remove quotes from zonecfg resource values",
            "description": "Treat quoted values inside () the same as scalars.",
        },
    },
    # ------------------------------------------------------------------ C277
    {
        "cid": "C277",
        "family": "salt.states.disk::_validate_int",
        "source_file": "salt/states/disk.py",
        "symbol": "_validate_int",
        "context_symbols": ["_validate_int"],
        "mutation_type": "wrong_argument",
        "find": '            value = value.strip(" " + strip)\n',
        "replace": '            value = value.strip(" ")\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert \('50%', 'percent must be an integer '\) == \(50, ''\)$",
        "regression_tests": ["test_regression_unit_stripped"],
        "preservation_tests": ["test_preservation_plain_values"],
        "test_source": HDR + '''
from salt.states.disk import _validate_int


def test_regression_unit_stripped():
    assert _validate_int("percent", "50%", (0, 100)) == (50, "")


def test_preservation_plain_values():
    assert _validate_int("percent", " 50 ", (0, 100)) == (50, "")
    assert _validate_int("percent", 75, (0, 100)) == (75, "")
    assert _validate_int("percent", "abc", (0, 100))[1] == "percent must be an integer "
''',
        "issue": {
            "title": "disk.status rejects thresholds written with a percent sign",
            "description": (
                "`salt.states.disk._validate_int('percent', '50%', (0, 100))` "
                "reports `percent must be an integer`, although the docstring says "
                "the supplied unit characters are stripped. Plain numbers, with or "
                "without surrounding spaces, are accepted."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.disk import _validate_int",
                ">>> _validate_int('percent', '50%', (0, 100))",
            ],
            "expected_behavior": "(50, '')",
            "actual_behavior": "('50%', 'percent must be an integer ')",
        },
        "pr": {
            "title": "Strip unit characters in disk._validate_int()",
            "description": "Remove the unit before converting to int.",
        },
    },
    # ------------------------------------------------------------------ C278
    {
        "cid": "C278",
        "family": "salt.states.rsync::_get_changes",
        "source_file": "salt/states/rsync.py",
        "symbol": "_get_changes",
        "context_symbols": ["_get_changes"],
        "mutation_type": "off_by_one",
        "find": '    for line in rsync_out.split("\\n\\n")[0].split("\\n")[1:]:\n',
        "replace": '    for line in rsync_out.split("\\n\\n")[0].split("\\n"):\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert 'building file list \.\.\. done' == 'N/A'$",
        "regression_tests": ["test_regression_header_not_a_copied_file"],
        "preservation_tests": ["test_preservation_deleted_files"],
        "test_source": HDR + '''
from salt.states.rsync import _get_changes


def test_regression_header_not_a_copied_file():
    ret = _get_changes("building file list ... done\\n\\nsent 10 bytes  received 2 bytes")
    assert ret["copied"] == "N/A"


def test_preservation_deleted_files():
    out = "building file list ... done\\ndeleting a.txt\\n\\nsent 10 bytes  received 2 bytes"
    assert _get_changes(out)["deleted"] == "a.txt"
''',
        "issue": {
            "title": "rsync.synchronized reports changes when nothing was copied",
            "description": (
                "`salt.states.rsync._get_changes()` lists the header line "
                "`building file list ... done` as a copied file. A synchronisation "
                "that copied nothing is therefore reported as a change. Deleted "
                "files are reported correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.rsync import _get_changes",
                ">>> _get_changes('building file list ... done\\n\\nsent 10 bytes  received 2 bytes')['copied']",
            ],
            "expected_behavior": "'N/A'",
            "actual_behavior": "'building file list ... done'",
        },
        "pr": {
            "title": "Skip the rsync header line in _get_changes()",
            "description": "The first line of the output is not a file.",
        },
    },
    # ------------------------------------------------------------------ C279
    {
        "cid": "C279",
        "family": "salt.modules.csf::_validate_direction_and_proto",
        "source_file": "salt/modules/csf.py",
        "symbol": "_validate_direction_and_proto",
        "context_symbols": ["_validate_direction_and_proto"],
        "mutation_type": "missing_case",
        "find": '    if direction.upper() not in ["IN", "OUT", "BOTH"]:\n',
        "replace": '    if direction.upper() not in ["IN", "OUT"]:\n',
        "expected_failure": r"SaltInvocationError: You must supply a direction of in, out, or both",
        "regression_tests": ["test_regression_both_direction"],
        "preservation_tests": ["test_preservation_in_out_invalid"],
        "test_source": HDR + '''
import pytest

from salt.exceptions import SaltInvocationError
from salt.modules.csf import _validate_direction_and_proto


def test_regression_both_direction():
    assert _validate_direction_and_proto("both", "tcp") is None


def test_preservation_in_out_invalid():
    assert _validate_direction_and_proto("in", "tcp") is None
    assert _validate_direction_and_proto("OUT", "udp") is None
    with pytest.raises(SaltInvocationError):
        _validate_direction_and_proto("up", "tcp")
''',
        "issue": {
            "title": "csf rejects direction='both'",
            "description": (
                "`salt.modules.csf._validate_direction_and_proto('both', 'tcp')` "
                "raises `SaltInvocationError: You must supply a direction of in, "
                "out, or both`, so a port cannot be opened in both directions in "
                "one call. `in` and `out` are accepted and unknown directions are "
                "rejected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.csf import _validate_direction_and_proto",
                ">>> _validate_direction_and_proto('both', 'tcp')",
            ],
            "expected_behavior": "None (no exception).",
            "actual_behavior": "SaltInvocationError: You must supply a direction of in, out, or both",
        },
        "pr": {
            "title": "Accept the 'both' direction in csf",
            "description": "Match the directions listed in the error message.",
        },
    },
    # ------------------------------------------------------------------ C280
    {
        "cid": "C280",
        "family": "salt.modules.pip::_format_env_vars",
        "source_file": "salt/modules/pip.py",
        "symbol": "_format_env_vars",
        "context_symbols": ["_format_env_vars"],
        "mutation_type": "missing_conversion",
        "max_changed_lines": 2,
        "find": "                if not isinstance(key, str):\n                    key = str(key)\n",
        "replace": "",
        "expected_failure": r"^E\s+(AssertionError: )?assert \{1: 'yes'\} == \{'1': 'yes'\}$",
        "regression_tests": ["test_regression_non_string_key"],
        "preservation_tests": ["test_preservation_string_keys"],
        "test_source": HDR + '''
from salt.modules.pip import _format_env_vars


def test_regression_non_string_key():
    assert _format_env_vars({1: "yes"}) == {"1": "yes"}


def test_preservation_string_keys():
    assert _format_env_vars({"PIP_TIMEOUT": 60}) == {"PIP_TIMEOUT": "60"}
    assert _format_env_vars({}) == {}
''',
        "issue": {
            "title": "pip env_vars with a non-string name break the pip call",
            "description": (
                "`salt.modules.pip._format_env_vars({1: 'yes'})` returns "
                "`{1: 'yes'}`. Values are converted to strings but names are not, "
                "and a process environment with a non-string name makes the pip "
                "call fail. String names are handled correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.pip import _format_env_vars",
                ">>> _format_env_vars({1: 'yes'})",
            ],
            "expected_behavior": "{'1': 'yes'}",
            "actual_behavior": "{1: 'yes'}",
        },
        "pr": {
            "title": "Convert environment variable names to str",
            "description": "Names need the same conversion as values.",
        },
    },
]
