"""Batch 25: C241-C250, second mutations of functions already in the dataset.

Each record reuses an existing family (same function), so it lands in that
family's split: more bug variety per function without cross-split leakage.
"""

from generator.candidate_batches import HDR

CANDIDATES = [
    # ------------------------------------------------------------------ C241
    {
        "cid": "C241",
        "family": "salt.utils.jid::is_jid",
        "source_file": "salt/utils/jid.py",
        "symbol": "is_jid",
        "context_symbols": ["is_jid"],
        "mutation_type": "off_by_one",
        "find": "        int(jid[:20])\n",
        "replace": "        int(jid[:19])\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert True is False$",
        "regression_tests": ["test_regression_last_digit_checked"],
        "preservation_tests": ["test_preservation_valid_and_non_string"],
        "test_source": HDR + '''
from salt.utils.jid import is_jid


def test_regression_last_digit_checked():
    result = is_jid("2024031510300012345x")
    assert result is False


def test_preservation_valid_and_non_string():
    assert is_jid("20240315103000123456") is True
    assert is_jid("20240315103000123456_minion-a") is True
    assert is_jid(20240315103000123456) is False
    assert is_jid("short") is False
''',
        "issue": {
            "title": "is_jid() accepts a job id whose last character is not a digit",
            "description": (
                "`salt.utils.jid.is_jid('2024031510300012345x')` returns True. A "
                "job id starts with 20 digits, so the trailing `x` makes it "
                "invalid. Normal job ids, job ids with a `_suffix`, short strings "
                "and non-strings are classified correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.jid import is_jid",
                ">>> is_jid('2024031510300012345x')",
            ],
            "expected_behavior": "False",
            "actual_behavior": "True",
        },
        "pr": {
            "title": "Check all 20 digits in is_jid()",
            "description": "The numeric part covers the first 20 characters.",
        },
    },
    # ------------------------------------------------------------------ C242
    {
        "cid": "C242",
        "family": "salt.utils.jid::jid_to_time",
        "source_file": "salt/utils/jid.py",
        "symbol": "jid_to_time",
        "context_symbols": ["jid_to_time"],
        "mutation_type": "off_by_one",
        "find": "    micro = jid[14:20]\n",
        "replace": "    micro = jid[14:]\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert '2024, Mar 15 10:30:00\.123456_web1' == '2024, Mar 15 10:30:00\.123456'$",
        "regression_tests": ["test_regression_suffix_not_in_time"],
        "preservation_tests": ["test_preservation_plain_and_invalid"],
        "test_source": HDR + '''
from salt.utils.jid import jid_to_time


def test_regression_suffix_not_in_time():
    assert jid_to_time("20240315103000123456_web1") == "2024, Mar 15 10:30:00.123456"


def test_preservation_plain_and_invalid():
    assert jid_to_time("20240315103000123456") == "2024, Mar 15 10:30:00.123456"
    assert jid_to_time("123") == ""
''',
        "issue": {
            "title": "jid_to_time() includes the jid suffix in the microseconds",
            "description": (
                "For a job id with a suffix, such as `20240315103000123456_web1`, "
                "`salt.utils.jid.jid_to_time()` returns "
                "`2024, Mar 15 10:30:00.123456_web1`. The suffix is not part of "
                "the time. Job ids without a suffix and invalid ids are handled "
                "correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.jid import jid_to_time",
                ">>> jid_to_time('20240315103000123456_web1')",
            ],
            "expected_behavior": "'2024, Mar 15 10:30:00.123456'",
            "actual_behavior": "'2024, Mar 15 10:30:00.123456_web1'",
        },
        "pr": {
            "title": "Limit microseconds to the jid digits",
            "description": "The time is encoded in the first 20 characters.",
        },
    },
    # ------------------------------------------------------------------ C243
    {
        "cid": "C243",
        "family": "salt.utils.find::_parse_size",
        "source_file": "salt/utils/find.py",
        "symbol": "_parse_size",
        "context_symbols": ["_parse_size"],
        "mutation_type": "wrong_variable",
        "find": "        max_size = sys.maxsize\n",
        "replace": "        max_size = num\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \(1024, 1024\) == \(1024, 9223372036854775807\)$",
        "regression_tests": ["test_regression_plus_has_no_upper_bound"],
        "preservation_tests": ["test_preservation_minus_and_exact"],
        "test_source": HDR + '''
import sys

from salt.utils.find import _parse_size


def test_regression_plus_has_no_upper_bound():
    assert _parse_size("+1k") == (1024, sys.maxsize)


def test_preservation_minus_and_exact():
    assert _parse_size("-1k") == (0, 1024)
    assert _parse_size("2") == (2, 2)
''',
        "issue": {
            "title": "file.find size=+1k only matches files of exactly 1k",
            "description": (
                "`salt.utils.find._parse_size('+1k')` should mean 'at least 1 KiB' "
                "with no upper limit. It returns `(1024, 1024)`, so only files of "
                "exactly 1024 bytes match. `-1k` and exact sizes are parsed "
                "correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.find import _parse_size",
                ">>> _parse_size('+1k')",
            ],
            "expected_behavior": "(1024, sys.maxsize)",
            "actual_behavior": "(1024, 1024)",
        },
        "pr": {
            "title": "Leave '+' sizes unbounded above",
            "description": "A '+' size has no maximum.",
        },
    },
    # ------------------------------------------------------------------ C244
    {
        "cid": "C244",
        "family": "salt.utils.find::_parse_interval",
        "source_file": "salt/utils/find.py",
        "symbol": "_parse_interval",
        "context_symbols": ["_parse_interval"],
        "mutation_type": "wrong_assignment",
        "find": "            result += float(match.group(name)) * multiplier\n",
        "replace": "            result = float(match.group(name)) * multiplier\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \(3600\.0, 60, ''\) == \(5400\.0, 60, ''\)$",
        "regression_tests": ["test_regression_units_are_summed"],
        "preservation_tests": ["test_preservation_single_unit_and_modifier"],
        "test_source": HDR + '''
import pytest

from salt.utils.find import _parse_interval


def test_regression_units_are_summed():
    assert _parse_interval("1h30m") == (5400.0, 60, "")


def test_preservation_single_unit_and_modifier():
    assert _parse_interval("45s") == (45.0, 1, "")
    assert _parse_interval("+2d") == (172800.0, 86400, "+")
    with pytest.raises(ValueError):
        _parse_interval("soon")
''',
        "issue": {
            "title": "file.find mtime=1h30m is read as one hour",
            "description": (
                "`salt.utils.find._parse_interval('1h30m')` returns "
                "`(3600.0, 60, '')`: the resolution is right but the minutes are "
                "lost, so the interval is one hour instead of 90 minutes. Intervals "
                "with a single unit, modifiers and invalid input are handled "
                "correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.find import _parse_interval",
                ">>> _parse_interval('1h30m')",
            ],
            "expected_behavior": "(5400.0, 60, '')",
            "actual_behavior": "(3600.0, 60, '')",
        },
        "pr": {
            "title": "Sum all units in _parse_interval()",
            "description": "Each unit adds to the interval.",
        },
    },
    # ------------------------------------------------------------------ C245
    {
        "cid": "C245",
        "family": "salt.utils.locales::split_locale",
        "source_file": "salt/utils/locales.py",
        "symbol": "split_locale",
        "context_symbols": ["split_locale"],
        "mutation_type": "wrong_constant",
        "find": '    work_st, comps["codeset"] = split(work_st, ".")\n',
        "replace": '    work_st, comps["codeset"] = split(work_st, "-")\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert '8' == 'UTF-8'$",
        "regression_tests": ["test_regression_codeset"],
        "preservation_tests": ["test_preservation_no_codeset"],
        "test_source": HDR + '''
from salt.utils.locales import split_locale


def test_regression_codeset():
    assert split_locale("de_DE.UTF-8")["codeset"] == "UTF-8"


def test_preservation_no_codeset():
    assert split_locale("en_US") == {
        "charmap": "", "modifier": "", "codeset": "", "language": "en", "territory": "US",
    }
    assert split_locale("C")["language"] == "C"
''',
        "issue": {
            "title": "split_locale() returns '8' as the codeset of de_DE.UTF-8",
            "description": (
                "`salt.utils.locales.split_locale('de_DE.UTF-8')` returns codeset "
                "`'8'` and territory `'DE.UTF'`. The codeset is the part after the "
                "dot. Locales without a codeset are split correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.locales import split_locale",
                ">>> split_locale('de_DE.UTF-8')['codeset']",
            ],
            "expected_behavior": "'UTF-8'",
            "actual_behavior": "'8'",
        },
        "pr": {
            "title": "Split the codeset off at the dot",
            "description": "Follow language[_territory][.codeset][@modifier].",
        },
    },
    # ------------------------------------------------------------------ C246
    {
        "cid": "C246",
        "family": "salt.utils.locales::join_locale",
        "source_file": "salt/utils/locales.py",
        "symbol": "join_locale",
        "context_symbols": ["join_locale"],
        "mutation_type": "wrong_constant",
        "find": '        loc += "@" + comps["modifier"]\n',
        "replace": '        loc += "." + comps["modifier"]\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert 'ca_ES\.valencia' == 'ca_ES@valencia'$",
        "regression_tests": ["test_regression_modifier_separator"],
        "preservation_tests": ["test_preservation_without_modifier"],
        "test_source": HDR + '''
from salt.utils.locales import join_locale


def test_regression_modifier_separator():
    assert join_locale({"language": "ca", "territory": "ES", "modifier": "valencia"}) == "ca_ES@valencia"


def test_preservation_without_modifier():
    assert join_locale({"language": "de", "territory": "DE", "codeset": "UTF-8"}) == "de_DE.UTF-8"
    assert join_locale({"language": "C"}) == "C"
''',
        "issue": {
            "title": "join_locale() writes the modifier after a dot",
            "description": (
                "`salt.utils.locales.join_locale({'language': 'ca', 'territory': "
                "'ES', 'modifier': 'valencia'})` returns `ca_ES.valencia`, which "
                "reads as a codeset. Locales use `@` before the modifier. Locales "
                "without a modifier are joined correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.locales import join_locale",
                ">>> join_locale({'language': 'ca', 'territory': 'ES', 'modifier': 'valencia'})",
            ],
            "expected_behavior": "'ca_ES@valencia'",
            "actual_behavior": "'ca_ES.valencia'",
        },
        "pr": {
            "title": "Use '@' before the locale modifier",
            "description": "Restore the modifier separator.",
        },
    },
    # ------------------------------------------------------------------ C247
    {
        "cid": "C247",
        "family": "salt.utils.dicttrim::trim_dict",
        "source_file": "salt/utils/dicttrim.py",
        "symbol": "trim_dict",
        "context_symbols": ["trim_dict"],
        "mutation_type": "wrong_operator",
        "find": "                        if sys.getsizeof(data[key]) > max_val_size:\n",
        "replace": "                        if sys.getsizeof(data[key]) < max_val_size:\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 'VALUE_TRIMMED' == 'b'$",
        "regression_tests": ["test_regression_small_values_kept"],
        "preservation_tests": ["test_preservation_dict_under_limit"],
        "test_source": HDR + '''
from salt.utils.dicttrim import trim_dict


def test_regression_small_values_kept():
    result = trim_dict({"a": "b", "c": "x" * 10000}, 100)
    assert result["a"] == "b"
    assert result["c"] == "VALUE_TRIMMED"


def test_preservation_dict_under_limit():
    assert trim_dict({"a": "b"}, 10000) == {"a": "b"}
''',
        "issue": {
            "title": "trim_dict() trims the small values and keeps the large ones",
            "description": (
                "`salt.utils.dicttrim.trim_dict({'a': 'b', 'c': 'x' * 10000}, 100)` "
                "should replace the oversized value, as in the docstring example. "
                "Instead `'a'` becomes `'VALUE_TRIMMED'` and the 10000-character "
                "value is kept, so the event stays too large. Dicts already under "
                "the limit are returned unchanged."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.dicttrim import trim_dict",
                ">>> r = trim_dict({'a': 'b', 'c': 'x' * 10000}, 100)",
                ">>> r['a'], len(r['c'])",
            ],
            "expected_behavior": "('b', 13)",
            "actual_behavior": "('VALUE_TRIMMED', 10000)",
        },
        "pr": {
            "title": "Trim values larger than the per-value limit",
            "description": "Fix the size comparison.",
        },
    },
    # ------------------------------------------------------------------ C248
    {
        "cid": "C248",
        "family": "salt.utils.event::tagify",
        "source_file": "salt/utils/event.py",
        "symbol": "tagify",
        "context_symbols": ["tagify"],
        "mutation_type": "wrong_call",
        "find": "        parts.extend(suffix)\n",
        "replace": "        parts.append(suffix)\n",
        "expected_failure": r"""^E\s+(AssertionError: )?assert "salt/job/\['20240315103000123456', 'ret'\]" == 'salt/job/20240315103000123456/ret'$""",
        "regression_tests": ["test_regression_list_suffix_joined"],
        "preservation_tests": ["test_preservation_string_suffix"],
        "test_source": HDR + '''
from salt.utils.event import tagify


def test_regression_list_suffix_joined():
    assert tagify(["20240315103000123456", "ret"], "job") == "salt/job/20240315103000123456/ret"


def test_preservation_string_suffix():
    assert tagify("abc") == "salt/abc"
    assert tagify("start", "custom") == "salt/custom/start"
''',
        "issue": {
            "title": "tagify() with a list suffix embeds the list's repr",
            "description": (
                "`salt.utils.event.tagify(['20240315103000123456', 'ret'], 'job')` "
                "should join each suffix element as its own tag part, as the "
                "docstring explains. The result is "
                "`salt/job/['20240315103000123456', 'ret']`. String suffixes work."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.event import tagify",
                ">>> tagify(['20240315103000123456', 'ret'], 'job')",
            ],
            "expected_behavior": "'salt/job/20240315103000123456/ret'",
            "actual_behavior": "\"salt/job/['20240315103000123456', 'ret']\"",
        },
        "pr": {
            "title": "Add list suffix elements individually in tagify()",
            "description": "Extend the parts with the list's elements.",
        },
    },
    # ------------------------------------------------------------------ C249
    {
        "cid": "C249",
        "family": "salt.utils.sanitizers::mask_args_value",
        "source_file": "salt/utils/sanitizers.py",
        "symbol": "mask_args_value",
        "context_symbols": ["mask_args_value"],
        "mutation_type": "missing_argument",
        "find": '            key, value = line.split(":", 1)\n',
        "replace": '            key, value = line.split(":")\n',
        "expected_failure": r"ValueError: too many values to unpack \(expected 2\)",
        "regression_tests": ["test_regression_value_with_colon"],
        "preservation_tests": ["test_preservation_simple_and_no_mask"],
        "test_source": HDR + '''
from salt.utils.sanitizers import mask_args_value


def test_regression_value_with_colon():
    assert mask_args_value("host: 10.0.0.1:2222", "host*") == "host: ** hidden **"


def test_preservation_simple_and_no_mask():
    assert mask_args_value("user: root", "user*") == "user: ** hidden **"
    assert mask_args_value("host: 10.0.0.1:2222", None) == "host: 10.0.0.1:2222"
''',
        "issue": {
            "title": "mask_args_value() fails on values that contain ':'",
            "description": (
                "`salt.utils.sanitizers.mask_args_value('host: 10.0.0.1:2222', "
                "'host*')` raises `ValueError: too many values to unpack`, so a "
                "roster with a `host:port` value cannot be displayed with masking. "
                "Values without a colon are masked as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.sanitizers import mask_args_value",
                ">>> mask_args_value('host: 10.0.0.1:2222', 'host*')",
            ],
            "expected_behavior": "'host: ** hidden **'",
            "actual_behavior": "ValueError: too many values to unpack (expected 2)",
        },
        "pr": {
            "title": "Split masked lines on the first colon",
            "description": "Values may contain colons.",
        },
    },
    # ------------------------------------------------------------------ C250
    {
        "cid": "C250",
        "family": "salt.utils.timeutil::get_timestamp_at",
        "source_file": "salt/utils/timeutil.py",
        "symbol": "get_timestamp_at",
        "context_symbols": ["get_timestamp_at"],
        "mutation_type": "missing_case",
        "find": '            fmts = ("%H%M", "%Hh%M", "%I%p", "%I:%M%p", "%I:%M %p")\n',
        "replace": '            fmts = ("%H%M", "%Hh%M", "%I:%M%p", "%I:%M %p")\n',
        "expected_failure": r"ValueError: 1pm does not match any of the accepted formats",
        "regression_tests": ["test_regression_hour_with_am_pm"],
        "preservation_tests": ["test_preservation_other_formats"],
        "test_source": HDR + '''
import time
from datetime import datetime

from salt.utils.timeutil import get_timestamp_at


def _ts(text, fmt):
    return time.mktime(datetime.strptime(text, fmt).timetuple())


def test_regression_hour_with_am_pm():
    assert get_timestamp_at(time_at="1pm") == _ts("1pm", "%I%p")


def test_preservation_other_formats():
    assert get_timestamp_at(time_at="18h30") == _ts("18h30", "%Hh%M")
    assert get_timestamp_at(time_at="1:20am") == _ts("1:20am", "%I:%M%p")
    assert get_timestamp_at(time_at=1700000000) == 1700000000
''',
        "issue": {
            "title": "get_timestamp_at(time_at='1pm') is rejected",
            "description": (
                "`salt.utils.timeutil.get_timestamp_at(time_at='1pm')` raises "
                "`ValueError: 1pm does not match any of the accepted formats`, "
                "although a fixed hour without minutes is listed as supported in "
                "the function's comments. `18h30`, `1:20am` and numeric timestamps "
                "work."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.timeutil import get_timestamp_at",
                ">>> get_timestamp_at(time_at='1pm')",
            ],
            "expected_behavior": "The timestamp for 1 PM.",
            "actual_behavior": "ValueError: 1pm does not match any of the accepted formats: ...",
        },
        "pr": {
            "title": "Accept hour-only am/pm times in get_timestamp_at()",
            "description": "Add the hour/am-pm format back to the list.",
        },
    },
]
