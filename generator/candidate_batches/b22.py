"""Batch 22: C211-C220 (salt/states helpers, returner helpers, utils.job)."""

from generator.candidate_batches import HDR

CANDIDATES = [
    # ------------------------------------------------------------------ C211
    {
        "cid": "C211",
        "family": "salt.states.selinux::_refine_mode",
        "source_file": "salt/states/selinux.py",
        "symbol": "_refine_mode",
        "context_symbols": ["_refine_mode"],
        "mutation_type": "wrong_constant",
        "find": '    if any([mode.startswith("p"), mode == "0", mode == "off"]):\n',
        "replace": '    if any([mode.startswith("p"), mode == "1", mode == "off"]):\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert 'unknown' == 'Permissive'$",
        "regression_tests": ["test_regression_zero_is_permissive"],
        "preservation_tests": ["test_preservation_named_modes"],
        "test_source": HDR + '''
from salt.states.selinux import _refine_mode


def test_regression_zero_is_permissive():
    assert _refine_mode(0) == "Permissive"


def test_preservation_named_modes():
    assert _refine_mode("enforcing") == "Enforcing"
    assert _refine_mode(1) == "Enforcing"
    assert _refine_mode("Permissive") == "Permissive"
    assert _refine_mode("off") == "Permissive"
    assert _refine_mode("disabled") == "Disabled"
    assert _refine_mode("weird") == "unknown"
''',
        "issue": {
            "title": "selinux.mode: 0 is not recognised as permissive",
            "description": (
                "`salt.states.selinux._refine_mode(0)` returns `'unknown'`, so "
                "`selinux.mode: name: 0` fails instead of setting permissive mode, "
                "matching `setenforce 0`. `1`, `off` and the mode names are "
                "recognised correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.selinux import _refine_mode",
                ">>> _refine_mode(0)",
            ],
            "expected_behavior": "'Permissive'",
            "actual_behavior": "'unknown'",
        },
        "pr": {
            "title": "Map 0 to Permissive in _refine_mode()",
            "description": "Numeric 0 is the permissive value.",
        },
    },
    # ------------------------------------------------------------------ C212
    {
        "cid": "C212",
        "family": "salt.states.selinux::_refine_value",
        "source_file": "salt/states/selinux.py",
        "symbol": "_refine_value",
        "context_symbols": ["_refine_value"],
        "mutation_type": "missing_normalization",
        "find": "    value = str(value).lower()\n",
        "replace": "    value = str(value)\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert None == 'on'$",
        "regression_tests": ["test_regression_python_booleans"],
        "preservation_tests": ["test_preservation_lowercase_and_numbers"],
        "test_source": HDR + '''
from salt.states.selinux import _refine_value


def test_regression_python_booleans():
    assert _refine_value(True) == "on"


def test_preservation_lowercase_and_numbers():
    assert _refine_value(1) == "on"
    assert _refine_value("off") == "off"
    assert _refine_value("no") == "off"
    assert _refine_value("maybe") is None
''',
        "issue": {
            "title": "selinux.boolean rejects value: True",
            "description": (
                "`salt.states.selinux._refine_value(True)` returns None, so "
                "`selinux.boolean` with `value: True` (as YAML parses it) fails "
                "with an invalid value error. Lower-case strings and 0/1 are "
                "accepted."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.selinux import _refine_value",
                ">>> _refine_value(True)",
            ],
            "expected_behavior": "'on'",
            "actual_behavior": "None",
        },
        "pr": {
            "title": "Compare SELinux boolean values case-insensitively",
            "description": "Lower-case the value before the lookup.",
        },
    },
    # ------------------------------------------------------------------ C213
    {
        "cid": "C213",
        "family": "salt.states.test::_if_str_then_list",
        "source_file": "salt/states/test.py",
        "symbol": "_if_str_then_list",
        "context_symbols": ["_if_str_then_list"],
        "mutation_type": "wrong_type_check",
        "find": "    if isinstance(listing, str):\n",
        "replace": "    if isinstance(listing, bytes):\n",
        "expected_failure": r"^E\s+TypeError$",
        "regression_tests": ["test_regression_string_wrapped"],
        "preservation_tests": ["test_preservation_lists_and_invalid"],
        "test_source": HDR + '''
import pytest

from salt.states.test import _if_str_then_list


def test_regression_string_wrapped():
    assert _if_str_then_list("pkg.installed") == ["pkg.installed"]


def test_preservation_lists_and_invalid():
    assert _if_str_then_list(["a", "b"]) == ["a", "b"]
    with pytest.raises(TypeError):
        _if_str_then_list(5)
''',
        "issue": {
            "title": "test.check_pillar fails with a single string key",
            "description": (
                "`salt.states.test._if_str_then_list()` should turn a string into "
                "a one-element list, as its docstring says. Passing `'pkg.installed'` "
                "raises a bare TypeError, so `test.check_pillar` with a single "
                "`present:` key fails. Lists pass through, and other types raise "
                "TypeError as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.test import _if_str_then_list",
                ">>> _if_str_then_list('pkg.installed')",
            ],
            "expected_behavior": "['pkg.installed']",
            "actual_behavior": "TypeError",
        },
        "pr": {
            "title": "Wrap str arguments in _if_str_then_list()",
            "description": "Check for str, the type the docstring describes.",
        },
    },
    # ------------------------------------------------------------------ C214
    {
        "cid": "C214",
        "family": "salt.states.statuspage::_clear_dict",
        "source_file": "salt/states/statuspage.py",
        "symbol": "_clear_dict",
        "context_symbols": ["_clear_dict"],
        "mutation_type": "wrong_condition",
        "find": "        if prop_val is not None\n",
        "replace": "        if prop_val\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \{'name': 'api'\} == \{'name': 'api', 'position': 0, 'showcase': False\}$",
        "regression_tests": ["test_regression_falsy_values_kept"],
        "preservation_tests": ["test_preservation_none_removed"],
        "test_source": HDR + '''
from salt.states.statuspage import _clear_dict


def test_regression_falsy_values_kept():
    props = {"name": "api", "position": 0, "showcase": False, "description": None}
    assert _clear_dict(props) == {"name": "api", "position": 0, "showcase": False}


def test_preservation_none_removed():
    assert _clear_dict({"name": "api", "description": None}) == {"name": "api"}
    assert _clear_dict({}) == {}
''',
        "issue": {
            "title": "statuspage drops position 0 and false flags",
            "description": (
                "`salt.states.statuspage._clear_dict()` removes unset (None) "
                "properties before comparing components. Properties set to `0` or "
                "`False`, such as `position: 0` or `showcase: False`, are removed "
                "too, so they are not applied. None values are removed as "
                "expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.statuspage import _clear_dict",
                ">>> _clear_dict({'name': 'api', 'position': 0, 'showcase': False, 'description': None})",
            ],
            "expected_behavior": "{'name': 'api', 'position': 0, 'showcase': False}",
            "actual_behavior": "{'name': 'api'}",
        },
        "pr": {
            "title": "Only drop None values in _clear_dict()",
            "description": "Falsy values other than None are real settings.",
        },
    },
    # ------------------------------------------------------------------ C215
    {
        "cid": "C215",
        "family": "salt.states.statuspage::_unique",
        "source_file": "salt/states/statuspage.py",
        "symbol": "_unique",
        "context_symbols": ["_unique"],
        "mutation_type": "wrong_variable",
        "find": "        if ele not in unique_list:\n",
        "replace": "        if ele not in list_of_dicts:\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \[\] == \[\{'a': 1\}, \{'b': 2\}\]$",
        "regression_tests": ["test_regression_duplicates_removed"],
        "preservation_tests": ["test_preservation_empty"],
        "test_source": HDR + '''
from salt.states.statuspage import _unique


def test_regression_duplicates_removed():
    assert _unique([{"a": 1}, {"a": 1}, {"b": 2}]) == [{"a": 1}, {"b": 2}]


def test_preservation_empty():
    assert _unique([]) == []
''',
        "issue": {
            "title": "statuspage _unique() returns an empty list",
            "description": (
                "`salt.states.statuspage._unique([{'a': 1}, {'a': 1}, {'b': 2}])` "
                "should drop the duplicate and keep the order. It returns `[]`, "
                "so no components are compared."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.statuspage import _unique",
                ">>> _unique([{'a': 1}, {'a': 1}, {'b': 2}])",
            ],
            "expected_behavior": "[{'a': 1}, {'b': 2}]",
            "actual_behavior": "[]",
        },
        "pr": {
            "title": "Check against the collected items in _unique()",
            "description": "An item is added when it is not yet in the result.",
        },
    },
    # ------------------------------------------------------------------ C216
    {
        "cid": "C216",
        "family": "salt.states.supervisord::_is_stopped_state",
        "source_file": "salt/states/supervisord.py",
        "symbol": "_is_stopped_state",
        "context_symbols": ["_is_stopped_state"],
        "mutation_type": "missing_case",
        "find": '    if state in ("STOPPED", "STOPPING", "EXITED", "FATAL", "BACKOFF"):\n',
        "replace": '    if state in ("STOPPED", "STOPPING", "EXITED", "FATAL"):\n',
        "expected_failure": r"where False = _is_stopped_state\('BACKOFF'\)",
        "regression_tests": ["test_regression_backoff_is_stopped"],
        "preservation_tests": ["test_preservation_other_states"],
        "test_source": HDR + '''
from salt.states.supervisord import _is_stopped_state


def test_regression_backoff_is_stopped():
    assert _is_stopped_state("BACKOFF")


def test_preservation_other_states():
    assert _is_stopped_state("STOPPED")
    assert _is_stopped_state("FATAL")
    assert not _is_stopped_state("RUNNING")
    assert not _is_stopped_state("STARTING")
''',
        "issue": {
            "title": "supervisord.running does not restart programs in BACKOFF",
            "description": (
                "A supervisor program in the BACKOFF state is not running. "
                "`salt.states.supervisord._is_stopped_state('BACKOFF')` returns "
                "False, so `supervisord.running` treats it as running and does "
                "nothing. STOPPED, FATAL and RUNNING are classified correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.supervisord import _is_stopped_state",
                ">>> _is_stopped_state('BACKOFF')",
            ],
            "expected_behavior": "True",
            "actual_behavior": "False",
        },
        "pr": {
            "title": "Treat BACKOFF as a stopped supervisord state",
            "description": "BACKOFF means the program failed to start.",
        },
    },
    # ------------------------------------------------------------------ C217
    {
        "cid": "C217",
        "family": "salt.utils.job::get_retcode",
        "source_file": "salt/utils/job.py",
        "symbol": "get_retcode",
        "context_symbols": ["get_retcode"],
        "mutation_type": "inverted_condition",
        "find": "    elif isinstance(ret, bool) and not ret:\n",
        "replace": "    elif isinstance(ret, bool) and ret:\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 0 == 1$",
        "regression_tests": ["test_regression_false_return_is_failure"],
        "preservation_tests": ["test_preservation_dict_and_other_returns"],
        "test_source": HDR + '''
from salt.utils.job import get_retcode


def test_regression_false_return_is_failure():
    assert get_retcode(False) == 1


def test_preservation_dict_and_other_returns():
    assert get_retcode({"retcode": 2}) == 2
    assert get_retcode({"retcode": 0}) == 0
    assert get_retcode("output") == 0
    assert get_retcode(None) == 0
''',
        "issue": {
            "title": "A False job return gets retcode 0",
            "description": (
                "`salt.utils.job.get_retcode(False)` returns 0, although the "
                "comment in the function says a boolean False return means 1. Jobs "
                "that return False are reported as successful. Dict returns with "
                "a retcode and other values are handled correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.job import get_retcode",
                ">>> get_retcode(False)",
            ],
            "expected_behavior": "1",
            "actual_behavior": "0",
        },
        "pr": {
            "title": "Return 1 for a False job return",
            "description": "Restore the boolean failure case.",
        },
    },
    # ------------------------------------------------------------------ C218
    {
        "cid": "C218",
        "family": "salt.returners.elasticsearch_return::_convert_keys",
        "source_file": "salt/returners/elasticsearch_return.py",
        "symbol": "_convert_keys",
        "context_symbols": ["_convert_keys"],
        "mutation_type": "wrong_constant",
        "find": '                k = k.replace(".", "_")\n',
        "replace": '                k = k.replace(".", "")\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert \{'_orig_key': 'pkg\.installed', 'pkginstalled': 1\} == \{'_orig_key': 'pkg\.installed', 'pkg_installed': 1\}$",
        "regression_tests": ["test_regression_dots_become_underscores"],
        "preservation_tests": ["test_preservation_plain_keys_lists_scalars"],
        "test_source": HDR + '''
from salt.returners.elasticsearch_return import _convert_keys


def test_regression_dots_become_underscores():
    assert _convert_keys({"pkg.installed": 1}) == {"_orig_key": "pkg.installed", "pkg_installed": 1}


def test_preservation_plain_keys_lists_scalars():
    assert _convert_keys({"a": [{"b": 1}, 2]}) == {"a": [{"b": 1}, 2]}
    assert _convert_keys("x") == "x"
''',
        "issue": {
            "title": "Elasticsearch returner merges words in dotted keys",
            "description": (
                "Elasticsearch does not accept dots in field names, so "
                "`salt.returners.elasticsearch_return._convert_keys()` rewrites "
                "them. `pkg.installed` becomes `pkginstalled` instead of "
                "`pkg_installed`, which makes keys such as `a.bc` and `ab.c` "
                "collide. Keys without dots, lists and scalars are unchanged."
            ),
            "steps_to_reproduce": [
                ">>> from salt.returners.elasticsearch_return import _convert_keys",
                ">>> _convert_keys({'pkg.installed': 1})",
            ],
            "expected_behavior": "{'_orig_key': 'pkg.installed', 'pkg_installed': 1}",
            "actual_behavior": "{'_orig_key': 'pkg.installed', 'pkginstalled': 1}",
        },
        "pr": {
            "title": "Replace dots with underscores in returner keys",
            "description": "Keep word boundaries when rewriting dotted keys.",
        },
    },
    # ------------------------------------------------------------------ C219
    {
        "cid": "C219",
        "family": "salt.returners.highstate_return::_dict_to_name_value",
        "source_file": "salt/returners/highstate_return.py",
        "symbol": "_dict_to_name_value",
        "context_symbols": ["_dict_to_name_value"],
        "mutation_type": "wrong_index",
        "find": "        sorted_data = sorted(data.items(), key=lambda s: s[0])\n",
        "replace": "        sorted_data = sorted(data.items(), key=lambda s: s[1])\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \[\{'b': 1\}, \{'a': 2\}\] == \[\{'a': 2\}, \{'b': 1\}\]$",
        "regression_tests": ["test_regression_sorted_by_name"],
        "preservation_tests": ["test_preservation_nested_and_non_dict"],
        "test_source": HDR + '''
from salt.returners.highstate_return import _dict_to_name_value


def test_regression_sorted_by_name():
    assert _dict_to_name_value({"b": 1, "a": 2}) == [{"a": 2}, {"b": 1}]


def test_preservation_nested_and_non_dict():
    assert _dict_to_name_value({"x": {"y": 1}}) == [{"x": [{"y": 1}]}]
    assert _dict_to_name_value("text") == "text"
''',
        "issue": {
            "title": "highstate returner orders entries by value instead of name",
            "description": (
                "`salt.returners.highstate_return._dict_to_name_value()` turns a "
                "dict into a list of one-item dicts ordered by name for the "
                "report. `{'b': 1, 'a': 2}` comes back as `[{'b': 1}, {'a': 2}]`, "
                "and dicts whose values cannot be compared raise TypeError. "
                "Nested dicts and non-dict data are converted correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.returners.highstate_return import _dict_to_name_value",
                ">>> _dict_to_name_value({'b': 1, 'a': 2})",
            ],
            "expected_behavior": "[{'a': 2}, {'b': 1}]",
            "actual_behavior": "[{'b': 1}, {'a': 2}]",
        },
        "pr": {
            "title": "Sort report entries by name",
            "description": "Order the items by their key.",
        },
    },
    # ------------------------------------------------------------------ C220
    {
        "cid": "C220",
        "family": "salt.returners.highstate_return::_lookup_style",
        "source_file": "salt/returners/highstate_return.py",
        "symbol": "_lookup_style",
        "context_symbols": ["_lookup_style"],
        "mutation_type": "wrong_key",
        "find": '    return _STYLES.get("_" + element, "") + "".join(\n',
        "replace": '    return _STYLES.get(element, "") + "".join(\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert 'color:red;' == 'border-collapse:collapse;width:100%;color:red;'$",
        "regression_tests": ["test_regression_element_style_included"],
        "preservation_tests": ["test_preservation_class_styles"],
        "test_source": HDR + '''
from salt.returners.highstate_return import _lookup_style


def test_regression_element_style_included():
    assert _lookup_style("table", ["failed"]) == "border-collapse:collapse;width:100%;color:red;"


def test_preservation_class_styles():
    assert _lookup_style("nosuchelement", ["failed", "unchanged"]) == "color:red;color:blue;"
    assert _lookup_style("nosuchelement", []) == ""
''',
        "issue": {
            "title": "highstate HTML report loses table and cell styles",
            "description": (
                "`salt.returners.highstate_return._lookup_style('table', "
                "['failed'])` combines the style for the element with the styles "
                "of its classes. Only the class styles are returned; the element "
                "styles defined in the module's style table (`_table`, `_td`) are "
                "missing, so the emailed report has no borders or fonts."
            ),
            "steps_to_reproduce": [
                ">>> from salt.returners.highstate_return import _lookup_style",
                ">>> _lookup_style('table', ['failed'])",
            ],
            "expected_behavior": "'border-collapse:collapse;width:100%;color:red;'",
            "actual_behavior": "'color:red;'",
        },
        "pr": {
            "title": "Look up element styles under their prefixed key",
            "description": "Element styles are stored with a leading underscore.",
        },
    },
]
