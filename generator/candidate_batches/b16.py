"""Batch 16: C151-C160 (serializers keyvalue/configparser/python, outputters, environment)."""

from generator.candidate_batches import HDR

CANDIDATES = [
    # ------------------------------------------------------------------ C151
    {
        "cid": "C151",
        "family": "salt.serializers.keyvalue::deserialize",
        "source_file": "salt/serializers/keyvalue.py",
        "symbol": "deserialize",
        "context_symbols": ["deserialize"],
        "mutation_type": "missing_argument",
        "find": "            key, val = line.split(separator, maxsplit=1)\n",
        "replace": "            key, val = line.split(separator)\n",
        "expected_failure": r"DeserializationError: too many values to unpack",
        "regression_tests": ["test_regression_value_containing_separator"],
        "preservation_tests": ["test_preservation_simple_lines_and_bytes"],
        "test_source": HDR + '''
from salt.serializers.keyvalue import deserialize


def test_regression_value_containing_separator():
    assert deserialize("OPTS=--level=3") == {"OPTS": "--level=3"}


def test_preservation_simple_lines_and_bytes():
    assert deserialize("A=1\\nB=2") == {"A": "1", "B": "2"}
    assert deserialize(b"A=1") == {"A": "1"}
    assert deserialize("A: 1", separator=": ") == {"A": "1"}
''',
        "issue": {
            "title": "keyvalue serializer fails on values that contain '='",
            "description": (
                "Loading an environment file with the `keyvalue` serializer fails "
                "with a DeserializationError when a value itself contains the "
                "separator, as in `OPTS=--level=3`. Only the first separator "
                "on a line splits key from value. Lines with a single separator, "
                "bytes input and custom separators work."
            ),
            "steps_to_reproduce": [
                ">>> from salt.serializers.keyvalue import deserialize",
                ">>> deserialize('OPTS=--level=3')",
            ],
            "expected_behavior": "{'OPTS': '--level=3'}",
            "actual_behavior": "DeserializationError: too many values to unpack (expected 2)",
        },
        "pr": {
            "title": "Split keyvalue lines on the first separator only",
            "description": "Values may contain the separator.",
        },
    },
    # ------------------------------------------------------------------ C152
    {
        "cid": "C152",
        "family": "salt.serializers.keyvalue::deserialize",
        "source_file": "salt/serializers/keyvalue.py",
        "symbol": "deserialize",
        "context_symbols": ["deserialize"],
        "mutation_type": "wrong_condition",
        "find": '            if options.get("quoting") is False:\n',
        "replace": '            if options.get("quoting"):\n',
        "expected_failure": r"""^E\s+(AssertionError: )?assert \{'A': '"x y"'\} == \{'A': 'x y'\}$""",
        "regression_tests": ["test_regression_quoting_false_dequotes"],
        "preservation_tests": ["test_preservation_default_keeps_quotes"],
        "test_source": HDR + '''
from salt.serializers.keyvalue import deserialize


def test_regression_quoting_false_dequotes():
    assert deserialize('A="x y"', quoting=False) == {"A": "x y"}


def test_preservation_default_keeps_quotes():
    assert deserialize('A="x y"') == {"A": '"x y"'}
    assert deserialize("A=plain", quoting=False) == {"A": "plain"}
''',
        "issue": {
            "title": "keyvalue deserialize(quoting=False) keeps the quotes",
            "description": (
                "The module docs of `salt.serializers.keyvalue` say `quoting=False` "
                "dequotes values during deserialization. "
                "`deserialize('A=\"x y\"', quoting=False)` returns the value with "
                "its double quotes. Without the option, values are left as they "
                "are, as documented."
            ),
            "steps_to_reproduce": [
                ">>> from salt.serializers.keyvalue import deserialize",
                ">>> deserialize('A=\"x y\"', quoting=False)",
            ],
            "expected_behavior": "{'A': 'x y'}",
            "actual_behavior": "{'A': '\"x y\"'}",
        },
        "pr": {
            "title": "Dequote values when quoting is False",
            "description": "Deserialization dequotes only for an explicit quoting=False.",
        },
    },
    # ------------------------------------------------------------------ C153
    # Replaced before review (2026-12-03): the first version restored a line
    # that already appears verbatim in the dict branch (export prompt leak).
    {
        "cid": "C153",
        "family": "salt.serializers.keyvalue::serialize",
        "source_file": "salt/serializers/keyvalue.py",
        "symbol": "serialize",
        "context_symbols": ["serialize"],
        "mutation_type": "wrong_operator",
        "find": '    if not options.get("line_ending") and salt.utils.platform.is_windows():\n',
        "replace": '    if not options.get("line_ending") or salt.utils.platform.is_windows():\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert 'A=1\\r\\nB=2' == 'A=1\\nB=2'$",
        "regression_tests": ["test_regression_default_line_ending_on_linux"],
        "preservation_tests": ["test_preservation_explicit_line_ending"],
        "test_source": HDR + '''
import sys

import pytest

from salt.serializers.keyvalue import serialize

pytestmark = pytest.mark.skipif(sys.platform != "linux", reason="checks the non-Windows default")


def test_regression_default_line_ending_on_linux():
    assert serialize({"A": "1", "B": "2"}) == "A=1\\nB=2"


def test_preservation_explicit_line_ending():
    assert serialize({"A": "1", "B": "2"}, line_ending="\\r\\n") == "A=1\\r\\nB=2"
    assert serialize({"A": "1"}) == "A=1"
''',
        "issue": {
            "title": "keyvalue serializer writes CRLF line endings on Linux",
            "description": (
                "The `salt.serializers.keyvalue` docs say `line_ending` defaults to "
                "`\\r\\n` on Windows and `\\n` on other systems. On Linux, "
                "`serialize({'A': '1', 'B': '2'})` joins the lines with `\\r\\n`, "
                "which breaks shell environment files. An explicitly given "
                "`line_ending` is used as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.serializers.keyvalue import serialize",
                ">>> serialize({'A': '1', 'B': '2'})",
            ],
            "expected_behavior": "'A=1\\nB=2' on Linux",
            "actual_behavior": "'A=1\\r\\nB=2'",
        },
        "pr": {
            "title": "Use CRLF by default only on Windows",
            "description": "The Windows default applies only when no line_ending was given.",
        },
    },
    # ------------------------------------------------------------------ C154
    {
        "cid": "C154",
        "family": "salt.serializers.keyvalue::serialize",
        "source_file": "salt/serializers/keyvalue.py",
        "symbol": "serialize",
        "context_symbols": ["serialize"],
        "mutation_type": "wrong_type_check",
        "find": "    if not isinstance(obj, (dict, list, tuple, set)):\n",
        "replace": "    if not isinstance(obj, (dict, list, set)):\n",
        "expected_failure": r"SerializationError: Input validation failed\. Iterable required\.",
        "regression_tests": ["test_regression_tuple_of_pairs"],
        "preservation_tests": ["test_preservation_lists_dicts_and_scalars"],
        "test_source": HDR + '''
import pytest

from salt.serializers import SerializationError
from salt.serializers.keyvalue import serialize


def test_regression_tuple_of_pairs():
    assert serialize((("A", "1"), ("B", "2")), line_ending="\\n") == "A=1\\nB=2"


def test_preservation_lists_dicts_and_scalars():
    assert serialize([("A", "1")]) == "A=1"
    assert serialize({"A": "1"}) == "A=1"
    with pytest.raises(SerializationError):
        serialize("A=1")
''',
        "issue": {
            "title": "keyvalue serialize() rejects a tuple of pairs",
            "description": (
                "`salt.serializers.keyvalue.serialize()` accepts dicts and lists of "
                "key/value pairs, but a tuple of pairs raises `SerializationError: "
                "Input validation failed. Iterable required.` even though a tuple "
                "is iterable. Strings are still rejected as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.serializers.keyvalue import serialize",
                ">>> serialize((('A', '1'), ('B', '2')), line_ending='\\n')",
            ],
            "expected_behavior": "'A=1\\nB=2'",
            "actual_behavior": "SerializationError: Input validation failed. Iterable required.",
        },
        "pr": {
            "title": "Accept tuples in keyvalue serialize()",
            "description": "Tuples of pairs are valid input, like lists.",
        },
    },
    # ------------------------------------------------------------------ C155
    {
        "cid": "C155",
        "family": "salt.output.newline_values_only::_get_values",
        "source_file": "salt/output/newline_values_only.py",
        "symbol": "_get_values",
        "context_symbols": ["_get_values"],
        "mutation_type": "wrong_call",
        "find": "            values.extend(minion_values)\n",
        "replace": "            values.append(minion_values)\n",
        "expected_failure": r"""^E\s+(AssertionError: )?assert \[\['127\.0\.0\.1', '10\.0\.0\.1'\], 8\] == \['127\.0\.0\.1', '10\.0\.0\.1', 8\]$""",
        "regression_tests": ["test_regression_list_values_flattened"],
        "preservation_tests": ["test_preservation_scalar_values"],
        "test_source": HDR + '''
from salt.output.newline_values_only import _get_values, output


def test_regression_list_values_flattened():
    data = {"m1": ["127.0.0.1", "10.0.0.1"], "m2": 8}
    assert _get_values(data) == ["127.0.0.1", "10.0.0.1", 8]


def test_preservation_scalar_values():
    assert output({"m1": 8, "m2": 10}) == "8\\n10"
    assert _get_values({}) == []
''',
        "issue": {
            "title": "newline_values_only prints list returns as Python lists",
            "description": (
                "The `newline_values_only` outputter should print each value of a "
                "list return on its own line, as in the module's first example. "
                "A minion returning `['127.0.0.1', '10.0.0.1']` is printed as "
                "`['127.0.0.1', '10.0.0.1']` on one line. Scalar returns are "
                "printed one per line as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.output.newline_values_only import _get_values",
                ">>> _get_values({'m1': ['127.0.0.1', '10.0.0.1'], 'm2': 8})",
            ],
            "expected_behavior": "['127.0.0.1', '10.0.0.1', 8]",
            "actual_behavior": "[['127.0.0.1', '10.0.0.1'], 8]",
        },
        "pr": {
            "title": "Flatten list returns in newline_values_only",
            "description": "Add the items of a list return, not the list itself.",
        },
    },
    # ------------------------------------------------------------------ C156
    {
        "cid": "C156",
        "family": "salt.serializers.configparser::_read_dict",
        "source_file": "salt/serializers/configparser.py",
        "symbol": "_read_dict",
        "context_symbols": ["_read_dict"],
        "mutation_type": "inverted_condition",
        "find": "            if value is not None:\n",
        "replace": "            if value is None:\n",
        "expected_failure": r"SerializationError: option values must be strings",
        "regression_tests": ["test_regression_non_string_values"],
        "preservation_tests": ["test_preservation_string_values"],
        "test_source": HDR + '''
from salt.serializers.configparser import serialize


def test_regression_non_string_values():
    assert serialize({"main": {"port": 8080, "debug": True}}) == "[main]\\nport = 8080\\ndebug = True\\n\\n"


def test_preservation_string_values():
    assert serialize({"main": {"name": "web"}}) == "[main]\\nname = web\\n\\n"
''',
        "issue": {
            "title": "configparser serializer fails on integer and boolean values",
            "description": (
                "`salt.serializers.configparser.serialize({'main': {'port': 8080}})` "
                "raises `SerializationError: option values must be strings`. "
                "Values from YAML or pillar are often numbers or booleans, so "
                "`file.serialize` with `serializer: configparser` fails for them. "
                "String values are written correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.serializers.configparser import serialize",
                ">>> serialize({'main': {'port': 8080}})",
            ],
            "expected_behavior": "'[main]\\nport = 8080\\n\\n'",
            "actual_behavior": "SerializationError: option values must be strings",
        },
        "pr": {
            "title": "Convert option values to strings before setting them",
            "description": "configparser only accepts string values; None stays None.",
        },
    },
    # ------------------------------------------------------------------ C157
    {
        "cid": "C157",
        "family": "salt.output.txt::output",
        "source_file": "salt/output/txt.py",
        "symbol": "output",
        "context_symbols": ["output"],
        "mutation_type": "missing_statement",
        "find": '            ret += data + "\\n"\n',
        "replace": "            ret += data\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 'hello' == 'hello\\n'$",
        "regression_tests": ["test_regression_string_ends_with_newline"],
        "preservation_tests": ["test_preservation_dicts_and_other_data"],
        "test_source": HDR + '''
from salt.output.txt import output


def test_regression_string_ends_with_newline():
    assert output("hello") == "hello\\n"


def test_preservation_dicts_and_other_data():
    assert output({"m": "a\\nb"}) == "m: a\\nm: b\\n"
    assert output({"m": 5}) == "m: 5\\n"
    assert output([1, 2]) == "[1, 2]\\n"
''',
        "issue": {
            "title": "txt outputter drops the trailing newline for string data",
            "description": (
                "`salt.output.txt.output('hello')` returns `'hello'` without the "
                "newline, so the next output starts on the same line. Dict data "
                "and other non-string data end with a newline as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.output.txt import output",
                ">>> output('hello')",
            ],
            "expected_behavior": "'hello\\n'",
            "actual_behavior": "'hello'",
        },
        "pr": {
            "title": "End string output with a newline in the txt outputter",
            "description": "String data is terminated like the other branches.",
        },
    },
    # ------------------------------------------------------------------ C158
    {
        "cid": "C158",
        "family": "salt.serializers.python::serialize",
        "source_file": "salt/serializers/python.py",
        "symbol": "serialize",
        "context_symbols": ["serialize"],
        "mutation_type": "missing_argument",
        "find": "        **options,\n",
        "replace": "",
        "expected_failure": r"""^E\s+(AssertionError: )?assert '\\n' in "\{'k': \[0, 1, 2, 3, 4, 5, 6, 7, 8, 9\]\}"$""",
        "regression_tests": ["test_regression_width_option_applied"],
        "preservation_tests": ["test_preservation_plain_and_ordered_data"],
        "test_source": HDR + '''
from collections import OrderedDict

from salt.serializers.python import serialize


def test_regression_width_option_applied():
    assert "\\n" in serialize({"k": list(range(10))}, width=20)


def test_preservation_plain_and_ordered_data():
    assert serialize({"a": 1}) == "{'a': 1}"
    assert serialize(OrderedDict([("b", 2), ("a", 1)])) == "{'a': 1, 'b': 2}"
''',
        "issue": {
            "title": "python serializer ignores pprint options such as width",
            "description": (
                "`salt.serializers.python.serialize()` documents that extra options "
                "are given to `pprint.pformat`. `serialize({'k': list(range(10))}, "
                "width=20)` still returns everything on one line. Without options, "
                "data (including OrderedDicts) is formatted as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.serializers.python import serialize",
                ">>> serialize({'k': list(range(10))}, width=20)",
            ],
            "expected_behavior": "The list wrapped over several lines.",
            "actual_behavior": "\"{'k': [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]}\"",
        },
        "pr": {
            "title": "Pass options to pprint.pformat in the python serializer",
            "description": "Forward the serializer options as documented.",
        },
    },
    # ------------------------------------------------------------------ C159
    {
        "cid": "C159",
        "family": "salt.output.pprint_out::output",
        "source_file": "salt/output/pprint_out.py",
        "symbol": "output",
        "context_symbols": ["output"],
        "mutation_type": "wrong_call",
        "find": "        data = str(data)\n",
        "replace": "        data = repr(data)\n",
        "expected_failure": r"""^E\s+(AssertionError: )?assert '"ValueError\(\\'boom\\'\)"' == "'boom'"$""",
        "regression_tests": ["test_regression_exception_message"],
        "preservation_tests": ["test_preservation_data_and_indent"],
        "test_source": HDR + '''
import salt.output.pprint_out as pprint_out


def test_regression_exception_message(monkeypatch):
    monkeypatch.setattr(pprint_out, "__opts__", {}, raising=False)
    assert pprint_out.output(ValueError("boom")) == "'boom'"


def test_preservation_data_and_indent(monkeypatch):
    monkeypatch.setattr(pprint_out, "__opts__", {}, raising=False)
    assert pprint_out.output({"a": 1}) == "{'a': 1}"
    monkeypatch.setattr(pprint_out, "__opts__", {"output_indent": 4}, raising=False)
    assert pprint_out.output(["x"]) == "['x']"
''',
        "issue": {
            "title": "pprint outputter shows the exception repr instead of its message",
            "description": (
                "When a return is an exception, the `pprint` outputter "
                "(`salt.output.pprint_out.output`) should print its message. It "
                "prints `\"ValueError('boom')\"` instead of `'boom'`. Other data "
                "is printed as before."
            ),
            "steps_to_reproduce": [
                ">>> import salt.output.pprint_out as p",
                ">>> p.__opts__ = {}",
                ">>> p.output(ValueError('boom'))",
            ],
            "expected_behavior": "\"'boom'\"",
            "actual_behavior": "'\"ValueError(\\'boom\\')\"'",
        },
        "pr": {
            "title": "Print exception messages in the pprint outputter",
            "description": "Convert exceptions to their message text.",
        },
    },
    # ------------------------------------------------------------------ C160
    {
        "cid": "C160",
        "family": "salt.utils.environment::get_module_environment",
        "source_file": "salt/utils/environment.py",
        "symbol": "get_module_environment",
        "context_symbols": ["get_module_environment"],
        "mutation_type": "inverted_condition",
        "find": "        if physical_name not in m_names:\n",
        "replace": "        if physical_name in m_names:\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \{\} == \{'LC_ALL': 'C'\}$",
        "regression_tests": ["test_regression_physical_module_name"],
        "preservation_tests": ["test_preservation_virtual_name_and_function"],
        "test_source": HDR + '''
from salt.utils.environment import get_module_environment


def _env(config):
    return {
        "__opts__": {"system-environment": {"modules": config}},
        "__file__": "/srv/salt/modules/aptpkg.py",
        "__virtualname__": "pkg",
    }


def test_regression_physical_module_name():
    env = _env({"aptpkg": {"_": {"LC_ALL": "C"}}})
    assert get_module_environment(env) == {"LC_ALL": "C"}


def test_preservation_virtual_name_and_function():
    env = _env({"pkg": {"_": {"A": "1"}, "install": {"B": "2"}}})
    assert get_module_environment(env) == {"A": "1"}
    assert get_module_environment(env, "install") == {"A": "1", "B": "2"}
    assert get_module_environment(None) == {}
''',
        "issue": {
            "title": "system-environment settings under the physical module name are ignored",
            "description": (
                "`salt.utils.environment.get_module_environment()` reads "
                "`system-environment` settings for a module by its virtual name and "
                "then by its physical file name, which overrides the first. "
                "Settings placed under the physical name (for example `aptpkg` for "
                "the `pkg` module) have no effect. Settings under the virtual name, "
                "including per-function ones, are applied."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.environment import get_module_environment",
                ">>> env = {'__opts__': {'system-environment': {'modules': {'aptpkg': {'_': {'LC_ALL': 'C'}}}}}, '__file__': '/srv/salt/modules/aptpkg.py', '__virtualname__': 'pkg'}",
                ">>> get_module_environment(env)",
            ],
            "expected_behavior": "{'LC_ALL': 'C'}",
            "actual_behavior": "{}",
        },
        "pr": {
            "title": "Look up the physical module name in get_module_environment()",
            "description": "Add the file's module name after the virtual name.",
        },
    },
]
