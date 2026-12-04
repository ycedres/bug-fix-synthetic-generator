"""Batch 20: C191-C200 (pure helpers in salt/modules)."""

from generator.candidate_batches import HDR

CANDIDATES = [
    # ------------------------------------------------------------------ C191
    {
        "cid": "C191",
        "family": "salt.modules.virt::_format_pci_address",
        "source_file": "salt/modules/virt.py",
        "symbol": "_format_pci_address",
        "context_symbols": ["_format_pci_address"],
        "mutation_type": "missing_normalization",
        "find": '        node.get("slot").replace("0x", ""),\n',
        "replace": '        node.get("slot"),\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert '0000:00:0x1f\.2' == '0000:00:1f\.2'$",
        "regression_tests": ["test_regression_slot_prefix_removed"],
        "preservation_tests": ["test_preservation_unprefixed_values"],
        "test_source": HDR + '''
from salt.modules.virt import _format_pci_address


def test_regression_slot_prefix_removed():
    node = {"domain": "0x0000", "bus": "0x00", "slot": "0x1f", "function": "0x2"}
    assert _format_pci_address(node) == "0000:00:1f.2"


def test_preservation_unprefixed_values():
    node = {"domain": "0000", "bus": "03", "slot": "00", "function": "0"}
    assert _format_pci_address(node) == "0000:03:00.0"
''',
        "issue": {
            "title": "virt PCI addresses keep the 0x prefix in the slot",
            "description": (
                "`salt.modules.virt._format_pci_address()` formats a libvirt PCI "
                "address node as `domain:bus:slot.function`. For "
                "`slot='0x1f'` the result is `0000:00:0x1f.2`, so host devices "
                "are not matched by address. The domain, bus and function fields "
                "are formatted correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.virt import _format_pci_address",
                ">>> _format_pci_address({'domain': '0x0000', 'bus': '0x00', 'slot': '0x1f', 'function': '0x2'})",
            ],
            "expected_behavior": "'0000:00:1f.2'",
            "actual_behavior": "'0000:00:0x1f.2'",
        },
        "pr": {
            "title": "Strip the hex prefix from the PCI slot",
            "description": "Format all four fields the same way.",
        },
    },
    # ------------------------------------------------------------------ C192
    {
        "cid": "C192",
        "family": "salt.modules.opkg::_parse_reported_packages_from_remove_output",
        "source_file": "salt/modules/opkg.py",
        "symbol": "_parse_reported_packages_from_remove_output",
        "context_symbols": ["_parse_reported_packages_from_remove_output"],
        "mutation_type": "wrong_key",
        "find": '            reported_pkgs[match.group("package")] = ""\n',
        "replace": '            reported_pkgs[match.group("target")] = ""\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert \{'': ''\} == \{'vim': '', 'nano': ''\}$",
        "regression_tests": ["test_regression_package_names_reported"],
        "preservation_tests": ["test_preservation_unrelated_output"],
        "test_source": HDR + '''
from salt.modules.opkg import _parse_reported_packages_from_remove_output


def test_regression_package_names_reported():
    out = "Removing vim (9.0) from root...\\nRemoving nano (7.2) from root...\\n"
    assert _parse_reported_packages_from_remove_output(out) == {"vim": "", "nano": ""}


def test_preservation_unrelated_output():
    assert _parse_reported_packages_from_remove_output("Nothing to remove.\\n") == {}
    assert _parse_reported_packages_from_remove_output("") == {}
''',
        "issue": {
            "title": "opkg remove --noaction does not report the removed packages",
            "description": (
                "In test mode, `pkg.remove` on opkg parses lines like "
                "`Removing vim (9.0) from root...` to list the packages that would "
                "be removed. "
                "`salt.modules.opkg._parse_reported_packages_from_remove_output()` "
                "returns `{'': ''}` for two removed packages. Output without "
                "removal lines gives an empty dict as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.opkg import _parse_reported_packages_from_remove_output",
                ">>> _parse_reported_packages_from_remove_output('Removing vim (9.0) from root...\\nRemoving nano (7.2) from root...\\n')",
            ],
            "expected_behavior": "{'vim': '', 'nano': ''}",
            "actual_behavior": "{'': ''}",
        },
        "pr": {
            "title": "Key removed packages by package name",
            "description": "Use the package group of the match.",
        },
    },
    # ------------------------------------------------------------------ C193
    {
        "cid": "C193",
        "family": "salt.modules.opkg::_convert_to_standard_attr",
        "source_file": "salt/modules/opkg.py",
        "symbol": "_convert_to_standard_attr",
        "context_symbols": ["_convert_to_standard_attr"],
        "mutation_type": "missing_normalization",
        "find": "        return attr.lower()\n",
        "replace": "        return attr\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 'Version' == 'version'$",
        "regression_tests": ["test_regression_unmapped_attr_lowercased"],
        "preservation_tests": ["test_preservation_mapped_attrs"],
        "test_source": HDR + '''
from salt.modules.opkg import _convert_to_standard_attr


def test_regression_unmapped_attr_lowercased():
    assert _convert_to_standard_attr("Version") == "version"


def test_preservation_mapped_attrs():
    assert _convert_to_standard_attr("Maintainer") == "packager"
    assert _convert_to_standard_attr("Package") == "name"
    assert _convert_to_standard_attr("status") == "status"
''',
        "issue": {
            "title": "opkg pkg.info_installed keeps capitalised attribute names",
            "description": (
                "`salt.modules.opkg._convert_to_standard_attr()` maps opkg field "
                "names to the attribute names shared by the pkg modules. Fields "
                "without a mapping, such as `Version`, are returned as `Version` "
                "instead of `version`, so `pkg.info_installed attr=version` finds "
                "nothing. Mapped fields such as `Maintainer` are converted "
                "correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.opkg import _convert_to_standard_attr",
                ">>> _convert_to_standard_attr('Version')",
            ],
            "expected_behavior": "'version'",
            "actual_behavior": "'Version'",
        },
        "pr": {
            "title": "Lower-case unmapped opkg attributes",
            "description": "Unmapped names follow the lower-case convention.",
        },
    },
    # ------------------------------------------------------------------ C194
    {
        "cid": "C194",
        "family": "salt.modules.zpool::_clean_vdev_config",
        "source_file": "salt/modules/zpool.py",
        "symbol": "_clean_vdev_config",
        "context_symbols": ["_clean_vdev_config"],
        "mutation_type": "missing_case",
        "find": '        if label not in ["state", "read", "write", "cksum"]:\n',
        "replace": '        if label not in ["state", "read", "write"]:\n',
        "expected_failure": r"AttributeError: 'str' object has no attribute 'items'",
        "regression_tests": ["test_regression_status_counters_ignored"],
        "preservation_tests": ["test_preservation_tree_without_checksums"],
        "test_source": HDR + '''
from salt.modules.zpool import _clean_vdev_config


def _dev(**extra):
    d = {"state": "ONLINE", "read": "0", "write": "0", "cksum": "0"}
    d.update(extra)
    return d


def test_regression_status_counters_ignored():
    config = {"tank": _dev(**{"mirror-0": _dev(sda=_dev(), sdb=_dev())})}
    assert _clean_vdev_config(config) == {"tank": {"mirror-0": ["sda", "sdb"]}}


def test_preservation_tree_without_checksums():
    config = {"tank": {"state": "ONLINE", "sda": {"state": "ONLINE"}}}
    assert _clean_vdev_config(config) == {"tank": ["sda"]}
''',
        "issue": {
            "title": "zpool.status fails on the CKSUM column",
            "description": (
                "`salt.modules.zpool._clean_vdev_config()` builds the vdev tree from "
                "the config section of `zpool status`. With the usual state, "
                "read, write and cksum columns it raises `AttributeError: 'str' "
                "object has no attribute 'items'`. Trees without a cksum entry "
                "are simplified correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.zpool import _clean_vdev_config",
                ">>> dev = {'state': 'ONLINE', 'read': '0', 'write': '0', 'cksum': '0'}",
                ">>> _clean_vdev_config({'tank': dict(dev, sda=dict(dev))})",
            ],
            "expected_behavior": "{'tank': ['sda']}",
            "actual_behavior": "AttributeError: 'str' object has no attribute 'items'",
        },
        "pr": {
            "title": "Skip the cksum counter in _clean_vdev_config()",
            "description": "Status counters are not vdevs.",
        },
    },
    # ------------------------------------------------------------------ C195
    {
        "cid": "C195",
        "family": "salt.modules.mac_shadow::_convert_to_datetime",
        "source_file": "salt/modules/mac_shadow.py",
        "symbol": "_convert_to_datetime",
        "context_symbols": ["_convert_to_datetime"],
        "mutation_type": "wrong_call",
        "find": "        unix_timestamp = float(unix_timestamp)\n",
        "replace": "        unix_timestamp = int(unix_timestamp)\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 'Invalid Timestamp' == '2023-11-1\d \d\d:\d\d:\d\d'$",
        "regression_tests": ["test_regression_fractional_timestamp_string"],
        "preservation_tests": ["test_preservation_numbers_and_invalid"],
        "test_source": HDR + '''
from datetime import datetime

from salt.modules.mac_shadow import _convert_to_datetime

FMT = "%Y-%m-%d %H:%M:%S"


def test_regression_fractional_timestamp_string():
    assert _convert_to_datetime("1700000000.5") == datetime.fromtimestamp(1700000000.5).strftime(FMT)


def test_preservation_numbers_and_invalid():
    assert _convert_to_datetime(1700000000) == datetime.fromtimestamp(1700000000).strftime(FMT)
    assert _convert_to_datetime("abc") == "Invalid Timestamp"
    assert _convert_to_datetime(None) == "Invalid Timestamp"
''',
        "issue": {
            "title": "mac_shadow reports fractional timestamps as invalid",
            "description": (
                "macOS stores password timestamps as strings like "
                "`'1700000000.5'`. `salt.modules.mac_shadow._convert_to_datetime()` "
                "returns `'Invalid Timestamp'` for them, as documented its input "
                "is a float. Numeric timestamps and garbage input are handled "
                "as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.mac_shadow import _convert_to_datetime",
                ">>> _convert_to_datetime('1700000000.5')",
            ],
            "expected_behavior": "The local date/time, e.g. '2023-11-14 22:13:20' in UTC.",
            "actual_behavior": "'Invalid Timestamp'",
        },
        "pr": {
            "title": "Parse timestamps as floats in mac_shadow",
            "description": "Fractional timestamps are valid.",
        },
    },
    # ------------------------------------------------------------------ C196
    {
        "cid": "C196",
        "family": "salt.modules.publish::_parse_args",
        "source_file": "salt/modules/publish.py",
        "symbol": "_parse_args",
        "context_symbols": ["_parse_args"],
        "mutation_type": "wrong_return",
        "find": "        return [yaml_args]\n",
        "replace": "        return yaml_args\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 'web1' == \['web1'\]$",
        "regression_tests": ["test_regression_scalar_wrapped_in_list"],
        "preservation_tests": ["test_preservation_lists_and_none"],
        "test_source": HDR + '''
from salt.modules.publish import _parse_args


def test_regression_scalar_wrapped_in_list():
    assert _parse_args("web1") == ["web1"]


def test_preservation_lists_and_none():
    assert _parse_args("[1, 2]") == [1, 2]
    assert _parse_args(None) == []
''',
        "issue": {
            "title": "publish.publish passes a single argument as a bare string",
            "description": (
                "`salt.modules.publish._parse_args()` should return the arguments "
                "as a list. A single argument such as `'web1'` is returned as the "
                "string itself, so the published job iterates over its characters. "
                "List arguments and no arguments are handled correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.publish import _parse_args",
                ">>> _parse_args('web1')",
            ],
            "expected_behavior": "['web1']",
            "actual_behavior": "'web1'",
        },
        "pr": {
            "title": "Wrap scalar publish arguments in a list",
            "description": "The outermost type is always a list.",
        },
    },
    # ------------------------------------------------------------------ C197
    {
        "cid": "C197",
        "family": "salt.modules.parallels::_normalize_args",
        "source_file": "salt/modules/parallels.py",
        "symbol": "_normalize_args",
        "context_symbols": ["_normalize_args"],
        "mutation_type": "missing_conversion",
        "find": "        return [str(arg) for arg in args]\n",
        "replace": "        return list(args)\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \['--memsize', 1024\] == \['--memsize', '1024'\]$",
        "regression_tests": ["test_regression_sequence_items_stringified"],
        "preservation_tests": ["test_preservation_strings_and_scalars"],
        "test_source": HDR + '''
from salt.modules.parallels import _normalize_args


def test_regression_sequence_items_stringified():
    assert _normalize_args(("--memsize", 1024)) == ["--memsize", "1024"]


def test_preservation_strings_and_scalars():
    assert _normalize_args("--name 'my vm'") == ["--name", "my vm"]
    assert _normalize_args(5) == ["5"]
    assert _normalize_args(["a"]) == ["a"]
''',
        "issue": {
            "title": "parallels passes non-string arguments to prlctl",
            "description": (
                "`salt.modules.parallels._normalize_args()` documents that it "
                "returns a list of strings. A tuple such as `('--memsize', 1024)` "
                "keeps the integer, so building the command line fails. Strings "
                "are split shell-style and scalars are converted as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.parallels import _normalize_args",
                ">>> _normalize_args(('--memsize', 1024))",
            ],
            "expected_behavior": "['--memsize', '1024']",
            "actual_behavior": "['--memsize', 1024]",
        },
        "pr": {
            "title": "Convert list and tuple items to strings",
            "description": "Return strings for every input type.",
        },
    },
    # ------------------------------------------------------------------ C198
    {
        "cid": "C198",
        "family": "salt.modules.openvswitch::_convert_json",
        "source_file": "salt/modules/openvswitch.py",
        "symbol": "_convert_json",
        "context_symbols": ["_convert_json"],
        "mutation_type": "missing_recursion",
        "find": "            return {elem[0]: _convert_json(elem[1]) for elem in second}\n",
        "replace": "            return {elem[0]: elem[1] for elem in second}\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \{'other_config': \{'ports': \['set', \['p1', 'p2'\]\]\}\} == \{'other_config': \{'ports': \['p1', 'p2'\]\}\}$",
        "regression_tests": ["test_regression_nested_values_in_maps"],
        "preservation_tests": ["test_preservation_sets_maps_and_scalars"],
        "test_source": HDR + '''
from salt.modules.openvswitch import _convert_json


def test_regression_nested_values_in_maps():
    obj = {"other_config": ["map", [["ports", ["set", ["p1", "p2"]]]]]}
    assert _convert_json(obj) == {"other_config": {"ports": ["p1", "p2"]}}


def test_preservation_sets_maps_and_scalars():
    assert _convert_json(["set", ["a", "b"]]) == ["a", "b"]
    assert _convert_json(["map", [["k", "v"]]]) == {"k": "v"}
    assert _convert_json(["uuid", "abc"]) == ["uuid", "abc"]
    assert _convert_json(5) == 5
''',
        "issue": {
            "title": "openvswitch leaves sets inside maps unconverted",
            "description": (
                "`salt.modules.openvswitch._convert_json()` converts ovs-vsctl JSON "
                "sets and maps into Python lists and dicts. A set nested as a "
                "value inside a map stays in its raw `['set', [...]]` form. "
                "Top-level sets and maps of plain values are converted correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.openvswitch import _convert_json",
                ">>> _convert_json({'other_config': ['map', [['ports', ['set', ['p1', 'p2']]]]]})",
            ],
            "expected_behavior": "{'other_config': {'ports': ['p1', 'p2']}}",
            "actual_behavior": "{'other_config': {'ports': ['set', ['p1', 'p2']]}}",
        },
        "pr": {
            "title": "Convert map values recursively",
            "description": "Map values can be sets or maps themselves.",
        },
    },
    # ------------------------------------------------------------------ C199
    {
        "cid": "C199",
        "family": "salt.modules.nxos::_parse_config_result",
        "source_file": "salt/modules/nxos.py",
        "symbol": "_parse_config_result",
        "context_symbols": ["_parse_config_result"],
        "mutation_type": "missing_normalization",
        "find": '    command_list = " ; ".join([x.strip() for x in data[0]])\n',
        "replace": '    command_list = " ; ".join(data[0])\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert \['interface Eth1/1  ;  shutdown', 'ok'\] == \['interface Eth1/1 ; shutdown', 'ok'\]$",
        "regression_tests": ["test_regression_commands_stripped"],
        "preservation_tests": ["test_preservation_result_shapes"],
        "test_source": HDR + '''
from salt.modules.nxos import _parse_config_result


def test_regression_commands_stripped():
    data = [["interface Eth1/1 ", " shutdown"], ["ok"]]
    assert _parse_config_result(data) == ["interface Eth1/1 ; shutdown", "ok"]


def test_preservation_result_shapes():
    assert _parse_config_result([["a"], [{"x": "1", "y": "2"}]]) == ["a", "12"]
    assert _parse_config_result([["a", "b"], "done"]) == ["a ; b", "done"]
''',
        "issue": {
            "title": "nxos config results show doubled spaces around ';'",
            "description": (
                "`salt.modules.nxos._parse_config_result()` joins the sent commands "
                "with ` ; `. Commands that came with surrounding whitespace keep "
                "it, giving `interface Eth1/1  ;  shutdown`. The config result "
                "part is extracted correctly for list, dict and string replies."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.nxos import _parse_config_result",
                ">>> _parse_config_result([['interface Eth1/1 ', ' shutdown'], ['ok']])",
            ],
            "expected_behavior": "['interface Eth1/1 ; shutdown', 'ok']",
            "actual_behavior": "['interface Eth1/1  ;  shutdown', 'ok']",
        },
        "pr": {
            "title": "Strip commands before joining them",
            "description": "Remove surrounding whitespace from each command.",
        },
    },
    # ------------------------------------------------------------------ C200
    {
        "cid": "C200",
        "family": "salt.modules.selinux::_parse_protocol_port",
        "source_file": "salt/modules/selinux.py",
        "symbol": "_parse_protocol_port",
        "context_symbols": ["_parse_protocol_port"],
        "mutation_type": "wrong_index",
        "find": "    return name_parts.group(1), name_parts.group(2)\n",
        "replace": "    return name_parts.group(1), name_parts.group(3)\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \('udp', '20'\) == \('udp', '20-21'\)$",
        "regression_tests": ["test_regression_port_range_kept"],
        "preservation_tests": ["test_preservation_invalid_names"],
        "test_source": HDR + '''
import pytest

from salt.exceptions import SaltInvocationError
from salt.modules.selinux import _parse_protocol_port


def test_regression_port_range_kept():
    assert _parse_protocol_port("udp/20-21", None, None) == ("udp", "20-21")


def test_preservation_invalid_names():
    with pytest.raises(SaltInvocationError):
        _parse_protocol_port("ssh", None, None)
    with pytest.raises(SaltInvocationError):
        _parse_protocol_port("icmp/80", "icmp", "80")
''',
        "issue": {
            "title": "selinux port policies lose the end of a port range",
            "description": (
                "`salt.modules.selinux._parse_protocol_port('udp/20-21', None, None)` "
                "parses a `protocol/port` name; the docstring gives `udp/20-21` as "
                "an example. The returned port is `'20'` instead of the range "
                "`'20-21'`, so `selinux.port_add_policy` labels only one port. "
                "Invalid names still raise SaltInvocationError."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.selinux import _parse_protocol_port",
                ">>> _parse_protocol_port('udp/20-21', None, None)",
            ],
            "expected_behavior": "('udp', '20-21')",
            "actual_behavior": "('udp', '20')",
        },
        "pr": {
            "title": "Return the whole port or range from _parse_protocol_port()",
            "description": "Use the group that spans the full port specification.",
        },
    },
]
