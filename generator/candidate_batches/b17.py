"""Batch 17: C161-C170 (immutabletypes, fsutils, cache, textformat, timeout, kickstart)."""

from generator.candidate_batches import HDR

CANDIDATES = [
    # ------------------------------------------------------------------ C161
    {
        "cid": "C161",
        "family": "salt.utils.immutabletypes::freeze",
        "source_file": "salt/utils/immutabletypes.py",
        "symbol": "freeze",
        "context_symbols": ["freeze"],
        "mutation_type": "wrong_return",
        "find": "        return ImmutableList(obj)\n",
        "replace": "        return ImmutableSet(obj)\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 'ImmutableSet' == 'ImmutableList'$",
        "regression_tests": ["test_regression_lists_freeze_to_immutable_list"],
        "preservation_tests": ["test_preservation_dicts_sets_scalars"],
        "test_source": HDR + '''
from salt.utils.immutabletypes import freeze


def test_regression_lists_freeze_to_immutable_list():
    assert type(freeze([1, 2])).__name__ == "ImmutableList"


def test_preservation_dicts_sets_scalars():
    assert type(freeze({"a": 1})).__name__ == "ImmutableDict"
    assert type(freeze({1})).__name__ == "ImmutableSet"
    assert freeze(5) == 5
''',
        "issue": {
            "title": "freeze() turns lists into immutable sets",
            "description": (
                "`salt.utils.immutabletypes.freeze([1, 2])` returns an "
                "`ImmutableSet`, so frozen lists lose their order and cannot be "
                "indexed (`freeze([1, 2])[0]` raises TypeError). Dicts and sets are "
                "frozen into the matching immutable types and scalars are returned "
                "unchanged."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.immutabletypes import freeze",
                ">>> type(freeze([1, 2])).__name__",
            ],
            "expected_behavior": "'ImmutableList'",
            "actual_behavior": "'ImmutableSet'",
        },
        "pr": {
            "title": "Freeze lists into ImmutableList",
            "description": "Lists keep their sequence semantics when frozen.",
        },
    },
    # ------------------------------------------------------------------ C162
    {
        "cid": "C162",
        "family": "salt.utils.immutabletypes::ImmutableList.__radd__",
        "source_file": "salt/utils/immutabletypes.py",
        "symbol": "ImmutableList.__radd__",
        "context_symbols": ["ImmutableList.__radd__"],
        "mutation_type": "swapped_operands",
        "find": "        return other + self.__obj\n",
        "replace": "        return self.__obj + other\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \[1, 2, 0\] == \[0, 1, 2\]$",
        "regression_tests": ["test_regression_list_plus_frozen_list"],
        "preservation_tests": ["test_preservation_frozen_list_plus_list"],
        "test_source": HDR + '''
from salt.utils.immutabletypes import freeze


def test_regression_list_plus_frozen_list():
    assert [0] + freeze([1, 2]) == [0, 1, 2]


def test_preservation_frozen_list_plus_list():
    assert freeze([1]) + [2] == [1, 2]
    assert list(freeze([1, 2])) == [1, 2]
''',
        "issue": {
            "title": "list + frozen list puts the frozen items first",
            "description": (
                "Adding a frozen list to a plain list, as in "
                "`[0] + freeze([1, 2])`, returns `[1, 2, 0]`. The plain list's items "
                "should come first. `freeze([1]) + [2]` gives `[1, 2]` as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.immutabletypes import freeze",
                ">>> [0] + freeze([1, 2])",
            ],
            "expected_behavior": "[0, 1, 2]",
            "actual_behavior": "[1, 2, 0]",
        },
        "pr": {
            "title": "Keep operand order in ImmutableList.__radd__",
            "description": "The left operand's items come first.",
        },
    },
    # ------------------------------------------------------------------ C163
    {
        "cid": "C163",
        "family": "salt.utils.immutabletypes::ImmutableSet.__contains__",
        "source_file": "salt/utils/immutabletypes.py",
        "symbol": "ImmutableSet.__contains__",
        "context_symbols": ["ImmutableSet.__contains__"],
        "mutation_type": "inverted_condition",
        "find": "        return key in self.__obj\n",
        "replace": "        return key not in self.__obj\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert False is True$",
        "regression_tests": ["test_regression_member_found"],
        "preservation_tests": ["test_preservation_len_and_iteration"],
        "test_source": HDR + '''
from salt.utils.immutabletypes import freeze


def test_regression_member_found():
    found = "a" in freeze({"a", "b"})
    assert found is True


def test_preservation_len_and_iteration():
    s = freeze({"a", "b"})
    assert len(s) == 2
    assert sorted(s) == ["a", "b"]
''',
        "issue": {
            "title": "Membership test on a frozen set is inverted",
            "description": (
                "For a set frozen with `salt.utils.immutabletypes.freeze()`, "
                "`'a' in freeze({'a', 'b'})` is False and `'z' in ...` is True. "
                "Length and iteration are correct."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.immutabletypes import freeze",
                ">>> 'a' in freeze({'a', 'b'})",
            ],
            "expected_behavior": "True",
            "actual_behavior": "False",
        },
        "pr": {
            "title": "Fix ImmutableSet.__contains__",
            "description": "Delegate the membership test to the wrapped set.",
        },
    },
    # ------------------------------------------------------------------ C164
    {
        "cid": "C164",
        "family": "salt.utils.fsutils::_blkid_output",
        "source_file": "salt/utils/fsutils.py",
        "symbol": "_blkid_output",
        "context_symbols": ["_blkid_output"],
        "mutation_type": "wrong_operator",
        "find": '            if "type" in dev and fs_type:\n',
        "replace": '            if "type" in dev or fs_type:\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert \{'/dev/sda1': \{'uuid': 'abc'\}\} == \{'/dev/sda1': \{'uuid': 'abc', 'type': 'ext4'\}\}$",
        "regression_tests": ["test_regression_type_kept_without_filter"],
        "preservation_tests": ["test_preservation_devices_without_type"],
        "test_source": HDR + '''
from salt.utils.fsutils import _blkid_output


def test_regression_type_kept_without_filter():
    out = "DEVNAME=/dev/sda1\\nUUID=abc\\nTYPE=ext4\\n"
    assert _blkid_output(out) == {"/dev/sda1": {"uuid": "abc", "type": "ext4"}}


def test_preservation_devices_without_type():
    out = "DEVNAME=/dev/sdb\\nUUID=x1\\n\\nDEVNAME=/dev/sdc\\nUUID=x2\\n"
    assert _blkid_output(out) == {"/dev/sdb": {"uuid": "x1"}, "/dev/sdc": {"uuid": "x2"}}
    assert _blkid_output("") == {}
''',
        "issue": {
            "title": "blkid parsing drops the filesystem type when no filter is given",
            "description": (
                "`salt.utils.fsutils._blkid_output()` parses `blkid -o export` "
                "output. Without an `fs_type` filter, the `type` key is removed from "
                "the devices, so callers cannot tell ext4 from xfs. Other keys and "
                "multiple devices are parsed correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.fsutils import _blkid_output",
                ">>> _blkid_output('DEVNAME=/dev/sda1\\nUUID=abc\\nTYPE=ext4\\n')",
            ],
            "expected_behavior": "{'/dev/sda1': {'uuid': 'abc', 'type': 'ext4'}}",
            "actual_behavior": "{'/dev/sda1': {'uuid': 'abc'}}",
        },
        "pr": {
            "title": "Drop the type key only when filtering by type",
            "description": "When filtering, the type is implied; otherwise keep it.",
        },
    },
    # ------------------------------------------------------------------ C165
    {
        "cid": "C165",
        "family": "salt.utils.fsutils::_verify_run",
        "source_file": "salt/utils/fsutils.py",
        "symbol": "_verify_run",
        "context_symbols": ["_verify_run"],
        "mutation_type": "wrong_operator",
        "find": '    if out.get("retcode", 0) and out["stderr"]:\n',
        "replace": '    if out.get("retcode", 0) or out["stderr"]:\n',
        "expected_failure": r"CommandExecutionError: warning: partition table outdated",
        "regression_tests": ["test_regression_success_with_warnings"],
        "preservation_tests": ["test_preservation_failures_raise"],
        "test_source": HDR + '''
import pytest

from salt.exceptions import CommandExecutionError
from salt.utils.fsutils import _verify_run


def test_regression_success_with_warnings():
    assert _verify_run({"retcode": 0, "stderr": "warning: partition table outdated"}) is None


def test_preservation_failures_raise():
    assert _verify_run({"retcode": 0, "stderr": ""}) is None
    with pytest.raises(CommandExecutionError):
        _verify_run({"retcode": 1, "stderr": "boom"}, cmd="blkid")
''',
        "issue": {
            "title": "fsutils treats successful commands with warnings as failures",
            "description": (
                "`salt.utils.fsutils._verify_run()` raises CommandExecutionError "
                "when a command exits with code 0 but writes a warning to stderr, "
                "so btrfs/xfs module calls fail although the tool succeeded. "
                "Failed commands with an error message still raise."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.fsutils import _verify_run",
                ">>> _verify_run({'retcode': 0, 'stderr': 'warning: partition table outdated'})",
            ],
            "expected_behavior": "None (no exception).",
            "actual_behavior": "CommandExecutionError: warning: partition table outdated",
        },
        "pr": {
            "title": "Raise only for failed commands in _verify_run()",
            "description": "A non-zero return code and an error message are both required.",
        },
    },
    # ------------------------------------------------------------------ C166
    {
        "cid": "C166",
        "family": "salt.utils.cache::CacheDict.__setitem__",
        "source_file": "salt/utils/cache.py",
        "symbol": "CacheDict.__setitem__",
        "context_symbols": ["CacheDict.__setitem__"],
        "mutation_type": "missing_statement",
        "find": "        self._key_cache_time[key] = time.time()\n        dict.__setitem__(self, key, val)\n",
        "replace": "        dict.__setitem__(self, key, val)\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert True is False$",
        "regression_tests": ["test_regression_expired_item_removed"],
        "preservation_tests": ["test_preservation_fresh_items"],
        "test_source": HDR + '''
from salt.utils.cache import CacheDict


def test_regression_expired_item_removed():
    d = CacheDict(-1)
    d["a"] = 1
    present = "a" in d
    assert present is False


def test_preservation_fresh_items():
    d = CacheDict(60)
    d["a"] = 1
    assert d["a"] == 1
    assert "a" in d
    assert "b" not in d
''',
        "issue": {
            "title": "CacheDict entries do not expire",
            "description": (
                "`salt.utils.cache.CacheDict(ttl)` should drop entries older than "
                "`ttl` seconds when they are accessed. Entries stored with "
                "`d[key] = value` do not expire: with a negative ttl, `key in d` "
                "is still True right after storing it. Lookups of fresh entries "
                "work."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.cache import CacheDict",
                ">>> d = CacheDict(-1)",
                ">>> d['a'] = 1",
                ">>> 'a' in d",
            ],
            "expected_behavior": "False",
            "actual_behavior": "True",
        },
        "pr": {
            "title": "Record the store time in CacheDict.__setitem__",
            "description": "Expiry needs the time each key was set.",
        },
    },
    # ------------------------------------------------------------------ C167
    {
        "cid": "C167",
        "family": "salt.utils.textformat::TextFormat.__init__",
        "source_file": "salt/utils/textformat.py",
        "symbol": "TextFormat.__init__",
        "context_symbols": ["TextFormat.__init__"],
        "mutation_type": "wrong_default",
        "find": '        if kwargs.get("reset", True):\n',
        "replace": '        if kwargs.get("reset", False):\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert '\\x1b\[31m' == '\\x1b\[0;31m'$",
        "regression_tests": ["test_regression_reset_prefix_by_default"],
        "preservation_tests": ["test_preservation_explicit_reset_flag"],
        "test_source": HDR + '''
from salt.utils.textformat import TextFormat


def test_regression_reset_prefix_by_default():
    assert str(TextFormat("red")) == "\\x1b[0;31m"


def test_preservation_explicit_reset_flag():
    assert str(TextFormat("red", reset=False)) == "\\x1b[31m"
    assert str(TextFormat("red", "bold", reset=True)) == "\\x1b[0;31;1m"
''',
        "issue": {
            "title": "TextFormat no longer resets attributes by default",
            "description": (
                "The `salt.utils.textformat.TextFormat` docstring says the reset "
                "code is prepended by default (`reset=True`). `str(TextFormat('red'))` "
                "is `'\\x1b[31m'` without the reset, so bold or underline from "
                "earlier output carries over. Passing `reset=True` or `reset=False` "
                "explicitly works."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.textformat import TextFormat",
                ">>> str(TextFormat('red'))",
            ],
            "expected_behavior": "'\\x1b[0;31m'",
            "actual_behavior": "'\\x1b[31m'",
        },
        "pr": {
            "title": "Default TextFormat reset to True",
            "description": "Match the documented default.",
        },
    },
    # ------------------------------------------------------------------ C168
    {
        "cid": "C168",
        "family": "salt.utils.textformat::TextFormat.__call__",
        "source_file": "salt/utils/textformat.py",
        "symbol": "TextFormat.__call__",
        "context_symbols": ["TextFormat.__call__"],
        "mutation_type": "inverted_condition",
        "find": '        end = TextFormat("reset") if reset else ""\n',
        "replace": '        end = TextFormat("reset") if not reset else ""\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert '\\x1b\[0;31mhi' == '\\x1b\[0;31mhi\\x1b\[0;0m'$",
        "regression_tests": ["test_regression_text_followed_by_reset"],
        "preservation_tests": ["test_preservation_sequence"],
        "test_source": HDR + '''
from salt.utils.textformat import TextFormat


def test_regression_text_followed_by_reset():
    assert TextFormat("red")("hi") == "\\x1b[0;31mhi\\x1b[0;0m"


def test_preservation_sequence():
    assert str(TextFormat("red")) == "\\x1b[0;31m"
    assert repr(TextFormat("bold", reset=False)) == "\\x1b[1m"
''',
        "issue": {
            "title": "Formatting text with TextFormat leaves the color on",
            "description": (
                "Calling a `salt.utils.textformat.TextFormat` on a string should "
                "wrap it in the format sequence and the reset sequence. "
                "`TextFormat('red')('hi')` has no reset after the text, so "
                "everything printed afterwards is red; `reset=False` adds one "
                "instead. The format sequence itself is correct."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.textformat import TextFormat",
                ">>> TextFormat('red')('hi')",
            ],
            "expected_behavior": "'\\x1b[0;31mhi\\x1b[0;0m'",
            "actual_behavior": "'\\x1b[0;31mhi'",
        },
        "pr": {
            "title": "Append the reset sequence when reset is requested",
            "description": "The reset suffix belongs to reset=True.",
        },
    },
    # ------------------------------------------------------------------ C169
    {
        "cid": "C169",
        "family": "salt.utils.timeout::wait_for",
        "source_file": "salt/utils/timeout.py",
        "symbol": "wait_for",
        "context_symbols": ["wait_for"],
        "mutation_type": "wrong_assignment",
        "find": "            ret = call_ret\n",
        "replace": "            ret = default\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert None == 'ready'$",
        "regression_tests": ["test_regression_returns_truthy_result"],
        "preservation_tests": ["test_preservation_default_on_timeout"],
        "test_source": HDR + '''
from salt.utils.timeout import wait_for


def test_regression_returns_truthy_result():
    assert wait_for(lambda: "ready", timeout=1) == "ready"


def test_preservation_default_on_timeout():
    assert wait_for(lambda: 0, timeout=0.2, step=0.05, default="gave up") == "gave up"
    assert wait_for(lambda x: x, timeout=0.2, step=0.05, func_args=(0,)) is None
''',
        "issue": {
            "title": "wait_for() returns the default even when the function succeeds",
            "description": (
                "`salt.utils.timeout.wait_for(func)` should return the first truthy "
                "value of `func`. It stops waiting at the right time but returns "
                "`default` (None) instead, so `wait_for(lambda: 'ready', timeout=1)` "
                "gives None. When `func` does not succeed, the default is returned "
                "after the timeout as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.timeout import wait_for",
                ">>> wait_for(lambda: 'ready', timeout=1)",
            ],
            "expected_behavior": "'ready'",
            "actual_behavior": "None",
        },
        "pr": {
            "title": "Return the function's result from wait_for()",
            "description": "Keep the truthy value that ended the wait.",
        },
    },
    # ------------------------------------------------------------------ C170
    {
        "cid": "C170",
        "family": "salt.utils.kickstart::line_parsers",
        "source_file": "salt/utils/kickstart.py",
        "symbol": "parse_firewall",
        "context_symbols": ["parse_firewall"],
        "mutation_type": "missing_case",
        "find": '    parser.add_argument("--enable", "--enabled", dest="enable", action="store_true")\n',
        "replace": '    parser.add_argument("--enable", dest="enable", action="store_true")\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert 'SystemExit\(2\)' == \{'enable': True, 'ssh': True\}$",
        "regression_tests": ["test_regression_enabled_spelling"],
        "preservation_tests": ["test_preservation_other_options"],
        "test_source": HDR + '''
import contextlib
import io

from salt.utils.kickstart import parse_firewall


def test_regression_enabled_spelling():
    try:
        # argparse prints its usage message on errors; keep it out of the log.
        with contextlib.redirect_stderr(io.StringIO()):
            result = parse_firewall("firewall --enabled --ssh")
    except SystemExit as exc:
        result = f"SystemExit({exc.code})"
    assert result == {"enable": True, "ssh": True}


def test_preservation_other_options():
    assert parse_firewall("firewall --enable --port=22:tcp") == {"enable": True, "port": "22:tcp"}
    assert parse_firewall("firewall --disabled") == {"disable": True}
''',
        "issue": {
            "title": "Kickstart 'firewall --enabled' is rejected",
            "description": (
                "Kickstart files commonly use `firewall --enabled`, which is a valid "
                "spelling. `salt.utils.kickstart.parse_firewall()` exits with an "
                "argparse usage error for it, while `--enable` and `--disabled` "
                "are accepted."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.kickstart import parse_firewall",
                ">>> parse_firewall('firewall --enabled --ssh')",
            ],
            "expected_behavior": "{'enable': True, 'ssh': True}",
            "actual_behavior": "argparse error 'unrecognized arguments: --enabled' and SystemExit: 2",
        },
        "pr": {
            "title": "Accept --enabled in parse_firewall()",
            "description": "Register the alias like --disabled.",
        },
    },
]
