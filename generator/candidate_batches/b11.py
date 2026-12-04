"""Batch 11: C101-C110 (jid, locales, find, dicttrim)."""

from generator.candidate_batches import HDR

CANDIDATES = [
    # ------------------------------------------------------------------ C101
    {
        "cid": "C101",
        "family": "salt.utils.jid::is_jid",
        "source_file": "salt/utils/jid.py",
        "symbol": "is_jid",
        "context_symbols": ["is_jid"],
        "mutation_type": "missing_normalization",
        "find": "        int(jid[:20])\n",
        "replace": "        int(jid)\n",
        "expected_failure": r"where False = is_jid\('20240315103000123456_minion-a'\)",
        "regression_tests": ["test_regression_suffixed_jid_is_recognized"],
        "preservation_tests": [
            "test_preservation_plain_jid",
            "test_preservation_non_jids_rejected",
        ],
        "test_source": HDR + '''
from salt.utils.jid import is_jid


def test_regression_suffixed_jid_is_recognized():
    assert is_jid("20240315103000123456_minion-a") is True


def test_preservation_plain_jid():
    assert is_jid("20240315103000123456") is True


def test_preservation_non_jids_rejected():
    assert is_jid(20240315103000123456) is False
    assert is_jid("2024031510300012345") is False
    assert is_jid("abcdefghijklmnopqrst") is False
    assert is_jid("20240315103000123456x1") is False
''',
        "issue": {
            "title": "is_jid() rejects job ids that carry a suffix",
            "description": (
                "Job ids can carry a suffix after an underscore, for example "
                "`20240315103000123456_minion-a`. `salt.utils.jid.is_jid()` reports such ids as "
                "not being job ids, so code that filters on it drops them. Plain "
                "20-digit ids are still recognized."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.jid import is_jid",
                ">>> is_jid('20240315103000123456_minion-a')",
            ],
            "expected_behavior": "The call returns True.",
            "actual_behavior": "The call returns False.",
        },
        "pr": {
            "title": "Accept suffixed job ids in is_jid()",
            "description": "Only the 20-digit prefix of a job id is numeric; validate that part.",
        },
    },
    # ------------------------------------------------------------------ C102
    {
        "cid": "C102",
        "family": "salt.utils.jid::jid_to_time",
        "source_file": "salt/utils/jid.py",
        "symbol": "jid_to_time",
        "context_symbols": ["jid_to_time"],
        "mutation_type": "off_by_one",
        "find": "months[int(month)]",
        "replace": "months[int(month) - 1]",
        "expected_failure": r"^E\s+(AssertionError: )?assert '2024, Feb 15 10:30:00\.123456' == '2024, Mar 15 10:30:00\.123456'$",
        "regression_tests": ["test_regression_month_name_matches_jid"],
        "preservation_tests": [
            "test_preservation_invalid_length_returns_empty",
        ],
        "test_source": HDR + '''
from salt.utils.jid import jid_to_time


def test_regression_month_name_matches_jid():
    assert jid_to_time("20240315103000123456") == "2024, Mar 15 10:30:00.123456"
    assert jid_to_time("20241201000000000001") == "2024, Dec 01 00:00:00.000001"


def test_preservation_invalid_length_returns_empty():
    assert jid_to_time("2024") == ""
    assert jid_to_time("20240315103000123456x") == ""
''',
        "issue": {
            "title": "jid_to_time() shows the wrong month",
            "description": (
                "`salt.utils.jid.jid_to_time()` turns a job id into a readable timestamp. "
                "For a job started in March it prints February, and a January job id has "
                "an empty month name. Day, time and year are correct."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.jid import jid_to_time",
                ">>> jid_to_time('20240315103000123456')",
            ],
            "expected_behavior": "'2024, Mar 15 10:30:00.123456'",
            "actual_behavior": "'2024, Feb 15 10:30:00.123456'",
        },
        "pr": {
            "title": "Fix month name in jid_to_time()",
            "description": "calendar.month_abbr is 1-based; index it with the month number directly.",
        },
    },
    # ------------------------------------------------------------------ C103
    {
        "cid": "C103",
        "family": "salt.utils.jid::format_job_instance",
        "source_file": "salt/utils/jid.py",
        "symbol": "format_job_instance",
        "context_symbols": ["format_job_instance"],
        "mutation_type": "inverted_condition",
        "find": 'arg.get("__kwarg__") is True',
        "replace": 'arg.get("__kwarg__") is False',
        "expected_failure": r"^E\s+(AssertionError: )?assert None == \{'team': 'ops'\}$",
        "regression_tests": ["test_regression_cli_kwarg_metadata_is_surfaced"],
        "preservation_tests": [
            "test_preservation_top_level_and_kwargs_metadata",
            "test_preservation_defaults",
        ],
        "test_source": HDR + '''
from salt.utils.jid import format_job_instance


def test_regression_cli_kwarg_metadata_is_surfaced():
    job = {
        "fun": "state.apply",
        "arg": ["web", {"__kwarg__": True, "metadata": {"team": "ops"}}],
        "tgt": "*",
        "tgt_type": "glob",
        "user": "admin",
    }
    assert format_job_instance(job).get("Metadata") == {"team": "ops"}


def test_preservation_top_level_and_kwargs_metadata():
    assert format_job_instance({"fun": "a", "metadata": {"x": 1}})["Metadata"] == {"x": 1}
    job = {"fun": "a", "kwargs": {"metadata": {"y": 2}}}
    assert format_job_instance(job)["Metadata"] == {"y": 2}
    job = {"fun": "a", "arg": [{"metadata": {"z": 3}}]}
    assert "Metadata" not in format_job_instance(job)


def test_preservation_defaults():
    ret = format_job_instance({})
    assert ret == {
        "Function": "unknown-function",
        "Arguments": [],
        "Target": "unknown-target",
        "Target-type": "list",
        "User": "root",
    }
''',
        "issue": {
            "title": "Metadata passed as a CLI keyword argument is missing from job listings",
            "description": (
                "When a job is started with `metadata='{...}'` on the command line, the "
                "metadata travels inside the job's `arg` list as a keyword-argument dict. "
                "`salt.utils.jid.format_job_instance()` does not report it as `Metadata`, "
                "so `jobs.list_jobs search_metadata=...` cannot find the job. Metadata at "
                "the top of the job payload or under `kwargs` is still reported."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.jid import format_job_instance",
                ">>> job = {'fun': 'state.apply', 'arg': ['web', {'__kwarg__': True, 'metadata': {'team': 'ops'}}]}",
                ">>> format_job_instance(job).get('Metadata')",
            ],
            "expected_behavior": "{'team': 'ops'}",
            "actual_behavior": "None",
        },
        "pr": {
            "title": "Surface CLI keyword metadata in format_job_instance()",
            "description": "Match the keyword-argument marker dict when scanning job arguments for metadata.",
        },
    },
    # ------------------------------------------------------------------ C104
    {
        "cid": "C104",
        "family": "salt.utils.locales::join_locale",
        "source_file": "salt/utils/locales.py",
        "symbol": "join_locale",
        "context_symbols": ["join_locale"],
        "mutation_type": "missing_statement",
        "max_changed_lines": 2,
        "find": '    if comps.get("codeset"):\n        loc += "." + comps["codeset"]\n',
        "replace": "",
        "expected_failure": r"^E\s+(AssertionError: )?assert 'en_US' == 'en_US\.UTF-8'$",
        "regression_tests": ["test_regression_codeset_is_joined"],
        "preservation_tests": [
            "test_preservation_language_territory_modifier_charmap",
        ],
        "test_source": HDR + '''
from salt.utils.locales import join_locale


def _comps(**kw):
    base = {"language": "", "territory": "", "codeset": "", "modifier": "", "charmap": ""}
    base.update(kw)
    return base


def test_regression_codeset_is_joined():
    assert join_locale(_comps(language="en", territory="US", codeset="UTF-8")) == "en_US.UTF-8"
    assert join_locale(_comps(language="de", codeset="ISO-8859-1")) == "de.ISO-8859-1"


def test_preservation_language_territory_modifier_charmap():
    assert join_locale(_comps(language="en")) == "en"
    assert join_locale(_comps(language="en", territory="GB")) == "en_GB"
    got = join_locale(_comps(language="ca", territory="ES", modifier="valencia", charmap="UTF-8"))
    assert got == "ca_ES@valencia UTF-8"
''',
        "issue": {
            "title": "join_locale() drops the codeset",
            "description": (
                "`salt.utils.locales.join_locale()` rebuilds a locale string from the "
                "parts returned by `split_locale()`. The codeset part is lost: "
                "`en_US.UTF-8` comes back as `en_US`. Language, territory, modifier and "
                "charmap are joined correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.locales import join_locale",
                ">>> join_locale({'language': 'en', 'territory': 'US', 'codeset': 'UTF-8', 'modifier': '', 'charmap': ''})",
            ],
            "expected_behavior": "'en_US.UTF-8'",
            "actual_behavior": "'en_US'",
        },
        "pr": {
            "title": "Restore the codeset in join_locale()",
            "description": "Append '.<codeset>' when a codeset is present.",
        },
    },
    # ------------------------------------------------------------------ C105
    {
        "cid": "C105",
        "family": "salt.utils.locales::normalize_locale",
        "source_file": "salt/utils/locales.py",
        "symbol": "normalize_locale",
        "context_symbols": ["normalize_locale"],
        "mutation_type": "missing_normalization",
        "find": '.lower().replace("-", "")',
        "replace": ".lower()",
        "expected_failure": r"^E\s+(AssertionError: )?assert 'en_US\.utf-8' == 'en_US\.utf8'$",
        "regression_tests": ["test_regression_codeset_hyphen_removed"],
        "preservation_tests": ["test_preservation_territory_and_charmap"],
        "test_source": HDR + '''
from salt.utils.locales import normalize_locale


def test_regression_codeset_hyphen_removed():
    assert normalize_locale("en_us.UTF-8") == "en_US.utf8"
    assert normalize_locale("de_DE.ISO-8859-1") == "de_DE.iso88591"


def test_preservation_territory_and_charmap():
    assert normalize_locale("de_de") == "de_DE"
    assert normalize_locale("en_us.UTF8 UTF-8") == "en_US.utf8"
    assert normalize_locale("fr") == "fr"
''',
        "issue": {
            "title": "normalize_locale() keeps hyphens in the codeset",
            "description": (
                "`salt.utils.locales.normalize_locale()` formats a locale the way "
                "`locale -a` lists it, where `UTF-8` appears as `utf8`. A locale given as "
                "`en_us.UTF-8` comes back as `en_US.utf-8`, which does not match the "
                "system's list. The territory is upper-cased and the charmap dropped "
                "correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.locales import normalize_locale",
                ">>> normalize_locale('en_us.UTF-8')",
            ],
            "expected_behavior": "'en_US.utf8'",
            "actual_behavior": "'en_US.utf-8'",
        },
        "pr": {
            "title": "Strip hyphens from the codeset in normalize_locale()",
            "description": "`locale -a` lists codesets lower-case without hyphens.",
        },
    },
    # ------------------------------------------------------------------ C106
    {
        "cid": "C106",
        "family": "salt.utils.locales::split_locale",
        "source_file": "salt/utils/locales.py",
        "symbol": "split_locale",
        "context_symbols": ["split_locale"],
        "mutation_type": "swapped_operands",
        "find": '    comps["language"], comps["territory"] = split(work_st, "_")\n',
        "replace": '    comps["territory"], comps["language"] = split(work_st, "_")\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert 'ES' == 'ca'$",
        "regression_tests": ["test_regression_language_comes_before_territory"],
        "preservation_tests": ["test_preservation_codeset_modifier_charmap"],
        "test_source": HDR + '''
from salt.utils.locales import split_locale


def test_regression_language_comes_before_territory():
    comps = split_locale("ca_ES.UTF-8@valencia")
    assert comps["language"] == "ca"
    assert comps["territory"] == "ES"


def test_preservation_codeset_modifier_charmap():
    comps = split_locale("ca_ES.UTF-8@valencia UTF-8")
    assert comps["codeset"] == "UTF-8"
    assert comps["modifier"] == "valencia"
    assert comps["charmap"] == "UTF-8"
    assert split_locale("de_DE")["codeset"] == ""
''',
        "issue": {
            "title": "split_locale() swaps language and territory",
            "description": (
                "`salt.utils.locales.split_locale('ca_ES.UTF-8@valencia')` returns "
                "`ES` as the language and `ca` as the territory. Code that rebuilds or "
                "normalizes the locale then produces `ES_CA`. The codeset, modifier and "
                "charmap are split correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.locales import split_locale",
                ">>> c = split_locale('ca_ES.UTF-8@valencia')",
                ">>> c['language'], c['territory']",
            ],
            "expected_behavior": "('ca', 'ES')",
            "actual_behavior": "('ES', 'ca')",
        },
        "pr": {
            "title": "Fix language/territory order in split_locale()",
            "description": "The language precedes the underscore and the territory follows it.",
        },
    },
    # ------------------------------------------------------------------ C107
    {
        "cid": "C107",
        "family": "salt.utils.find::_parse_size",
        "source_file": "salt/utils/find.py",
        "symbol": "_parse_size",
        "context_symbols": ["_parse_size"],
        "mutation_type": "boundary_condition",
        "find": "        max_size = num + multiplier - 1\n",
        "replace": "        max_size = num + multiplier\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \(1024, 2048\) == \(1024, 2047\)$",
        "regression_tests": ["test_regression_exact_size_range_is_one_unit"],
        "preservation_tests": [
            "test_preservation_open_ranges",
            "test_preservation_invalid_size",
        ],
        "test_source": HDR + '''
import sys

import pytest

from salt.utils.find import _parse_size


def test_regression_exact_size_range_is_one_unit():
    assert _parse_size("1k") == (1024, 2047)
    assert _parse_size("10") == (10, 10)


def test_preservation_open_ranges():
    assert _parse_size("+1k") == (1024, sys.maxsize)
    assert _parse_size("-2m") == (0, 2 * 2**20)


def test_preservation_invalid_size():
    with pytest.raises(ValueError):
        _parse_size("abc")
''',
        "issue": {
            "title": "find size=1k matches files one byte too large",
            "description": (
                "`salt.utils.find` treats an exact size such as `1k` as the range of "
                "sizes that round to one kilobyte, 1024 to 2047 bytes. The parsed range "
                "now ends at 2048, and a plain `10` matches 10 and 11 bytes. Sizes with a "
                "`+` or `-` prefix are parsed correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.find import _parse_size",
                ">>> _parse_size('1k'), _parse_size('10')",
            ],
            "expected_behavior": "((1024, 2047), (10, 10))",
            "actual_behavior": "((1024, 2048), (10, 11))",
        },
        "pr": {
            "title": "Fix upper bound of exact sizes in _parse_size()",
            "description": "An exact size covers one unit, so the range ends one byte before the next unit.",
        },
    },
    # ------------------------------------------------------------------ C108
    {
        "cid": "C108",
        "family": "salt.utils.find::_parse_interval",
        "source_file": "salt/utils/find.py",
        "symbol": "_parse_interval",
        "context_symbols": ["_parse_interval"],
        "mutation_type": "missing_condition",
        "max_changed_lines": 2,
        "find": "            if resolution is None:\n                resolution = multiplier\n",
        "replace": "            resolution = multiplier\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \(864000\.0, 604800, ''\) == \(864000\.0, 86400, ''\)$",
        "regression_tests": ["test_regression_resolution_is_smallest_unit"],
        "preservation_tests": [
            "test_preservation_single_unit_and_modifier",
            "test_preservation_invalid_interval",
        ],
        "test_source": HDR + '''
import pytest

from salt.utils.find import _parse_interval


def test_regression_resolution_is_smallest_unit():
    assert _parse_interval("1w3d") == (864000.0, 86400, "")
    assert _parse_interval("2h30m") == (9000.0, 60, "")


def test_preservation_single_unit_and_modifier():
    assert _parse_interval("2h") == (7200.0, 3600, "")
    assert _parse_interval("+30m") == (1800.0, 60, "+")


def test_preservation_invalid_interval():
    with pytest.raises(ValueError):
        _parse_interval("soon")
''',
        "issue": {
            "title": "find mtime intervals report the coarsest unit as resolution",
            "description": (
                "`salt.utils.find._parse_interval()` returns the total seconds, the time "
                "resolution (one unit of the smallest unit given) and the modifier. For "
                "`1w3d` the resolution comes back as one week instead of one day, so "
                "mtime matching is far too coarse. Intervals with a single unit are "
                "parsed correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.find import _parse_interval",
                ">>> _parse_interval('1w3d')",
            ],
            "expected_behavior": "(864000.0, 86400, '')",
            "actual_behavior": "(864000.0, 604800, '')",
        },
        "pr": {
            "title": "Keep the smallest unit as resolution in _parse_interval()",
            "description": "Units are scanned from seconds upwards; record only the first one found.",
        },
    },
    # ------------------------------------------------------------------ C109
    {
        "cid": "C109",
        "family": "salt.utils.find::path_depth",
        "source_file": "salt/utils/find.py",
        "symbol": "path_depth",
        "context_symbols": ["path_depth"],
        "mutation_type": "missing_condition",
        "find": "        if tail and tail not in _PATH_DEPTH_IGNORED:\n",
        "replace": "        if tail:\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 3 == 2$",
        "regression_tests": ["test_regression_dot_components_not_counted"],
        "preservation_tests": ["test_preservation_plain_paths"],
        "test_source": HDR + '''
from salt.utils.find import path_depth


def test_regression_dot_components_not_counted():
    assert path_depth("a/./b") == 2
    assert path_depth("a/../b") == 2


def test_preservation_plain_paths():
    assert path_depth("/a/b/c") == 3
    assert path_depth("a/b") == 2
    assert path_depth("/") == 0
''',
        "issue": {
            "title": "path_depth() counts '.' and '..' as directory levels",
            "description": (
                "`salt.utils.find.path_depth()` is used to apply `maxdepth`/`mindepth`. A "
                "path like `a/./b` is reported as three levels deep instead of two, so "
                "depth limits cut off too early. Paths without `.` or `..` components "
                "are counted correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.find import path_depth",
                ">>> path_depth('a/./b'), path_depth('a/../b')",
            ],
            "expected_behavior": "(2, 2)",
            "actual_behavior": "(3, 3)",
        },
        "pr": {
            "title": "Ignore '.' and '..' in path_depth()",
            "description": "Skip separator and dot components when counting depth.",
        },
    },
    # ------------------------------------------------------------------ C110
    {
        "cid": "C110",
        "family": "salt.utils.dicttrim::trim_dict",
        "source_file": "salt/utils/dicttrim.py",
        "symbol": "trim_dict",
        "context_symbols": ["_trim_dict_in_dict", "trim_dict"],
        "mutation_type": "wrong_type_check",
        "find": "                    if isinstance(data[key], dict):\n",
        "replace": "                    if isinstance(data[key], list):\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 'VALUE_TRIMMED' == \{'small': 'x', 'big': 'VALUE_TRIMMED'\}$",
        "regression_tests": ["test_regression_nested_dict_trimmed_inside"],
        "preservation_tests": [
            "test_preservation_small_dict_unchanged",
            "test_preservation_flat_large_value_trimmed",
        ],
        "test_source": HDR + '''
from salt.utils.dicttrim import trim_dict


def test_regression_nested_dict_trimmed_inside():
    data = {"a": "b", "n": {"small": "x", "big": "x" * 10000}}
    out = trim_dict(data, 100)
    assert out["n"] == {"small": "x", "big": "VALUE_TRIMMED"}


def test_preservation_small_dict_unchanged():
    assert trim_dict({"a": "b"}, 1000) == {"a": "b"}


def test_preservation_flat_large_value_trimmed():
    assert trim_dict({"a": "b", "c": "x" * 10000}, 100) == {"a": "b", "c": "VALUE_TRIMMED"}
''',
        "issue": {
            "title": "trim_dict() replaces a whole nested dict instead of its large value",
            "description": (
                "`salt.utils.dicttrim.trim_dict()` replaces oversized values with "
                "`VALUE_TRIMMED` and recurses into nested dicts. With "
                "`{'a': 'b', 'n': {'small': 'x', 'big': 'x' * 10000}}` and a 100-byte "
                "limit, the whole `n` entry is replaced, so the small nested value is "
                "lost. Flat dicts are trimmed correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.dicttrim import trim_dict",
                ">>> trim_dict({'a': 'b', 'n': {'small': 'x', 'big': 'x' * 10000}}, 100)['n']",
            ],
            "expected_behavior": "{'small': 'x', 'big': 'VALUE_TRIMMED'}",
            "actual_behavior": "'VALUE_TRIMMED'",
        },
        "pr": {
            "title": "Recurse into nested dicts in trim_dict()",
            "description": "Nested dicts are trimmed value by value rather than replaced.",
        },
    },
]
