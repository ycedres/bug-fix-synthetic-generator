"""Batch 24: C231-C240 (salt/modules pure helpers, grains.core helpers)."""

from generator.candidate_batches import HDR

CANDIDATES = [
    # ------------------------------------------------------------------ C231
    {
        "cid": "C231",
        "family": "salt.modules.nagios::_format_dict_key",
        "source_file": "salt/modules/nagios.py",
        "symbol": "_format_dict_key",
        "context_symbols": ["_format_dict_key"],
        "mutation_type": "missing_normalization",
        "find": '    args_key = args.replace(" ", "")\n',
        "replace": "    args_key = args\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 'check_load_-w 5 -c 10' == 'check_load_-w5-c10'$",
        "regression_tests": ["test_regression_spaces_removed_from_key"],
        "preservation_tests": ["test_preservation_no_args"],
        "test_source": HDR + '''
from salt.modules.nagios import _format_dict_key


def test_regression_spaces_removed_from_key():
    assert _format_dict_key("-w 5 -c 10", "check_load") == "check_load_-w5-c10"


def test_preservation_no_args():
    assert _format_dict_key("", "check_load") == "check_load"
    assert _format_dict_key("-v", "check_ssh") == "check_ssh_-v"
''',
        "issue": {
            "title": "nagios.run_all result keys contain spaces",
            "description": (
                "`salt.modules.nagios._format_dict_key()` builds the result key from "
                "the plugin name and its arguments. With arguments `-w 5 -c 10` the "
                "key is `check_load_-w 5 -c 10`, which breaks consumers that use the "
                "keys as identifiers. Plugins without arguments, or with arguments "
                "that contain no spaces, get the expected key."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.nagios import _format_dict_key",
                ">>> _format_dict_key('-w 5 -c 10', 'check_load')",
            ],
            "expected_behavior": "'check_load_-w5-c10'",
            "actual_behavior": "'check_load_-w 5 -c 10'",
        },
        "pr": {
            "title": "Remove spaces from nagios result keys",
            "description": "Strip spaces from the arguments part of the key.",
        },
    },
    # ------------------------------------------------------------------ C232
    {
        "cid": "C232",
        "family": "salt.modules.netbox::_strip_url_field",
        "source_file": "salt/modules/netbox.py",
        "symbol": "_strip_url_field",
        "context_symbols": ["_strip_url_field"],
        "mutation_type": "missing_recursion",
        "max_changed_lines": 2,
        "find": "        if isinstance(v, dict):\n            _strip_url_field(v)\n",
        "replace": "        pass\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \{'name': 'sw1', 'site': \{'url': 'https://nb/api/dcim/sites/1/', 'name': 'mad1'\}\} == \{'name': 'sw1', 'site': \{'name': 'mad1'\}\}$",
        "regression_tests": ["test_regression_nested_urls_removed"],
        "preservation_tests": ["test_preservation_top_level_url"],
        "test_source": HDR + '''
from salt.modules.netbox import _strip_url_field


def test_regression_nested_urls_removed():
    data = {
        "url": "https://nb/api/dcim/devices/7/",
        "name": "sw1",
        "site": {"url": "https://nb/api/dcim/sites/1/", "name": "mad1"},
    }
    assert _strip_url_field(data) == {"name": "sw1", "site": {"name": "mad1"}}


def test_preservation_top_level_url():
    assert _strip_url_field({"url": "u", "name": "sw1"}) == {"name": "sw1"}
    assert _strip_url_field({"name": "sw1"}) == {"name": "sw1"}
''',
        "issue": {
            "title": "netbox results keep url fields in nested objects",
            "description": (
                "`salt.modules.netbox._strip_url_field()` removes the `url` fields "
                "from NetBox API objects so that comparisons are stable. The "
                "top-level `url` is removed, but nested objects such as `site` keep "
                "theirs, so `netbox.get_` results still differ between NetBox "
                "hosts."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.netbox import _strip_url_field",
                ">>> _strip_url_field({'url': 'https://nb/api/dcim/devices/7/', 'name': 'sw1', 'site': {'url': 'https://nb/api/dcim/sites/1/', 'name': 'mad1'}})",
            ],
            "expected_behavior": "{'name': 'sw1', 'site': {'name': 'mad1'}}",
            "actual_behavior": "{'name': 'sw1', 'site': {'url': 'https://nb/api/dcim/sites/1/', 'name': 'mad1'}}",
        },
        "pr": {
            "title": "Strip url fields recursively",
            "description": "Apply the same cleanup to nested objects.",
        },
    },
    # ------------------------------------------------------------------ C233
    {
        "cid": "C233",
        "family": "salt.modules.puppet::_format_fact",
        "source_file": "salt/modules/puppet.py",
        "symbol": "_format_fact",
        "context_symbols": ["_format_fact"],
        "mutation_type": "missing_argument",
        "find": '        fact, value = output.split(" => ", 1)\n',
        "replace": '        fact, value = output.split(" => ")\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert \(None, None\) == \('motd', 'Welcome => admin'\)$",
        "regression_tests": ["test_regression_value_containing_arrow"],
        "preservation_tests": ["test_preservation_simple_and_invalid"],
        "test_source": HDR + '''
from salt.modules.puppet import _format_fact


def test_regression_value_containing_arrow():
    assert _format_fact("motd => Welcome => admin") == ("motd", "Welcome => admin")


def test_preservation_simple_and_invalid():
    assert _format_fact("kernel => Linux\\n") == ("kernel", "Linux")
    assert _format_fact("garbage") == (None, None)
''',
        "issue": {
            "title": "puppet.facts drops facts whose value contains '=>'",
            "description": (
                "`salt.modules.puppet._format_fact()` parses `facter` lines of the "
                "form `name => value`. A fact whose value itself contains ` => ` "
                "is returned as `(None, None)` and is missing from `puppet.facts`. "
                "Ordinary facts and unparsable lines are handled correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.puppet import _format_fact",
                ">>> _format_fact('motd => Welcome => admin')",
            ],
            "expected_behavior": "('motd', 'Welcome => admin')",
            "actual_behavior": "(None, None)",
        },
        "pr": {
            "title": "Split facter lines on the first arrow",
            "description": "Values may contain the separator.",
        },
    },
    # ------------------------------------------------------------------ C234
    {
        "cid": "C234",
        "family": "salt.modules.rabbitmq::_format_response",
        "source_file": "salt/modules/rabbitmq.py",
        "symbol": "_format_response",
        "context_symbols": ["_format_response"],
        "mutation_type": "wrong_operator",
        "find": '        if response["retcode"] != 0 or response["stderr"]:\n',
        "replace": '        if response["retcode"] != 0 and response["stderr"]:\n',
        "expected_failure": r"Failed: DID NOT RAISE <class 'salt\.exceptions\.CommandExecutionError'>",
        "regression_tests": ["test_regression_nonzero_retcode_raises"],
        "preservation_tests": ["test_preservation_success_and_string_responses"],
        "test_source": HDR + '''
import pytest

from salt.exceptions import CommandExecutionError
from salt.modules.rabbitmq import _format_response


def test_regression_nonzero_retcode_raises():
    with pytest.raises(CommandExecutionError):
        _format_response({"retcode": 2, "stderr": "", "stdout": ""}, "Added")


def test_preservation_success_and_string_responses():
    assert _format_response({"retcode": 0, "stderr": "", "stdout": "done"}, "Added") == {"Added": "done"}
    assert _format_response("ok", "Set") == {"Set": "ok"}
    with pytest.raises(CommandExecutionError):
        _format_response({"retcode": 1, "stderr": "boom", "stdout": ""}, "Added")
''',
        "issue": {
            "title": "rabbitmq reports success for failed commands with empty stderr",
            "description": (
                "`salt.modules.rabbitmq._format_response()` raises "
                "CommandExecutionError when `rabbitmqctl` fails. A non-zero return "
                "code with an empty stderr is treated as success, so for example "
                "`rabbitmq.add_user` reports the user as added when it was not. "
                "Successful commands and failures with an error message are "
                "handled correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.rabbitmq import _format_response",
                ">>> _format_response({'retcode': 2, 'stderr': '', 'stdout': ''}, 'Added')",
            ],
            "expected_behavior": "CommandExecutionError: RabbitMQ command failed: ",
            "actual_behavior": "{'Added': ''}",
        },
        "pr": {
            "title": "Treat a non-zero retcode as failure in _format_response()",
            "description": "Either a non-zero code or an error message means failure.",
        },
    },
    # ------------------------------------------------------------------ C235
    {
        "cid": "C235",
        "family": "salt.modules.pip::_format_env_vars",
        "source_file": "salt/modules/pip.py",
        "symbol": "_format_env_vars",
        "context_symbols": ["_format_env_vars"],
        "mutation_type": "wrong_variable",
        "find": "                ret[key] = val\n",
        "replace": "                ret[key] = env_vars[key]\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \{'PIP_TIMEOUT': 60\} == \{'PIP_TIMEOUT': '60'\}$",
        "regression_tests": ["test_regression_values_stringified"],
        "preservation_tests": ["test_preservation_strings_none_and_invalid"],
        "test_source": HDR + '''
import pytest

from salt.exceptions import CommandExecutionError
from salt.modules.pip import _format_env_vars


def test_regression_values_stringified():
    assert _format_env_vars({"PIP_TIMEOUT": 60}) == {"PIP_TIMEOUT": "60"}


def test_preservation_strings_none_and_invalid():
    assert _format_env_vars({"PIP_INDEX_URL": "https://mirror/simple"}) == {"PIP_INDEX_URL": "https://mirror/simple"}
    assert _format_env_vars(None) == {}
    with pytest.raises(CommandExecutionError):
        _format_env_vars(["PIP_TIMEOUT=60"])
''',
        "issue": {
            "title": "pip env_vars with numeric values break the pip call",
            "description": (
                "`salt.modules.pip._format_env_vars({'PIP_TIMEOUT': 60})` should "
                "return string values, because the result is passed as process "
                "environment. The integer 60 is returned unchanged, so the pip "
                "command fails with a TypeError when the environment is built. "
                "String values, None and invalid input are handled correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.pip import _format_env_vars",
                ">>> _format_env_vars({'PIP_TIMEOUT': 60})",
            ],
            "expected_behavior": "{'PIP_TIMEOUT': '60'}",
            "actual_behavior": "{'PIP_TIMEOUT': 60}",
        },
        "pr": {
            "title": "Store the converted value in _format_env_vars()",
            "description": "Use the stringified value, not the original one.",
        },
    },
    # ------------------------------------------------------------------ C236
    {
        "cid": "C236",
        "family": "salt.modules.freebsdports::_normalize",
        "source_file": "salt/modules/freebsdports.py",
        "symbol": "_normalize",
        "context_symbols": ["_normalize"],
        "mutation_type": "missing_normalization",
        "find": "    return str(val).lower()\n",
        "replace": "    return str(val)\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 'ON' == 'on'$",
        "regression_tests": ["test_regression_uppercase_string"],
        "preservation_tests": ["test_preservation_bools_and_lowercase"],
        "test_source": HDR + '''
from salt.modules.freebsdports import _normalize


def test_regression_uppercase_string():
    assert _normalize("ON") == "on"


def test_preservation_bools_and_lowercase():
    assert _normalize(True) == "on"
    assert _normalize(False) == "off"
    assert _normalize("off") == "off"
''',
        "issue": {
            "title": "ports.config writes upper-case option values",
            "description": (
                "`salt.modules.freebsdports._normalize('ON')` should normalise "
                "option values to `on`/`off` for the port options file. It returns "
                "`'ON'`, so the options file contains values the ports framework "
                "does not read. Booleans and lower-case strings are normalised "
                "correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.freebsdports import _normalize",
                ">>> _normalize('ON')",
            ],
            "expected_behavior": "'on'",
            "actual_behavior": "'ON'",
        },
        "pr": {
            "title": "Lower-case string option values in _normalize()",
            "description": "Normalise strings as well as booleans.",
        },
    },
    # ------------------------------------------------------------------ C237
    {
        "cid": "C237",
        "family": "salt.modules.csf::_validate_direction_and_proto",
        "source_file": "salt/modules/csf.py",
        "symbol": "_validate_direction_and_proto",
        "context_symbols": ["_validate_direction_and_proto"],
        "mutation_type": "missing_case",
        "find": '    if proto.upper() not in ["TCP", "UDP", "TCP6", "UDP6"]:\n',
        "replace": '    if proto.upper() not in ["TCP", "UDP", "TCP6"]:\n',
        "expected_failure": r"SaltInvocationError: You must supply tcp, udp, tcp6, or udp6 for the proto keyword",
        "regression_tests": ["test_regression_udp6_accepted"],
        "preservation_tests": ["test_preservation_other_values"],
        "test_source": HDR + '''
import pytest

from salt.exceptions import SaltInvocationError
from salt.modules.csf import _validate_direction_and_proto


def test_regression_udp6_accepted():
    assert _validate_direction_and_proto("in", "udp6") is None


def test_preservation_other_values():
    assert _validate_direction_and_proto("out", "tcp") is None
    assert _validate_direction_and_proto("both", "TCP6") is None
    with pytest.raises(SaltInvocationError):
        _validate_direction_and_proto("in", "icmp")
    with pytest.raises(SaltInvocationError):
        _validate_direction_and_proto("sideways", "tcp")
''',
        "issue": {
            "title": "csf rejects udp6 although the error message lists it",
            "description": (
                "`salt.modules.csf._validate_direction_and_proto('in', 'udp6')` "
                "raises `SaltInvocationError: You must supply tcp, udp, tcp6, or "
                "udp6 for the proto keyword`, so IPv6 UDP port rules cannot be "
                "managed. tcp, udp and tcp6 are accepted, and invalid protocols and "
                "directions are rejected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.csf import _validate_direction_and_proto",
                ">>> _validate_direction_and_proto('in', 'udp6')",
            ],
            "expected_behavior": "None (no exception).",
            "actual_behavior": "SaltInvocationError: You must supply tcp, udp, tcp6, or udp6 for the proto keyword",
        },
        "pr": {
            "title": "Accept udp6 in csf protocol validation",
            "description": "Match the protocols listed in the error message.",
        },
    },
    # ------------------------------------------------------------------ C238
    {
        "cid": "C238",
        "family": "salt.modules.mongodb::_to_dict",
        "source_file": "salt/modules/mongodb.py",
        "symbol": "_to_dict",
        "context_symbols": ["_to_dict"],
        "mutation_type": "wrong_type_check",
        "find": "        if isinstance(objects, str):\n",
        "replace": "        if isinstance(objects, bytes):\n",
        "expected_failure": r"""^E\s+(AssertionError: )?assert '\{"name": "web"\}' == \{'name': 'web'\}$""",
        "regression_tests": ["test_regression_json_string_parsed"],
        "preservation_tests": ["test_preservation_objects_passed_through"],
        "test_source": HDR + '''
from salt.modules.mongodb import _to_dict


def test_regression_json_string_parsed():
    assert _to_dict('{"name": "web"}') == {"name": "web"}


def test_preservation_objects_passed_through():
    assert _to_dict({"name": "web"}) == {"name": "web"}
    assert _to_dict([{"a": 1}]) == [{"a": 1}]
''',
        "issue": {
            "title": "mongodb.insert passes JSON strings to Mongo unparsed",
            "description": (
                "`salt.modules.mongodb._to_dict()` should interpret a string as "
                "JSON, as its docstring says, so that `objects` can be given on the "
                "command line. `_to_dict('{\"name\": \"web\"}')` returns the string "
                "itself and the insert fails. Dicts and lists pass through "
                "unchanged."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.mongodb import _to_dict",
                ">>> _to_dict('{\"name\": \"web\"}')",
            ],
            "expected_behavior": "{'name': 'web'}",
            "actual_behavior": "'{\"name\": \"web\"}'",
        },
        "pr": {
            "title": "Parse str input as JSON in _to_dict()",
            "description": "Check for str before loading JSON.",
        },
    },
    # ------------------------------------------------------------------ C239
    {
        "cid": "C239",
        "family": "salt.grains.core::_derive_os_grain",
        "source_file": "salt/grains/core.py",
        "symbol": "_derive_os_grain",
        "context_symbols": ["_derive_os_grain"],
        "mutation_type": "missing_normalization",
        "find": '    shortname = distroname.replace(" ", "").lower()[:10]\n',
        "replace": '    shortname = distroname.replace(" ", "")[:10]\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert 'Red Hat Enterprise' == 'RedHat'$",
        "regression_tests": ["test_regression_long_name_mapped"],
        "preservation_tests": ["test_preservation_unmapped_names"],
        "test_source": HDR + '''
from salt.grains.core import _derive_os_grain


def test_regression_long_name_mapped():
    assert _derive_os_grain("Red Hat Enterprise Linux") == "RedHat"


def test_preservation_unmapped_names():
    assert _derive_os_grain("Gentoo") == "Gentoo"
    assert _derive_os_grain("My Distro Linux") == "My Distro"
''',
        "issue": {
            "title": "os grain is the long name for Red Hat Enterprise Linux",
            "description": (
                "`salt.grains.core._derive_os_grain('Red Hat Enterprise Linux')` "
                "should map the full name to the traditional short `os` grain "
                "`RedHat`. It returns `'Red Hat Enterprise'`, so states that match "
                "on `os: RedHat` stop applying. Names that have no short form are "
                "returned without the `Linux` suffix as before."
            ),
            "steps_to_reproduce": [
                ">>> from salt.grains.core import _derive_os_grain",
                ">>> _derive_os_grain('Red Hat Enterprise Linux')",
            ],
            "expected_behavior": "'RedHat'",
            "actual_behavior": "'Red Hat Enterprise'",
        },
        "pr": {
            "title": "Lower-case the short name before the os map lookup",
            "description": "The map keys are lower-case.",
        },
    },
    # ------------------------------------------------------------------ C240
    {
        "cid": "C240",
        "family": "salt.grains.core::_os_release_quirks_for_osrelease",
        "source_file": "salt/grains/core.py",
        "symbol": "_os_release_quirks_for_osrelease",
        "context_symbols": ["_os_release_quirks_for_osrelease"],
        "mutation_type": "boundary_condition",
        "find": "        if len(test_strg) >= 3:\n",
        "replace": "        if len(test_strg) > 3:\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert None == '5'$",
        "regression_tests": ["test_regression_pretty_name_without_codename"],
        "preservation_tests": ["test_preservation_codename_and_other_distros"],
        "test_source": HDR + '''
from salt.grains.core import _os_release_quirks_for_osrelease


def test_regression_pretty_name_without_codename():
    assert _os_release_quirks_for_osrelease({"ID": "mendel", "PRETTY_NAME": "Mendel GNU/Linux 5"}) == "5"


def test_preservation_codename_and_other_distros():
    assert _os_release_quirks_for_osrelease({"ID": "mendel", "PRETTY_NAME": "Mendel GNU/Linux 5 (Eagle)"}) == "5"
    assert _os_release_quirks_for_osrelease({"ID": "mendel", "PRETTY_NAME": "Mendel"}) is None
    assert _os_release_quirks_for_osrelease({"ID": "debian", "PRETTY_NAME": "Debian GNU/Linux 12"}) is None
''',
        "issue": {
            "title": "osrelease grain missing on Mendel without a codename",
            "description": (
                "Mendel Linux has no VERSION_ID, so "
                "`salt.grains.core._os_release_quirks_for_osrelease()` takes the "
                "release from PRETTY_NAME. For `Mendel GNU/Linux 5` it returns None; "
                "only `Mendel GNU/Linux 5 (Eagle)` yields `'5'`. Other distributions "
                "are left alone as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.grains.core import _os_release_quirks_for_osrelease",
                ">>> _os_release_quirks_for_osrelease({'ID': 'mendel', 'PRETTY_NAME': 'Mendel GNU/Linux 5'})",
            ],
            "expected_behavior": "'5'",
            "actual_behavior": "None",
        },
        "pr": {
            "title": "Accept a three-word PRETTY_NAME for Mendel",
            "description": "The release is the third word; a codename is optional.",
        },
    },
]
