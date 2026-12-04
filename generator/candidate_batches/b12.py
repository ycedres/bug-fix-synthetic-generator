"""Batch 12: C111-C120 (beacons, doc, mine, sanitizers, value, color, timeutil, event)."""

from generator.candidate_batches import HDR

CANDIDATES = [
    # ------------------------------------------------------------------ C111
    {
        "cid": "C111",
        "family": "salt.utils.beacons::remove_hidden_options",
        "source_file": "salt/utils/beacons.py",
        "symbol": "remove_hidden_options",
        "context_symbols": ["remove_hidden_options"],
        "mutation_type": "inverted_condition",
        "find": "func not in whitelist",
        "replace": "func in whitelist",
        "expected_failure": r"^E\s+(AssertionError: )?assert \[\{'_hidden': 1\}, \{'interval': 5\}\] == \[\{'_allowed': 2\}, \{'interval': 5\}\]$",
        "regression_tests": ["test_regression_whitelisted_hidden_option_kept"],
        "preservation_tests": ["test_preservation_public_options_untouched"],
        "test_source": HDR + '''
from salt.utils.beacons import remove_hidden_options


def test_regression_whitelisted_hidden_option_kept():
    config = [{"_hidden": 1}, {"_allowed": 2}, {"interval": 5}]
    assert remove_hidden_options(config, ["_allowed"]) == [{"_allowed": 2}, {"interval": 5}]


def test_preservation_public_options_untouched():
    config = [{"interval": 5}, {"disable": False}]
    assert remove_hidden_options(config, ["_allowed"]) == [{"interval": 5}, {"disable": False}]
    assert remove_hidden_options([], []) == []
''',
        "issue": {
            "title": "Beacon hidden options: whitelisted entries are removed, others kept",
            "description": (
                "`salt.utils.beacons.remove_hidden_options()` strips beacon options "
                "whose names start with an underscore unless they are in the whitelist. "
                "With `['_allowed']` as the whitelist, `_allowed` is removed and "
                "`_hidden` survives. Options without an underscore are kept as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.beacons import remove_hidden_options",
                ">>> remove_hidden_options([{'_hidden': 1}, {'_allowed': 2}, {'interval': 5}], ['_allowed'])",
            ],
            "expected_behavior": "[{'_allowed': 2}, {'interval': 5}]",
            "actual_behavior": "[{'_hidden': 1}, {'interval': 5}]",
        },
        "pr": {
            "title": "Fix whitelist check in remove_hidden_options()",
            "description": "Drop hidden options that are not whitelisted, keep whitelisted ones.",
        },
    },
    # ------------------------------------------------------------------ C112
    {
        "cid": "C112",
        "family": "salt.utils.beacons::list_to_dict",
        "source_file": "salt/utils/beacons.py",
        "symbol": "list_to_dict",
        "context_symbols": ["list_to_dict"],
        "mutation_type": "off_by_one",
        "find": "    list(map(_config.update, config))\n",
        "replace": "    list(map(_config.update, config[1:]))\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \{'disable': False\} == \{'interval': 10, 'disable': False\}$",
        "regression_tests": ["test_regression_first_entry_included"],
        "preservation_tests": ["test_preservation_empty_and_override"],
        "test_source": HDR + '''
from salt.utils.beacons import list_to_dict


def test_regression_first_entry_included():
    assert list_to_dict([{"interval": 10}, {"disable": False}]) == {"interval": 10, "disable": False}


def test_preservation_empty_and_override():
    assert list_to_dict([]) == {}
    assert list_to_dict([{"a": 1}, {"a": 2}]) == {"a": 2}
''',
        "issue": {
            "title": "Beacon list config loses its first option",
            "description": (
                "`salt.utils.beacons.list_to_dict()` turns a list-style beacon "
                "configuration into a dict. The first entry of the list is missing from "
                "the result, so `[{'interval': 10}, {'disable': False}]` loses its "
                "interval. Later entries are merged correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.beacons import list_to_dict",
                ">>> list_to_dict([{'interval': 10}, {'disable': False}])",
            ],
            "expected_behavior": "{'interval': 10, 'disable': False}",
            "actual_behavior": "{'disable': False}",
        },
        "pr": {
            "title": "Merge every entry in list_to_dict()",
            "description": "Include the first list entry when building the dict.",
        },
    },
    # ------------------------------------------------------------------ C113
    {
        "cid": "C113",
        "family": "salt.utils.doc::strip_rst",
        "source_file": "salt/utils/doc.py",
        "symbol": "strip_rst",
        "context_symbols": ["strip_rst"],
        "mutation_type": "inverted_condition",
        "find": "        if docstring != docstring_new:\n",
        "replace": "        if docstring == docstring_new:\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert '\.\. note:: Be careful\.' == 'Note: Be careful\.'$",
        "regression_tests": ["test_regression_directives_replaced"],
        "preservation_tests": ["test_preservation_empty_and_plain_docstrings"],
        "test_source": HDR + '''
from salt.utils.doc import strip_rst


def test_regression_directives_replaced():
    assert strip_rst({"f": ".. note:: Be careful."})["f"] == "Note: Be careful."
    assert strip_rst({"g": ".. versionadded:: 3006"})["g"] == "New in version 3006"


def test_preservation_empty_and_plain_docstrings():
    assert strip_rst({"f": None}) == {"f": None}
    assert strip_rst({"f": ""}) == {"f": ""}
    assert strip_rst({"f": "Plain text."}) == {"f": "Plain text."}
''',
        "issue": {
            "title": "strip_rst() leaves reStructuredText directives in docstrings",
            "description": (
                "`salt.utils.doc.strip_rst()` replaces directives such as "
                "`.. note::` and `.. versionadded::` with plain text for `sys.doc` "
                "output. The returned docs still contain the raw directives. Docstrings "
                "without directives, and empty ones, come back unchanged as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.doc import strip_rst",
                ">>> strip_rst({'f': '.. note:: Be careful.'})['f']",
            ],
            "expected_behavior": "'Note: Be careful.'",
            "actual_behavior": "'.. note:: Be careful.'",
        },
        "pr": {
            "title": "Store rewritten docstrings in strip_rst()",
            "description": "Write the rewritten docstring back when the substitutions changed it.",
        },
    },
    # ------------------------------------------------------------------ C114
    {
        "cid": "C114",
        "family": "salt.utils.doc::parse_docstring",
        "source_file": "salt/utils/doc.py",
        "symbol": "parse_docstring",
        "context_symbols": ["parse_docstring"],
        "mutation_type": "missing_normalization",
        "find": '.strip().split(", ")',
        "replace": '.strip().split(",")',
        "expected_failure": r"^E\s+(AssertionError: )?assert \['boto3', ' requests'\] == \['boto3', 'requests'\]$",
        "regression_tests": ["test_regression_one_liner_dependencies"],
        "preservation_tests": ["test_preservation_depends_block_and_none"],
        "test_source": HDR + '''
from salt.utils.doc import parse_docstring


def test_regression_one_liner_dependencies():
    doc = "Manage things.\\n\\nRequired python modules: boto3, requests\\n"
    assert parse_docstring(doc)["deps"] == ["boto3", "requests"]


def test_preservation_depends_block_and_none():
    assert parse_docstring(":depends: - boto3\\n")["deps"] == ["boto3"]
    assert parse_docstring("Required python modules: boto3\\n")["deps"] == ["boto3"]
    assert parse_docstring("Nothing here.\\n") == {"full": "Nothing here.\\n", "deps": []}
''',
        "issue": {
            "title": "parse_docstring() keeps a leading space on one-liner dependencies",
            "description": (
                "`salt.utils.doc.parse_docstring()` reads dependencies from a "
                "`Required python modules: boto3, requests` line. The second and later "
                "names come back with a leading space (`' requests'`), so dependency "
                "checks fail to import them. `:depends:` blocks and a single module name "
                "are parsed correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.doc import parse_docstring",
                ">>> parse_docstring('Required python modules: boto3, requests\\n')['deps']",
            ],
            "expected_behavior": "['boto3', 'requests']",
            "actual_behavior": "['boto3', ' requests']",
        },
        "pr": {
            "title": "Split one-liner dependencies on comma and space",
            "description": "The list is written as comma-plus-space separated names.",
        },
    },
    # ------------------------------------------------------------------ C115
    {
        "cid": "C115",
        "family": "salt.utils.mine::parse_function_definition",
        "source_file": "salt/utils/mine.py",
        "symbol": "parse_function_definition",
        "context_symbols": ["parse_function_definition"],
        "mutation_type": "wrong_call",
        "find": 'function_kwargs.pop("mine_function", None)',
        "replace": 'function_kwargs.get("mine_function", None)',
        "expected_failure": r"^E\s+(AssertionError: )?assert \{'mine_function': 'network\.ip_addrs', 'cidr': '10\.0\.0\.0/8'\} == \{'cidr': '10\.0\.0\.0/8'\}$",
        "regression_tests": ["test_regression_list_form_kwargs_exclude_function_name"],
        "preservation_tests": [
            "test_preservation_dict_form",
            "test_preservation_list_form_name_args_and_acl",
        ],
        "test_source": HDR + '''
from salt.utils.mine import parse_function_definition


def test_regression_list_form_kwargs_exclude_function_name():
    definition = ["eth0", {"mine_function": "network.ip_addrs"}, {"cidr": "10.0.0.0/8"}]
    name, args, kwargs, acl = parse_function_definition(definition)
    assert kwargs == {"cidr": "10.0.0.0/8"}


def test_preservation_dict_form():
    out = parse_function_definition({"mine_function": "grains.get", "key": "os"})
    assert out == ("grains.get", [], {"key": "os"}, {})


def test_preservation_list_form_name_args_and_acl():
    definition = ["eth0", {"mine_function": "network.ip_addrs"}, {"allow_tgt": "web*"}]
    name, args, kwargs, acl = parse_function_definition(definition)
    assert name == "network.ip_addrs"
    assert args == ["eth0"]
    assert acl == {"allow_tgt": "web*"}
''',
        "issue": {
            "title": "List-style mine_functions pass mine_function as a keyword argument",
            "description": (
                "For a list-style mine definition such as "
                "`['eth0', {'mine_function': 'network.ip_addrs'}, {'cidr': '10.0.0.0/8'}]`, "
                "`salt.utils.mine.parse_function_definition()` returns `mine_function` "
                "among the keyword arguments, so the called function receives an "
                "unexpected `mine_function=` argument. The function name, positional "
                "arguments and ACL are correct, and dict-style definitions work."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.mine import parse_function_definition",
                ">>> parse_function_definition(['eth0', {'mine_function': 'network.ip_addrs'}, {'cidr': '10.0.0.0/8'}])[2]",
            ],
            "expected_behavior": "{'cidr': '10.0.0.0/8'}",
            "actual_behavior": "{'mine_function': 'network.ip_addrs', 'cidr': '10.0.0.0/8'}",
        },
        "pr": {
            "title": "Remove mine_function from list-style kwargs",
            "description": "Take the function name out of the keyword arguments for list definitions.",
        },
    },
    # ------------------------------------------------------------------ C116
    {
        "cid": "C116",
        "family": "salt.utils.sanitizers::mask_args_value",
        "source_file": "salt/utils/sanitizers.py",
        "symbol": "mask_args_value",
        "context_symbols": ["mask_args_value"],
        "mutation_type": "wrong_operator",
        "find": 'mask) and ":" in line',
        "replace": 'mask) or ":" in line',
        "expected_failure": r"^E\s+(AssertionError: )?assert 'host: \*\* hidden \*\*\\nuser: \*\* hidden \*\*' == 'host: \*\* hidden \*\*\\nuser: root'$",
        "regression_tests": ["test_regression_only_matching_line_masked"],
        "preservation_tests": ["test_preservation_no_mask"],
        "test_source": HDR + '''
from salt.utils.sanitizers import mask_args_value


def test_regression_only_matching_line_masked():
    data = "host: 10.0.0.1\\nuser: root"
    assert mask_args_value(data, "host*") == "host: ** hidden **\\nuser: root"


def test_preservation_no_mask():
    data = "host: 10.0.0.1\\nuser: root"
    assert mask_args_value(data, None) == data
    assert mask_args_value(data, "") == data
''',
        "issue": {
            "title": "mask_args_value() hides unrelated key: value lines",
            "description": (
                "`salt.utils.sanitizers.mask_args_value()` masks the roster line that "
                "matches the given pattern. With the pattern `host*`, the `user:` line is "
                "hidden as well, so the roster output loses unrelated values. Without a "
                "pattern the data is returned unchanged."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.sanitizers import mask_args_value",
                ">>> mask_args_value('host: 10.0.0.1\\nuser: root', 'host*')",
            ],
            "expected_behavior": "'host: ** hidden **\\nuser: root'",
            "actual_behavior": "'host: ** hidden **\\nuser: ** hidden **'",
        },
        "pr": {
            "title": "Only mask lines matching the pattern",
            "description": "A line is masked when it matches the pattern and has a key/value separator.",
        },
    },
    # ------------------------------------------------------------------ C117
    {
        "cid": "C117",
        "family": "salt.utils.value::xor",
        "source_file": "salt/utils/value.py",
        "symbol": "xor",
        "context_symbols": ["xor"],
        "mutation_type": "wrong_operator",
        "find": "        sum_ = sum_ ^ bool(value)\n",
        "replace": "        sum_ = sum_ or bool(value)\n",
        "expected_failure": r"where True = xor\(True, True\)",
        "regression_tests": ["test_regression_two_true_values"],
        "preservation_tests": ["test_preservation_basic_cases"],
        "test_source": HDR + '''
from salt.utils.value import xor


def test_regression_two_true_values():
    assert xor(True, True) is False


def test_preservation_basic_cases():
    assert xor() is False
    assert xor(1) is True
    assert xor(0, 0) is False
    assert xor(1, 0) is True
    assert xor(0, "a") is True
''',
        "issue": {
            "title": "salt.utils.value.xor() returns True for two true values",
            "description": (
                "`xor(True, True)` returns True. Mutually exclusive options validated "
                "with it are then accepted together. Calls with zero or one true value "
                "give the right answer."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.value import xor",
                ">>> xor(True, True)",
            ],
            "expected_behavior": "False",
            "actual_behavior": "True",
        },
        "pr": {
            "title": "Use exclusive or in xor()",
            "description": "Combine the values with exclusive or rather than inclusive or.",
        },
    },
    # ------------------------------------------------------------------ C118
    {
        "cid": "C118",
        "family": "salt.utils.color::get_colors",
        "source_file": "salt/utils/color.py",
        "symbol": "get_colors",
        "context_symbols": ["get_colors"],
        "mutation_type": "missing_condition",
        "max_changed_lines": 2,
        "find": '                if color == "ENDC":\n                    continue\n',
        "replace": "",
        "expected_failure": r"^E\s+(AssertionError: )?assert '\\x1b\[0;31m' == '\\x1b\[0;0m'$",
        "regression_tests": ["test_regression_single_color_keeps_reset"],
        "preservation_tests": ["test_preservation_default_and_disabled"],
        "test_source": HDR + '''
from salt.utils.color import get_colors
from salt.utils.textformat import TextFormat


def test_regression_single_color_keeps_reset():
    colors = get_colors("RED")
    assert str(colors["ENDC"]) == str(TextFormat("reset"))


def test_preservation_default_and_disabled():
    colors = get_colors("RED")
    assert str(colors["GREEN"]) == str(TextFormat("red"))
    assert str(get_colors()["ENDC"]) == str(TextFormat("reset"))
    assert set(get_colors(False).values()) == {""}
''',
        "issue": {
            "title": "get_colors('RED') makes the reset code red too",
            "description": (
                "`salt.utils.color.get_colors('RED')` sets the colors to red, which is "
                "intended, but the `ENDC` entry is also red instead of the reset "
                "sequence. Output colored this way does not return to the terminal's "
                "default color. `get_colors()` and `get_colors(False)` behave correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.color import get_colors",
                ">>> str(get_colors('RED')['ENDC'])",
            ],
            "expected_behavior": "The reset sequence '\\x1b[0;0m'.",
            "actual_behavior": "The red color sequence.",
        },
        "pr": {
            "title": "Keep ENDC as reset in single-color mode",
            "description": "Skip the reset entry when applying one color to every key.",
        },
    },
    # ------------------------------------------------------------------ C119
    {
        "cid": "C119",
        "family": "salt.utils.timeutil::get_timestamp_at",
        "source_file": "salt/utils/timeutil.py",
        "symbol": "get_timestamp_at",
        "context_symbols": ["get_timestamp_at"],
        "mutation_type": "missing_normalization",
        "find": '            time_in = time_in.replace("h", ":")\n',
        "replace": '            time_in = time_in.replace("h", "")\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert 130 == 90$",
        "regression_tests": ["test_regression_hours_and_minutes_string"],
        "preservation_tests": [
            "test_preservation_minutes_and_timestamps",
        ],
        "test_source": HDR + '''
import time
from datetime import datetime

from salt.utils.timeutil import get_timestamp_at


def _minutes_from_now(ts):
    now = time.mktime(datetime.utcnow().timetuple())
    return round((ts - now) / 60)


def test_regression_hours_and_minutes_string():
    assert _minutes_from_now(get_timestamp_at(time_in="1h30m")) == 90


def test_preservation_minutes_and_timestamps():
    assert _minutes_from_now(get_timestamp_at(time_in=45)) == 45
    assert _minutes_from_now(get_timestamp_at(time_in="20m")) == 20
    assert get_timestamp_at(time_at=1700000000) == 1700000000
''',
        "issue": {
            "title": "get_timestamp_at(time_in='1h30m') schedules 130 minutes ahead",
            "description": (
                "`salt.utils.timeutil.get_timestamp_at()` accepts a delay like `1h30m`. "
                "That value is read as 130 minutes instead of one hour and thirty "
                "minutes. Plain minute values (`45` or `'20m'`) and absolute timestamps "
                "are handled correctly."
            ),
            "steps_to_reproduce": [
                ">>> import time; from datetime import datetime",
                ">>> from salt.utils.timeutil import get_timestamp_at",
                ">>> round((get_timestamp_at(time_in='1h30m') - time.mktime(datetime.utcnow().timetuple())) / 60)",
            ],
            "expected_behavior": "90",
            "actual_behavior": "130",
        },
        "pr": {
            "title": "Parse hours in get_timestamp_at() delays",
            "description": "Treat the 'h' as the hours/minutes separator before splitting.",
        },
    },
    # ------------------------------------------------------------------ C120
    {
        "cid": "C120",
        "family": "salt.utils.event::tagify",
        "source_file": "salt/utils/event.py",
        "symbol": "tagify",
        "context_symbols": ["tagify"],
        "mutation_type": "missing_condition",
        "find": "    return TAGPARTER.join([part for part in parts if part])\n",
        "replace": "    return TAGPARTER.join(parts)\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 'salt//abc' == 'salt/abc'$",
        "regression_tests": ["test_regression_empty_prefix_skipped"],
        "preservation_tests": ["test_preservation_prefix_and_list_suffix"],
        "test_source": HDR + '''
from salt.utils.event import tagify


def test_regression_empty_prefix_skipped():
    assert tagify("abc") == "salt/abc"


def test_preservation_prefix_and_list_suffix():
    assert tagify(["20240315103000123456", "ret"], "job") == "salt/job/20240315103000123456/ret"
    assert tagify("start", "custom") == "salt/custom/start"
''',
        "issue": {
            "title": "tagify() without a prefix produces a double slash",
            "description": (
                "`salt.utils.event.tagify('abc')` builds the event tag `salt//abc`; "
                "listeners matching `salt/abc` miss it. Tags built with a prefix, or "
                "from a list suffix, look correct."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.event import tagify",
                ">>> tagify('abc')",
            ],
            "expected_behavior": "'salt/abc'",
            "actual_behavior": "'salt//abc'",
        },
        "pr": {
            "title": "Skip empty parts in tagify()",
            "description": "Join only non-empty tag parts.",
        },
    },
]
