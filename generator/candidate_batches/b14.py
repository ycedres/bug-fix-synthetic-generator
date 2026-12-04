"""Batch 14: C131-C140 (kickstart, aggregation, zfs, configcomparer, yamlencoding)."""

from generator.candidate_batches import HDR

CANDIDATES = [
    # ------------------------------------------------------------------ C131
    {
        "cid": "C131",
        "family": "salt.utils.kickstart::line_parsers",
        "source_file": "salt/utils/kickstart.py",
        "symbol": "clean_args",
        "context_symbols": ["clean_args"],
        "mutation_type": "wrong_condition",
        "find": "        if not args[arg]:\n",
        "replace": "        if args[arg] is None:\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \{'name': 'web', 'gid': '10', 'system': False\} == \{'name': 'web', 'gid': '10'\}$",
        "regression_tests": ["test_regression_unset_flags_removed"],
        "preservation_tests": ["test_preservation_set_values_kept"],
        "test_source": HDR + '''
from salt.utils.kickstart import clean_args


def test_regression_unset_flags_removed():
    args = {"name": "web", "gid": "10", "system": False, "home": None}
    assert clean_args(args) == {"name": "web", "gid": "10"}


def test_preservation_set_values_kept():
    assert clean_args({"name": "web", "system": True}) == {"name": "web", "system": True}
    assert clean_args({"home": None}) == {}
''',
        "issue": {
            "title": "Kickstart parsing keeps unset flags as False",
            "description": (
                "`salt.utils.kickstart.clean_args()` drops arguments that were not "
                "passed on a kickstart line, so the parsed result only lists the "
                "options that appear. Unset `store_true` flags now remain in the "
                "result as `False`, so a `group` or `clearpart` line produces many "
                "extra keys. Options that were not given and have no value (`None`) "
                "are removed as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.kickstart import clean_args",
                ">>> clean_args({'name': 'web', 'gid': '10', 'system': False, 'home': None})",
            ],
            "expected_behavior": "{'name': 'web', 'gid': '10'}",
            "actual_behavior": "{'name': 'web', 'gid': '10', 'system': False}",
        },
        "pr": {
            "title": "Drop falsy arguments in clean_args()",
            "description": "Arguments that were not passed are removed whatever their default.",
        },
    },
    # ------------------------------------------------------------------ C132
    {
        "cid": "C132",
        "family": "salt.utils.kickstart::line_parsers",
        "source_file": "salt/utils/kickstart.py",
        "symbol": "parse_clearpart",
        "context_symbols": ["parse_clearpart"],
        "mutation_type": "wrong_key",
        "find": '    parser.add_argument("--initlabel", dest="init_label", action="store_true")\n',
        "replace": '    parser.add_argument("--initlabel", dest="initlabel", action="store_true")\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert \{'all': True, 'initlabel': True\} == \{'all': True, 'init_label': True\}$",
        "regression_tests": ["test_regression_initlabel_spelling"],
        "preservation_tests": ["test_preservation_other_options"],
        "test_source": HDR + '''
from salt.utils.kickstart import parse_clearpart


def test_regression_initlabel_spelling():
    assert parse_clearpart("clearpart --all --initlabel") == {"all": True, "init_label": True}


def test_preservation_other_options():
    assert parse_clearpart("clearpart --all --drives=sda") == {"all": True, "drives": "sda"}
    assert parse_clearpart("clearpart --init_label") == {"init_label": True}
''',
        "issue": {
            "title": "clearpart --initlabel is stored under a different key than --init_label",
            "description": (
                "Kickstart accepts both `--initlabel` and `--init_label` on a "
                "`clearpart` line. `salt.utils.kickstart.parse_clearpart()` returns "
                "`init_label` for the underscore spelling but `initlabel` for the "
                "other, so the converted SLS ignores the option. Other clearpart "
                "options parse correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.kickstart import parse_clearpart",
                ">>> parse_clearpart('clearpart --all --initlabel')",
            ],
            "expected_behavior": "{'all': True, 'init_label': True}",
            "actual_behavior": "{'all': True, 'initlabel': True}",
        },
        "pr": {
            "title": "Store --initlabel as init_label",
            "description": "Both spellings of the option map to the same key.",
        },
    },
    # ------------------------------------------------------------------ C133
    {
        "cid": "C133",
        "family": "salt.utils.aggregation::levelise",
        "source_file": "salt/utils/aggregation.py",
        "symbol": "levelise",
        "context_symbols": ["levelise"],
        "mutation_type": "off_by_one",
        "find": "        return True, level - 1\n",
        "replace": "        return True, level\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \(True, 2\) == \(True, 1\)$",
        "regression_tests": ["test_regression_integer_level_decrements"],
        "preservation_tests": ["test_preservation_bool_and_sequence_levels"],
        "test_source": HDR + '''
from salt.utils.aggregation import levelise


def test_regression_integer_level_decrements():
    assert levelise(2) == (True, 1)


def test_preservation_bool_and_sequence_levels():
    assert levelise(True) == (True, True)
    assert levelise(False) == (False, False)
    assert levelise(0) == (False, False)
    assert levelise("10") == (True, "0")
    assert levelise([1, 0]) == (True, [0])
''',
        "issue": {
            "title": "Aggregation with an integer level merges too deep",
            "description": (
                "`salt.utils.aggregation.levelise(n)` decides whether the current "
                "level merges deeply and what level the next one gets. An integer "
                "level is passed on unchanged (`levelise(2)` gives `(True, 2)`), so "
                "deep merging does not stop after `n` levels. Boolean and sequence "
                "levels are handled correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.aggregation import levelise",
                ">>> levelise(2)",
            ],
            "expected_behavior": "(True, 1)",
            "actual_behavior": "(True, 2)",
        },
        "pr": {
            "title": "Decrement integer levels in levelise()",
            "description": "The next level is one less than the current one.",
        },
    },
    # ------------------------------------------------------------------ C134
    {
        "cid": "C134",
        "family": "salt.utils.aggregation::mark",
        "source_file": "salt/utils/aggregation.py",
        "symbol": "mark",
        "context_symbols": ["mark"],
        "mutation_type": "wrong_type_check",
        "find": "    if isinstance(obj, (list, tuple, set)):\n",
        "replace": "    if isinstance(obj, (list, set)):\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \[\('a', 'b'\)\] == \['a', 'b'\]$",
        "regression_tests": ["test_regression_tuple_becomes_sequence_of_items"],
        "preservation_tests": ["test_preservation_lists_dicts_scalars"],
        "test_source": HDR + '''
from salt.utils.aggregation import mark


def test_regression_tuple_becomes_sequence_of_items():
    assert mark(("a", "b")) == ["a", "b"]


def test_preservation_lists_dicts_scalars():
    assert mark(["a"]) == ["a"]
    assert mark("a") == ["a"]
    assert mark({"k": 1}) == {"k": 1}
''',
        "issue": {
            "title": "aggregation.mark() wraps a tuple instead of converting it",
            "description": (
                "`salt.utils.aggregation.mark()` turns lists into a `Sequence` of "
                "their items and wraps scalars in a one-item `Sequence`. A tuple is "
                "wrapped as a single item (`[('a', 'b')]`), so merging it with a list "
                "keeps the tuple as one element. Lists, dicts and scalars are "
                "converted correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.aggregation import mark",
                ">>> mark(('a', 'b'))",
            ],
            "expected_behavior": "['a', 'b']",
            "actual_behavior": "[('a', 'b')]",
        },
        "pr": {
            "title": "Treat tuples as sequences in mark()",
            "description": "Convert tuples item by item, like lists and sets.",
        },
    },
    # ------------------------------------------------------------------ C135
    {
        "cid": "C135",
        "family": "salt.utils.aggregation::aggregate",
        "source_file": "salt/utils/aggregation.py",
        "symbol": "aggregate",
        "context_symbols": ["aggregate"],
        "mutation_type": "inverted_condition",
        "find": "            if value not in obj_a:\n",
        "replace": "            if value in obj_a:\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \['a', 'b', 'b'\] == \['a', 'b', 'c'\]$",
        "regression_tests": ["test_regression_sequences_merge_new_items"],
        "preservation_tests": ["test_preservation_maps_and_scalars"],
        "test_source": HDR + '''
from salt.utils.aggregation import aggregate


def test_regression_sequences_merge_new_items():
    assert aggregate(["a", "b"], ["b", "c"], True) == ["a", "b", "c"]


def test_preservation_maps_and_scalars():
    assert aggregate("first", "second") == "second"
    assert aggregate({"a": 1}, {"b": 2}, True) == {"a": 1, "b": 2}
    assert aggregate({"a": 1}, {"a": 2}) == {"a": 2}
''',
        "issue": {
            "title": "Deep aggregation of lists duplicates shared items and drops new ones",
            "description": (
                "`salt.utils.aggregation.aggregate(['a', 'b'], ['b', 'c'], True)` "
                "should merge the second list into the first. The result is "
                "`['a', 'b', 'b']`: the shared item is repeated and the new item is "
                "missing. Merging dicts and scalars works."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.aggregation import aggregate",
                ">>> aggregate(['a', 'b'], ['b', 'c'], True)",
            ],
            "expected_behavior": "['a', 'b', 'c']",
            "actual_behavior": "['a', 'b', 'b']",
        },
        "pr": {
            "title": "Append only new items when aggregating sequences",
            "description": "Items already present in the first sequence are skipped.",
        },
    },
    # ------------------------------------------------------------------ C136
    {
        "cid": "C136",
        "family": "salt.utils.zfs::from_size",
        "source_file": "salt/utils/zfs.py",
        "symbol": "from_size",
        "context_symbols": ["from_size"],
        "mutation_type": "off_by_one",
        "find": "        v_multiplier = math.pow(1024, zfs_size.index(v_unit) + 1)\n",
        "replace": "        v_multiplier = math.pow(1024, zfs_size.index(v_unit))\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 1 == 1024$",
        "regression_tests": ["test_regression_kilobytes"],
        "preservation_tests": ["test_preservation_none_and_plain_numbers"],
        "test_source": HDR + '''
from salt.utils.zfs import from_size


def test_regression_kilobytes():
    assert from_size("1K") == 1024


def test_preservation_none_and_plain_numbers():
    assert from_size("none") is None
    assert from_size(None) is None
    assert from_size(1000) == 1000
''',
        "issue": {
            "title": "zfs from_size() is off by a factor of 1024",
            "description": (
                "`salt.utils.zfs.from_size('1K')` converts a zfs size to bytes. It "
                "returns 1 instead of 1024; `'1G'` gives the number of bytes in a "
                "megabyte. Quota and reservation comparisons are wrong as a result. "
                "Plain numbers and `none` are converted correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.zfs import from_size",
                ">>> from_size('1K')",
            ],
            "expected_behavior": "1024",
            "actual_behavior": "1",
        },
        "pr": {
            "title": "Fix unit exponent in zfs from_size()",
            "description": "K is 1024**1, M is 1024**2, and so on.",
        },
    },
    # ------------------------------------------------------------------ C137
    {
        "cid": "C137",
        "family": "salt.utils.zfs::from_bool",
        "source_file": "salt/utils/zfs.py",
        "symbol": "from_bool",
        "context_symbols": ["from_bool"],
        "mutation_type": "missing_case",
        "find": '    if value in ["on", "yes"]:\n',
        "replace": '    if value in ["on"]:\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert 'yes' is True$",
        "regression_tests": ["test_regression_yes_is_true"],
        "preservation_tests": ["test_preservation_other_values"],
        "test_source": HDR + '''
from salt.utils.zfs import from_bool


def test_regression_yes_is_true():
    assert from_bool("yes") is True


def test_preservation_other_values():
    assert from_bool("on") is True
    assert from_bool("off") is False
    assert from_bool("no") is False
    assert from_bool("none") is None
    assert from_bool("lz4") == "lz4"
''',
        "issue": {
            "title": "zfs from_bool('yes') is not converted to True",
            "description": (
                "`salt.utils.zfs.from_bool()` converts zfs boolean values to Python. "
                "`'yes'` is returned unchanged as a string, while `'no'` becomes "
                "False, so yes/no properties such as `readonly` are reported "
                "inconsistently. `'on'`, `'off'` and `'none'` are converted correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.zfs import from_bool",
                ">>> from_bool('yes'), from_bool('no')",
            ],
            "expected_behavior": "(True, False)",
            "actual_behavior": "('yes', False)",
        },
        "pr": {
            "title": "Convert 'yes' to True in zfs from_bool()",
            "description": "yes/no is the alternate spelling of on/off.",
        },
    },
    # ------------------------------------------------------------------ C138
    {
        "cid": "C138",
        "family": "salt.utils.configcomparer::compare_and_update_config",
        "source_file": "salt/utils/configcomparer.py",
        "symbol": "compare_and_update_config",
        "context_symbols": ["compare_and_update_config"],
        "mutation_type": "off_by_one",
        "find": "                del update_config[len(config) :]\n",
        "replace": "                del update_config[len(config) + 1 :]\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \['a', 'b'\] == \['a'\]$",
        "regression_tests": ["test_regression_extra_list_items_trimmed"],
        "preservation_tests": ["test_preservation_growing_lists_and_scalars"],
        "test_source": HDR + '''
from salt.utils.configcomparer import compare_and_update_config


def test_regression_extra_list_items_trimmed():
    changes = {}
    assert compare_and_update_config(["a"], ["a", "b", "c"], changes) == ["a"]


def test_preservation_growing_lists_and_scalars():
    changes = {}
    assert compare_and_update_config(["a", "b"], ["a"], changes) == ["a", "b"]
    assert changes == {"[1]": {"new": "b", "old": None}}
    changes = {}
    assert compare_and_update_config("x", "y", changes) == "x"
    assert changes == {"": {"new": "x", "old": "y"}}
''',
        "issue": {
            "title": "compare_and_update_config() leaves one stale list item",
            "description": (
                "When the new config list is shorter than the existing one, "
                "`salt.utils.configcomparer.compare_and_update_config()` reports the "
                "extra items as removed in `changes`, but one of them is still in "
                "the returned list: `(['a'], ['a', 'b', 'c'])` returns `['a', 'b']`. "
                "Growing lists and scalar values are updated correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.configcomparer import compare_and_update_config",
                ">>> compare_and_update_config(['a'], ['a', 'b', 'c'], {})",
            ],
            "expected_behavior": "['a']",
            "actual_behavior": "['a', 'b']",
        },
        "pr": {
            "title": "Trim the updated list to the config length",
            "description": "Remove every item past the end of the new list.",
        },
    },
    # ------------------------------------------------------------------ C139
    {
        "cid": "C139",
        "family": "salt.utils.configcomparer::compare_and_update_config",
        "source_file": "salt/utils/configcomparer.py",
        "symbol": "compare_and_update_config",
        "context_symbols": ["compare_and_update_config"],
        "mutation_type": "wrong_format",
        "find": '                    _namespace = f"{namespace}.{_namespace}"\n',
        "replace": '                    _namespace = f"{namespace}{_namespace}"\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert \{'ab': \{'new': 1, 'old': 2\}\} == \{'a\.b': \{'new': 1, 'old': 2\}\}$",
        "regression_tests": ["test_regression_nested_key_path"],
        "preservation_tests": ["test_preservation_top_level_and_list_paths"],
        "test_source": HDR + '''
from salt.utils.configcomparer import compare_and_update_config


def test_regression_nested_key_path():
    changes = {}
    compare_and_update_config({"a": {"b": 1}}, {"a": {"b": 2}}, changes)
    assert changes == {"a.b": {"new": 1, "old": 2}}


def test_preservation_top_level_and_list_paths():
    changes = {}
    assert compare_and_update_config({"x": 1}, {"x": 2, "y": 3}, changes) == {"x": 1, "y": 3}
    assert changes == {"x": {"new": 1, "old": 2}}
    changes = {}
    compare_and_update_config(["a", "b"], ["a"], changes, namespace="ports")
    assert changes == {"ports[1]": {"new": "b", "old": None}}
''',
        "issue": {
            "title": "Nested config changes are reported under run-together key paths",
            "description": (
                "`salt.utils.configcomparer.compare_and_update_config()` records "
                "changes in a dict keyed by the dotted path of the setting. When `b` "
                "inside `a` differs, the key is `ab` instead of `a.b`, which is "
                "ambiguous and does not match the config layout. Top-level keys and "
                "list index paths are reported correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.configcomparer import compare_and_update_config",
                ">>> changes = {}",
                ">>> compare_and_update_config({'a': {'b': 1}}, {'a': {'b': 2}}, changes)",
                ">>> changes",
            ],
            "expected_behavior": "{'a.b': {'new': 1, 'old': 2}}",
            "actual_behavior": "{'ab': {'new': 1, 'old': 2}}",
        },
        "pr": {
            "title": "Separate nested dict keys with a dot in change paths",
            "description": "Restore the dotted namespace for nested dict keys.",
        },
    },
    # ------------------------------------------------------------------ C140
    {
        "cid": "C140",
        "family": "salt.utils.yamlencoding::yaml_encode",
        "source_file": "salt/utils/yamlencoding.py",
        "symbol": "yaml_encode",
        "context_symbols": ["yaml_encode"],
        "mutation_type": "wrong_index",
        "find": '    tag = ynode.tag.rsplit(":", 1)[-1]\n',
        "replace": '    tag = ynode.tag.rsplit(":", 1)[0]\n',
        "expected_failure": r"""^E\s+(AssertionError: )?assert 'yes' == '"yes"'$""",
        "regression_tests": ["test_regression_strings_are_quoted"],
        "preservation_tests": ["test_preservation_numbers_bools_and_errors"],
        "test_source": HDR + '''
import pytest

from salt.utils.yamlencoding import yaml_encode


def test_regression_strings_are_quoted():
    assert yaml_encode("yes") == '"yes"'


def test_preservation_numbers_bools_and_errors():
    assert yaml_encode(5) == "5"
    assert yaml_encode(True) == "true"
    with pytest.raises(TypeError):
        yaml_encode([1, 2])
''',
        "issue": {
            "title": "yaml_encode() leaves strings unquoted",
            "description": (
                "The `yaml_encode` Jinja filter quotes strings so that values such as "
                "`yes` stay strings in the rendered SLS. `yaml_encode('yes')` returns "
                "the bare `yes`, which YAML loads as a boolean. Numbers, booleans and "
                "the error for non-scalar data are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.yamlencoding import yaml_encode",
                ">>> yaml_encode('yes')",
            ],
            "expected_behavior": "'\"yes\"'",
            "actual_behavior": "'yes'",
        },
        "pr": {
            "title": "Read the type name from the node tag in yaml_encode()",
            "description": "Use the last component of the YAML tag to detect strings.",
        },
    },
]
