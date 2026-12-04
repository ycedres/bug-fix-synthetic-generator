"""Batch 23: C221-C230 (pillar, renderers, returners, beacons, grains helpers)."""

from generator.candidate_batches import HDR

CANDIDATES = [
    # ------------------------------------------------------------------ C221
    {
        "cid": "C221",
        "family": "salt.pillar.stack::_merge_list",
        "source_file": "salt/pillar/stack.py",
        "symbol": "_merge_list",
        "context_symbols": ["_merge_list"],
        "mutation_type": "wrong_default",
        "find": '    strategy = "merge-last"\n',
        "replace": '    strategy = "merge-first"\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert \['b', 'a'\] == \['a', 'b'\]$",
        "regression_tests": ["test_regression_default_appends"],
        "preservation_tests": ["test_preservation_explicit_strategies"],
        "test_source": HDR + '''
from salt.pillar.stack import _merge_list


def test_regression_default_appends():
    assert _merge_list(["a"], ["b"]) == ["a", "b"]


def test_preservation_explicit_strategies():
    assert _merge_list(["a"], [{"__": "overwrite"}, "x"]) == ["x"]
    assert _merge_list(["a", "b"], [{"__": "remove"}, "a"]) == ["b"]
    assert _merge_list(["a"], [{"__": "merge-first"}, "b"]) == ["b", "a"]
    assert _merge_list(["a"], [{"__": "merge-last"}, "b"]) == ["a", "b"]
''',
        "issue": {
            "title": "PillarStack prepends lists when no strategy is given",
            "description": (
                "When a list in a PillarStack file names no strategy, it should be "
                "appended (`merge-last`). "
                "`salt.pillar.stack._merge_list(['a'], ['b'])` returns `['b', 'a']`, "
                "so later stack files end up in front. Lists that name a strategy "
                "with a `__` entry are merged as requested."
            ),
            "steps_to_reproduce": [
                ">>> from salt.pillar.stack import _merge_list",
                ">>> _merge_list(['a'], ['b'])",
            ],
            "expected_behavior": "['a', 'b']",
            "actual_behavior": "['b', 'a']",
        },
        "pr": {
            "title": "Default PillarStack list merging to merge-last",
            "description": "Match the documented default strategy.",
        },
    },
    # ------------------------------------------------------------------ C222
    {
        "cid": "C222",
        "family": "salt.pillar.stack::_cleanup",
        "source_file": "salt/pillar/stack.py",
        "symbol": "_cleanup",
        "context_symbols": ["_cleanup"],
        "mutation_type": "missing_branch",
        "max_changed_lines": 2,
        "find": '        elif isinstance(obj, list) and isinstance(obj[0], dict) and "__" in obj[0]:\n            del obj[0]\n',
        "replace": "",
        "expected_failure": r"^E\s+(AssertionError: )?assert \[\{'__': 'overwrite'\}, 'x'\] == \['x'\]$",
        "regression_tests": ["test_regression_list_strategy_marker_removed"],
        "preservation_tests": ["test_preservation_dicts_and_plain_lists"],
        "test_source": HDR + '''
from salt.pillar.stack import _cleanup


def test_regression_list_strategy_marker_removed():
    assert _cleanup([{"__": "overwrite"}, "x"]) == ["x"]


def test_preservation_dicts_and_plain_lists():
    assert _cleanup({"__": "merge-last", "a": {"__": "overwrite", "b": 1}}) == {"a": {"b": 1}}
    assert _cleanup(["x", "y"]) == ["x", "y"]
    assert _cleanup(None) is None
''',
        "issue": {
            "title": "PillarStack leaves strategy markers in list pillars",
            "description": (
                "After merging, `salt.pillar.stack._cleanup()` removes the `__` "
                "strategy markers from the pillar data. In a list like "
                "`[{'__': 'overwrite'}, 'x']` the marker stays in the final pillar, "
                "so minions see an extra `{'__': 'overwrite'}` item. Markers in "
                "dicts are removed correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.pillar.stack import _cleanup",
                ">>> _cleanup([{'__': 'overwrite'}, 'x'])",
            ],
            "expected_behavior": "['x']",
            "actual_behavior": "[{'__': 'overwrite'}, 'x']",
        },
        "pr": {
            "title": "Remove strategy markers from lists in _cleanup()",
            "description": "Lists carry their marker as the first item.",
        },
    },
    # ------------------------------------------------------------------ C223
    {
        "cid": "C223",
        "family": "salt.pillar.git_pillar::_extract_key_val",
        "source_file": "salt/pillar/git_pillar.py",
        "symbol": "_extract_key_val",
        "context_symbols": ["_extract_key_val"],
        "mutation_type": "wrong_index",
        "find": "    val = delimiter.join(pieces[1:])\n",
        "replace": "    val = pieces[1]\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \('env', 'a'\) == \('env', 'a=b'\)$",
        "regression_tests": ["test_regression_value_with_delimiter"],
        "preservation_tests": ["test_preservation_simple_and_custom_delimiter"],
        "test_source": HDR + '''
from salt.pillar.git_pillar import _extract_key_val


def test_regression_value_with_delimiter():
    assert _extract_key_val("env=a=b") == ("env", "a=b")


def test_preservation_simple_and_custom_delimiter():
    assert _extract_key_val("foo=bar") == ("foo", "bar")
    assert _extract_key_val("root:pillar", ":") == ("root", "pillar")
''',
        "issue": {
            "title": "git_pillar truncates option values that contain '='",
            "description": (
                "`salt.pillar.git_pillar._extract_key_val('env=a=b')` returns "
                "`('env', 'a')`; everything after the second `=` is lost. Simple "
                "`key=value` strings and custom delimiters work."
            ),
            "steps_to_reproduce": [
                ">>> from salt.pillar.git_pillar import _extract_key_val",
                ">>> _extract_key_val('env=a=b')",
            ],
            "expected_behavior": "('env', 'a=b')",
            "actual_behavior": "('env', 'a')",
        },
        "pr": {
            "title": "Keep the rest of the string as the value",
            "description": "Only the first delimiter separates key and value.",
        },
    },
    # ------------------------------------------------------------------ C224
    {
        "cid": "C224",
        "family": "salt.renderers.stateconf::_relative_to_abs_sls",
        "source_file": "salt/renderers/stateconf.py",
        "symbol": "_relative_to_abs_sls",
        "context_symbols": ["_relative_to_abs_sls"],
        "mutation_type": "boundary_condition",
        "find": "    if level_count > len(p_comps):\n",
        "replace": "    if level_count >= len(p_comps):\n",
        "expected_failure": r"SaltRenderError: Attempted relative include goes beyond top level package",
        "regression_tests": ["test_regression_relative_from_top_level_sls"],
        "preservation_tests": ["test_preservation_nested_and_too_deep"],
        "test_source": HDR + '''
import pytest

from salt.exceptions import SaltRenderError
from salt.renderers.stateconf import _relative_to_abs_sls


def test_regression_relative_from_top_level_sls():
    assert _relative_to_abs_sls(".users", "top") == "users"


def test_preservation_nested_and_too_deep():
    assert _relative_to_abs_sls(".foo", "a.b.c") == "a.b.foo"
    assert _relative_to_abs_sls("..x", "a.b.c") == "a.x"
    with pytest.raises(SaltRenderError):
        _relative_to_abs_sls("....x", "a.b")
''',
        "issue": {
            "title": "stateconf rejects a relative include from a top-level sls",
            "description": (
                "In an sls file named `top`, the stateconf renderer resolves "
                "`include: [.users]` with "
                "`salt.renderers.stateconf._relative_to_abs_sls('.users', 'top')`. "
                "It raises `SaltRenderError: Attempted relative include goes beyond "
                "top level package` instead of returning `users`. Relative "
                "includes from nested sls files resolve correctly, and includes "
                "that really go too far up still raise."
            ),
            "steps_to_reproduce": [
                ">>> from salt.renderers.stateconf import _relative_to_abs_sls",
                ">>> _relative_to_abs_sls('.users', 'top')",
            ],
            "expected_behavior": "'users'",
            "actual_behavior": "SaltRenderError: Attempted relative include goes beyond top level package",
        },
        "pr": {
            "title": "Allow one relative level per sls component",
            "description": "Raise only when there are more levels than components.",
        },
    },
    # ------------------------------------------------------------------ C225
    {
        "cid": "C225",
        "family": "salt.renderers.stateconf::_local_to_abs_sid",
        "source_file": "salt/renderers/stateconf.py",
        "symbol": "_local_to_abs_sid",
        "context_symbols": ["_local_to_abs_sid"],
        "mutation_type": "wrong_call",
        "find": '        return "::".join(abs_sls.rsplit(".", 1))\n',
        "replace": '        return "::".join(abs_sls.split(".", 1))\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert 'web::nginx\.config' == 'web\.nginx::config'$",
        "regression_tests": ["test_regression_nested_sls_local_id"],
        "preservation_tests": ["test_preservation_explicit_and_top_level"],
        "test_source": HDR + '''
from salt.renderers.stateconf import _local_to_abs_sid


def test_regression_nested_sls_local_id():
    assert _local_to_abs_sid(".config", "web.nginx") == "web.nginx::config"


def test_preservation_explicit_and_top_level():
    assert _local_to_abs_sid(".config", "web") == "web::config"
    assert _local_to_abs_sid(".x::y", "a.b") == "a.x::y"
''',
        "issue": {
            "title": "stateconf resolves local ids in nested sls files to the wrong sls",
            "description": (
                "In the sls `web.nginx`, the local state id `.config` should become "
                "`web.nginx::config`. "
                "`salt.renderers.stateconf._local_to_abs_sid('.config', 'web.nginx')` "
                "returns `web::nginx.config`, so requisites point to a state that "
                "does not exist. Ids in top-level sls files and ids that already "
                "contain `::` resolve correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.renderers.stateconf import _local_to_abs_sid",
                ">>> _local_to_abs_sid('.config', 'web.nginx')",
            ],
            "expected_behavior": "'web.nginx::config'",
            "actual_behavior": "'web::nginx.config'",
        },
        "pr": {
            "title": "Split the state id off the last dot",
            "description": "The id is the last component of the resolved name.",
        },
    },
    # ------------------------------------------------------------------ C226
    {
        "cid": "C226",
        "family": "salt.returners.sentry_return::_ret_is_not_error",
        "source_file": "salt/returners/sentry_return.py",
        "symbol": "_ret_is_not_error",
        "context_symbols": ["_ret_is_not_error"],
        "mutation_type": "inverted_condition",
        "find": "            if failed_states:\n",
        "replace": "            if not failed_states:\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert False is True$",
        "regression_tests": ["test_regression_successful_state_run"],
        "preservation_tests": ["test_preservation_non_state_returns"],
        "test_source": HDR + '''
from salt.returners.sentry_return import _ret_is_not_error


def test_regression_successful_state_run():
    ret = {"return": {"pkg_|-vim_|-vim_|-installed": {"result": True}}}
    ok = _ret_is_not_error(ret)
    assert ok is True


def test_preservation_non_state_returns():
    assert _ret_is_not_error({"success": True, "return": "pong"}) is True
    assert _ret_is_not_error({"success": False, "return": "boom"}) is False
''',
        "issue": {
            "title": "Sentry returner reports successful state runs as errors",
            "description": (
                "`salt.returners.sentry_return._ret_is_not_error()` decides whether "
                "a return is sent to Sentry as an error. A state run in which "
                "no state failed is classified as an error, and a run with "
                "failed states is classified as fine. Non-state returns are "
                "classified by their `success` flag correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.returners.sentry_return import _ret_is_not_error",
                ">>> _ret_is_not_error({'return': {'pkg_|-vim_|-vim_|-installed': {'result': True}}})",
            ],
            "expected_behavior": "True",
            "actual_behavior": "False",
        },
        "pr": {
            "title": "Flag state runs as errors only when states failed",
            "description": "Fix the failed-states check.",
        },
    },
    # ------------------------------------------------------------------ C227
    {
        "cid": "C227",
        "family": "salt.returners.sentry_return::_get_message",
        "source_file": "salt/returners/sentry_return.py",
        "symbol": "_get_message",
        "context_symbols": ["_get_message"],
        "mutation_type": "inverted_condition",
        "find": '                sorted(f"{k}={v}" for k, v in kwargs.items() if not k.startswith("_"))\n',
        "replace": '                sorted(f"{k}={v}" for k, v in kwargs.items() if k.startswith("_"))\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert 'salt func: test\.arg a __pub_jid=1' == 'salt func: test\.arg a x=1'$",
        "regression_tests": ["test_regression_public_kwargs_listed"],
        "preservation_tests": ["test_preservation_no_kwargs"],
        "test_source": HDR + '''
from salt.returners.sentry_return import _get_message


def test_regression_public_kwargs_listed():
    ret = {"fun": "test.arg", "fun_args": ["a", {"x": 1, "__pub_jid": "1"}]}
    assert _get_message(ret) == "salt func: test.arg a x=1"


def test_preservation_no_kwargs():
    assert _get_message({"fun": "test.ping", "fun_args": []}) == "salt func: test.ping"
    assert _get_message({"fun": "cmd.run", "fun_args": ["ls", "-l"]}) == "salt func: cmd.run ls -l"
''',
        "issue": {
            "title": "Sentry messages show internal __pub kwargs instead of real ones",
            "description": (
                "`salt.returners.sentry_return._get_message()` builds the Sentry "
                "message from the function and its arguments. For "
                "`test.arg a x=1` the message lists `__pub_jid=1` and omits `x=1`. "
                "Messages for calls without keyword arguments are correct."
            ),
            "steps_to_reproduce": [
                ">>> from salt.returners.sentry_return import _get_message",
                ">>> _get_message({'fun': 'test.arg', 'fun_args': ['a', {'x': 1, '__pub_jid': '1'}]})",
            ],
            "expected_behavior": "'salt func: test.arg a x=1'",
            "actual_behavior": "'salt func: test.arg a __pub_jid=1'",
        },
        "pr": {
            "title": "Hide private kwargs in Sentry messages",
            "description": "List only keyword arguments that are not private.",
        },
    },
    # ------------------------------------------------------------------ C228
    {
        "cid": "C228",
        "family": "salt.beacons.avahi_announce::_enforce_txt_record_maxlen",
        "source_file": "salt/beacons/avahi_announce.py",
        "symbol": "_enforce_txt_record_maxlen",
        "context_symbols": ["_enforce_txt_record_maxlen"],
        "mutation_type": "off_by_one",
        "find": '        return value[: 251 - len(key)] + "..."\n',
        "replace": '        return value[: 252 - len(key)] + "..."\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert 256 == 255$",
        "regression_tests": ["test_regression_truncated_record_fits"],
        "preservation_tests": ["test_preservation_short_values"],
        "test_source": HDR + '''
from salt.beacons.avahi_announce import _enforce_txt_record_maxlen


def test_regression_truncated_record_fits():
    key = "kernel"
    value = _enforce_txt_record_maxlen(key, "v" * 300)
    total = len(key) + 1 + len(value)
    assert total == 255


def test_preservation_short_values():
    assert _enforce_txt_record_maxlen("os", "linux") == "linux"
    assert _enforce_txt_record_maxlen("k", "v" * 253) == "v" * 253
''',
        "issue": {
            "title": "avahi_announce truncated TXT records are one byte too long",
            "description": (
                "`salt.beacons.avahi_announce._enforce_txt_record_maxlen()` "
                "truncates TXT record values so that `key=value` stays within 255 "
                "characters, adding `...`. For a 300-character value the truncated "
                "record is 256 characters long. Values that already fit are "
                "returned unchanged."
            ),
            "steps_to_reproduce": [
                ">>> from salt.beacons.avahi_announce import _enforce_txt_record_maxlen",
                ">>> v = _enforce_txt_record_maxlen('kernel', 'v' * 300)",
                ">>> len('kernel') + 1 + len(v)",
            ],
            "expected_behavior": "255",
            "actual_behavior": "256",
        },
        "pr": {
            "title": "Fix the truncation length for TXT records",
            "description": "Account for the separator and the ellipsis.",
        },
    },
    # ------------------------------------------------------------------ C229
    {
        "cid": "C229",
        "family": "salt.grains.junos::_remove_complex_types",
        "source_file": "salt/grains/junos.py",
        "symbol": "_remove_complex_types",
        "context_symbols": ["_remove_complex_types"],
        "mutation_type": "missing_recursion",
        "find": "            dictionary[k] = _remove_complex_types(v)\n",
        "replace": "            dictionary[k] = v\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \{'re0': \{'temp': Decimal\('41\.5'\)\}\} == \{'re0': \{'temp': '41\.5'\}\}$",
        "regression_tests": ["test_regression_nested_decimals_converted"],
        "preservation_tests": ["test_preservation_top_level_and_plain_values"],
        "test_source": HDR + '''
from decimal import Decimal

from salt.grains.junos import _remove_complex_types


def test_regression_nested_decimals_converted():
    assert _remove_complex_types({"re0": {"temp": Decimal("41.5")}}) == {"re0": {"temp": "41.5"}}


def test_preservation_top_level_and_plain_values():
    assert _remove_complex_types({"uptime": Decimal("10")}) == {"uptime": "10"}
    assert _remove_complex_types({"model": "mx480", "re": {}}) == {"model": "mx480", "re": {}}
''',
        "issue": {
            "title": "junos grains keep nested Decimal values",
            "description": (
                "`salt.grains.junos._remove_complex_types()` converts values that "
                "msgpack cannot serialise, such as `Decimal`, into strings. Values "
                "inside nested dicts (for example routing-engine facts) are left as "
                "`Decimal`, so returning the grains fails. Top-level values are "
                "converted correctly."
            ),
            "steps_to_reproduce": [
                ">>> from decimal import Decimal",
                ">>> from salt.grains.junos import _remove_complex_types",
                ">>> _remove_complex_types({'re0': {'temp': Decimal('41.5')}})",
            ],
            "expected_behavior": "{'re0': {'temp': '41.5'}}",
            "actual_behavior": "{'re0': {'temp': Decimal('41.5')}}",
        },
        "pr": {
            "title": "Recurse into nested dicts in _remove_complex_types()",
            "description": "Convert complex values at every level.",
        },
    },
    # ------------------------------------------------------------------ C230
    {
        "cid": "C230",
        "family": "salt.beacons.btmp::_validate_time_range",
        "source_file": "salt/beacons/btmp.py",
        "symbol": "_validate_time_range",
        "context_symbols": ["_validate_time_range"],
        "mutation_type": "missing_statement",
        "find": '        msg = "The time_range parameter for btmp beacon must be a dictionary."\n',
        "replace": "",
        "expected_failure": r"^E\s+(AssertionError: )?assert '' == 'The time_range parameter for btmp beacon must be a dictionary\.'$",
        "regression_tests": ["test_regression_string_range_rejected"],
        "preservation_tests": ["test_preservation_empty_valid_and_incomplete"],
        "test_source": HDR + '''
from salt.beacons.btmp import _validate_time_range


def test_regression_string_range_rejected():
    status, msg = _validate_time_range("start 9am end 5pm", True, "")
    assert status is False
    assert msg == "The time_range parameter for btmp beacon must be a dictionary."


def test_preservation_empty_valid_and_incomplete():
    assert _validate_time_range({}, True, "ok") == (True, "ok")
    assert _validate_time_range({"start": "8am", "end": "5pm"}, True, "ok") == (True, "ok")
    status, msg = _validate_time_range({"start": "8am"}, True, "")
    assert status is False
    assert "start & end" in msg
''',
        "issue": {
            "title": "btmp beacon gives no message for a string time_range",
            "description": (
                "The btmp beacon expects `time_range` to be a dict with `start` and "
                "`end`. `salt.beacons.btmp._validate_time_range('start 9am end 5pm', "
                "True, '')` marks the configuration invalid but returns an empty "
                "message, so the minion log does not say what is wrong. Dict ranges with or without "
                "start/end are validated with the right messages."
            ),
            "steps_to_reproduce": [
                ">>> from salt.beacons.btmp import _validate_time_range",
                ">>> _validate_time_range('start 9am end 5pm', True, '')",
            ],
            "expected_behavior": "(False, 'The time_range parameter for btmp beacon must be a dictionary.')",
            "actual_behavior": "(False, '')",
        },
        "pr": {
            "title": "Explain non-dict time ranges in the btmp beacon",
            "description": "Set the message for the type check.",
        },
    },
]
