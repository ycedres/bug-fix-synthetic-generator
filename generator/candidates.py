"""Pilot candidate specifications (10 candidates, one controlled mutation each).

Selection criteria: top-level, deterministic, side-effect-free helpers in
``salt/utils/`` whose contract is visible from docstrings/behaviour, with no
loader dunders, I/O, network, crypto, credentials or privileged operations.

Each spec defines exactly one semantic mutation (``find`` -> ``replace``
inside ``symbol``; validated by generator.mutate.apply_mutation), the hidden
tests (regression must fail on the buggy code; preservation must pass on
original, buggy and patched code), the regex identifying the *expected*
failure reason, and the synthetic issue / PR texts.

The mutation sites were chosen by the coding agent (not sampled randomly);
``seed`` is recorded for reproducible split assignment and ordering.
Issue texts were drafted by the agent from the behavioural contract and the
observed failure, without quoting the changed code or the hidden assertions.
"""

_HDR = '"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""\n'

CANDIDATES = [
    # ------------------------------------------------------------------ C01
    {
        "cid": "C01",
        "family": "salt.utils.data::is_true",
        "source_file": "salt/utils/data.py",
        "symbol": "is_true",
        "context_symbols": ["is_true"],
        "mutation_type": "boundary_condition",
        "find": "        return value > 0\n",
        "replace": "        return value >= 0\n",
        "occurrence": 1,
        "expected_failure": 'where True = <function is_true at 0x[0-9a-f]+>\\(0\\)',
        "regression_tests": ["test_regression_zero_values_are_not_true"],
        "preservation_tests": [
            "test_preservation_positive_numbers_are_true",
            "test_preservation_negative_numbers_are_not_true",
            "test_preservation_strings_and_objects",
        ],
        "test_source": _HDR + '''
import salt.utils.data


def test_regression_zero_values_are_not_true():
    for value in (0, "0", 0.0, "0.0"):
        assert salt.utils.data.is_true(value) is False, value


def test_preservation_positive_numbers_are_true():
    for value in (1, "1", 2.5, "10"):
        assert salt.utils.data.is_true(value) is True, value


def test_preservation_negative_numbers_are_not_true():
    for value in (-1, "-1", "-2.5"):
        assert salt.utils.data.is_true(value) is False, value


def test_preservation_strings_and_objects():
    assert salt.utils.data.is_true("true") is True
    assert salt.utils.data.is_true("True") is True
    assert salt.utils.data.is_true("yes") is False
    assert salt.utils.data.is_true("") is False
    assert salt.utils.data.is_true(None) is False
    assert salt.utils.data.is_true([]) is False
    assert salt.utils.data.is_true({"a": 1}) is True
''',
        "issue": {
            "title": "salt.utils.data.is_true() reports zero as a true value",
            "description": (
                "`salt.utils.data.is_true()` documents that integer/float values are "
                "only true when they are greater than 0. On my build a literal zero "
                "(as an int, a float, or the string \"0\" coming from CLI/pillar input) "
                "is reported as true, so options set to 0 to disable a feature end up "
                "enabling it."
            ),
            "steps_to_reproduce": [
                "Start a Python shell in the Salt source tree.",
                ">>> import salt.utils.data",
                ">>> salt.utils.data.is_true(0), salt.utils.data.is_true('0')",
            ],
            "expected_behavior": "Zero (0, 0.0, '0', '0.0') is not considered true; the call shows (False, False).",
            "actual_behavior": "The call shows (True, True). Positive numbers and the string 'true' still behave correctly.",
        },
        "pr": {
            "title": "Fix is_true() treating zero as true",
            "description": (
                "`is_true()` must only consider numeric values strictly greater than "
                "zero to be true. Restore the strict comparison so 0/'0'/0.0 are false."
            ),
        },
    },
    # ------------------------------------------------------------------ C02
    {
        "cid": "C02",
        "family": "salt.utils.stringutils::human_to_bytes",
        "source_file": "salt/utils/stringutils.py",
        "symbol": "human_to_bytes",
        "context_symbols": ["human_to_bytes"],
        "mutation_type": "inverted_condition",
        "find": "        dec = True if handle_metric else False\n",
        "replace": "        dec = False if handle_metric else True\n",
        "occurrence": 1,
        "expected_failure": '^E\\s+(AssertionError: )?assert 1000000 == 1048576$',
        "regression_tests": [
            "test_regression_xb_suffix_is_binary_by_default",
            "test_regression_handle_metric_uses_powers_of_ten",
        ],
        "preservation_tests": [
            "test_preservation_iec_and_single_letter_units",
            "test_preservation_plain_numbers_and_invalid_input",
        ],
        "test_source": _HDR + '''
from salt.utils.stringutils import human_to_bytes


def test_regression_xb_suffix_is_binary_by_default():
    assert human_to_bytes("1MB") == 1048576
    assert human_to_bytes("2KB") == 2048


def test_regression_handle_metric_uses_powers_of_ten():
    assert human_to_bytes("1MB", handle_metric=True) == 1000000
    assert human_to_bytes("5GB", handle_metric=True) == 5 * 10**9


def test_preservation_iec_and_single_letter_units():
    assert human_to_bytes("1MiB") == 1048576
    assert human_to_bytes("1M") == 1048576
    assert human_to_bytes("64KiB") == 65536
    assert human_to_bytes("1.5K") == 1536
    assert human_to_bytes("1MiB", handle_metric=True) == 1048576


def test_preservation_plain_numbers_and_invalid_input():
    assert human_to_bytes("10") == 10
    assert human_to_bytes("2", default_unit="K") == 2048
    assert human_to_bytes("abc") == 0
''',
        "issue": {
            "title": "human_to_bytes(): handle_metric flag has the opposite effect for KB/MB/GB sizes",
            "description": (
                "`salt.utils.stringutils.human_to_bytes()` converts sizes such as \"30MB\". "
                "The `handle_metric` flag is meant to switch two-letter suffixes like "
                "KB/MB/GB from binary multiples (powers of 1024) to decimal ones (powers "
                "of 1000). On this build the flag has the opposite effect: the default call "
                "produces decimal values and passing handle_metric=True produces binary "
                "ones. Sizes with IEC suffixes (MiB) or a single letter (M) are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.stringutils import human_to_bytes",
                ">>> human_to_bytes('1MB')",
                ">>> human_to_bytes('1MB', handle_metric=True)",
            ],
            "expected_behavior": "human_to_bytes('1MB') gives 1048576 and human_to_bytes('1MB', handle_metric=True) gives 1000000.",
            "actual_behavior": "human_to_bytes('1MB') gives 1000000 and human_to_bytes('1MB', handle_metric=True) gives 1048576.",
        },
        "pr": {
            "title": "Fix inverted handle_metric handling in human_to_bytes()",
            "description": (
                "Decimal (power-of-ten) multipliers for KB/MB/GB/... must only be used when "
                "`handle_metric` is true. The flag was being applied inversely."
            ),
        },
    },
    # ------------------------------------------------------------------ C03
    {
        "cid": "C03",
        "family": "salt.utils.stringutils::camel_to_snake_case",
        "source_file": "salt/utils/stringutils.py",
        "symbol": "camel_to_snake_case",
        "context_symbols": ["camel_to_snake_case"],
        "mutation_type": "off_by_one",
        "find": "i != len(camel_input) - 1 and",
        "replace": "i != len(camel_input) and",
        "occurrence": 1,
        "expected_failure": '^E\\s+IndexError: string index out of range$',
        "regression_tests": ["test_regression_trailing_uppercase_run"],
        "preservation_tests": [
            "test_preservation_common_camel_case",
            "test_preservation_acronym_followed_by_word",
        ],
        "test_source": _HDR + '''
from salt.utils.stringutils import camel_to_snake_case


def test_regression_trailing_uppercase_run():
    assert camel_to_snake_case("getHTTP") == "get_http"
    assert camel_to_snake_case("ABC") == "abc"


def test_preservation_common_camel_case():
    assert camel_to_snake_case("fooBar") == "foo_bar"
    assert camel_to_snake_case("FooBar") == "foo_bar"
    assert camel_to_snake_case("simpleX") == "simple_x"
    assert camel_to_snake_case("a") == "a"


def test_preservation_acronym_followed_by_word():
    assert camel_to_snake_case("getHTTPResponse") == "get_http_response"
''',
        "issue": {
            "title": "camel_to_snake_case() crashes on names that end with consecutive capitals",
            "description": (
                "`salt.utils.stringutils.camel_to_snake_case()` raises an exception for "
                "identifiers whose last characters are a run of uppercase letters, e.g. an "
                "acronym at the end of the name. Names like 'fooBar' or 'getHTTPResponse' "
                "convert fine."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.stringutils import camel_to_snake_case",
                ">>> camel_to_snake_case('getHTTP')",
                ">>> camel_to_snake_case('ABC')",
            ],
            "expected_behavior": "'getHTTP' converts to 'get_http' and 'ABC' converts to 'abc'.",
            "actual_behavior": "Both calls raise IndexError: string index out of range.",
        },
        "pr": {
            "title": "Fix IndexError in camel_to_snake_case() for trailing capitals",
            "description": (
                "When the current uppercase letter is the last character there is no next "
                "character to inspect; the look-ahead guard must exclude the final index."
            ),
        },
    },
    # ------------------------------------------------------------------ C04
    {
        "cid": "C04",
        "family": "salt.utils.stringutils::is_quoted",
        "source_file": "salt/utils/stringutils.py",
        "symbol": "is_quoted",
        "context_symbols": ["is_quoted", "dequote"],
        "mutation_type": "missing_condition",
        "find": "        and value[0] == value[-1]\n",
        "replace": "",
        "occurrence": 1,
        "expected_failure": '^E\\s+(AssertionError: )?assert \'\\"\' == \'\'$',
        "regression_tests": ["test_regression_mismatched_quotes_are_not_quoted"],
        "preservation_tests": [
            "test_preservation_matching_quotes",
            "test_preservation_unquoted_values",
        ],
        "test_source": _HDR + '''
from salt.utils.stringutils import dequote, is_quoted


def test_regression_mismatched_quotes_are_not_quoted():
    assert is_quoted('"foo') == ""
    assert is_quoted("'bar\\"") == ""
    assert dequote('"unterminated') == '"unterminated'


def test_preservation_matching_quotes():
    assert is_quoted('"foo"') == '"'
    assert is_quoted("'bar'") == "'"
    assert dequote("'bar'") == "bar"
    assert dequote('"a b"') == "a b"


def test_preservation_unquoted_values():
    assert is_quoted("plain") == ""
    assert is_quoted('foo"') == ""
    assert is_quoted(42) == ""
    assert dequote("plain") == "plain"
''',
        "issue": {
            "title": "dequote() strips characters from strings that only start with a quote",
            "description": (
                "`salt.utils.stringutils.is_quoted()` reports a quote character for a "
                "string that merely begins with a quote, so `dequote()` chops off the first "
                "and last characters of values like '\"unterminated'. This corrupts "
                "user-supplied values that legitimately start with a quote. Properly quoted "
                "values still work."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.stringutils import is_quoted, dequote",
                ">>> is_quoted('\"foo')",
                ">>> dequote('\"unterminated')",
            ],
            "expected_behavior": "is_quoted('\"foo') gives '' and dequote('\"unterminated') leaves the string unchanged.",
            "actual_behavior": "is_quoted('\"foo') gives '\"' and dequote('\"unterminated') gives 'unterminate'.",
        },
        "pr": {
            "title": "Require matching opening and closing quotes in is_quoted()",
            "description": (
                "is_quoted() must check that the first and last characters are identical in "
                "addition to the first one being a quote, otherwise dequote() mangles values."
            ),
        },
    },
    # ------------------------------------------------------------------ C05
    {
        "cid": "C05",
        "family": "salt.utils.data::exactly_n",
        "source_file": "salt/utils/data.py",
        "symbol": "exactly_n",
        "context_symbols": ["exactly_n", "exactly_one"],
        "mutation_type": "off_by_one",
        "find": "for j in range(amount))",
        "replace": "for j in range(amount - 1))",
        "occurrence": 1,
        "expected_failure": 'where False = <function exactly_one at 0x[0-9a-f]+>\\(\\[True\\]\\)',
        "regression_tests": ["test_regression_exact_count_is_accepted"],
        "preservation_tests": ["test_preservation_too_many_truthy_items_rejected"],
        "test_source": _HDR + '''
import salt.utils.data


def test_regression_exact_count_is_accepted():
    assert salt.utils.data.exactly_one([True]) is True
    assert salt.utils.data.exactly_n([1, 1], 2) is True
    assert salt.utils.data.exactly_n([0, "x", None, 3], 2) is True
    assert salt.utils.data.exactly_n([0], 1) is False
    assert salt.utils.data.exactly_n([1], 2) is False


def test_preservation_too_many_truthy_items_rejected():
    assert salt.utils.data.exactly_one([1, 1]) is False
    assert salt.utils.data.exactly_one([True, True, False]) is False
    assert salt.utils.data.exactly_n([1, 1, 1], 2) is False
    assert salt.utils.data.exactly_n([1, 1, 1, 1], 2) is False
''',
        "issue": {
            "title": "exactly_one()/exactly_n() return False when the count of truthy items is exactly right",
            "description": (
                "`salt.utils.data.exactly_n(iterable, amount)` is documented to test that "
                "exactly N items are truthy, and `exactly_one()` (also exposed as the "
                "`exactly_one_true` Jinja filter) builds on it. When the iterable contains "
                "exactly the requested number of truthy items the result is False. Inputs "
                "with too many truthy items are still rejected correctly, and inputs with "
                "fewer truthy items than requested are now reported as True."
            ),
            "steps_to_reproduce": [
                ">>> import salt.utils.data",
                ">>> salt.utils.data.exactly_one([True])",
                ">>> salt.utils.data.exactly_n([0, 'x', None, 3], 2)",
            ],
            "expected_behavior": "Both calls give True: there is exactly one / exactly two truthy items.",
            "actual_behavior": "Both calls give False.",
        },
        "pr": {
            "title": "Fix exactly_n() undercounting required truthy items",
            "description": (
                "exactly_n() must consume `amount` truthy items before checking that no "
                "further truthy item remains; it was consuming one fewer."
            ),
        },
    },
    # ------------------------------------------------------------------ C06
    {
        "cid": "C06",
        "family": "salt.utils.data::flatten",
        "source_file": "salt/utils/data.py",
        "symbol": "flatten",
        "context_symbols": ["flatten"],
        "mutation_type": "boundary_condition",
        "find": "            elif levels >= 1:\n",
        "replace": "            elif levels > 1:\n",
        "occurrence": 1,
        "expected_failure": '^E\\s+(AssertionError: )?assert \\[3, \\[4, \\[2\\]\\]\\] == \\[3, 4, \\[2\\]\\]$',
        "regression_tests": ["test_regression_single_level_flatten"],
        "preservation_tests": [
            "test_preservation_full_flatten_and_nulls",
            "test_preservation_zero_levels_and_cycles",
        ],
        "test_source": _HDR + '''
import pytest

import salt.utils.data


def test_regression_single_level_flatten():
    assert salt.utils.data.flatten([3, [4, [2]]], levels=1) == [3, 4, [2]]


def test_preservation_full_flatten_and_nulls():
    assert salt.utils.data.flatten([3, [4, [2]]]) == [3, 4, 2]
    assert salt.utils.data.flatten([3, None, "null", [4]]) == [3, 4]
    assert salt.utils.data.flatten([1, (2, 3)]) == [1, 2, 3]
    assert salt.utils.data.flatten(["ab", ["cd"]]) == ["ab", "cd"]


def test_preservation_zero_levels_and_cycles():
    assert salt.utils.data.flatten([3, [4, [2]]], levels=0) == [3, [4, [2]]]
    cyclic = [1]
    cyclic.append(cyclic)
    with pytest.raises(RecursionError):
        salt.utils.data.flatten(cyclic)
''',
        "issue": {
            "title": "flatten filter ignores levels=1 and returns the list unchanged",
            "description": (
                "The `flatten` Jinja filter (`salt.utils.data.flatten`) documents that "
                "`levels=1` flattens only the first level of nested lists, e.g. "
                "`[3, [4, [2]]] | flatten(levels=1)` gives `[3, 4, [2]]`. In my templates "
                "levels=1 has no effect at all; flattening without `levels` works."
            ),
            "steps_to_reproduce": [
                ">>> import salt.utils.data",
                ">>> salt.utils.data.flatten([3, [4, [2]]], levels=1)",
            ],
            "expected_behavior": "[3, 4, [2]] as documented in the function docstring.",
            "actual_behavior": "[3, [4, [2]]] — the input is returned without any flattening.",
        },
        "pr": {
            "title": "Fix flatten(levels=1) not descending into sub-lists",
            "description": (
                "A remaining depth of exactly one level must still descend into the "
                "sub-list; only a depth of zero should keep the element as-is."
            ),
        },
    },
    # ------------------------------------------------------------------ C07
    {
        "cid": "C07",
        "family": "salt.utils.data::is_dictlist",
        "source_file": "salt/utils/data.py",
        "symbol": "is_dictlist",
        "context_symbols": ["is_dictlist"],
        "mutation_type": "wrong_return",
        "find": "            else:\n                return False\n",
        "replace": "            else:\n                return True\n",
        "occurrence": 1,
        "expected_failure": "where True = <function is_dictlist at 0x[0-9a-f]+>\\(\\[1, \\{'a': 1\\}\\]\\)",
        "regression_tests": ["test_regression_non_dict_items_rejected"],
        "preservation_tests": [
            "test_preservation_valid_dictlists",
            "test_preservation_invalid_shapes",
        ],
        "test_source": _HDR + '''
import salt.utils.data


def test_regression_non_dict_items_rejected():
    assert salt.utils.data.is_dictlist([1, {"a": 1}]) is False
    assert salt.utils.data.is_dictlist(["a", "b"]) is False
    assert salt.utils.data.is_dictlist([{"a": 1}, "b"]) is False


def test_preservation_valid_dictlists():
    assert salt.utils.data.is_dictlist([{"a": 1}, {"b": 2}]) is True
    assert salt.utils.data.is_dictlist([]) is True


def test_preservation_invalid_shapes():
    assert salt.utils.data.is_dictlist([{"a": 1, "b": 2}]) is False
    assert salt.utils.data.is_dictlist({"a": 1}) is False
    assert salt.utils.data.is_dictlist("abc") is False
''',
        "issue": {
            "title": "is_dictlist() accepts lists containing non-dict items",
            "description": (
                "`salt.utils.data.is_dictlist()` is supposed to report True only for a list "
                "of one-element dicts (the SLS 'dictlist' shape). Lists that contain plain "
                "strings or numbers are reported as dictlists, which then makes "
                "`repack_dictlist()`-style consumers choke on the non-dict entries."
            ),
            "steps_to_reproduce": [
                ">>> import salt.utils.data",
                ">>> salt.utils.data.is_dictlist(['a', 'b'])",
                ">>> salt.utils.data.is_dictlist([1, {'a': 1}])",
            ],
            "expected_behavior": "Both calls give False because not every element is a single-key dict.",
            "actual_behavior": "Both calls give True. Multi-key dicts are still (correctly) rejected.",
        },
        "pr": {
            "title": "Reject non-dict elements in is_dictlist()",
            "description": (
                "Any element that is not a dict means the input is not a dictlist; the "
                "function must report False in that case."
            ),
        },
    },
    # ------------------------------------------------------------------ C08
    {
        "cid": "C08",
        "family": "salt.utils.args::split_input",
        "source_file": "salt/utils/args.py",
        "symbol": "split_input",
        "context_symbols": ["split_input"],
        "mutation_type": "missing_normalization",
        "find": 'list(map(mapper, [x.strip() for x in val.split(",")]))',
        "replace": 'list(map(mapper, [x for x in val.split(",")]))',
        "occurrence": 1,
        "expected_failure": "^E\\s+(AssertionError: )?assert \\['a', ' b ', 'c'\\] == \\['a', 'b', 'c'\\]$",
        "regression_tests": ["test_regression_whitespace_around_items_removed"],
        "preservation_tests": [
            "test_preservation_lists_and_non_strings",
            "test_preservation_compact_strings_and_mapper",
        ],
        "test_source": _HDR + '''
from salt.utils.args import split_input


def test_regression_whitespace_around_items_removed():
    assert split_input("a, b ,c") == ["a", "b", "c"]
    assert split_input("web1 , web2") == ["web1", "web2"]


def test_preservation_lists_and_non_strings():
    assert split_input(["x ", "y"]) == ["x ", "y"]
    assert split_input(5) == ["5"]


def test_preservation_compact_strings_and_mapper():
    assert split_input("a,b") == ["a", "b"]
    assert split_input("1, 2", mapper=int) == [1, 2]
''',
        "issue": {
            "title": "split_input() keeps surrounding spaces in comma-separated values",
            "description": (
                "`salt.utils.args.split_input()` turns a comma-separated string into a list. "
                "Users commonly write lists as 'a, b, c' on the CLI; the resulting items keep "
                "the spaces around them (' b', ' c'), so later lookups/comparisons against "
                "the item names fail. Compact input without spaces ('a,b') works."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.args import split_input",
                ">>> split_input('a, b ,c')",
            ],
            "expected_behavior": "['a', 'b', 'c']",
            "actual_behavior": "['a', ' b ', 'c'] — whitespace around the items is preserved.",
        },
        "pr": {
            "title": "Strip whitespace around items in split_input()",
            "description": (
                "Items produced by splitting a comma-separated string must have surrounding "
                "whitespace removed before the mapper is applied."
            ),
        },
    },
    # ------------------------------------------------------------------ C09
    {
        "cid": "C09",
        "family": "salt.utils.dictupdate::merge_list",
        "source_file": "salt/utils/dictupdate.py",
        "symbol": "merge_list",
        "context_symbols": ["merge_list"],
        "mutation_type": "swapped_operands",
        "find": "ret[key] = [val, obj_b[key]]",
        "replace": "ret[key] = [obj_b[key], val]",
        "occurrence": 1,
        "expected_failure": "^E\\s+(AssertionError: )?assert \\{'a': \\[3, 1\\]\\} == \\{'a': \\[1, 3\\]\\}$",
        "regression_tests": ["test_regression_shared_keys_keep_source_order"],
        "preservation_tests": ["test_preservation_unshared_keys"],
        "test_source": _HDR + '''
from salt.utils.dictupdate import merge, merge_list


def test_regression_shared_keys_keep_source_order():
    assert merge_list({"a": 1}, {"a": 3}) == {"a": [1, 3]}
    assert merge({"pkg": "vim"}, {"pkg": "git"}, strategy="list") == {"pkg": ["vim", "git"]}


def test_preservation_unshared_keys():
    assert merge_list({"b": 2}, {"c": 4}) == {"b": 2}
    assert merge_list({}, {"x": 1}) == {}
    assert merge_list({"a": [1]}, {}) == {"a": [1]}
''',
        "issue": {
            "title": "'list' merge strategy puts the overriding value first",
            "description": (
                "With the `list` merging strategy (`salt.utils.dictupdate.merge(..., "
                "strategy='list')`; the pillar code passes `pillar_source_merging_strategy` "
                "straight through to this function, although `list` is not among the "
                "documented values for that option), a key "
                "present in both dicts is merged into a two-item list. The value from the "
                "second (newer) source ends up first and the original value second, which "
                "reverses precedence for anything consuming the list in order."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.dictupdate import merge",
                ">>> merge({'pkg': 'vim'}, {'pkg': 'git'}, strategy='list')",
            ],
            "expected_behavior": "{'pkg': ['vim', 'git']} — the first source's value followed by the second's.",
            "actual_behavior": "{'pkg': ['git', 'vim']}",
        },
        "pr": {
            "title": "Preserve source order when merging shared keys with the list strategy",
            "description": (
                "merge_list() must place the value from obj_a before the value from obj_b."
            ),
        },
    },
    # ------------------------------------------------------------------ C10
    {
        "cid": "C10",
        "family": "salt.utils.stringutils::to_num",
        "source_file": "salt/utils/stringutils.py",
        "symbol": "to_num",
        "context_symbols": ["to_num"],
        "mutation_type": "exception_handling",
        "find": "        return int(text)\n    except ValueError:\n",
        "replace": "        return int(text)\n    except TypeError:\n",
        "occurrence": 1,
        "expected_failure": "^E\\s+ValueError: invalid literal for int\\(\\) with base 10: '1\\.5'$",
        "regression_tests": ["test_regression_floats_and_text"],
        "preservation_tests": ["test_preservation_integers"],
        "test_source": _HDR + '''
from salt.utils.stringutils import to_num


def test_regression_floats_and_text():
    assert to_num("1.5") == 1.5
    assert to_num("1e3") == 1000.0
    assert to_num("abc") == "abc"


def test_preservation_integers():
    assert to_num("12") == 12
    assert isinstance(to_num("12"), int)
    assert to_num("-7") == -7
    assert to_num(5) == 5
''',
        "issue": {
            "title": "to_num() raises ValueError for floats and non-numeric strings",
            "description": (
                "`salt.utils.stringutils.to_num()` is documented to return an int for "
                "integer strings, a float for real numbers, and the original string "
                "otherwise. Only integer strings work now; non-integer strings such as "
                "'1.5' and 'abc' raise instead of falling back."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.stringutils import to_num",
                ">>> to_num('12')    # fine",
                ">>> to_num('1.5')",
                ">>> to_num('abc')",
            ],
            "expected_behavior": "to_num('1.5') gives 1.5 and to_num('abc') gives 'abc'.",
            "actual_behavior": "Both raise ValueError: invalid literal for int() with base 10.",
        },
        "pr": {
            "title": "Restore float/string fallback in to_num()",
            "description": (
                "A failed int() conversion of a string raises ValueError, which must be "
                "caught so the float and plain-string fallbacks are reached."
            ),
        },
    },
    # ------------------------------------------------------------------ C11
    {
        "cid": "C11",
        "family": "salt.utils.versions::version_cmp",
        "source_file": "salt/utils/versions.py",
        "symbol": "version_cmp",
        "context_symbols": ["version_cmp"],
        "mutation_type": "boundary_condition",
        "find": "        if LooseVersion(pkg1) < LooseVersion(pkg2):\n",
        "replace": "        if LooseVersion(pkg1) <= LooseVersion(pkg2):\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert -1 == 0$",
        "regression_tests": ["test_regression_equal_versions_compare_equal"],
        "preservation_tests": ["test_preservation_strict_ordering"],
        "test_source": _HDR + '''
from salt.utils.versions import version_cmp


def test_regression_equal_versions_compare_equal():
    assert version_cmp("1.0", "1.0") == 0
    assert version_cmp("3.10.0", "3.10.0") == 0


def test_preservation_strict_ordering():
    assert version_cmp("1.0", "2.0") == -1
    assert version_cmp("2.0", "1.0") == 1
    assert version_cmp("1.5.1", "1.5.2b2") == -1
''',
        "issue": {
            "title": "version_cmp() reports identical versions as different",
            "description": (
                "`salt.utils.versions.version_cmp()` is documented to return 0 when the "
                "two versions are equal. Comparing a version with itself, for example "
                "`version_cmp('1.0', '1.0')`, returns -1 instead, so callers treat an "
                "installed package as older than itself. Ordering of genuinely different "
                "versions still looks correct."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.versions import version_cmp",
                ">>> version_cmp('1.0', '1.0')",
            ],
            "expected_behavior": "Equal versions compare equal: the call returns 0.",
            "actual_behavior": "The call returns -1.",
        },
        "pr": {
            "title": "Return 0 when version_cmp() compares equal versions",
            "description": "Handle equality before the less-than branch.",
        },
    },
    # ------------------------------------------------------------------ C12
    {
        "cid": "C12",
        "family": "salt.utils.versions::version_cmp",
        "source_file": "salt/utils/versions.py",
        "symbol": "version_cmp",
        "context_symbols": ["version_cmp"],
        "mutation_type": "wrong_return",
        "find": '        return str(x).split(":", 1)[-1] if ignore_epoch else str(x)\n',
        "replace": '        return str(x).split(":", 1)[0] if ignore_epoch else str(x)\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert -1 == 0$",
        "regression_tests": ["test_regression_ignore_epoch_strips_epoch"],
        "preservation_tests": [
            "test_preservation_without_ignore_epoch",
            "test_preservation_strict_ordering",
        ],
        "test_source": _HDR + '''
from salt.utils.versions import version_cmp


def test_regression_ignore_epoch_strips_epoch():
    assert version_cmp("1:2.0", "2.0", ignore_epoch=True) == 0
    assert version_cmp("2:3.1", "3.1", ignore_epoch=True) == 0


def test_preservation_without_ignore_epoch():
    assert version_cmp("1:2.0", "1:2.0", ignore_epoch=False) == 0


def test_preservation_strict_ordering():
    assert version_cmp("1.0", "2.0") == -1
    assert version_cmp("2.0", "1.0") == 1
''',
        "issue": {
            "title": "version_cmp(ignore_epoch=True) keeps the epoch instead of ignoring it",
            "description": (
                "With `ignore_epoch=True`, `salt.utils.versions.version_cmp()` is "
                "documented to ignore a leading `<epoch>:` component. On this build the "
                "epoch is kept and the version part is dropped, so "
                "`version_cmp('1:2.0', '2.0', ignore_epoch=True)` returns -1 instead of 0. "
                "Calls without the flag are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.versions import version_cmp",
                ">>> version_cmp('1:2.0', '2.0', ignore_epoch=True)",
            ],
            "expected_behavior": "The epoch is ignored, so the versions compare equal: 0.",
            "actual_behavior": "The call returns -1.",
        },
        "pr": {
            "title": "Strip the epoch component correctly in version_cmp()",
            "description": "Keep the part after the epoch separator when ignore_epoch is set.",
        },
    },
    # ------------------------------------------------------------------ C13
    {
        "cid": "C13",
        "family": "salt.utils.versions::compare",
        "source_file": "salt/utils/versions.py",
        "symbol": "compare",
        "context_symbols": ["compare"],
        "mutation_type": "inverted_condition",
        "find": '        return cmp_result not in cmp_map["=="]\n',
        "replace": '        return cmp_result in cmp_map["=="]\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert True is False$",
        "regression_tests": ["test_regression_not_equal_for_equal_versions"],
        "preservation_tests": ["test_preservation_other_operators"],
        "upstream_tests": ["tests/pytests/unit/utils/test_versions.py::test_compare"],
        "test_source": _HDR + '''
from salt.utils.versions import compare


def test_regression_not_equal_for_equal_versions():
    assert compare("1.0", "!=", "1.0") is False
    assert compare("1.0", "!=", "2.0") is True


def test_preservation_other_operators():
    assert compare("1.0", "==", "1.0") is True
    assert compare("1.0", "<", "2.0") is True
    assert compare("2.0", ">=", "2.0") is True
    assert compare("2.0", ">", "1.0") is True
    assert compare("1.0", "INVALID", "1.0") is False
''',
        "issue": {
            "title": "compare(..., '!=') returns True for equal versions",
            "description": (
                "`salt.utils.versions.compare()` uses `!=` to test that two versions are "
                "different. Comparing two equal versions with `!=` reports them as "
                "different, while `==` still reports them equal; the other operators "
                "behave as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.versions import compare",
                ">>> compare('1.0', '!=', '1.0')",
            ],
            "expected_behavior": "Equal versions are not different, so the call returns False.",
            "actual_behavior": "The call returns True.",
        },
        "pr": {
            "title": "Fix != handling in compare()",
            "description": "Test inequality against the equality result set.",
        },
    },
    # ------------------------------------------------------------------ C14
    {
        "cid": "C14",
        "family": "salt.utils.versions::compare",
        "source_file": "salt/utils/versions.py",
        "symbol": "compare",
        "context_symbols": ["compare"],
        "mutation_type": "inverted_condition",
        "find": "        return cmp_result in cmp_map[oper]\n",
        "replace": "        return cmp_result not in cmp_map[oper]\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert False is True$",
        "regression_tests": ["test_regression_operator_match_is_true"],
        "preservation_tests": ["test_preservation_not_equal_and_invalid"],
        "upstream_tests": ["tests/pytests/unit/utils/test_versions.py::test_compare"],
        "test_source": _HDR + '''
from salt.utils.versions import compare


def test_regression_operator_match_is_true():
    assert compare("1.0", "==", "1.0") is True
    assert compare("1.0", "<", "2.0") is True


def test_preservation_not_equal_and_invalid():
    assert compare("1.0", "!=", "2.0") is True
    assert compare("1.0", "!=", "1.0") is False
    assert compare("1.0", "INVALID", "1.0") is False
''',
        "issue": {
            "title": "compare() inverts the result of the comparison operators",
            "description": (
                "`salt.utils.versions.compare()` is supposed to report success when the "
                "comparison holds. With `==` and `<` it reports the opposite: equal "
                "versions are reported as not equal and a smaller version is reported "
                "as not smaller. `!=` and unsupported operators still behave correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.versions import compare",
                ">>> compare('1.0', '==', '1.0')",
            ],
            "expected_behavior": "Equal versions satisfy ==, so the call returns True.",
            "actual_behavior": "The call returns False.",
        },
        "pr": {
            "title": "Return the operator match instead of its negation in compare()",
            "description": "Check the comparison result against the operator's set.",
        },
    },
    # ------------------------------------------------------------------ C15
    {
        "cid": "C15",
        "family": "salt.utils.args::parse_input",
        "source_file": "salt/utils/args.py",
        "symbol": "parse_input",
        "context_symbols": ["parse_input", "parse_kwarg", "condition_input"],
        "mutation_type": "inverted_condition",
        "find": (
            "                    yamlify_arg(arg_value) if arg_name not in no_parse else arg_value\n"
        ),
        "replace": (
            "                    yamlify_arg(arg_value) if arg_name in no_parse else arg_value\n"
        ),
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert 1 == '1'$",
        "regression_tests": [
            "test_regression_no_parse_keeps_string",
            "test_regression_default_yaml_decoding",
        ],
        "preservation_tests": ["test_preservation_positional_args"],
        "test_source": _HDR + '''
from salt.utils.args import parse_input


def test_regression_no_parse_keeps_string():
    args, kwargs = parse_input(["count=1"], condition=False, no_parse=("count",))
    assert kwargs["count"] == "1"


def test_regression_default_yaml_decoding():
    args, kwargs = parse_input(["count=1"], condition=False)
    assert kwargs["count"] == 1


def test_preservation_positional_args():
    args, kwargs = parse_input(["one", "two"], condition=False)
    assert args == ["one", "two"]
    assert kwargs == {}
''',
        "issue": {
            "title": "parse_input() YAML-decodes values listed in no_parse",
            "description": (
                "`salt.utils.args.parse_input(..., no_parse=(...))` should leave the "
                "values of the named arguments as strings. On this build those arguments "
                "are decoded instead, so `count=1` becomes the integer 1 even though "
                "`count` is listed in `no_parse`. Arguments that are not listed are left "
                "as strings as well, so the setting no longer has any effect."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.args import parse_input",
                ">>> parse_input(['count=1'], condition=False, no_parse=('count',))",
            ],
            "expected_behavior": "The value of count stays the string '1'.",
            "actual_behavior": "The value of count is the integer 1.",
        },
        "pr": {
            "title": "Honour no_parse in parse_input()",
            "description": "Skip YAML decoding for the arguments named in no_parse.",
        },
    },
    # ------------------------------------------------------------------ C16
    {
        "cid": "C16",
        "family": "salt.utils.args::parse_input",
        "source_file": "salt/utils/args.py",
        "symbol": "parse_input",
        "context_symbols": ["parse_input", "parse_kwarg", "condition_input"],
        "mutation_type": "inverted_condition",
        "find": "            if arg_name:\n",
        "replace": "            if not arg_name:\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert None == 'bar'$",
        "regression_tests": [
            "test_regression_kwarg_is_extracted",
            "test_regression_positional_args_survive",
        ],
        "preservation_tests": [
            "test_preservation_kwarg_dict_marker",
            "test_preservation_empty_input",
        ],
        "test_source": _HDR + '''
from salt.utils.args import parse_input


def test_regression_kwarg_is_extracted():
    args, kwargs = parse_input(["foo=bar"], condition=False)
    assert kwargs.get("foo") == "bar"


def test_regression_positional_args_survive():
    args, kwargs = parse_input(["one", "two"], condition=False)
    assert args == ["one", "two"]


def test_preservation_kwarg_dict_marker():
    args, kwargs = parse_input([{"__kwarg__": True, "a": 1}], condition=False)
    assert kwargs == {"a": 1}


def test_preservation_empty_input():
    assert parse_input([], condition=False) == ([], {})
''',
        "issue": {
            "title": "parse_input() stops splitting key=value arguments",
            "description": (
                "`salt.utils.args.parse_input()` is supposed to return `key=value` "
                "strings as keyword arguments and everything else as positional args. "
                "On this build `foo=bar` is left in the positional list and the kwargs "
                "dict is empty, so callers see the literal string as a positional "
                "argument."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.args import parse_input",
                ">>> parse_input(['foo=bar'], condition=False)",
            ],
            "expected_behavior": "The result is ([], {'foo': 'bar'}).",
            "actual_behavior": "The result is (['foo=bar'], {}).",
        },
        "pr": {
            "title": "Restore key=value parsing in parse_input()",
            "description": "Treat strings with a parsed name as keyword arguments.",
        },
    },
    # ------------------------------------------------------------------ C17
    {
        "cid": "C17",
        "family": "salt.utils.args::parse_kwarg",
        "source_file": "salt/utils/args.py",
        "symbol": "parse_kwarg",
        "context_symbols": ["parse_kwarg", "parse_input"],
        "mutation_type": "wrong_return",
        "find": "        return None, None\n",
        "replace": "        return string_, None\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert \('foobar', None\) == \(None, None\)$",
        "regression_tests": [
            "test_regression_plain_word_is_not_a_kwarg",
            "test_regression_malformed_kwarg_is_not_a_kwarg",
        ],
        "preservation_tests": ["test_preservation_kwarg_forms"],
        "upstream_tests": ["tests/pytests/unit/utils/test_args.py::test_parse_kwarg"],
        "test_source": _HDR + '''
from salt.utils.args import parse_kwarg


def test_regression_plain_word_is_not_a_kwarg():
    assert parse_kwarg("foobar") == (None, None)


def test_regression_malformed_kwarg_is_not_a_kwarg():
    assert parse_kwarg("foo==bar") == (None, None)


def test_preservation_kwarg_forms():
    assert parse_kwarg("foo=bar") == ("foo", "bar")
    assert parse_kwarg("foo=") == ("foo", "")
''',
        "issue": {
            "title": "parse_kwarg() treats a plain word as a keyword argument",
            "description": (
                "`salt.utils.args.parse_kwarg()` is documented to return `(None, None)` "
                "when the string does not have the `name=value` form. A plain word such "
                "as `foobar` comes back as `('foobar', None)`, which also makes "
                "`parse_input()` turn ordinary positional arguments into keyword "
                "arguments with a None value."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.args import parse_kwarg",
                ">>> parse_kwarg('foobar')",
            ],
            "expected_behavior": "The call returns (None, None).",
            "actual_behavior": "The call returns ('foobar', None).",
        },
        "pr": {
            "title": "Return (None, None) for non-kwarg strings in parse_kwarg()",
            "description": "Keep the no-match fallback distinct from a parsed name.",
        },
    },
    # ------------------------------------------------------------------ C18
    {
        "cid": "C18",
        "family": "salt.utils.dictdiffer::deep_diff",
        "source_file": "salt/utils/dictdiffer.py",
        "symbol": "deep_diff",
        "context_symbols": ["deep_diff"],
        "mutation_type": "missing_condition",
        "find": "                if key in tmp_old and key in ignore:\n",
        "replace": "                if key in tmp_old and key not in ignore:\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert None == \{'a': 1\}$",
        "regression_tests": ["test_regression_changed_key_has_old_and_new"],
        "preservation_tests": [
            "test_preservation_identical_dicts",
            "test_preservation_ignored_equal_key",
        ],
        "test_source": _HDR + '''
from salt.utils.dictdiffer import deep_diff


def test_regression_changed_key_has_old_and_new():
    diff = deep_diff({"a": 1}, {"a": 2})
    assert diff.get("old") == {"a": 1}
    assert diff.get("new") == {"a": 2}


def test_preservation_identical_dicts():
    assert deep_diff({"a": 1}, {"a": 1}) == {}
    assert deep_diff({}, {}) == {}


def test_preservation_ignored_equal_key():
    assert deep_diff({"a": 1}, {"a": 1}, ignore=["a"]) == {}
''',
        "issue": {
            "title": "deep_diff() drops the old value for changed keys",
            "description": (
                "`salt.utils.dictdiffer.deep_diff()` is supposed to return the `old` and "
                "`new` values for keys that differ. For two dictionaries with a changed "
                "value the result contains only the new value, so consumers see what the "
                "data became but not what it was."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.dictdiffer import deep_diff",
                ">>> deep_diff({'a': 1}, {'a': 2})",
            ],
            "expected_behavior": "The result contains old {'a': 1} and new {'a': 2}.",
            "actual_behavior": "The result contains only new {'a': 2}.",
        },
        "pr": {
            "title": "Keep the old value in deep_diff()",
            "description": "Do not delete non-ignored keys from the old side.",
        },
    },
    # ------------------------------------------------------------------ C19
    {
        "cid": "C19",
        "family": "salt.utils.dictdiffer::recursive_diff",
        "source_file": "salt/utils/dictdiffer.py",
        "symbol": "recursive_diff",
        "context_symbols": ["recursive_diff"],
        "mutation_type": "swapped_operands",
        "find": "    return RecursiveDictDiffer(past_dict, current_dict, ignore_missing_keys)\n",
        "replace": "    return RecursiveDictDiffer(current_dict, past_dict, ignore_missing_keys)\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert 2 == 1$",
        "regression_tests": ["test_regression_old_new_direction"],
        "preservation_tests": ["test_preservation_identical_dicts"],
        "test_source": _HDR + '''
from salt.utils.dictdiffer import recursive_diff


def test_regression_old_new_direction():
    d = recursive_diff({"a": 1}, {"a": 2})
    assert d.diffs["a"]["old"] == 1
    assert d.diffs["a"]["new"] == 2


def test_preservation_identical_dicts():
    assert recursive_diff({"a": 1}, {"a": 1}).diffs == {}
    assert recursive_diff({}, {}).diffs == {}
''',
        "issue": {
            "title": "recursive_diff() reports old and new values in the wrong order",
            "description": (
                "`salt.utils.dictdiffer.recursive_diff(past, current)` should report "
                "`old` from the first argument and `new` from the second. For "
                "`recursive_diff({'a': 1}, {'a': 2})` the resulting diff has `old` equal "
                "to 2 and `new` equal to 1, reversing the direction of the change."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.dictdiffer import recursive_diff",
                ">>> recursive_diff({'a': 1}, {'a': 2}).diffs",
            ],
            "expected_behavior": "The diff reports old 1 and new 2.",
            "actual_behavior": "The diff reports old 2 and new 1.",
        },
        "pr": {
            "title": "Preserve past/current order in recursive_diff()",
            "description": "Pass the arguments to the differ in the documented order.",
        },
    },
    # ------------------------------------------------------------------ C20
    {
        "cid": "C20",
        "family": "salt.utils.listdiffer::list_diff",
        "source_file": "salt/utils/listdiffer.py",
        "symbol": "list_diff",
        "context_symbols": ["list_diff"],
        "mutation_type": "swapped_operands",
        "find": "    return ListDictDiffer(list_a, list_b, key)\n",
        "replace": "    return ListDictDiffer(list_b, list_a, key)\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert 1 == 2$",
        "regression_tests": ["test_regression_added_and_removed_direction"],
        "preservation_tests": ["test_preservation_matching_items"],
        "upstream_tests": [
            "tests/pytests/unit/utils/test_listdiffer.py::test_added",
            "tests/pytests/unit/utils/test_listdiffer.py::test_removed",
        ],
        "test_source": _HDR + '''
from salt.utils.listdiffer import list_diff


def test_regression_added_and_removed_direction():
    d = list_diff([{"key": 1}], [{"key": 2}], "key")
    assert d.added[0]["key"] == 2
    assert d.removed[0]["key"] == 1


def test_preservation_matching_items():
    d = list_diff([{"key": 1}, {"key": 2}], [{"key": 1}, {"key": 2}], "key")
    assert d.added == []
    assert d.removed == []
''',
        "issue": {
            "title": "list_diff() swaps added and removed items",
            "description": (
                "`salt.utils.listdiffer.list_diff(old, new, key)` is supposed to report "
                "items only in `new` as added and items only in `old` as removed. With "
                "an old item and a different new item, the old one is listed as added "
                "and the new one as removed, reversing the direction of the change."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.listdiffer import list_diff",
                ">>> list_diff([{'key': 1}], [{'key': 2}], 'key')",
            ],
            "expected_behavior": "Item 2 is added and item 1 is removed.",
            "actual_behavior": "Item 1 is added and item 2 is removed.",
        },
        "pr": {
            "title": "Keep old/new direction in list_diff()",
            "description": "Pass the current and next lists to the differ in order.",
        },
    },
    # ------------------------------------------------------------------ C21
    {
        "cid": "C21",
        "family": "salt.utils.files::guess_archive_type",
        "source_file": "salt/utils/files.py",
        "symbol": "guess_archive_type",
        "context_symbols": ["guess_archive_type"],
        "mutation_type": "missing_condition",
        "find": '        "tgz",\n',
        "replace": "",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert None == 'tar'$",
        "regression_tests": ["test_regression_tgz_is_tar"],
        "preservation_tests": ["test_preservation_other_archives"],
        "test_source": _HDR + '''
from salt.utils.files import guess_archive_type


def test_regression_tgz_is_tar():
    assert guess_archive_type("backup.tgz") == "tar"


def test_preservation_other_archives():
    assert guess_archive_type("backup.tar.gz") == "tar"
    assert guess_archive_type("backup.tar.bz2") == "tar"
    assert guess_archive_type("backup.zip") == "zip"
    assert guess_archive_type("backup.rar") == "rar"
    assert guess_archive_type("backup.txt") is None
''',
        "issue": {
            "title": "guess_archive_type() no longer recognizes .tgz archives",
            "description": (
                "`salt.utils.files.guess_archive_type()` returns 'tar' for `.tar.gz`, "
                "`.tar.bz2`, `.txz` and other tar variants. For a `.tgz` file it returns "
                "None, so callers treat a valid tarball as an unknown archive. Other "
                "extensions are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.files import guess_archive_type",
                ">>> guess_archive_type('backup.tgz')",
            ],
            "expected_behavior": "The call returns 'tar'.",
            "actual_behavior": "The call returns None.",
        },
        "pr": {
            "title": "Recognize .tgz in guess_archive_type()",
            "description": "Keep the short tar extension in the recognized set.",
        },
    },
    # ------------------------------------------------------------------ C22
    {
        "cid": "C22",
        "family": "salt.utils.files::human_size_to_bytes",
        "source_file": "salt/utils/files.py",
        "symbol": "human_size_to_bytes",
        "context_symbols": ["human_size_to_bytes"],
        "mutation_type": "off_by_one",
        "find": '    size_exp_map = {"K": 1, "M": 2, "G": 3, "T": 4, "P": 5}\n',
        "replace": '    size_exp_map = {"K": 0, "M": 2, "G": 3, "T": 4, "P": 5}\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert 1 == 1024$",
        "regression_tests": ["test_regression_kilobytes"],
        "preservation_tests": ["test_preservation_units_and_plain"],
        "test_source": _HDR + '''
from salt.utils.files import human_size_to_bytes


def test_regression_kilobytes():
    assert human_size_to_bytes("1K") == 1024


def test_preservation_units_and_plain():
    assert human_size_to_bytes("1M") == 1024 ** 2
    assert human_size_to_bytes("1G") == 1024 ** 3
    assert human_size_to_bytes("10") == 10
    assert human_size_to_bytes("2P") == 2 * 1024 ** 5
''',
        "issue": {
            "title": "human_size_to_bytes() treats K as no unit",
            "description": (
                "`salt.utils.files.human_size_to_bytes()` converts a size such as '1M' "
                "to bytes. On this build '1K' returns 1 byte instead of 1024; M, G, T, "
                "P and plain byte counts are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.files import human_size_to_bytes",
                ">>> human_size_to_bytes('1K')",
            ],
            "expected_behavior": "One kilobyte is 1024 bytes.",
            "actual_behavior": "The call returns 1.",
        },
        "pr": {
            "title": "Use the correct multiplier for kilobytes",
            "description": "Map K to the 1024 exponent.",
        },
    },
    # ------------------------------------------------------------------ C23
    {
        "cid": "C23",
        "family": "salt.utils.files::human_size_to_bytes",
        "source_file": "salt/utils/files.py",
        "symbol": "human_size_to_bytes",
        "context_symbols": ["human_size_to_bytes"],
        "mutation_type": "missing_condition",
        "find": '    match = re.match(r"^(\\d+)([KMGTP])?$", human_size_str)\n',
        "replace": '    match = re.match(r"^(\\d+)([KMGTP])$", human_size_str)\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+ValueError: Size must be all digits",
        "regression_tests": ["test_regression_plain_bytes_accepted"],
        "preservation_tests": ["test_preservation_units_and_invalid"],
        "test_source": _HDR + '''
import pytest

from salt.utils.files import human_size_to_bytes


def test_regression_plain_bytes_accepted():
    assert human_size_to_bytes("10") == 10
    assert human_size_to_bytes(512) == 512


def test_preservation_units_and_invalid():
    assert human_size_to_bytes("1K") == 1024
    assert human_size_to_bytes("1M") == 1024 ** 2
    with pytest.raises(ValueError):
        human_size_to_bytes("1X")
''',
        "issue": {
            "title": "human_size_to_bytes() rejects plain byte counts",
            "description": (
                "A plain byte count such as '10' is accepted and returned unchanged. On "
                "this build it raises ValueError, so callers that pass an integer or a "
                "unit-less string fail. Sizes with a unit ('1K', '1M') still work."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.files import human_size_to_bytes",
                ">>> human_size_to_bytes('10')",
            ],
            "expected_behavior": "The call returns 10.",
            "actual_behavior": "The call raises ValueError.",
        },
        "pr": {
            "title": "Accept a missing unit in human_size_to_bytes()",
            "description": "Keep the optional unit group in the size regex.",
        },
    },
    # ------------------------------------------------------------------ C24
    {
        "cid": "C24",
        "family": "salt.utils.xmlutil::to_dict",
        "source_file": "salt/utils/xmlutil.py",
        "symbol": "to_dict",
        "context_symbols": ["to_dict"],
        "mutation_type": "inverted_condition",
        "find": "    if attr:\n",
        "replace": "    if not attr:\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert None == '1'$",
        "regression_tests": ["test_regression_attr_flag_selects_full_dict"],
        "preservation_tests": ["test_preservation_no_attributes"],
        "test_source": _HDR + '''
import xml.etree.ElementTree as ET

from salt.utils.xmlutil import to_dict


def test_regression_attr_flag_selects_full_dict():
    tree = ET.fromstring('<root a="1"><child b="2">text</child></root>')
    full = to_dict(tree, attr=True)
    assert full.get("a") == "1"
    assert full["child"].get("b") == "2"
    assert to_dict(tree, attr=False) == {"child": "text"}


def test_preservation_no_attributes():
    tree = ET.fromstring("<root><child>text</child></root>")
    assert to_dict(tree, attr=False) == {"child": "text"}
    assert to_dict(tree, attr=True) == {"child": "text"}
''',
        "issue": {
            "title": "to_dict() swaps the two XML output formats",
            "description": (
                "`salt.utils.xmlutil.to_dict(tree, attr=True)` should include XML "
                "attributes and `attr=False` should omit them. On this build the flag has "
                "the opposite effect: attr=True returns the item-only dict and attr=False "
                "returns the full dict. Trees without attributes look the same in both "
                "modes."
            ),
            "steps_to_reproduce": [
                ">>> import xml.etree.ElementTree as ET",
                ">>> from salt.utils.xmlutil import to_dict",
                '>>> tree = ET.fromstring(\'<root a="1"><child>text</child></root>\')',
                ">>> to_dict(tree, attr=True)",
            ],
            "expected_behavior": "The result includes the root attribute.",
            "actual_behavior": "The attribute is missing.",
        },
        "pr": {
            "title": "Honour the attr flag in xmlutil.to_dict()",
            "description": "Select the full-dict path when attr is true.",
        },
    },
    # ------------------------------------------------------------------ C25
    {
        "cid": "C25",
        "family": "salt.utils.xmlutil::to_dict",
        "source_file": "salt/utils/xmlutil.py",
        "symbol": "to_dict",
        "context_symbols": ["_to_dict", "_to_full_dict", "to_dict"],
        "mutation_type": "wrong_return",
        "find": "        return _to_full_dict(xmltree)\n",
        "replace": "        return _to_dict(xmltree)\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert None == '1'$",
        "regression_tests": ["test_regression_attr_true_includes_attributes"],
        "preservation_tests": ["test_preservation_attr_false_ignores_attributes"],
        "test_source": _HDR + '''
import xml.etree.ElementTree as ET

from salt.utils.xmlutil import to_dict


def test_regression_attr_true_includes_attributes():
    tree = ET.fromstring('<root a="1"><child b="2">text</child></root>')
    full = to_dict(tree, attr=True)
    assert full.get("a") == "1"
    assert full["child"].get("b") == "2"


def test_preservation_attr_false_ignores_attributes():
    tree = ET.fromstring('<root a="1"><child b="2">text</child></root>')
    assert to_dict(tree, attr=False) == {"child": "text"}
''',
        "issue": {
            "title": "to_dict(attr=True) drops XML attributes",
            "description": (
                "`salt.utils.xmlutil.to_dict(tree, attr=True)` should return the full "
                "dictionary including XML attributes. On this build it returns the same "
                "item-only dictionary as attr=False, so attributes are lost. attr=False "
                "is unaffected."
            ),
            "steps_to_reproduce": [
                ">>> import xml.etree.ElementTree as ET",
                ">>> from salt.utils.xmlutil import to_dict",
                '>>> tree = ET.fromstring(\'<root a="1"><child>text</child></root>\')',
                ">>> to_dict(tree, attr=True)",
            ],
            "expected_behavior": "The result includes the root attribute.",
            "actual_behavior": "The attribute is missing.",
        },
        "pr": {
            "title": "Return the full dict when attr=True",
            "description": "Use the full-dict converter in the attr branch.",
        },
    },
    # ------------------------------------------------------------------ C26
    {
        "cid": "C26",
        "family": "salt.utils.xmlutil::strip_spaces",
        "source_file": "salt/utils/xmlutil.py",
        "symbol": "strip_spaces",
        "context_symbols": ["strip_spaces"],
        "mutation_type": "boundary_condition",
        "find": "        node.tail = node.tail.strip(\" \\t\\n\")\n",
        "replace": "        node.tail = node.tail.strip(\" \\t\")\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert '\\n' == ''$",
        "regression_tests": ["test_regression_newlines_removed"],
        "preservation_tests": ["test_preservation_spaces_and_tabs"],
        "upstream_tests": ["tests/pytests/unit/utils/test_xmlutil.py::test_strip_spaces"],
        "test_source": _HDR + '''
import xml.etree.ElementTree as ET

from salt.utils.xmlutil import strip_spaces


def test_regression_newlines_removed():
    node = ET.fromstring("<root>\\n  <child>  text  </child>\\n</root>")
    strip_spaces(node)
    child = node.find("child")
    assert child.tail == ""
    assert child.text == "text"


def test_preservation_spaces_and_tabs():
    node = ET.fromstring("<root>  <child>\\ttext\\t</child>  </root>")
    strip_spaces(node)
    child = node.find("child")
    assert child.tail == ""
    assert child.text == "text"
''',
        "issue": {
            "title": "strip_spaces() leaves newlines in XML tails",
            "description": (
                "`salt.utils.xmlutil.strip_spaces()` removes spaces, tabs and newlines "
                "from XML text and tail. On this build newlines in a tail survive, so "
                "`ET.tostring()` still contains blank lines and tree comparisons differ. "
                "Spaces and tabs are removed."
            ),
            "steps_to_reproduce": [
                ">>> import xml.etree.ElementTree as ET",
                ">>> from salt.utils.xmlutil import strip_spaces",
                '>>> node = ET.fromstring("<root>\\n  <child>text</child>\\n</root>")',
                ">>> strip_spaces(node)",
                ">>> ET.tostring(node)",
            ],
            "expected_behavior": "The tail is empty and the tree is compact.",
            "actual_behavior": "The tail still contains a newline.",
        },
        "pr": {
            "title": "Strip newlines from XML tails in strip_spaces()",
            "description": "Include the newline character in the tail strip set.",
        },
    },
    # ------------------------------------------------------------------ C27
    {
        "cid": "C27",
        "family": "salt.utils.yamldumper+json::dump_wrappers",
        "source_file": "salt/utils/yamldumper.py",
        "symbol": "safe_dump",
        "context_symbols": ["safe_dump"],
        "mutation_type": "inverted_condition",
        "find": '        kwargs["allow_unicode"] = True\n',
        "replace": '        kwargs["allow_unicode"] = False\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert True is False$",
        "regression_tests": ["test_regression_unicode_is_literal"],
        "preservation_tests": ["test_preservation_ascii_and_explicit_escape"],
        "test_source": _HDR + '''
from salt.utils.yamldumper import safe_dump


def test_regression_unicode_is_literal():
    out = safe_dump({"x": "é"})
    assert out.isascii() is False


def test_preservation_ascii_and_explicit_escape():
    assert safe_dump({"foo": "bar"}) == "{foo: bar}\\n"
    out = safe_dump({"x": "é"}, allow_unicode=False)
    assert out.isascii() is True
''',
        "issue": {
            "title": "safe_dump() escapes non-ASCII text by default",
            "description": (
                "`safe_dump({'x': 'é'})` emits the value literally as 'é'. On this build "
                "the default output is ASCII-escaped, and only an explicit "
                "`allow_unicode=True` restores the literal text. ASCII data and explicit "
                "`allow_unicode=False` are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.yamldumper import safe_dump",
                ">>> safe_dump({'x': 'é'})",
            ],
            "expected_behavior": "The output contains the literal é.",
            "actual_behavior": "The output escapes the character.",
        },
        "pr": {
            "title": "Keep unicode literal by default in safe_dump()",
            "description": "Default allow_unicode to true when the caller omits it.",
        },
    },
    # ------------------------------------------------------------------ C28
    {
        "cid": "C28",
        "family": "salt.utils.compat::cmp",
        "source_file": "salt/utils/compat.py",
        "symbol": "cmp",
        "context_symbols": ["cmp"],
        "mutation_type": "swapped_operands",
        "find": "    return (x > y) - (x < y)\n",
        "replace": "    return (x < y) - (x > y)\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert 1 == -1$",
        "regression_tests": ["test_regression_ordering"],
        "preservation_tests": ["test_preservation_dicts"],
        "upstream_tests": [
            "tests/pytests/unit/utils/test_compat.py::test_cmp_int_x_less_than_y",
            "tests/pytests/unit/utils/test_compat.py::test_cmp_int_x_greater_than_y",
            "tests/pytests/unit/utils/test_compat.py::test_cmp_int_x_equals_y",
        ],
        "test_source": _HDR + '''
from salt.utils.compat import cmp


def test_regression_ordering():
    assert cmp(1, 2) == -1
    assert cmp(2, 1) == 1
    assert cmp(1, 1) == 0


def test_preservation_dicts():
    assert cmp({"a": 1}, {"a": 1}) == 0
    assert cmp({"a": 1}, {"a": 2}) == -1
''',
        "issue": {
            "title": "cmp() reverses the ordering result",
            "description": (
                "`salt.utils.compat.cmp(x, y)` returns a negative number when x < y and a "
                "positive number when x > y. On this build the sign is reversed: cmp(1, 2) "
                "returns 1 and cmp(2, 1) returns -1. Equal values and the special dict "
                "comparison are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.compat import cmp",
                ">>> cmp(1, 2)",
                ">>> cmp(2, 1)",
            ],
            "expected_behavior": "The calls return -1 and 1.",
            "actual_behavior": "The calls return 1 and -1.",
        },
        "pr": {
            "title": "Restore cmp() ordering direction",
            "description": "Subtract the greater-than result from the less-than result.",
        },
    },
    # ------------------------------------------------------------------ C29
    {
        "cid": "C29",
        "family": "salt.utils.saltclass::dict_merge",
        "source_file": "salt/utils/saltclass.py",
        "symbol": "dict_merge",
        "context_symbols": ["dict_merge"],
        "mutation_type": "missing_condition",
        "find": '                if b[key][0] == "^":\n',
        "replace": '                if b[key][0] == "!":\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert 3 == 1$",
        "regression_tests": ["test_regression_override_marker_replaces_list"],
        "preservation_tests": ["test_preservation_plain_lists_and_scalars"],
        "upstream_tests": [
            "tests/pytests/unit/utils/test_saltclass.py::test_dict_merge_list_override_key_present_50755",
        ],
        "test_source": _HDR + '''
from salt.utils.saltclass import dict_merge


def test_regression_override_marker_replaces_list():
    merged = dict_merge({"a": [1]}, {"a": ["^", 2]})
    assert len(merged["a"]) == 1
    assert merged["a"][0] == 2


def test_preservation_plain_lists_and_scalars():
    assert dict_merge({"a": [1]}, {"a": [2]}) == {"a": [1, 2]}
    assert dict_merge({"a": 1}, {"a": 2}) == {"a": 2}
    assert dict_merge({}, {"a": [1]}) == {"a": [1]}
''',
        "issue": {
            "title": "dict_merge() ignores the '^' list override marker",
            "description": (
                "`salt.utils.saltclass.dict_merge()` treats a list beginning with the "
                "'^' marker as a replacement for the existing list. On this build the "
                "marker is not recognized, so the list is extended and the literal '^' is "
                "kept: merging {'a': [1]} with {'a': ['^', 2]} produces "
                "{'a': [1, '^', 2]}. Plain lists still extend."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.saltclass import dict_merge",
                ">>> dict_merge({'a': [1]}, {'a': ['^', 2]})",
            ],
            "expected_behavior": "The result is {'a': [2]}.",
            "actual_behavior": "The result is {'a': [1, '^', 2]}.",
        },
        "pr": {
            "title": "Honour the '^' override marker for existing lists",
            "description": "Recognize the marker before extending the list.",
        },
    },
    # ------------------------------------------------------------------ C30
    {
        "cid": "C30",
        "family": "salt.utils.saltclass::dict_merge",
        "source_file": "salt/utils/saltclass.py",
        "symbol": "dict_merge",
        "context_symbols": ["dict_merge"],
        "mutation_type": "wrong_return",
        "find": "                a[key] = b[key][1:]\n",
        "replace": "                a[key] = b[key]\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert 2 == 1$",
        "regression_tests": ["test_regression_absent_key_strips_marker"],
        "preservation_tests": ["test_preservation_absent_plain_and_present_lists"],
        "upstream_tests": [
            "tests/pytests/unit/utils/test_saltclass.py::test_dict_merge_list_override_single_class_50755",
            "tests/pytests/unit/utils/test_saltclass.py::test_dict_merge_list_override_deeper_nesting_50755",
        ],
        "test_source": _HDR + '''
from salt.utils.saltclass import dict_merge


def test_regression_absent_key_strips_marker():
    merged = dict_merge({}, {"a": ["^", 1]})
    assert len(merged["a"]) == 1
    assert merged["a"][0] == 1


def test_preservation_absent_plain_and_present_lists():
    assert dict_merge({}, {"a": [1]}) == {"a": [1]}
    assert dict_merge({"a": [1]}, {"a": [2]}) == {"a": [1, 2]}
''',
        "issue": {
            "title": "dict_merge() keeps the '^' marker when the key is absent",
            "description": (
                "When the target dict has no list for a key, `dict_merge()` should copy "
                "the source list with a leading '^' marker removed. On this build the "
                "marker is kept: merging {} with {'a': ['^', 1]} gives "
                "{'a': ['^', 1]}. Lists without the marker are copied unchanged."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.saltclass import dict_merge",
                ">>> dict_merge({}, {'a': ['^', 1]})",
            ],
            "expected_behavior": "The result is {'a': [1]}.",
            "actual_behavior": "The result is {'a': ['^', 1]}.",
        },
        "pr": {
            "title": "Strip the '^' marker for absent list keys",
            "description": "Drop the first element when copying an override list.",
        },
    },
    # ------------------------------------------------------------------ C31
    {
        "cid": "C31",
        "family": "salt.utils.jinja::to_bool",
        "source_file": "salt/utils/jinja.py",
        "symbol": "to_bool",
        "context_symbols": ["to_bool"],
        "mutation_type": "missing_condition",
        "find": '        return val.lower() in ("yes", "1", "true")\n',
        "replace": '        return val.lower() in ("yes", "true")\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert False is True$",
        "regression_tests": ["test_regression_string_one_is_true"],
        "preservation_tests": ["test_preservation_strings_ints_and_objects"],
        "upstream_tests": [
            "tests/pytests/unit/utils/jinja/test_jinja_custom_filters.py::test_to_bool_strings",
        ],
        "test_source": _HDR + '''
from salt.utils.jinja import to_bool


def test_regression_string_one_is_true():
    assert to_bool("1") is True


def test_preservation_strings_ints_and_objects():
    assert to_bool("yes") is True
    assert to_bool("TRUE") is True
    assert to_bool("0") is False
    assert to_bool(1) is True
    assert to_bool(0) is False
    assert to_bool(None) is False
    assert to_bool([]) is False
    assert to_bool([0]) is True
''',
        "issue": {
            "title": "to_bool() treats the string '1' as false",
            "description": (
                "`to_bool()` returns True for the strings 'yes', 'true' and '1'. On this "
                "build the string '1' returns False; the other strings, integers, None "
                "and non-hashable values are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.jinja import to_bool",
                ">>> to_bool('1')",
            ],
            "expected_behavior": "The call returns True.",
            "actual_behavior": "The call returns False.",
        },
        "pr": {
            "title": "Keep '1' in the true string set in to_bool()",
            "description": "Recognize the numeric string form as true.",
        },
    },
    # ------------------------------------------------------------------ C32
    {
        "cid": "C32",
        "family": "salt.utils.jinja::unique",
        "source_file": "salt/utils/jinja.py",
        "symbol": "unique",
        "context_symbols": ["unique"],
        "mutation_type": "wrong_return",
        "find": "        ret = set(values)\n",
        "replace": "        ret = list(values)\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert False is True$",
        "regression_tests": ["test_regression_string_returns_set"],
        "preservation_tests": ["test_preservation_list_values"],
        "test_source": _HDR + '''
from salt.utils.jinja import unique


def test_regression_string_returns_set():
    assert isinstance(unique("aabb"), set) is True


def test_preservation_list_values():
    assert unique(["a", "b", "a"]) == ["a", "b"]
    assert unique(["a", "b"]) == ["a", "b"]
''',
        "issue": {
            "title": "unique() returns a list instead of a set for string input",
            "description": (
                "For a string input `unique()` returns a set of its characters, so "
                "`unique('aabb')` is `{'a', 'b'}`. On this build it returns a list that "
                "keeps duplicates (`['a', 'a', 'b', 'b']`). List inputs are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.jinja import unique",
                ">>> unique('aabb')",
            ],
            "expected_behavior": "The result is a set containing a and b.",
            "actual_behavior": "The result is a list with duplicates.",
        },
        "pr": {
            "title": "Return a set for hashable input in unique()",
            "description": "Keep the set conversion for hashable values.",
        },
    },
    # ------------------------------------------------------------------ C33
    {
        "cid": "C33",
        "family": "salt.utils.jinja::unique",
        "source_file": "salt/utils/jinja.py",
        "symbol": "unique",
        "context_symbols": ["unique"],
        "mutation_type": "boundary_condition",
        "find": "            if value not in ret:\n",
        "replace": "            if value not in ret[:1]:\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert \[1, 2, 2\] == \[1, 2\]$",
        "regression_tests": ["test_regression_repeated_non_first_value_kept"],
        "preservation_tests": ["test_preservation_unique_list_and_hashable"],
        "test_source": _HDR + '''
from salt.utils.jinja import unique


def test_regression_repeated_non_first_value_kept():
    assert unique([1, 2, 1, 2]) == [1, 2]


def test_preservation_unique_list_and_hashable():
    assert unique([1, 2, 3]) == [1, 2, 3]
    assert unique("aabb") == {"a", "b"}
''',
        "issue": {
            "title": "unique() keeps duplicates that repeat a non-first value",
            "description": (
                "`unique()` removes duplicates from a list. On this build a value that "
                "repeats after another value is kept: `unique([1, 2, 1, 2])` returns "
                "`[1, 2, 2]`. Lists without duplicates and hashable inputs are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.jinja import unique",
                ">>> unique([1, 2, 1, 2])",
            ],
            "expected_behavior": "The result is [1, 2].",
            "actual_behavior": "The result is [1, 2, 2].",
        },
        "pr": {
            "title": "Compare against the whole result list in unique()",
            "description": "Check the full accumulated list, not only its first item.",
        },
    },
    # ------------------------------------------------------------------ C34
    {
        "cid": "C34",
        "family": "salt.utils.jinja::lst_avg",
        "source_file": "salt/utils/jinja.py",
        "symbol": "lst_avg",
        "context_symbols": ["lst_avg"],
        "mutation_type": "wrong_return",
        "find": "        return float(sum(lst) / len(lst))\n",
        "replace": "        return float(sum(lst) // len(lst))\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert 1\.0 == 1\.5$",
        "regression_tests": ["test_regression_fractional_average"],
        "preservation_tests": ["test_preservation_whole_and_scalar"],
        "upstream_tests": [
            "tests/pytests/unit/utils/jinja/test_jinja_custom_filters.py::test_lst_avg_list",
        ],
        "test_source": _HDR + '''
from salt.utils.jinja import lst_avg


def test_regression_fractional_average():
    assert lst_avg([1, 2]) == 1.5


def test_preservation_whole_and_scalar():
    assert lst_avg([2, 4]) == 3.0
    assert lst_avg([1, 2, 3]) == 2.0
    assert lst_avg(3) == 3.0
''',
        "issue": {
            "title": "lst_avg() truncates fractional averages",
            "description": (
                "`lst_avg([1, 2])` should return 1.5. On this build it returns 1.0 "
                "because the division truncates; averages that are already whole numbers "
                "and scalar inputs are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.jinja import lst_avg",
                ">>> lst_avg([1, 2])",
            ],
            "expected_behavior": "The call returns 1.5.",
            "actual_behavior": "The call returns 1.0.",
        },
        "pr": {
            "title": "Use true division in lst_avg()",
            "description": "Keep the fractional part of the average.",
        },
    },
    # ------------------------------------------------------------------ C35
    {
        "cid": "C35",
        "family": "salt.utils.msgpack::kwargs_sanitizing_wrappers",
        "source_file": "salt/utils/msgpack.py",
        "symbol": "packb",
        "context_symbols": ["packb"],
        "mutation_type": "wrong_return",
        "find": "    return msgpack.packb(o, **_sanitize_msgpack_kwargs(kwargs))\n",
        "replace": "    return msgpack.packb(str(o), **_sanitize_msgpack_kwargs(kwargs))\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert '1' == 1$",
        "regression_tests": ["test_regression_integer_roundtrip"],
        "preservation_tests": ["test_preservation_string_roundtrip"],
        "test_source": _HDR + '''
import msgpack

from salt.utils.msgpack import packb


def test_regression_integer_roundtrip():
    assert msgpack.unpackb(packb(1)) == 1


def test_preservation_string_roundtrip():
    assert msgpack.unpackb(packb("x")) == "x"
    assert msgpack.unpackb(packb("1")) == "1"
''',
        "issue": {
            "title": "packb() encodes integers as strings",
            "description": (
                "`packb(1)` should encode the integer 1, so unpacking the result returns "
                "`1`. On this build the value is encoded as the string `'1'`, and "
                "unpacking returns `'1'`. String inputs are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> import msgpack",
                ">>> from salt.utils.msgpack import packb",
                ">>> msgpack.unpackb(packb(1))",
            ],
            "expected_behavior": "The round-trip returns the integer 1.",
            "actual_behavior": "The round-trip returns the string '1'.",
        },
        "pr": {
            "title": "Encode the value itself in packb()",
            "description": "Do not coerce the object to a string before packing.",
        },
    },
    # ------------------------------------------------------------------ C36
    {
        "cid": "C36",
        "family": "salt.utils.url::create",
        "source_file": "salt/utils/url.py",
        "symbol": "create",
        "context_symbols": ["create"],
        "mutation_type": "inverted_condition",
        "find": '    path = path.replace("\\\\", "/")\n',
        "replace": '    path = path.replace("/", "\\\\")\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert False is True$",
        "regression_tests": ["test_regression_forward_slash_preserved"],
        "preservation_tests": ["test_preservation_no_separator_and_saltenv"],
        "upstream_tests": [
            "tests/pytests/unit/utils/test_url_create.py::test_create_relative_path_python_3_13",
            "tests/pytests/unit/utils/test_url_create.py::test_create_nested_relative_path_python_3_13",
        ],
        "test_source": _HDR + '''
from salt.utils.url import create


def test_regression_forward_slash_preserved():
    assert create("a/b").endswith("a/b") is True


def test_preservation_no_separator_and_saltenv():
    assert create("a") == "salt://a"
    assert create("a", "prod") == "salt://a?saltenv=prod"
''',
        "issue": {
            "title": "create() reverses path separator normalization",
            "description": (
                "`create()` converts backslashes to forward slashes before building the "
                "`salt://` URL. On this build a forward slash becomes a backslash: "
                "`create('a/b')` returns `salt://a\\b`. Paths without separators and the "
                "saltenv query are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.url import create",
                ">>> create('a/b')",
            ],
            "expected_behavior": "The result is salt://a/b.",
            "actual_behavior": "The result contains a backslash.",
        },
        "pr": {
            "title": "Normalize backslashes to forward slashes in create()",
            "description": "Keep the documented separator direction.",
        },
    },
    # ------------------------------------------------------------------ C37
    {
        "cid": "C37",
        "family": "salt.utils.url::create",
        "source_file": "salt/utils/url.py",
        "symbol": "create",
        "context_symbols": ["create"],
        "mutation_type": "wrong_return",
        "find": '    query = f"saltenv={saltenv}" if saltenv else ""\n',
        "replace": '    query = f"env={saltenv}" if saltenv else ""\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+.*salt://a\?env=prod.* is True$",
        "regression_tests": ["test_regression_saltenv_query_name"],
        "preservation_tests": ["test_preservation_without_saltenv_and_path"],
        "upstream_tests": [
            "tests/pytests/unit/utils/test_url_create.py::test_create_relative_path_with_saltenv_python_3_13",
        ],
        "test_source": _HDR + '''
from salt.utils.url import create


def test_regression_saltenv_query_name():
    assert ("?saltenv=prod" in create("a", "prod")) is True


def test_preservation_without_saltenv_and_path():
    assert create("a") == "salt://a"
    assert create("a/b") == "salt://a/b"
''',
        "issue": {
            "title": "create() uses the unsupported 'env' query name",
            "description": (
                "`create('a', 'prod')` should produce `salt://a?saltenv=prod`. On this "
                "build it produces `salt://a?env=prod`, a form the URL parser ignores. "
                "Calls without a saltenv and ordinary paths are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.url import create",
                ">>> create('a', 'prod')",
            ],
            "expected_behavior": "The query is saltenv=prod.",
            "actual_behavior": "The query is env=prod.",
        },
        "pr": {
            "title": "Use the saltenv query key in create()",
            "description": "Keep the supported query name.",
        },
    },
    # ------------------------------------------------------------------ C38
    {
        "cid": "C38",
        "family": "salt.utils.url::parse",
        "source_file": "salt/utils/url.py",
        "symbol": "parse",
        "context_symbols": ["parse"],
        "mutation_type": "wrong_return",
        "find": '        path, saltenv = resource.split("?saltenv=", 1)\n',
        "replace": '        path, saltenv = resource.split("?saltenv=", 1)[0], None\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert None == 'prod'$",
        "regression_tests": ["test_regression_saltenv_returned"],
        "preservation_tests": ["test_preservation_no_saltenv_and_env_ignored"],
        "test_source": _HDR + '''
from salt.utils.url import parse


def test_regression_saltenv_returned():
    assert parse("salt://a?saltenv=prod")[1] == "prod"


def test_preservation_no_saltenv_and_env_ignored():
    assert parse("salt://a") == ("a", None)
    assert parse("http://example.com") == ("http://example.com", None)
    assert parse("salt://a?env=prod") == ("a", None)
''',
        "issue": {
            "title": "parse() drops the saltenv query",
            "description": (
                "`parse('salt://a?saltenv=prod')` returns the path `'a'` and the "
                "environment `'prod'`. On this build the environment is `None`. URLs "
                "without a saltenv and non-salt URLs are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.url import parse",
                ">>> parse('salt://a?saltenv=prod')",
            ],
            "expected_behavior": "The result is ('a', 'prod').",
            "actual_behavior": "The result is ('a', None).",
        },
        "pr": {
            "title": "Return the saltenv from parse()",
            "description": "Keep both halves of the split.",
        },
    },
    # ------------------------------------------------------------------ C39
    {
        "cid": "C39",
        "family": "salt.utils.network::is_ip",
        "source_file": "salt/utils/network.py",
        "symbol": "is_ip",
        "context_symbols": ["is_ip"],
        "mutation_type": "inverted_condition",
        "find": "    return is_ipv4(ip_addr) or is_ipv6(ip_addr)\n",
        "replace": "    return is_ipv4(ip_addr) and is_ipv6(ip_addr)\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert False is True$",
        "regression_tests": ["test_regression_valid_addresses"],
        "preservation_tests": ["test_preservation_invalid_addresses"],
        "upstream_tests": ["tests/pytests/unit/utils/test_network.py::test_is_ip"],
        "test_source": _HDR + '''
from salt.utils.network import is_ip


def test_regression_valid_addresses():
    assert is_ip("1.2.3.4") is True
    assert is_ip("::1") is True


def test_preservation_invalid_addresses():
    assert is_ip("not-an-ip") is False
    assert is_ip("999.1.1.1") is False
    assert is_ip("") is False
''',
        "issue": {
            "title": "is_ip() rejects valid IP addresses",
            "description": (
                "`is_ip('1.2.3.4')` should return True for a valid IPv4 address. On this "
                "build valid IPv4 and IPv6 addresses are rejected; invalid addresses "
                "still return False."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.network import is_ip",
                ">>> is_ip('1.2.3.4')",
                ">>> is_ip('::1')",
            ],
            "expected_behavior": "Both calls return True.",
            "actual_behavior": "Both calls return False.",
        },
        "pr": {
            "title": "Accept either address family in is_ip()",
            "description": "Combine the IPv4 and IPv6 checks with a logical OR.",
        },
    },
    # ------------------------------------------------------------------ C40
    {
        "cid": "C40",
        "family": "salt.utils.network::cidr_to_ipv4_netmask",
        "source_file": "salt/utils/network.py",
        "symbol": "cidr_to_ipv4_netmask",
        "context_symbols": ["cidr_to_ipv4_netmask"],
        "mutation_type": "boundary_condition",
        "find": "        if not 1 <= cidr_bits <= 32:\n",
        "replace": "        if not 0 <= cidr_bits <= 32:\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert '0\.0\.0\.0' == ''$",
        "regression_tests": ["test_regression_zero_is_out_of_range"],
        "preservation_tests": ["test_preservation_valid_and_high_invalid"],
        "test_source": _HDR + '''
from salt.utils.network import cidr_to_ipv4_netmask


def test_regression_zero_is_out_of_range():
    assert cidr_to_ipv4_netmask(0) == ""


def test_preservation_valid_and_high_invalid():
    assert cidr_to_ipv4_netmask(8) == "255.0.0.0"
    assert cidr_to_ipv4_netmask(24) == "255.255.255.0"
    assert cidr_to_ipv4_netmask(32) == "255.255.255.255"
    assert cidr_to_ipv4_netmask(33) == ""
    assert cidr_to_ipv4_netmask("lol") == ""
''',
        "issue": {
            "title": "cidr_to_ipv4_netmask() accepts 0 and returns a netmask",
            "description": (
                "`cidr_to_ipv4_netmask(0)` should return an empty string because 0 is "
                "outside the supported 1-32 range. On this build it returns '0.0.0.0'. "
                "Valid prefixes and values above 32 are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.network import cidr_to_ipv4_netmask",
                ">>> cidr_to_ipv4_netmask(0)",
            ],
            "expected_behavior": "The call returns an empty string.",
            "actual_behavior": "The call returns 0.0.0.0.",
        },
        "pr": {
            "title": "Keep the lower CIDR bound at 1",
            "description": "Reject zero prefix bits as out of range.",
        },
    },
    # ------------------------------------------------------------------ C41
    {
        "cid": "C41",
        "family": "salt.utils.network::cidr_to_ipv4_netmask",
        "source_file": "salt/utils/network.py",
        "symbol": "cidr_to_ipv4_netmask",
        "context_symbols": ["cidr_to_ipv4_netmask"],
        "mutation_type": "off_by_one",
        "find": "            cidr_bits -= 8\n",
        "replace": "            cidr_bits -= 7\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert '255\.255\.255\.224' == '255\.255\.255\.0'$",
        "regression_tests": ["test_regression_24_bit_netmask"],
        "preservation_tests": ["test_preservation_boundary_prefixes"],
        "upstream_tests": [
            "tests/pytests/unit/utils/test_network.py::test_cidr_to_ipv4_netmask",
        ],
        "test_source": _HDR + '''
from salt.utils.network import cidr_to_ipv4_netmask


def test_regression_24_bit_netmask():
    assert cidr_to_ipv4_netmask(24) == "255.255.255.0"


def test_preservation_boundary_prefixes():
    assert cidr_to_ipv4_netmask(1) == "128.0.0.0"
    assert cidr_to_ipv4_netmask(32) == "255.255.255.255"
    assert cidr_to_ipv4_netmask(33) == ""
    assert cidr_to_ipv4_netmask("lol") == ""
''',
        "issue": {
            "title": "cidr_to_ipv4_netmask() produces the wrong netmask for 24-bit prefixes",
            "description": (
                "For a 24-bit prefix the netmask should be '255.255.255.0'. On this "
                "build it is '255.255.255.224'. Boundary prefixes such as 1 and 32 and "
                "invalid inputs are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.network import cidr_to_ipv4_netmask",
                ">>> cidr_to_ipv4_netmask(24)",
            ],
            "expected_behavior": "The call returns 255.255.255.0.",
            "actual_behavior": "The call returns 255.255.255.224.",
        },
        "pr": {
            "title": "Consume eight bits per octet in cidr_to_ipv4_netmask()",
            "description": "Keep the per-octet decrement at eight bits.",
        },
    },
    # ------------------------------------------------------------------ C42
    {
        "cid": "C42",
        "family": "salt.utils.network::parse_host_port",
        "source_file": "salt/utils/network.py",
        "symbol": "parse_host_port",
        "context_symbols": ["parse_host_port"],
        "mutation_type": "off_by_one",
        "find": "                port = int(port)\n",
        "replace": "                port = int(port) + 1\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert 4568 == 4567$",
        "regression_tests": ["test_regression_ipv4_port"],
        "preservation_tests": ["test_preservation_host_only_and_ipv6"],
        "upstream_tests": [
            "tests/pytests/unit/utils/test_network.py::test_parse_host_port_good",
        ],
        "test_source": _HDR + '''
from salt.utils.network import parse_host_port


def test_regression_ipv4_port():
    assert parse_host_port("10.11.12.13:4567")[1] == 4567


def test_preservation_host_only_and_ipv6():
    assert parse_host_port("10.11.12.13") == ("10.11.12.13", None)
    assert parse_host_port("[1234::5]:5678") == ("1234::5", 5678)
    assert parse_host_port("example.com") == ("example.com", None)
''',
        "issue": {
            "title": "parse_host_port() increments the port",
            "description": (
                "`parse_host_port('10.11.12.13:4567')` should return port 4567. On this "
                "build it returns 4568. Host-only inputs and bracketed IPv6 addresses are "
                "unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.network import parse_host_port",
                ">>> parse_host_port('10.11.12.13:4567')",
            ],
            "expected_behavior": "The port is 4567.",
            "actual_behavior": "The port is 4568.",
        },
        "pr": {
            "title": "Return the parsed port unchanged in parse_host_port()",
            "description": "Do not adjust the integer conversion.",
        },
    },
    # ------------------------------------------------------------------ C43
    {
        "cid": "C43",
        "family": "salt.utils.dictupdate::merge",
        "source_file": "salt/utils/dictupdate.py",
        "symbol": "merge",
        "context_symbols": ["merge"],
        "mutation_type": "wrong_return",
        "find": '            strategy = "recurse"\n',
        "replace": '            strategy = "list"\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert \[1, 2\] == 2$",
        "regression_tests": ["test_regression_default_strategy_overwrites"],
        "preservation_tests": ["test_preservation_explicit_strategies"],
        "test_source": _HDR + '''
from salt.utils.dictupdate import merge


def test_regression_default_strategy_overwrites():
    assert merge({"a": 1}, {"a": 2})["a"] == 2


def test_preservation_explicit_strategies():
    assert merge({"a": 1}, {"a": 2}, strategy="list")["a"] == [1, 2]
    assert merge({"a": 1}, {"a": 2}, strategy="recurse")["a"] == 2
    assert merge({"a": 1}, {"a": 2}, strategy="overwrite")["a"] == 2
''',
        "issue": {
            "title": "merge() applies the list strategy to the default smart strategy",
            "description": (
                "`merge({'a': 1}, {'a': 2})` with the default strategy should return "
                "`{'a': 2}`. On this build it returns `{'a': [1, 2]}`. Explicit 'list', "
                "'recurse' and 'overwrite' strategies are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.dictupdate import merge",
                ">>> merge({'a': 1}, {'a': 2})",
            ],
            "expected_behavior": "The result is {'a': 2}.",
            "actual_behavior": "The result is {'a': [1, 2]}.",
        },
        "pr": {
            "title": "Resolve the smart strategy to recurse in merge()",
            "description": "Keep the default resolution to the recursive merge.",
        },
    },
    # ------------------------------------------------------------------ C44
    {
        "cid": "C44",
        "family": "salt.utils.platform::spawning_platform",
        "source_file": "salt/utils/platform.py",
        "symbol": "spawning_platform",
        "context_symbols": ["spawning_platform"],
        "mutation_type": "missing_condition",
        "find": '    return multiprocessing.get_start_method(allow_none=False) in ("spawn", "forkserver")\n',
        "replace": '    return multiprocessing.get_start_method(allow_none=False) in ("spawn",)\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert False is True$",
        "regression_tests": ["test_regression_forkserver_is_spawning"],
        "preservation_tests": ["test_preservation_spawn_and_fork"],
        "upstream_tests": [
            "tests/pytests/unit/utils/test_platform.py::test_spawning_platform_spawn",
            "tests/pytests/unit/utils/test_platform.py::test_spawning_platform_forkserver",
            "tests/pytests/unit/utils/test_platform.py::test_spawning_platform_fork",
        ],
        "test_source": _HDR + '''
import multiprocessing
from unittest.mock import patch

from salt.utils.platform import spawning_platform


def test_regression_forkserver_is_spawning():
    with patch.object(multiprocessing, "get_start_method", return_value="forkserver"):
        assert spawning_platform() is True


def test_preservation_spawn_and_fork():
    with patch.object(multiprocessing, "get_start_method", return_value="spawn"):
        assert spawning_platform() is True
    with patch.object(multiprocessing, "get_start_method", return_value="fork"):
        assert spawning_platform() is False
''',
        "issue": {
            "title": "spawning_platform() rejects the forkserver start method",
            "description": (
                "`spawning_platform()` should return True for both 'spawn' and "
                "'forkserver' start methods. On this build 'forkserver' returns False; "
                "'spawn' and 'fork' are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> import multiprocessing",
                ">>> from unittest.mock import patch",
                ">>> from salt.utils.platform import spawning_platform",
                ">>> with patch.object(multiprocessing, 'get_start_method', return_value='forkserver'):",
                "...     spawning_platform()",
            ],
            "expected_behavior": "The call returns True for forkserver.",
            "actual_behavior": "The call returns False for forkserver.",
        },
        "pr": {
            "title": "Treat forkserver as a spawning platform",
            "description": "Keep both pickling start methods in the check.",
        },
    },
    # ------------------------------------------------------------------ C45
    {
        "cid": "C45",
        "family": "salt.utils.state::queue_base_dir",
        "source_file": "salt/utils/state.py",
        "symbol": "queue_base_dir",
        "context_symbols": ["queue_base_dir"],
        "mutation_type": "wrong_return",
        "find": '        opts["cachedir"], "queues", _sanitize_master_id(opts.get("master"))\n',
        "replace": '        opts["cachedir"], "queue", _sanitize_master_id(opts.get("master"))\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert 'queue' == 'queues'$",
        "regression_tests": ["test_regression_queues_directory"],
        "preservation_tests": ["test_preservation_cachedir_and_master"],
        "upstream_tests": [
            "tests/pytests/unit/utils/test_state.py::test_queue_paths_use_per_master_namespace",
        ],
        "test_source": _HDR + '''
import os

from salt.utils.state import queue_base_dir


def test_regression_queues_directory():
    opts = {"cachedir": "/tmp/cache", "master": "master-a"}
    parent = os.path.dirname(queue_base_dir(opts))
    assert os.path.basename(parent) == "queues"


def test_preservation_cachedir_and_master():
    opts = {"cachedir": "/tmp/cache", "master": "master-a"}
    base = queue_base_dir(opts)
    assert base.startswith(opts["cachedir"])
    assert base.endswith("master-a")
''',
        "issue": {
            "title": "queue_base_dir() uses the singular 'queue' directory",
            "description": (
                "The per-master queue base should end in `queues/<master>`. On this "
                "build it ends in `queue/<master>`. The cachedir prefix and the master "
                "suffix are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.state import queue_base_dir",
                ">>> queue_base_dir({'cachedir': '/tmp/cache', 'master': 'master-a'})",
            ],
            "expected_behavior": "The path contains a 'queues' directory.",
            "actual_behavior": "The path contains a 'queue' directory.",
        },
        "pr": {
            "title": "Keep the plural queues directory in queue_base_dir()",
            "description": "Use the documented directory name.",
        },
    },
    # ------------------------------------------------------------------ C46
    {
        "cid": "C46",
        "family": "salt.utils.state::queue_lock_path",
        "source_file": "salt/utils/state.py",
        "symbol": "queue_lock_path",
        "context_symbols": ["queue_lock_path"],
        "mutation_type": "wrong_return",
        "find": '    return os.path.join(queue_base_dir(opts), "queue.lock")\n',
        "replace": '    return os.path.join(queue_base_dir(opts), "queue.lck")\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert 'queue\.lck' == 'queue\.lock'$",
        "regression_tests": ["test_regression_lock_filename"],
        "preservation_tests": ["test_preservation_lock_directory"],
        "upstream_tests": [
            "tests/pytests/unit/utils/test_state.py::test_queue_paths_use_per_master_namespace",
        ],
        "test_source": _HDR + '''
import os

from salt.utils.state import queue_base_dir, queue_lock_path


def test_regression_lock_filename():
    opts = {"cachedir": "/tmp/cache", "master": "master-a"}
    assert os.path.basename(queue_lock_path(opts)) == "queue.lock"


def test_preservation_lock_directory():
    opts = {"cachedir": "/tmp/cache", "master": "master-a"}
    assert os.path.dirname(queue_lock_path(opts)) == queue_base_dir(opts)
''',
        "issue": {
            "title": "queue_lock_path() uses the wrong lock filename",
            "description": (
                "The queue lock file should be named `queue.lock`. On this build it is "
                "named `queue.lck`. The containing directory is unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.state import queue_lock_path",
                ">>> queue_lock_path({'cachedir': '/tmp/cache', 'master': 'master-a'})",
            ],
            "expected_behavior": "The path ends in queue.lock.",
            "actual_behavior": "The path ends in queue.lck.",
        },
        "pr": {
            "title": "Restore the queue.lock filename",
            "description": "Use the documented lock file name.",
        },
    },
    # ------------------------------------------------------------------ C47
    {
        "cid": "C47",
        "family": "salt.utils.json::find_json",
        "source_file": "salt/utils/json.py",
        "symbol": "find_json",
        "context_symbols": ["find_json"],
        "mutation_type": "missing_condition",
        "find": '        if char == "{" or char == "[":\n',
        "replace": '        if char == "{":\n',
        "occurrence": 1,
        "expected_failure": r"^s\s+= 'noise \[1, 2\] tail'\n(?:.*\n)*?salt/utils/json\.py:\d+: ValueError$",
        "regression_tests": ["test_regression_array_is_found"],
        "preservation_tests": ["test_preservation_object_and_errors"],
        "test_source": _HDR + '''
import pytest

from salt.utils.json import find_json


def test_regression_array_is_found():
    assert find_json("noise [1, 2] tail") == [1, 2]


def test_preservation_object_and_errors():
    assert find_json('noise {"a": 1} tail') == {"a": 1}
    with pytest.raises(ValueError):
        find_json("no json here")
    with pytest.raises(ValueError):
        find_json("{bad}")
''',
        "issue": {
            "title": "find_json() ignores JSON arrays",
            "description": (
                "`find_json()` returns the first JSON object or array in a string. On "
                "this build arrays are skipped, so `find_json('[1, 2]')` raises "
                "ValueError. JSON objects are still found."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.json import find_json",
                ">>> find_json('noise [1, 2] tail')",
            ],
            "expected_behavior": "The call returns [1, 2].",
            "actual_behavior": "The call raises ValueError.",
        },
        "pr": {
            "title": "Recognize JSON arrays in find_json()",
            "description": "Treat an opening bracket as a JSON start.",
        },
    },
    # ------------------------------------------------------------------ C48
    {
        "cid": "C48",
        "family": "salt.utils.itertools::split",
        "source_file": "salt/utils/itertools.py",
        "symbol": "split",
        "context_symbols": ["split"],
        "mutation_type": "inverted_condition",
        "find": "        if pos < match.start() or sep is not None:\n",
        "replace": "        if pos < match.start() or sep is None:\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert \['a', 'b'\] == \['a', '', 'b'\]$",
        "regression_tests": ["test_regression_empty_field_kept"],
        "preservation_tests": ["test_preservation_whitespace_and_trailing_sep"],
        "test_source": _HDR + '''
from salt.utils.itertools import split


def test_regression_empty_field_kept():
    assert list(split("a,,b", sep=",")) == ["a", "", "b"]


def test_preservation_whitespace_and_trailing_sep():
    assert list(split("a b")) == ["a", "b"]
    assert list(split("a,", sep=",")) == ["a"]
''',
        "issue": {
            "title": "split() drops empty fields between separators",
            "description": (
                "`split('a,,b', sep=',')` should yield `['a', '', 'b']`. On this build "
                "the empty field is dropped, returning `['a', 'b']`. Whitespace splitting "
                "and a trailing separator are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.itertools import split",
                ">>> list(split('a,,b', sep=','))",
            ],
            "expected_behavior": "The result is ['a', '', 'b'].",
            "actual_behavior": "The result is ['a', 'b'].",
        },
        "pr": {
            "title": "Keep empty fields when splitting on an explicit separator",
            "description": "Yield the empty slice between adjacent separators.",
        },
    },
    # ------------------------------------------------------------------ C49
    {
        "cid": "C49",
        "family": "salt.utils.dateutils::total_seconds",
        "source_file": "salt/utils/dateutils.py",
        "symbol": "total_seconds",
        "context_symbols": ["total_seconds"],
        "mutation_type": "wrong_return",
        "find": "    return (td.microseconds + (td.seconds + td.days * 24 * 3600) * 10**6) / 10**6\n",
        "replace": "    return (td.microseconds + (td.seconds + td.days * 3600) * 10**6) / 10**6\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert 3600\.0 == 86400$",
        "regression_tests": ["test_regression_one_day"],
        "preservation_tests": ["test_preservation_seconds_and_microseconds"],
        "test_source": _HDR + '''
from datetime import timedelta

from salt.utils.dateutils import total_seconds


def test_regression_one_day():
    assert total_seconds(timedelta(days=1)) == 86400


def test_preservation_seconds_and_microseconds():
    assert total_seconds(timedelta(seconds=90)) == 90
    assert total_seconds(timedelta(microseconds=500000)) == 0.5
''',
        "issue": {
            "title": "total_seconds() treats days as hours",
            "description": (
                "`total_seconds(timedelta(days=1))` should return 86400. On this build "
                "it returns 3600, as if a day had only one hour. Inputs with no days and "
                "no microseconds are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from datetime import timedelta",
                ">>> from salt.utils.dateutils import total_seconds",
                ">>> total_seconds(timedelta(days=1))",
            ],
            "expected_behavior": "The call returns 86400.",
            "actual_behavior": "The call returns 3600.",
        },
        "pr": {
            "title": "Convert days to seconds in total_seconds()",
            "description": "Keep the 24-hour day factor.",
        },
    },
    # ------------------------------------------------------------------ C50
    {
        "cid": "C50",
        "family": "salt.utils.dateutils::total_seconds",
        "source_file": "salt/utils/dateutils.py",
        "symbol": "total_seconds",
        "context_symbols": ["total_seconds"],
        "mutation_type": "missing_condition",
        "find": "    return (td.microseconds + (td.seconds + td.days * 24 * 3600) * 10**6) / 10**6\n",
        "replace": "    return (0 + (td.seconds + td.days * 24 * 3600) * 10**6) / 10**6\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert 0\.0 == 0\.5$",
        "regression_tests": ["test_regression_microseconds"],
        "preservation_tests": ["test_preservation_seconds_and_days"],
        "test_source": _HDR + '''
from datetime import timedelta

from salt.utils.dateutils import total_seconds


def test_regression_microseconds():
    assert total_seconds(timedelta(microseconds=500000)) == 0.5


def test_preservation_seconds_and_days():
    assert total_seconds(timedelta(seconds=90)) == 90
    assert total_seconds(timedelta(days=1)) == 86400
''',
        "issue": {
            "title": "total_seconds() ignores microseconds",
            "description": (
                "`total_seconds(timedelta(microseconds=500000))` should return 0.5. On "
                "this build it returns 0.0 because the microsecond component is dropped. "
                "Inputs with whole seconds or days are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from datetime import timedelta",
                ">>> from salt.utils.dateutils import total_seconds",
                ">>> total_seconds(timedelta(microseconds=500000))",
            ],
            "expected_behavior": "The call returns 0.5.",
            "actual_behavior": "The call returns 0.0.",
        },
        "pr": {
            "title": "Include microseconds in total_seconds()",
            "description": "Keep the microsecond component in the sum.",
        },
    },
    # ------------------------------------------------------------------ C51
    {
        "cid": "C51",
        "family": "salt.utils.state::job_queue_dir",
        "source_file": "salt/utils/state.py",
        "symbol": "job_queue_dir",
        "context_symbols": ["job_queue_dir"],
        "mutation_type": "wrong_return",
        "find": '    return os.path.join(queue_base_dir(opts), "job_queue")\n',
        "replace": '    return os.path.join(queue_base_dir(opts), "jobqueue")\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert 'jobqueue' == 'job_queue'$",
        "regression_tests": ["test_regression_job_queue_dirname"],
        "preservation_tests": ["test_preservation_parent"],
        "upstream_tests": [
            "tests/pytests/unit/utils/test_state.py::test_queue_paths_use_per_master_namespace",
        ],
        "test_source": _HDR + '''
import os

from salt.utils.state import job_queue_dir, queue_base_dir


def test_regression_job_queue_dirname():
    opts = {"cachedir": "/tmp/cache", "master": "master-a"}
    assert os.path.basename(job_queue_dir(opts)) == "job_queue"


def test_preservation_parent():
    opts = {"cachedir": "/tmp/cache", "master": "master-a"}
    assert os.path.dirname(job_queue_dir(opts)) == queue_base_dir(opts)
''',
        "issue": {
            "title": "job_queue_dir() uses the wrong directory name",
            "description": (
                "The per-master job queue directory should be named `job_queue`. On this "
                "build it is named `jobqueue`. The containing queue base is unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.state import job_queue_dir",
                ">>> job_queue_dir({'cachedir': '/tmp/cache', 'master': 'master-a'})",
            ],
            "expected_behavior": "The path ends in job_queue.",
            "actual_behavior": "The path ends in jobqueue.",
        },
        "pr": {
            "title": "Restore the job_queue directory name",
            "description": "Use the documented directory name.",
        },
    },
    # ------------------------------------------------------------------ C52
    {
        "cid": "C52",
        "family": "salt.utils.state::state_queue_dir",
        "source_file": "salt/utils/state.py",
        "symbol": "state_queue_dir",
        "context_symbols": ["state_queue_dir"],
        "mutation_type": "wrong_return",
        "find": '    return os.path.join(queue_base_dir(opts), "state_queue")\n',
        "replace": '    return os.path.join(queue_base_dir(opts), "statequeue")\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert 'statequeue' == 'state_queue'$",
        "regression_tests": ["test_regression_state_queue_dirname"],
        "preservation_tests": ["test_preservation_parent"],
        "upstream_tests": [
            "tests/pytests/unit/utils/test_state.py::test_queue_paths_use_per_master_namespace",
        ],
        "test_source": _HDR + '''
import os

from salt.utils.state import queue_base_dir, state_queue_dir


def test_regression_state_queue_dirname():
    opts = {"cachedir": "/tmp/cache", "master": "master-a"}
    assert os.path.basename(state_queue_dir(opts)) == "state_queue"


def test_preservation_parent():
    opts = {"cachedir": "/tmp/cache", "master": "master-a"}
    assert os.path.dirname(state_queue_dir(opts)) == queue_base_dir(opts)
''',
        "issue": {
            "title": "state_queue_dir() uses the wrong directory name",
            "description": (
                "The per-master state queue directory should be named `state_queue`. On "
                "this build it is named `statequeue`. The containing queue base is "
                "unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.state import state_queue_dir",
                ">>> state_queue_dir({'cachedir': '/tmp/cache', 'master': 'master-a'})",
            ],
            "expected_behavior": "The path ends in state_queue.",
            "actual_behavior": "The path ends in statequeue.",
        },
        "pr": {
            "title": "Restore the state_queue directory name",
            "description": "Use the documented directory name.",
        },
    },
    # ------------------------------------------------------------------ C53
    {
        "cid": "C53",
        "family": "salt.utils.dictupdate::merge_recurse",
        "source_file": "salt/utils/dictupdate.py",
        "symbol": "merge_recurse",
        "context_symbols": ["merge_recurse"],
        "mutation_type": "wrong_return",
        "find": "    return update(copied, obj_b, merge_lists=merge_lists)\n",
        "replace": "    return update(copied, obj_b, merge_lists=False)\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert \[2\] == \[1, 2\]$",
        "regression_tests": ["test_regression_merge_lists_aggregates"],
        "preservation_tests": ["test_preservation_default_and_nested"],
        "test_source": _HDR + '''
from salt.utils.dictupdate import merge_recurse


def test_regression_merge_lists_aggregates():
    merged = merge_recurse({"a": [1]}, {"a": [2]}, merge_lists=True)
    assert merged["a"] == [1, 2]


def test_preservation_default_and_nested():
    assert merge_recurse({"a": [1]}, {"a": [2]}) == {"a": [2]}
    assert merge_recurse({"a": {"b": 1}}, {"a": {"c": 2}}) == {
        "a": {"b": 1, "c": 2}
    }
''',
        "issue": {
            "title": "merge_recurse() ignores merge_lists=True",
            "description": (
                "`merge_recurse()` should aggregate lists when `merge_lists=True`, so "
                "merging `{'a': [1]}` with `{'a': [2]}` gives `{'a': [1, 2]}`. On this "
                "build the list is replaced and the result is `{'a': [2]}`. The default "
                "behaviour and nested dicts are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.dictupdate import merge_recurse",
                ">>> merge_recurse({'a': [1]}, {'a': [2]}, merge_lists=True)",
            ],
            "expected_behavior": "The result is {'a': [1, 2]}.",
            "actual_behavior": "The result is {'a': [2]}.",
        },
        "pr": {
            "title": "Pass merge_lists through merge_recurse()",
            "description": "Keep the caller's list-merging setting.",
        },
    },
    # ------------------------------------------------------------------ C54
    {
        "cid": "C54",
        "family": "salt.utils.yamldumper::get_dumper",
        "source_file": "salt/utils/yamldumper.py",
        "symbol": "get_dumper",
        "context_symbols": ["get_dumper"],
        "mutation_type": "wrong_return",
        "find": '        "SafeOrderedDumper": SafeOrderedDumper,\n',
        "replace": '        "SafeOrderedDumper": OrderedDumper,\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert 'OrderedDumper' == 'SafeOrderedDumper'$",
        "regression_tests": ["test_regression_safe_dumper"],
        "preservation_tests": ["test_preservation_known_and_unknown"],
        "test_source": _HDR + '''
from salt.utils.yamldumper import OrderedDumper, get_dumper


def test_regression_safe_dumper():
    assert get_dumper("SafeOrderedDumper").__name__ == "SafeOrderedDumper"


def test_preservation_known_and_unknown():
    assert get_dumper("OrderedDumper") is OrderedDumper
    assert get_dumper("not-a-dumper") is None
''',
        "issue": {
            "title": "get_dumper() returns the wrong class for SafeOrderedDumper",
            "description": (
                "`get_dumper('SafeOrderedDumper')` should return the safe ordered dumper "
                "class. On this build it returns the non-safe ordered dumper. The other "
                "known names and unknown names are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.yamldumper import get_dumper",
                ">>> get_dumper('SafeOrderedDumper').__name__",
            ],
            "expected_behavior": "The name is SafeOrderedDumper.",
            "actual_behavior": "The name is OrderedDumper.",
        },
        "pr": {
            "title": "Map SafeOrderedDumper to the safe class",
            "description": "Keep the safe dumper in the name map.",
        },
    },
    # ------------------------------------------------------------------ C55
    {
        "cid": "C55",
        "family": "salt.utils.msgpack::kwargs_sanitizing_wrappers",
        "source_file": "salt/utils/msgpack.py",
        "symbol": "unpackb",
        "context_symbols": ["_sanitize_msgpack_kwargs", "_sanitize_msgpack_unpack_kwargs", "unpackb"],
        "mutation_type": "missing_condition",
        "find": "    return msgpack.unpackb(packed, **_sanitize_msgpack_unpack_kwargs(kwargs))\n",
        "replace": "    return msgpack.unpackb(packed, **kwargs)\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+TypeError: .*encoding",
        "regression_tests": ["test_regression_encoding_is_sanitized"],
        "preservation_tests": ["test_preservation_default_roundtrip"],
        "test_source": _HDR + '''
from salt.utils.msgpack import packb, unpackb


def test_regression_encoding_is_sanitized():
    assert unpackb(packb("x"), raw=False, encoding="utf-8") == "x"


def test_preservation_default_roundtrip():
    assert unpackb(packb("x"), raw=False) == "x"
    assert unpackb(packb({"a": 1}), raw=False) == {"a": 1}
''',
        "issue": {
            "title": "unpackb() rejects the encoding keyword",
            "description": (
                "`unpackb()` accepts a legacy `encoding` keyword and removes it before "
                "calling msgpack. On this build the keyword is passed through, so the "
                "call raises TypeError. Calls without the keyword are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.msgpack import packb, unpackb",
                ">>> unpackb(packb('x'), raw=False, encoding='utf-8')",
            ],
            "expected_behavior": "The call returns 'x'.",
            "actual_behavior": "The call raises TypeError.",
        },
        "pr": {
            "title": "Sanitize unpack kwargs in unpackb()",
            "description": "Keep the version-specific keyword cleanup.",
        },
    },
    # ------------------------------------------------------------------ C56
    {
        "cid": "C56",
        "family": "salt.utils.yamldumper+json::dump_wrappers",
        "source_file": "salt/utils/json.py",
        "symbol": "dumps",
        "context_symbols": ["dumps"],
        "mutation_type": "inverted_condition",
        "find": '        kwargs["ensure_ascii"] = False\n',
        "replace": '        kwargs["ensure_ascii"] = True\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert True is False$",
        "regression_tests": ["test_regression_unicode_literal_by_default"],
        "preservation_tests": ["test_preservation_ascii_and_explicit_escape"],
        "test_source": _HDR + '''
from salt.utils.json import dumps


def test_regression_unicode_literal_by_default():
    assert dumps({"x": "é"}).isascii() is False


def test_preservation_ascii_and_explicit_escape():
    assert dumps({"x": "é"}, ensure_ascii=True).isascii() is True
    assert dumps({"a": 1}) == '{"a": 1}'
''',
        "issue": {
            "title": "dumps() escapes non-ASCII text by default",
            "description": (
                "`dumps({'x': 'é'})` should emit the value literally. On this build the "
                "default output is ASCII-escaped. ASCII data and an explicit "
                "`ensure_ascii=True` are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.json import dumps",
                ">>> dumps({'x': 'é'})",
            ],
            "expected_behavior": "The output contains the literal é.",
            "actual_behavior": "The output escapes the character.",
        },
        "pr": {
            "title": "Keep ensure_ascii False by default in dumps()",
            "description": "Preserve literal unicode output.",
        },
    },
    # ------------------------------------------------------------------ C57
    {
        "cid": "C57",
        "family": "salt.utils.yamldumper+json::dump_wrappers",
        "source_file": "salt/utils/json.py",
        "symbol": "dumps",
        "context_symbols": ["dumps"],
        "mutation_type": "inverted_condition",
        "find": '    if "ensure_ascii" not in kwargs:\n',
        "replace": '    if "ensure_ascii" in kwargs:\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert True is False$",
        "regression_tests": ["test_regression_unicode_literal_by_default"],
        "preservation_tests": ["test_preservation_explicit_false_and_ascii"],
        "test_source": _HDR + '''
from salt.utils.json import dumps


def test_regression_unicode_literal_by_default():
    assert dumps({"x": "é"}).isascii() is False


def test_preservation_explicit_false_and_ascii():
    assert dumps({"x": "é"}, ensure_ascii=False).isascii() is False
    assert dumps({"a": 1}) == '{"a": 1}'
''',
        "issue": {
            "title": "dumps() ignores ensure_ascii=True",
            "description": (
                "`dumps()` should leave unicode literal unless `ensure_ascii=True` is "
                "passed. On this build unicode is escaped by default and an explicit "
                "`ensure_ascii=True` does not force escaping. ASCII data and an explicit "
                "`ensure_ascii=False` are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.json import dumps",
                ">>> dumps({'x': 'é'})",
                ">>> dumps({'x': 'é'}, ensure_ascii=True)",
            ],
            "expected_behavior": "The first call is literal; the second escapes.",
            "actual_behavior": "The first call escapes; the second is literal.",
        },
        "pr": {
            "title": "Only override ensure_ascii when it is absent",
            "description": "Keep the caller's explicit ascii setting.",
        },
    },
    # ------------------------------------------------------------------ C58
    {
        "cid": "C58",
        "family": "salt.utils.path::join",
        "source_file": "salt/utils/path.py",
        "symbol": "join",
        "context_symbols": ["join"],
        "mutation_type": "missing_normalization",
        "find": "        stripped = [p.lstrip(os.sep) for p in parts]\n",
        "replace": "        stripped = parts\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert '/b' == '/a/b'$",
        "regression_tests": ["test_regression_absolute_later_part"],
        "preservation_tests": ["test_preservation_relative_and_empty"],
        "test_source": _HDR + '''
from salt.utils.path import join


def test_regression_absolute_later_part():
    assert join("/a", "/b") == "/a/b"


def test_preservation_relative_and_empty():
    assert join("a", "b") == "a/b"
    assert join("/a", "b") == "/a/b"
    assert join() == ""
''',
        "issue": {
            "title": "join() drops the parent when a later part is absolute",
            "description": (
                "`join('/a', '/b')` should normalize the second part and return `/a/b`. "
                "On this build the absolute second part replaces the parent and the "
                "result is `/b`. Relative parts and a single part are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.path import join",
                ">>> join('/a', '/b')",
            ],
            "expected_behavior": "The result is /a/b.",
            "actual_behavior": "The result is /b.",
        },
        "pr": {
            "title": "Strip leading separators before joining path parts",
            "description": "Keep the parent when a later part is absolute.",
        },
    },
    # ------------------------------------------------------------------ C59
    {
        "cid": "C59",
        "family": "salt.utils.path::sanitize_win_path",
        "source_file": "salt/utils/path.py",
        "symbol": "sanitize_win_path",
        "context_symbols": ["sanitize_win_path"],
        "mutation_type": "missing_condition",
        "find": '    intab = "<>:|?*"\n',
        "replace": '    intab = "<>:|?"\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert 'a\*b' == 'a_b'$",
        "regression_tests": ["test_regression_star_replaced"],
        "preservation_tests": ["test_preservation_other_illegal"],
        "test_source": _HDR + '''
from salt.utils.path import sanitize_win_path


def test_regression_star_replaced():
    assert sanitize_win_path("a*b") == "a_b"


def test_preservation_other_illegal():
    assert sanitize_win_path("a<b") == "a_b"
    assert sanitize_win_path("a?b") == "a_b"
    assert sanitize_win_path("abc") == "abc"
''',
        "issue": {
            "title": "sanitize_win_path() leaves '*' in place",
            "description": (
                "`sanitize_win_path()` replaces Windows-illegal path characters with an "
                "underscore. On this build `*` survives, so `sanitize_win_path('a*b')` "
                "returns `a*b`. The other illegal characters are still replaced."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.path import sanitize_win_path",
                ">>> sanitize_win_path('a*b')",
            ],
            "expected_behavior": "The result is a_b.",
            "actual_behavior": "The result is a*b.",
        },
        "pr": {
            "title": "Keep '*' in the Windows illegal-character set",
            "description": "Replace every illegal character with an underscore.",
        },
    },
    # ------------------------------------------------------------------ C60
    {
        "cid": "C60",
        "family": "salt.utils.path::join",
        "source_file": "salt/utils/path.py",
        "symbol": "join",
        "context_symbols": ["join"],
        "mutation_type": "missing_normalization",
        "find": "    return pathlib.normpath(ret)\n",
        "replace": "    return ret\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert 'a/\.\./b' == 'b'$",
        "regression_tests": ["test_regression_parent_segment_normalized"],
        "preservation_tests": ["test_preservation_simple_and_empty"],
        "test_source": _HDR + '''
from salt.utils.path import join


def test_regression_parent_segment_normalized():
    assert join("a", "..", "b") == "b"


def test_preservation_simple_and_empty():
    assert join("a", "b") == "a/b"
    assert join("/a", "b") == "/a/b"
    assert join() == ""
''',
        "issue": {
            "title": "join() returns an unnormalized path",
            "description": (
                "`join('a', '..', 'b')` should normalize the parent segment and return "
                "`b`. On this build it returns `a/../b`. Simple relative paths, absolute "
                "parents and the empty call are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.path import join",
                ">>> join('a', '..', 'b')",
            ],
            "expected_behavior": "The result is b.",
            "actual_behavior": "The result is a/../b.",
        },
        "pr": {
            "title": "Normalize the joined path before returning",
            "description": "Keep the final normpath call.",
        },
    },
    # ------------------------------------------------------------------ C61
    {
        "cid": "C61",
        "family": "salt.utils.dictupdate::update",
        "source_file": "salt/utils/dictupdate.py",
        "symbol": "update",
        "context_symbols": ["update"],
        "mutation_type": "inverted_condition",
        "find": "def update(dest, upd, recursive_update=True, merge_lists=False):\n",
        "replace": "def update(dest, upd, recursive_update=False, merge_lists=False):\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert None == 1$",
        "regression_tests": ["test_regression_nested_recursive"],
        "preservation_tests": ["test_preservation_flat_and_new"],
        "test_source": _HDR + '''
from salt.utils.dictupdate import update


def test_regression_nested_recursive():
    merged = update({"a": {"b": 1}}, {"a": {"c": 2}})
    assert merged["a"].get("b") == 1
    assert merged["a"].get("c") == 2


def test_preservation_flat_and_new():
    assert update({"a": 1}, {"a": 2}) == {"a": 2}
    assert update({}, {"a": 1}) == {"a": 1}
''',
        "issue": {
            "title": "update() defaults to a flat update instead of a recursive one",
            "description": (
                "`update()` should merge nested dictionaries by default, so updating "
                "`{'a': {'b': 1}}` with `{'a': {'c': 2}}` gives "
                "`{'a': {'b': 1, 'c': 2}}`. On this build the nested dict is replaced and "
                "the result is `{'a': {'c': 2}}`. Flat updates and new keys are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.dictupdate import update",
                ">>> update({'a': {'b': 1}}, {'a': {'c': 2}})",
            ],
            "expected_behavior": "The nested keys are merged.",
            "actual_behavior": "The nested dict is replaced.",
        },
        "pr": {
            "title": "Keep recursive_update enabled by default",
            "description": "Preserve the documented default merge mode.",
        },
    },
    # ------------------------------------------------------------------ C62
    {
        "cid": "C62",
        "family": "salt.utils.msgpack::kwargs_sanitizing_wrappers",
        "source_file": "salt/utils/msgpack.py",
        "symbol": "pack",
        "context_symbols": ["_sanitize_msgpack_kwargs", "_sanitize_msgpack_unpack_kwargs", "pack"],
        "mutation_type": "missing_condition",
        "find": "    msgpack.pack(o, stream, **_sanitize_msgpack_kwargs(kwargs))\n",
        "replace": "    msgpack.pack(o, stream, **kwargs)\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+TypeError: .*encoding",
        "regression_tests": ["test_regression_encoding_is_sanitized"],
        "preservation_tests": ["test_preservation_default_pack"],
        "test_source": _HDR + '''
import io

import msgpack

from salt.utils.msgpack import pack


def test_regression_encoding_is_sanitized():
    buf = io.BytesIO()
    pack(1, buf, encoding="utf-8")
    buf.seek(0)
    assert msgpack.unpack(buf, raw=False) == 1


def test_preservation_default_pack():
    buf = io.BytesIO()
    pack("x", buf)
    buf.seek(0)
    assert msgpack.unpack(buf, raw=False) == "x"
''',
        "issue": {
            "title": "pack() rejects the encoding keyword",
            "description": (
                "`pack()` accepts a legacy `encoding` keyword and removes it before "
                "calling msgpack. On this build the keyword is passed through, so the "
                "call raises TypeError. Calls without the keyword are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> import io",
                ">>> from salt.utils.msgpack import pack",
                ">>> pack(1, io.BytesIO(), encoding='utf-8')",
            ],
            "expected_behavior": "The call writes the value without error.",
            "actual_behavior": "The call raises TypeError.",
        },
        "pr": {
            "title": "Sanitize pack kwargs in pack()",
            "description": "Keep the version-specific keyword cleanup.",
        },
    },
    # ------------------------------------------------------------------ C63
    {
        "cid": "C63",
        "family": "salt.utils.msgpack::kwargs_sanitizing_wrappers",
        "source_file": "salt/utils/msgpack.py",
        "symbol": "unpack",
        "context_symbols": ["_sanitize_msgpack_kwargs", "_sanitize_msgpack_unpack_kwargs", "unpack"],
        "mutation_type": "missing_condition",
        "find": "    return msgpack.unpack(stream, **_sanitize_msgpack_unpack_kwargs(kwargs))\n",
        "replace": "    return msgpack.unpack(stream, **kwargs)\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+TypeError: .*encoding",
        "regression_tests": ["test_regression_encoding_is_sanitized"],
        "preservation_tests": ["test_preservation_default_unpack"],
        "test_source": _HDR + '''
import io

from salt.utils.msgpack import packb, unpack


def test_regression_encoding_is_sanitized():
    assert unpack(io.BytesIO(packb("x")), raw=False, encoding="utf-8") == "x"


def test_preservation_default_unpack():
    assert unpack(io.BytesIO(packb("x")), raw=False) == "x"
''',
        "issue": {
            "title": "unpack() rejects the encoding keyword",
            "description": (
                "`unpack()` accepts a legacy `encoding` keyword and removes it before "
                "calling msgpack. On this build the keyword is passed through, so the "
                "call raises TypeError. Calls without the keyword are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> import io",
                ">>> from salt.utils.msgpack import packb, unpack",
                ">>> unpack(io.BytesIO(packb('x')), raw=False, encoding='utf-8')",
            ],
            "expected_behavior": "The call returns 'x'.",
            "actual_behavior": "The call raises TypeError.",
        },
        "pr": {
            "title": "Sanitize stream unpack kwargs in unpack()",
            "description": "Keep the version-specific keyword cleanup.",
        },
    },
    # ------------------------------------------------------------------ C64
    {
        "cid": "C64",
        "family": "salt.utils.dateutils::date_cast",
        "source_file": "salt/utils/dateutils.py",
        "symbol": "date_cast",
        "context_symbols": ["date_cast"],
        "mutation_type": "wrong_return",
        "find": "        return datetime.datetime.now()\n",
        "replace": "        return None\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert False is True$",
        "regression_tests": ["test_regression_none_returns_datetime"],
        "preservation_tests": ["test_preservation_datetime_identity"],
        "test_source": _HDR + '''
import datetime

from salt.utils.dateutils import date_cast


def test_regression_none_returns_datetime():
    assert isinstance(date_cast(None), datetime.datetime) is True


def test_preservation_datetime_identity():
    dt = datetime.datetime(2020, 1, 1)
    assert date_cast(dt) is dt
''',
        "issue": {
            "title": "date_cast(None) returns None instead of the current time",
            "description": (
                "`date_cast(None)` should return the current datetime. On this build it "
                "returns None. Datetime inputs are returned unchanged and are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.dateutils import date_cast",
                ">>> date_cast(None)",
            ],
            "expected_behavior": "The call returns a datetime.",
            "actual_behavior": "The call returns None.",
        },
        "pr": {
            "title": "Return the current time for None in date_cast()",
            "description": "Keep the default datetime branch.",
        },
    },
    # ------------------------------------------------------------------ C65
    {
        "cid": "C65",
        "family": "salt.utils.itertools::fnmatch_multiple",
        "source_file": "salt/utils/itertools.py",
        "symbol": "fnmatch_multiple",
        "context_symbols": ["fnmatch_multiple"],
        "mutation_type": "swapped_operands",
        "find": "            if fnmatch.fnmatch(candidate, pattern):\n",
        "replace": "            if fnmatch.fnmatch(pattern, candidate):\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert None == 'foo\.py'$",
        "regression_tests": ["test_regression_pattern_order"],
        "preservation_tests": ["test_preservation_no_match_and_non_iterable"],
        "test_source": _HDR + '''
from salt.utils.itertools import fnmatch_multiple


def test_regression_pattern_order():
    assert fnmatch_multiple(["foo.py", "bar.txt"], "*.py") == "foo.py"


def test_preservation_no_match_and_non_iterable():
    assert fnmatch_multiple(["foo.py"], "*.txt") is None
    assert fnmatch_multiple(5, "*.py") is None
''',
        "issue": {
            "title": "fnmatch_multiple() swaps the pattern and candidate",
            "description": (
                "`fnmatch_multiple(['foo.py', 'bar.txt'], '*.py')` should return "
                "`'foo.py'`. On this build the pattern and candidate are passed to "
                "fnmatch in the wrong order, so the call returns None. No-match inputs "
                "and non-iterables are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.itertools import fnmatch_multiple",
                ">>> fnmatch_multiple(['foo.py', 'bar.txt'], '*.py')",
            ],
            "expected_behavior": "The call returns 'foo.py'.",
            "actual_behavior": "The call returns None.",
        },
        "pr": {
            "title": "Pass candidate and pattern to fnmatch in order",
            "description": "Keep the documented argument order.",
        },
    },
    # ------------------------------------------------------------------ C66
    {
        "cid": "C66",
        "family": "salt.utils.dateutils::strftime",
        "source_file": "salt/utils/dateutils.py",
        "symbol": "strftime",
        "context_symbols": ["strftime"],
        "mutation_type": "wrong_return",
        "find": '    return date_cast(date).strftime(format)\n',
        "replace": '    return date_cast(date).strftime("%Y-%m-%d")\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert '2002-12-25' == '12:00'$",
        "regression_tests": ["test_regression_custom_format"],
        "preservation_tests": ["test_preservation_default"],
        "test_source": _HDR + '''
import datetime

from salt.utils.dateutils import strftime


def test_regression_custom_format():
    value = datetime.datetime(2002, 12, 25, 12, 0, 0)
    assert strftime(value, "%H:%M") == "12:00"


def test_preservation_default():
    assert strftime(datetime.datetime(2002, 12, 25)) == "2002-12-25"
''',
        "issue": {
            "title": "strftime() ignores the custom format",
            "description": (
                "`strftime(datetime(2002, 12, 25, 12, 0, 0), '%H:%M')` should return "
                "`'12:00'`. On this build it returns the default date string "
                "`'2002-12-25'`. The default format is unaffected."
            ),
            "steps_to_reproduce": [
                ">>> import datetime",
                ">>> from salt.utils.dateutils import strftime",
                ">>> strftime(datetime.datetime(2002, 12, 25, 12), '%H:%M')",
            ],
            "expected_behavior": "The call returns 12:00.",
            "actual_behavior": "The call returns 2002-12-25.",
        },
        "pr": {
            "title": "Pass the requested format to strftime()",
            "description": "Keep the caller's format string.",
        },
    },
    # ------------------------------------------------------------------ C67
    {
        "cid": "C67",
        "family": "salt.utils.listdiffer::list_diff",
        "source_file": "salt/utils/listdiffer.py",
        "symbol": "list_diff",
        "context_symbols": ["list_diff"],
        "mutation_type": "swapped_operands",
        "find": "    return ListDictDiffer(list_a, list_b, key)\n",
        "replace": "    return ListDictDiffer(list_a, list_a, key)\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert 0 == 1$",
        "regression_tests": ["test_regression_added_and_removed"],
        "preservation_tests": ["test_preservation_matching_items"],
        "test_source": _HDR + '''
from salt.utils.listdiffer import list_diff


def test_regression_added_and_removed():
    d = list_diff([{"key": 1}], [{"key": 2}], "key")
    assert len(d.added) == 1
    assert len(d.removed) == 1


def test_preservation_matching_items():
    d = list_diff([{"key": 1}], [{"key": 1}], "key")
    assert d.added == []
    assert d.removed == []
''',
        "issue": {
            "title": "list_diff() compares the old list with itself",
            "description": (
                "`list_diff([{'key': 1}], [{'key': 2}], 'key')` should report one added "
                "and one removed item. On this build both lists are the old list, so "
                "`added` and `removed` are empty. Matching lists are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.listdiffer import list_diff",
                ">>> list_diff([{'key': 1}], [{'key': 2}], 'key')",
            ],
            "expected_behavior": "One item is added and one removed.",
            "actual_behavior": "Both result lists are empty.",
        },
        "pr": {
            "title": "Use the new list in list_diff()",
            "description": "Pass both lists to the differ.",
        },
    },
    # ------------------------------------------------------------------ C68
    {
        "cid": "C68",
        "family": "salt.utils.dictdiffer::deep_diff",
        "source_file": "salt/utils/dictdiffer.py",
        "symbol": "deep_diff",
        "context_symbols": ["deep_diff"],
        "mutation_type": "missing_condition",
        "find": "    if old:\n",
        "replace": "    if new:\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert None == \{'a': 1\}$",
        "regression_tests": ["test_regression_old_only_is_reported"],
        "preservation_tests": ["test_preservation_changed_and_equal"],
        "test_source": _HDR + '''
from salt.utils.dictdiffer import deep_diff


def test_regression_old_only_is_reported():
    assert deep_diff({"a": 1}, {}).get("old") == {"a": 1}


def test_preservation_changed_and_equal():
    assert deep_diff({"a": 1}, {"a": 2}) == {"old": {"a": 1}, "new": {"a": 2}}
    assert deep_diff({"a": 1}, {"a": 1}) == {}
''',
        "issue": {
            "title": "deep_diff() omits old-only keys",
            "description": (
                "`deep_diff({'a': 1}, {})` should report the removed key under `old`. On "
                "this build the result is empty because the old side is only included "
                "when the new side is non-empty. Changed keys and equal dicts are "
                "unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.dictdiffer import deep_diff",
                ">>> deep_diff({'a': 1}, {})",
            ],
            "expected_behavior": "The result contains old {'a': 1}.",
            "actual_behavior": "The result is an empty dict.",
        },
        "pr": {
            "title": "Include the old side when only removals differ",
            "description": "Keep the old-side condition independent of the new side.",
        },
    },
    # ------------------------------------------------------------------ C69
    {
        "cid": "C69",
        "family": "salt.utils.saltclass::dict_merge",
        "source_file": "salt/utils/saltclass.py",
        "symbol": "dict_merge",
        "context_symbols": ["dict_merge"],
        "mutation_type": "missing_condition",
        "find": "            if isinstance(a[key], list) and isinstance(b[key], list):\n",
        "replace": "            if isinstance(a[key], list):\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert \[1, 'x'\] == 'x'$",
        "regression_tests": ["test_regression_non_list_override"],
        "preservation_tests": ["test_preservation_list_and_scalar"],
        "test_source": _HDR + '''
from salt.utils.saltclass import dict_merge


def test_regression_non_list_override():
    assert dict_merge({"a": [1]}, {"a": "x"})["a"] == "x"


def test_preservation_list_and_scalar():
    assert dict_merge({"a": [1]}, {"a": [2]}) == {"a": [1, 2]}
    assert dict_merge({"a": 1}, {"a": 2}) == {"a": 2}
    assert dict_merge({}, {"a": 1}) == {"a": 1}
''',
        "issue": {
            "title": "dict_merge() treats a non-list override as a list",
            "description": (
                "Merging `{'a': [1]}` with `{'a': 'x'}` should replace the list with "
                "`'x'`, so the result is `{'a': 'x'}`. On this build the string is "
                "extended into the list and the result is `{'a': [1, 'x']}`. List "
                "overrides and scalar merges are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.saltclass import dict_merge",
                ">>> dict_merge({'a': [1]}, {'a': 'x'})",
            ],
            "expected_behavior": "The result is {'a': 'x'}.",
            "actual_behavior": "The result is {'a': [1, 'x']}.",
        },
        "pr": {
            "title": "Require both values to be lists before extending",
            "description": "Only extend when the existing and new values are lists.",
        },
    },
    # ------------------------------------------------------------------ C70
    {
        "cid": "C70",
        "family": "salt.utils.files::guess_archive_type",
        "source_file": "salt/utils/files.py",
        "symbol": "guess_archive_type",
        "context_symbols": ["guess_archive_type"],
        "mutation_type": "missing_condition",
        "find": '        "tbz2",\n',
        "replace": "",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert None == 'tar'$",
        "regression_tests": ["test_regression_tbz2_is_tar"],
        "preservation_tests": ["test_preservation_other_archives"],
        "test_source": _HDR + '''
from salt.utils.files import guess_archive_type


def test_regression_tbz2_is_tar():
    assert guess_archive_type("backup.tbz2") == "tar"


def test_preservation_other_archives():
    assert guess_archive_type("backup.tgz") == "tar"
    assert guess_archive_type("backup.tar.gz") == "tar"
    assert guess_archive_type("backup.zip") == "zip"
    assert guess_archive_type("backup.rar") == "rar"
    assert guess_archive_type("backup.txt") is None
''',
        "issue": {
            "title": "guess_archive_type() no longer recognizes .tbz2 archives",
            "description": (
                "`guess_archive_type('backup.tbz2')` should return 'tar'. On this build "
                "it returns None, so a valid bzip2 tarball is treated as an unknown "
                "archive. The other extensions are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.files import guess_archive_type",
                ">>> guess_archive_type('backup.tbz2')",
            ],
            "expected_behavior": "The call returns 'tar'.",
            "actual_behavior": "The call returns None.",
        },
        "pr": {
            "title": "Recognize .tbz2 in guess_archive_type()",
            "description": "Keep the short bzip2 tar extension.",
        },
    },
    # ------------------------------------------------------------------ C71
    {
        "cid": "C71",
        "family": "salt.utils.gzip_util::compress",
        "source_file": "salt/utils/gzip_util.py",
        "symbol": "compress",
        "context_symbols": ["compress"],
        "mutation_type": "wrong_return",
        "find": "        ogz.write(data)\n",
        "replace": "        ogz.write(data.upper())\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert b'ABC' == b'abc'$",
        "regression_tests": ["test_regression_case_preserved"],
        "preservation_tests": ["test_preservation_non_letters_and_empty"],
        "test_source": _HDR + '''
from salt.utils.gzip_util import compress, uncompress


def test_regression_case_preserved():
    assert uncompress(compress(b"abc")) == b"abc"


def test_preservation_non_letters_and_empty():
    assert uncompress(compress(b"123")) == b"123"
    assert uncompress(compress(b"")) == b""
''',
        "issue": {
            "title": "compress() uppercases the input before compressing",
            "description": (
                "Compressing and decompressing `b'abc'` should return `b'abc'`. On this "
                "build the round-trip returns `b'ABC'`. Inputs without letters and the "
                "empty payload are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.gzip_util import compress, uncompress",
                ">>> uncompress(compress(b'abc'))",
            ],
            "expected_behavior": "The round-trip returns b'abc'.",
            "actual_behavior": "The round-trip returns b'ABC'.",
        },
        "pr": {
            "title": "Write the input unchanged in compress()",
            "description": "Do not transform the bytes before compression.",
        },
    },
    # ------------------------------------------------------------------ C72
    {
        "cid": "C72",
        "family": "salt.utils.gzip_util::compress",
        "source_file": "salt/utils/gzip_util.py",
        "symbol": "compress",
        "context_symbols": ["compress"],
        "mutation_type": "wrong_return",
        "find": '    with open_fileobj(buf, "wb", compresslevel) as ogz:\n',
        "replace": '    with open_fileobj(buf, "wb", 1) as ogz:\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert \(80 != 80\) is True$",
        "regression_tests": ["test_regression_level_changes_output"],
        "preservation_tests": ["test_preservation_roundtrip"],
        "test_source": _HDR + '''
from salt.utils.gzip_util import compress, uncompress


def test_regression_level_changes_output():
    level9 = compress(b"a" * 10000, compresslevel=9)
    level1 = compress(b"a" * 10000, compresslevel=1)
    assert (len(level9) != len(level1)) is True


def test_preservation_roundtrip():
    assert uncompress(compress(b"hello")) == b"hello"
    assert uncompress(compress(b"")) == b""
''',
        "issue": {
            "title": "compress() ignores the requested compression level",
            "description": (
                "Compressing highly compressible data with `compresslevel=9` should "
                "produce a smaller payload than `compresslevel=1`. On this build both "
                "calls produce the same size because the level is not passed through. "
                "The decompressed content is unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.gzip_util import compress",
                ">>> len(compress(b'a' * 10000, compresslevel=9))",
                ">>> len(compress(b'a' * 10000, compresslevel=1))",
            ],
            "expected_behavior": "The level-9 payload is smaller.",
            "actual_behavior": "Both payloads have the same size.",
        },
        "pr": {
            "title": "Pass compresslevel through in compress()",
            "description": "Use the caller's compression level.",
        },
    },
    # ------------------------------------------------------------------ C73
    {
        "cid": "C73",
        "family": "salt.utils.gzip_util::uncompress",
        "source_file": "salt/utils/gzip_util.py",
        "symbol": "uncompress",
        "context_symbols": ["uncompress"],
        "mutation_type": "boundary_condition",
        "find": "        unc = igz.read()\n",
        "replace": "        unc = igz.read(1)\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert b'h' == b'hello'$",
        "regression_tests": ["test_regression_full_payload"],
        "preservation_tests": ["test_preservation_empty_payload"],
        "test_source": _HDR + '''
from salt.utils.gzip_util import compress, uncompress


def test_regression_full_payload():
    assert uncompress(compress(b"hello")) == b"hello"


def test_preservation_empty_payload():
    assert uncompress(compress(b"")) == b""
''',
        "issue": {
            "title": "uncompress() returns only the first byte",
            "description": (
                "Decompressing a payload containing `b'hello'` should return the whole "
                "value. On this build it returns `b'h'`. An empty payload is unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.gzip_util import compress, uncompress",
                ">>> uncompress(compress(b'hello'))",
            ],
            "expected_behavior": "The call returns b'hello'.",
            "actual_behavior": "The call returns b'h'.",
        },
        "pr": {
            "title": "Read the whole gzip stream in uncompress()",
            "description": "Do not limit the read to one byte.",
        },
    },
    # ------------------------------------------------------------------ C74
    {
        "cid": "C74",
        "family": "salt.utils.gzip_util::uncompress",
        "source_file": "salt/utils/gzip_util.py",
        "symbol": "uncompress",
        "context_symbols": ["uncompress"],
        "mutation_type": "wrong_return",
        "find": "        unc = igz.read()\n",
        "replace": "        unc = igz.read().upper()\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert b'ABC' == b'abc'$",
        "regression_tests": ["test_regression_case_preserved"],
        "preservation_tests": ["test_preservation_digits_and_empty"],
        "test_source": _HDR + '''
from salt.utils.gzip_util import compress, uncompress


def test_regression_case_preserved():
    assert uncompress(compress(b"abc")) == b"abc"


def test_preservation_digits_and_empty():
    assert uncompress(compress(b"123")) == b"123"
    assert uncompress(compress(b"")) == b""
''',
        "issue": {
            "title": "uncompress() uppercases text data",
            "description": (
                "Decompressing a payload containing `b'abc'` should return `b'abc'`. On "
                "this build it returns `b'ABC'`. Inputs without letters and the empty "
                "payload are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.gzip_util import compress, uncompress",
                ">>> uncompress(compress(b'abc'))",
            ],
            "expected_behavior": "The call returns b'abc'.",
            "actual_behavior": "The call returns b'ABC'.",
        },
        "pr": {
            "title": "Return the decompressed bytes unchanged",
            "description": "Do not transform the payload after reading.",
        },
    },
    # ------------------------------------------------------------------ C75
    {
        "cid": "C75",
        "family": "salt.utils.yamldumper+json::dump_wrappers",
        "source_file": "salt/utils/yamldumper.py",
        "symbol": "dump",
        "context_symbols": ["dump"],
        "mutation_type": "inverted_condition",
        "find": '        kwargs["allow_unicode"] = True\n',
        "replace": '        kwargs["allow_unicode"] = False\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert True is False$",
        "regression_tests": ["test_regression_unicode_literal"],
        "preservation_tests": ["test_preservation_ascii_and_explicit_escape"],
        "test_source": _HDR + '''
from salt.utils.yamldumper import dump


def test_regression_unicode_literal():
    assert dump({"x": "é"}).isascii() is False


def test_preservation_ascii_and_explicit_escape():
    assert dump({"x": "é"}, allow_unicode=False).isascii() is True
    assert dump({"a": 1}) == "{a: 1}\\n"
''',
        "issue": {
            "title": "dump() escapes non-ASCII text by default",
            "description": (
                "`dump({'x': 'é'})` should emit the value literally. On this build the "
                "default output is ASCII-escaped. ASCII data and an explicit "
                "`allow_unicode=False` are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.yamldumper import dump",
                ">>> dump({'x': 'é'})",
            ],
            "expected_behavior": "The output contains the literal é.",
            "actual_behavior": "The output escapes the character.",
        },
        "pr": {
            "title": "Keep unicode literal by default in dump()",
            "description": "Default allow_unicode to true when the caller omits it.",
        },
    },
    # ------------------------------------------------------------------ C76
    {
        "cid": "C76",
        "family": "salt.utils.yamldumper+json::dump_wrappers",
        "source_file": "salt/utils/yamldumper.py",
        "symbol": "dump",
        "context_symbols": ["dump"],
        "mutation_type": "wrong_return",
        "find": '    kwargs.setdefault("default_flow_style", None)\n',
        "replace": '    kwargs.setdefault("default_flow_style", False)\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert False is True$",
        "regression_tests": ["test_regression_simple_mapping_flow_style"],
        "preservation_tests": ["test_preservation_explicit_flow_styles"],
        "test_source": _HDR + '''
from salt.utils.yamldumper import dump


def test_regression_simple_mapping_flow_style():
    assert dump({"a": 1}).strip().startswith("{") is True


def test_preservation_explicit_flow_styles():
    assert dump({"a": 1}, default_flow_style=True).strip().startswith("{") is True
    assert dump({"a": 1}, default_flow_style=False).strip().startswith("a: 1") is True
''',
        "issue": {
            "title": "dump() forces block style for simple mappings",
            "description": (
                "`dump({'a': 1})` should use the default flow style and start with `{`. "
                "On this build it emits block style (`a: 1`). An explicit "
                "`default_flow_style` value is unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.yamldumper import dump",
                ">>> dump({'a': 1})",
            ],
            "expected_behavior": "The output starts with a flow-style brace.",
            "actual_behavior": "The output is block style.",
        },
        "pr": {
            "title": "Leave default_flow_style unset in dump()",
            "description": "Let the YAML emitter choose the default style.",
        },
    },
    # ------------------------------------------------------------------ C77
    {
        "cid": "C77",
        "family": "salt.utils.json::loads",
        "source_file": "salt/utils/json.py",
        "symbol": "loads",
        "context_symbols": ["loads"],
        "mutation_type": "wrong_return",
        "find": '    json_module = kwargs.pop("_json_module", json)\n',
        "replace": '    json_module = kwargs.pop("_json_module", None)\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+AttributeError: .*has no attribute 'loads'$",
        "regression_tests": ["test_regression_default_module"],
        "preservation_tests": ["test_preservation_explicit_module"],
        "test_source": _HDR + '''
import json

from salt.utils.json import loads


def test_regression_default_module():
    assert loads('{"a": 1}') == {"a": 1}


def test_preservation_explicit_module():
    assert loads('{"a": 1}', _json_module=json) == {"a": 1}
''',
        "issue": {
            "title": "loads() fails when no custom JSON module is supplied",
            "description": (
                "`loads('{\"a\": 1}')` should use the standard json module and return the "
                "decoded dict. On this build the default module is None and the call "
                "raises AttributeError. Passing `_json_module` explicitly still works."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.json import loads",
                ">>> loads('{\"a\": 1}')",
            ],
            "expected_behavior": "The call returns {'a': 1}.",
            "actual_behavior": "The call raises AttributeError.",
        },
        "pr": {
            "title": "Default to the json module in loads()",
            "description": "Keep the standard module as the fallback.",
        },
    },
    # ------------------------------------------------------------------ C78
    {
        "cid": "C78",
        "family": "salt.utils.xmlutil::get_xml_node",
        "source_file": "salt/utils/xmlutil.py",
        "symbol": "get_xml_node",
        "context_symbols": ["get_xml_node"],
        "mutation_type": "missing_condition",
        "find": '        res = ElementTree.SubElement(parent, matcher.group("tag"), attrib)\n',
        "replace": '        res = ElementTree.SubElement(parent, matcher.group("tag"))\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert None == '1'$",
        "regression_tests": ["test_regression_attribute_filter"],
        "preservation_tests": ["test_preservation_plain_path"],
        "test_source": _HDR + '''
import xml.etree.ElementTree as ET

from salt.utils.xmlutil import get_xml_node


def test_regression_attribute_filter():
    root = ET.fromstring("<root/>")
    node = get_xml_node(root, "child[@id='1']")
    assert node.get("id") == "1"


def test_preservation_plain_path():
    root = ET.fromstring("<root/>")
    node = get_xml_node(root, "child")
    assert node.tag == "child"
''',
        "issue": {
            "title": "get_xml_node() drops attributes from the xpath filter",
            "description": (
                "`get_xml_node(root, \"child[@id='1']\")` should create a child with "
                "`id='1'`. On this build the child is created without the attribute, so "
                "`node.get('id')` is None. Plain paths are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> import xml.etree.ElementTree as ET",
                ">>> from salt.utils.xmlutil import get_xml_node",
                ">>> root = ET.fromstring('<root/>')",
                ">>> get_xml_node(root, \"child[@id='1']\").get('id')",
            ],
            "expected_behavior": "The attribute value is '1'.",
            "actual_behavior": "The attribute is missing.",
        },
        "pr": {
            "title": "Keep xpath attributes when creating XML nodes",
            "description": "Pass the parsed attributes to SubElement.",
        },
    },
    # ------------------------------------------------------------------ C79
    {
        "cid": "C79",
        "family": "salt.utils.url::strip_proto",
        "source_file": "salt/utils/url.py",
        "symbol": "strip_proto",
        "context_symbols": ["strip_proto"],
        "mutation_type": "boundary_condition",
        "find": '    return re.sub("^[^:/]+://", "", url)\n',
        "replace": '    return re.sub("^[^:/]+:/", "", url)\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert '/example\.com/x' == 'example\.com/x'$",
        "regression_tests": ["test_regression_http_prefix"],
        "preservation_tests": ["test_preservation_no_protocol"],
        "test_source": _HDR + '''
from salt.utils.url import strip_proto


def test_regression_http_prefix():
    assert strip_proto("http://example.com/x") == "example.com/x"


def test_preservation_no_protocol():
    assert strip_proto("no-proto") == "no-proto"
    assert strip_proto("/path") == "/path"
''',
        "issue": {
            "title": "strip_proto() leaves a leading slash after the scheme",
            "description": (
                "`strip_proto('http://example.com/x')` should return "
                "`'example.com/x'`. On this build it returns `'/example.com/x'`. Strings "
                "without a protocol are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.url import strip_proto",
                ">>> strip_proto('http://example.com/x')",
            ],
            "expected_behavior": "The result is example.com/x.",
            "actual_behavior": "The result starts with a slash.",
        },
        "pr": {
            "title": "Strip both slashes of the scheme separator",
            "description": "Keep the protocol pattern anchored at both slashes.",
        },
    },
    # ------------------------------------------------------------------ C80
    {
        "cid": "C80",
        "family": "salt.utils.platform::is_linux",
        "source_file": "salt/utils/platform.py",
        "symbol": "is_linux",
        "context_symbols": ["is_linux"],
        "mutation_type": "wrong_return",
        "find": '    return sys.platform.startswith("linux")\n',
        "replace": '    return sys.platform.startswith("win")\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert False is True$",
        "regression_tests": ["test_regression_linux_detected"],
        "preservation_tests": ["test_preservation_other_platforms"],
        "test_source": _HDR + '''
from salt.utils.platform import is_linux, is_windows


def test_regression_linux_detected():
    assert is_linux() is True


def test_preservation_other_platforms():
    assert is_windows() is False
''',
        "issue": {
            "title": "is_linux() reports False on Linux",
            "description": (
                "`is_linux()` should return True when `sys.platform` starts with "
                "'linux'. On this build it checks for 'win' and returns False. The "
                "Windows check is unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.platform import is_linux",
                ">>> is_linux()",
            ],
            "expected_behavior": "The call returns True on Linux.",
            "actual_behavior": "The call returns False.",
        },
        "pr": {
            "title": "Check the linux platform prefix in is_linux()",
            "description": "Keep the platform prefix aligned with the function name.",
        },
    },
    # ------------------------------------------------------------------ C81
    {
        "cid": "C81",
        "family": "salt.utils.compat::cmp",
        "source_file": "salt/utils/compat.py",
        "symbol": "cmp",
        "context_symbols": ["cmp"],
        "mutation_type": "missing_condition",
        "find": "    if isinstance(x, dict) and isinstance(y, dict):\n",
        "replace": "    if isinstance(x, dict) or isinstance(y, dict):\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+Failed: DID NOT RAISE",
        "regression_tests": ["test_regression_mixed_types_raise"],
        "preservation_tests": ["test_preservation_dicts_and_scalars"],
        "upstream_tests": [
            "tests/pytests/unit/utils/test_compat.py::test_cmp_dict_x_not_equals_int_y",
        ],
        "test_source": _HDR + '''
import pytest

from salt.utils.compat import cmp


def test_regression_mixed_types_raise():
    with pytest.raises(TypeError):
        cmp({}, 1)


def test_preservation_dicts_and_scalars():
    assert cmp({"a": 1}, {"a": 1}) == 0
    assert cmp(1, 2) == -1
''',
        "issue": {
            "title": "cmp() returns a value for mixed dict and scalar input",
            "description": (
                "`cmp({}, 1)` should raise TypeError because a dict cannot be ordered "
                "against an integer. On this build it returns -1. Dict-vs-dict and "
                "scalar-vs-scalar comparisons are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.compat import cmp",
                ">>> cmp({}, 1)",
            ],
            "expected_behavior": "The call raises TypeError.",
            "actual_behavior": "The call returns -1.",
        },
        "pr": {
            "title": "Restrict the dict branch to two dicts in cmp()",
            "description": "Keep the both-dict condition.",
        },
    },
    # ------------------------------------------------------------------ C82
    {
        "cid": "C82",
        "family": "salt.utils.compat::cmp",
        "source_file": "salt/utils/compat.py",
        "symbol": "cmp",
        "context_symbols": ["cmp"],
        "mutation_type": "wrong_return",
        "find": "        return 0 if x == y else -1\n",
        "replace": "        return 0 if x == y else 1\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert 1 == -1$",
        "regression_tests": ["test_regression_dict_order_sign"],
        "preservation_tests": ["test_preservation_dict_equal_and_scalars"],
        "upstream_tests": [
            "tests/pytests/unit/utils/test_compat.py::test_cmp_dict_x_not_equals_y",
        ],
        "test_source": _HDR + '''
from salt.utils.compat import cmp


def test_regression_dict_order_sign():
    assert cmp({"a": 1}, {"a": 2}) == -1


def test_preservation_dict_equal_and_scalars():
    assert cmp({"a": 1}, {"a": 1}) == 0
    assert cmp(1, 2) == -1
    assert cmp(2, 1) == 1
''',
        "issue": {
            "title": "cmp() returns the wrong sign for differing dicts",
            "description": (
                "`cmp({'a': 1}, {'a': 2})` should return -1 for unequal dictionaries. On "
                "this build it returns 1. Equal dicts and scalar comparisons are "
                "unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.compat import cmp",
                ">>> cmp({'a': 1}, {'a': 2})",
            ],
            "expected_behavior": "The call returns -1.",
            "actual_behavior": "The call returns 1.",
        },
        "pr": {
            "title": "Restore the negative dict-comparison result",
            "description": "Keep the unequal-dict branch negative.",
        },
    },
    # ------------------------------------------------------------------ C83
    {
        "cid": "C83",
        "family": "salt.utils.compat::cmp",
        "source_file": "salt/utils/compat.py",
        "symbol": "cmp",
        "context_symbols": ["cmp"],
        "mutation_type": "boundary_condition",
        "find": "    return (x > y) - (x < y)\n",
        "replace": "    return (x >= y) - (x < y)\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert 1 == 0$",
        "regression_tests": ["test_regression_equal_scalars"],
        "preservation_tests": ["test_preservation_ordering_and_dicts"],
        "upstream_tests": [
            "tests/pytests/unit/utils/test_compat.py::test_cmp_int_x_equals_y",
        ],
        "test_source": _HDR + '''
from salt.utils.compat import cmp


def test_regression_equal_scalars():
    assert cmp(1, 1) == 0


def test_preservation_ordering_and_dicts():
    assert cmp(1, 2) == -1
    assert cmp(2, 1) == 1
    assert cmp({"a": 1}, {"a": 1}) == 0
''',
        "issue": {
            "title": "cmp() reports equal numbers as greater",
            "description": (
                "`cmp(1, 1)` should return 0. On this build it returns 1 because equality "
                "is counted as greater-than. Strict ordering and dict comparisons are "
                "unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.compat import cmp",
                ">>> cmp(1, 1)",
            ],
            "expected_behavior": "The call returns 0.",
            "actual_behavior": "The call returns 1.",
        },
        "pr": {
            "title": "Keep equality at zero in cmp()",
            "description": "Use strict greater-than in the scalar comparison.",
        },
    },
    # ------------------------------------------------------------------ C84
    {
        "cid": "C84",
        "family": "salt.utils.dictdiffer::recursive_diff",
        "source_file": "salt/utils/dictdiffer.py",
        "symbol": "recursive_diff",
        "context_symbols": ["recursive_diff"],
        "mutation_type": "inverted_condition",
        "find": "    return RecursiveDictDiffer(past_dict, current_dict, ignore_missing_keys)\n",
        "replace": "    return RecursiveDictDiffer(past_dict, current_dict, not ignore_missing_keys)\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert \['a'\] == \[\]$",
        "regression_tests": ["test_regression_missing_keys_ignored"],
        "preservation_tests": ["test_preservation_changed_and_equal"],
        "test_source": _HDR + '''
from salt.utils.dictdiffer import recursive_diff


def test_regression_missing_keys_ignored():
    assert recursive_diff({"a": 1}, {}).removed() == []


def test_preservation_changed_and_equal():
    assert recursive_diff({"a": 1}, {"a": 2}).diffs == {"a": {"old": 1, "new": 2}}
    assert recursive_diff({"a": 1}, {"a": 1}).diffs == {}
''',
        "issue": {
            "title": "recursive_diff() reports missing keys by default",
            "description": (
                "`recursive_diff({'a': 1}, {})` should ignore keys missing from the "
                "current dict by default and report no removed keys. On this build it "
                "reports `'a'` as removed. Changed and equal dicts are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.dictdiffer import recursive_diff",
                ">>> recursive_diff({'a': 1}, {}).removed()",
            ],
            "expected_behavior": "The removed list is empty.",
            "actual_behavior": "The removed list contains 'a'.",
        },
        "pr": {
            "title": "Keep ignore_missing_keys enabled by default in recursive_diff()",
            "description": "Do not invert the caller's flag.",
        },
    },
    # ------------------------------------------------------------------ C85
    {
        "cid": "C85",
        "family": "salt.utils.saltclass::dict_merge",
        "source_file": "salt/utils/saltclass.py",
        "symbol": "dict_merge",
        "context_symbols": ["dict_merge"],
        "mutation_type": "missing_condition",
        "find": "            elif isinstance(a[key], dict) and isinstance(b[key], dict):\n",
        "replace": "            elif isinstance(a[key], dict):\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+TypeError: string indices must be integers",
        "regression_tests": ["test_regression_dict_replaced_by_scalar"],
        "preservation_tests": ["test_preservation_nested_and_lists"],
        "test_source": _HDR + '''
from salt.utils.saltclass import dict_merge


def test_regression_dict_replaced_by_scalar():
    assert dict_merge({"a": {"b": 1}}, {"a": "x"}) == {"a": "x"}


def test_preservation_nested_and_lists():
    assert dict_merge({"a": {"b": 1}}, {"a": {"c": 2}}) == {
        "a": {"b": 1, "c": 2}
    }
    assert dict_merge({"a": [1]}, {"a": [2]}) == {"a": [1, 2]}
''',
        "issue": {
            "title": "dict_merge() crashes when a dict is replaced by a scalar",
            "description": (
                "Merging `{'a': {'b': 1}}` with `{'a': 'x'}` should replace the nested "
                "dict with `'x'`. On this build the merge tries to recurse into the "
                "string and raises TypeError. Nested dicts and lists are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.saltclass import dict_merge",
                ">>> dict_merge({'a': {'b': 1}}, {'a': 'x'})",
            ],
            "expected_behavior": "The result is {'a': 'x'}.",
            "actual_behavior": "The call raises TypeError.",
        },
        "pr": {
            "title": "Recurse only when both values are dicts",
            "description": "Restore the type check on the new value.",
        },
    },
    # ------------------------------------------------------------------ C86
    {
        "cid": "C86",
        "family": "salt.utils.xmlutil::to_dict",
        "source_file": "salt/utils/xmlutil.py",
        "symbol": "to_dict",
        "context_symbols": ["_to_dict", "_to_full_dict", "to_dict"],
        "mutation_type": "wrong_return",
        "find": "        return _to_dict(xmltree)\n",
        "replace": "        return _to_full_dict(xmltree)\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert '1' is None$",
        "regression_tests": ["test_regression_attr_false_omits_attributes"],
        "preservation_tests": ["test_preservation_attr_true_and_plain"],
        "test_source": _HDR + '''
import xml.etree.ElementTree as ET

from salt.utils.xmlutil import to_dict


def test_regression_attr_false_omits_attributes():
    tree = ET.fromstring('<root a="1"><child>text</child></root>')
    assert to_dict(tree, attr=False).get("a") is None


def test_preservation_attr_true_and_plain():
    tree = ET.fromstring('<root a="1"><child>text</child></root>')
    assert to_dict(tree, attr=True).get("a") == "1"
    plain = ET.fromstring("<root><child>text</child></root>")
    assert to_dict(plain, attr=False) == {"child": "text"}
''',
        "issue": {
            "title": "to_dict(attr=False) includes XML attributes",
            "description": (
                "`to_dict(tree, attr=False)` should omit XML attributes. On this build "
                "the root attribute appears in the result. `attr=True` and trees without "
                "attributes are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> import xml.etree.ElementTree as ET",
                ">>> from salt.utils.xmlutil import to_dict",
                ">>> tree = ET.fromstring('<root a=\"1\"><child>text</child></root>')",
                ">>> to_dict(tree, attr=False).get('a')",
            ],
            "expected_behavior": "The attribute is absent (None).",
            "actual_behavior": "The attribute value '1' is present.",
        },
        "pr": {
            "title": "Use the item-only converter when attr=False",
            "description": "Keep the plain-dict path for the default mode.",
        },
    },
    # ------------------------------------------------------------------ C87
    {
        "cid": "C87",
        "family": "salt.utils.url::create",
        "source_file": "salt/utils/url.py",
        "symbol": "create",
        "context_symbols": ["create"],
        "mutation_type": "wrong_return",
        "find": '    return f\'salt://{salt.utils.data.decode(urlunsplit(("", "", path, query, "")))}\'\n',
        "replace": '    return salt.utils.data.decode(urlunsplit(("", "", path, query, "")))\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert False is True$",
        "regression_tests": ["test_regression_scheme_present"],
        "preservation_tests": ["test_preservation_path_and_saltenv_parts"],
        "upstream_tests": [
            "tests/pytests/unit/utils/test_url_create.py::test_create_relative_path_python_3_13",
        ],
        "test_source": _HDR + '''
from salt.utils.url import create


def test_regression_scheme_present():
    assert create("a").startswith("salt://") is True


def test_preservation_path_and_saltenv_parts():
    assert create("a").endswith("a") is True
    assert create("a", "prod").endswith("?saltenv=prod") is True
''',
        "issue": {
            "title": "create() drops the salt:// scheme",
            "description": (
                "`create('a')` should return `salt://a`. On this build it returns `a`, so "
                "callers lose the scheme. The path and saltenv query content are still "
                "present."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.url import create",
                ">>> create('a')",
            ],
            "expected_behavior": "The result starts with salt://.",
            "actual_behavior": "The result has no scheme.",
        },
        "pr": {
            "title": "Keep the salt:// prefix in create()",
            "description": "Restore the scheme in the formatted URL.",
        },
    },
    # ------------------------------------------------------------------ C88
    {
        "cid": "C88",
        "family": "salt.utils.itertools::split",
        "source_file": "salt/utils/itertools.py",
        "symbol": "split",
        "context_symbols": ["split"],
        "mutation_type": "boundary_condition",
        "find": '    exp = re.compile(r"\\s+" if sep is None else re.escape(sep))\n',
        "replace": '    exp = re.compile(r" +" if sep is None else re.escape(sep))\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert 1 == 2$",
        "regression_tests": ["test_regression_tabs_split"],
        "preservation_tests": ["test_preservation_spaces_and_explicit_sep"],
        "test_source": _HDR + '''
from salt.utils.itertools import split


def test_regression_tabs_split():
    assert len(list(split("a\\tb"))) == 2


def test_preservation_spaces_and_explicit_sep():
    assert list(split("a b")) == ["a", "b"]
    assert list(split("a,b", sep=",")) == ["a", "b"]
''',
        "issue": {
            "title": "split() ignores tabs when no separator is given",
            "description": (
                "`split('a\\\\tb')` should split on whitespace and yield two values. On "
                "this build only spaces are recognized, so the tab variant yields one "
                "value. Space splitting and explicit separators are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.itertools import split",
                ">>> list(split('a\\tb'))",
            ],
            "expected_behavior": "The result has two values.",
            "actual_behavior": "The result has one value.",
        },
        "pr": {
            "title": "Split on all whitespace in split()",
            "description": "Keep the whitespace class in the default expression.",
        },
    },
    # ------------------------------------------------------------------ C89
    {
        "cid": "C89",
        "family": "salt.utils.state::queue_base_dir",
        "source_file": "salt/utils/state.py",
        "symbol": "queue_base_dir",
        "context_symbols": ["_sanitize_master_id", "queue_base_dir"],
        "mutation_type": "missing_normalization",
        "find": '        opts["cachedir"], "queues", _sanitize_master_id(opts.get("master"))\n',
        "replace": '        opts["cachedir"], "queues", opts.get("master")\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert '127\.0\.0\.1:4506' == '127\.0\.0\.1_4506'$",
        "regression_tests": ["test_regression_master_id_sanitized"],
        "preservation_tests": ["test_preservation_simple_master"],
        "test_source": _HDR + '''
import os

from salt.utils.state import queue_base_dir


def test_regression_master_id_sanitized():
    opts = {"cachedir": "/tmp/cache", "master": "127.0.0.1:4506"}
    assert os.path.basename(queue_base_dir(opts)) == "127.0.0.1_4506"


def test_preservation_simple_master():
    opts = {"cachedir": "/tmp/cache", "master": "master-a"}
    assert queue_base_dir(opts) == "/tmp/cache/queues/master-a"
''',
        "issue": {
            "title": "queue_base_dir() leaves unsanitized master IDs in the path",
            "description": (
                "A master address such as `127.0.0.1:4506` should be sanitized to "
                "`127.0.0.1_4506` in the queue path. On this build the colon is kept. "
                "Simple master names are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.state import queue_base_dir",
                ">>> queue_base_dir({'cachedir': '/tmp/cache', 'master': '127.0.0.1:4506'})",
            ],
            "expected_behavior": "The path ends in 127.0.0.1_4506.",
            "actual_behavior": "The path ends in 127.0.0.1:4506.",
        },
        "pr": {
            "title": "Sanitize the master ID in queue_base_dir()",
            "description": "Keep the per-master sanitizer.",
        },
    },
    # ------------------------------------------------------------------ C90
    {
        "cid": "C90",
        "family": "salt.utils.compat::cmp",
        "source_file": "salt/utils/compat.py",
        "symbol": "cmp",
        "context_symbols": ["cmp"],
        "mutation_type": "wrong_return",
        "find": "        return 0 if x == y else -1\n",
        "replace": "        return 0 if x == y else -2\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert -2 == -1$",
        "regression_tests": ["test_regression_dict_order_value"],
        "preservation_tests": ["test_preservation_dict_equal_and_scalars"],
        "upstream_tests": [
            "tests/pytests/unit/utils/test_compat.py::test_cmp_dict_x_not_equals_y",
        ],
        "test_source": _HDR + '''
from salt.utils.compat import cmp


def test_regression_dict_order_value():
    assert cmp({"a": 1}, {"a": 2}) == -1


def test_preservation_dict_equal_and_scalars():
    assert cmp({"a": 1}, {"a": 1}) == 0
    assert cmp(1, 2) == -1
    assert cmp(2, 1) == 1
''',
        "issue": {
            "title": "cmp() returns -2 for differing dicts",
            "description": (
                "`cmp({'a': 1}, {'a': 2})` should return -1. On this build it returns -2. "
                "Equal dicts and scalar comparisons are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.compat import cmp",
                ">>> cmp({'a': 1}, {'a': 2})",
            ],
            "expected_behavior": "The call returns -1.",
            "actual_behavior": "The call returns -2.",
        },
        "pr": {
            "title": "Return -1 for unequal dicts in cmp()",
            "description": "Keep the documented cmp result set.",
        },
    },
    # ------------------------------------------------------------------ C91
    {
        "cid": "C91",
        "family": "salt.utils.args::parse_input",
        "source_file": "salt/utils/args.py",
        "symbol": "parse_input",
        "context_symbols": ["parse_input", "parse_kwarg"],
        "mutation_type": "missing_condition",
        "find": "                _args.append(yamlify_arg(arg))\n",
        "replace": "                _args.append(arg)\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert \['1'\] == \[1\]$",
        "regression_tests": ["test_regression_positional_yaml_decoding"],
        "preservation_tests": ["test_preservation_kwargs_and_text"],
        "test_source": _HDR + '''
from salt.utils.args import parse_input


def test_regression_positional_yaml_decoding():
    args, kwargs = parse_input(["1"], condition=False)
    assert args == [1]


def test_preservation_kwargs_and_text():
    args, kwargs = parse_input(["a=1"], condition=False)
    assert kwargs == {"a": 1}
    args, kwargs = parse_input(["text"], condition=False)
    assert args == ["text"]
''',
        "issue": {
            "title": "parse_input() stops YAML-decoding positional arguments",
            "description": (
                "`parse_input(['1'], condition=False)` should return `[1]`, decoding the "
                "positional value like YAML. On this build it returns `['1']`. Keyword "
                "arguments and plain text are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.args import parse_input",
                ">>> parse_input(['1'], condition=False)",
            ],
            "expected_behavior": "The positional list is [1].",
            "actual_behavior": "The positional list is ['1'].",
        },
        "pr": {
            "title": "Keep YAML decoding for positional args in parse_input()",
            "description": "Decode positional strings as before.",
        },
    },
    # ------------------------------------------------------------------ C92
    {
        "cid": "C92",
        "family": "salt.utils.itertools::split",
        "source_file": "salt/utils/itertools.py",
        "symbol": "split",
        "context_symbols": ["split"],
        "mutation_type": "off_by_one",
        "find": "    length = len(orig)\n",
        "replace": "    length = len(orig) - 1\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert \['a'\] == \['a', 'b'\]$",
        "regression_tests": ["test_regression_whitespace_last_value"],
        "preservation_tests": ["test_preservation_explicit_sep_and_empty"],
        "test_source": _HDR + '''
from salt.utils.itertools import split


def test_regression_whitespace_last_value():
    assert list(split("a b")) == ["a", "b"]


def test_preservation_explicit_sep_and_empty():
    assert list(split("a,b", sep=",")) == ["a", "b"]
    assert list(split("")) == []
''',
        "issue": {
            "title": "split() drops the last whitespace-separated value",
            "description": (
                "`split('a b')` should yield `['a', 'b']`. On this build the final value "
                "is dropped and only `['a']` is returned. Explicit separators and the "
                "empty string are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.itertools import split",
                ">>> list(split('a b'))",
            ],
            "expected_behavior": "The result is ['a', 'b'].",
            "actual_behavior": "The result is ['a'].",
        },
        "pr": {
            "title": "Keep the full length when splitting on whitespace",
            "description": "Do not shorten the final boundary check.",
        },
    },
    # ------------------------------------------------------------------ C93
    {
        "cid": "C93",
        "family": "salt.utils.data::flatten",
        "source_file": "salt/utils/data.py",
        "symbol": "flatten",
        "context_symbols": ["flatten"],
        "mutation_type": "missing_condition",
        "find": '        if not preserve_nulls and element in (None, "None", "null"):\n',
        "replace": "        if not preserve_nulls and element is None:\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert 4 == 2$",
        "regression_tests": ["test_regression_null_strings_removed"],
        "preservation_tests": ["test_preservation_none_and_nested"],
        "test_source": _HDR + '''
from salt.utils.data import flatten


def test_regression_null_strings_removed():
    assert len(flatten([1, "None", "null", 2])) == 2


def test_preservation_none_and_nested():
    assert flatten([1, None, 2]) == [1, 2]
    assert flatten([3, [4, [2]]], levels=1) == [3, 4, [2]]
''',
        "issue": {
            "title": "flatten() keeps the strings 'None' and 'null'",
            "description": (
                "`flatten()` should drop `None`, `'None'` and `'null'` items by default. "
                "On this build the strings are kept: `flatten([1, 'None', 'null', 2])` "
                "returns four items. A real `None` and nested-list flattening are "
                "unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.data import flatten",
                ">>> flatten([1, 'None', 'null', 2])",
            ],
            "expected_behavior": "The result has two items.",
            "actual_behavior": "The result has four items.",
        },
        "pr": {
            "title": "Restore the null-string drop set in flatten()",
            "description": "Treat None, 'None' and 'null' as nulls.",
        },
    },
    # ------------------------------------------------------------------ C94
    {
        "cid": "C94",
        "family": "salt.utils.stringutils::to_num",
        "source_file": "salt/utils/stringutils.py",
        "symbol": "to_num",
        "context_symbols": ["to_num"],
        "mutation_type": "wrong_return",
        "find": "            return float(text)\n",
        "replace": "            return int(float(text))\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert 1 == 1\.5$",
        "regression_tests": ["test_regression_float_preserved"],
        "preservation_tests": ["test_preservation_int_and_text"],
        "test_source": _HDR + '''
from salt.utils.stringutils import to_num


def test_regression_float_preserved():
    assert to_num("1.5") == 1.5


def test_preservation_int_and_text():
    assert to_num("12") == 12
    assert to_num("abc") == "abc"
''',
        "issue": {
            "title": "to_num() truncates real numbers to integers",
            "description": (
                "`to_num('1.5')` should return the float `1.5`. On this build it returns "
                "the integer `1`. Integer strings and non-numeric text are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.stringutils import to_num",
                ">>> to_num('1.5')",
            ],
            "expected_behavior": "The call returns 1.5.",
            "actual_behavior": "The call returns 1.",
        },
        "pr": {
            "title": "Keep the float result in to_num()",
            "description": "Do not cast the parsed float back to int.",
        },
    },
    # ------------------------------------------------------------------ C95
    {
        "cid": "C95",
        "family": "salt.utils.jinja::lst_avg",
        "source_file": "salt/utils/jinja.py",
        "symbol": "lst_avg",
        "context_symbols": ["lst_avg"],
        "mutation_type": "wrong_return",
        "find": "    return float(lst)\n",
        "replace": "    return lst\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert False is True$",
        "regression_tests": ["test_regression_scalar_is_float"],
        "preservation_tests": ["test_preservation_list_averages"],
        "test_source": _HDR + '''
from salt.utils.jinja import lst_avg


def test_regression_scalar_is_float():
    assert isinstance(lst_avg(3), float) is True


def test_preservation_list_averages():
    assert lst_avg([1, 2]) == 1.5
    assert lst_avg([2, 4]) == 3.0
''',
        "issue": {
            "title": "lst_avg() returns an integer for scalar input",
            "description": (
                "`lst_avg(3)` should return the float `3.0`. On this build it returns the "
                "input unchanged, so the result is an int. List averages are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.jinja import lst_avg",
                ">>> type(lst_avg(3))",
            ],
            "expected_behavior": "The result is a float.",
            "actual_behavior": "The result is an int.",
        },
        "pr": {
            "title": "Cast scalar input to float in lst_avg()",
            "description": "Keep the float conversion for non-list input.",
        },
    },
    # ------------------------------------------------------------------ C96
    {
        "cid": "C96",
        "family": "salt.utils.network::is_ip",
        "source_file": "salt/utils/network.py",
        "symbol": "is_ip",
        "context_symbols": ["is_ip", "is_ipv4", "is_ipv6"],
        "mutation_type": "missing_condition",
        "find": "    return is_ipv4(ip_addr) or is_ipv6(ip_addr)\n",
        "replace": "    return is_ipv4(ip_addr)\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert False is True$",
        "regression_tests": ["test_regression_ipv6_accepted"],
        "preservation_tests": ["test_preservation_ipv4_and_invalid"],
        "test_source": _HDR + '''
from salt.utils.network import is_ip


def test_regression_ipv6_accepted():
    assert is_ip("::1") is True


def test_preservation_ipv4_and_invalid():
    assert is_ip("1.2.3.4") is True
    assert is_ip("not-an-ip") is False
''',
        "issue": {
            "title": "is_ip() rejects IPv6 addresses",
            "description": (
                "`is_ip('::1')` should return True for a valid IPv6 address. On this "
                "build only IPv4 is checked and the IPv6 form returns False. IPv4 and "
                "invalid inputs are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.network import is_ip",
                ">>> is_ip('::1')",
            ],
            "expected_behavior": "The call returns True.",
            "actual_behavior": "The call returns False.",
        },
        "pr": {
            "title": "Keep the IPv6 check in is_ip()",
            "description": "Accept both address families.",
        },
    },
    # ------------------------------------------------------------------ C97
    {
        "cid": "C97",
        "family": "salt.utils.platform::is_linux",
        "source_file": "salt/utils/platform.py",
        "symbol": "is_linux",
        "context_symbols": ["is_linux"],
        "mutation_type": "wrong_return",
        "find": '    return sys.platform.startswith("linux")\n',
        "replace": '    return sys.platform == "linux2"\n',
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert False is True$",
        "regression_tests": ["test_regression_linux_detected"],
        "preservation_tests": ["test_preservation_windows_not_detected"],
        "test_source": _HDR + '''
from salt.utils.platform import is_linux, is_windows


def test_regression_linux_detected():
    assert is_linux() is True


def test_preservation_windows_not_detected():
    assert is_windows() is False
''',
        "issue": {
            "title": "is_linux() no longer recognizes modern Linux",
            "description": (
                "`is_linux()` should return True when `sys.platform` is `'linux'`. On "
                "this build it only matches the legacy `'linux2'` value and returns False. "
                "The Windows check is unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.platform import is_linux",
                ">>> is_linux()",
            ],
            "expected_behavior": "The call returns True on Linux.",
            "actual_behavior": "The call returns False.",
        },
        "pr": {
            "title": "Match the modern linux platform value in is_linux()",
            "description": "Keep the platform prefix check.",
        },
    },
    # ------------------------------------------------------------------ C98
    {
        "cid": "C98",
        "family": "salt.utils.saltclass::dict_merge",
        "source_file": "salt/utils/saltclass.py",
        "symbol": "dict_merge",
        "context_symbols": ["dict_merge"],
        "mutation_type": "missing_condition",
        "find": "    if path is None:\n",
        "replace": "    if path is not None:\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+TypeError: .*NoneType",
        "regression_tests": ["test_regression_nested_merge_path"],
        "preservation_tests": ["test_preservation_lists_and_scalars"],
        "test_source": _HDR + '''
from salt.utils.saltclass import dict_merge


def test_regression_nested_merge_path():
    assert dict_merge({"a": {"b": 1}}, {"a": {"c": 2}}) == {
        "a": {"b": 1, "c": 2}
    }


def test_preservation_lists_and_scalars():
    assert dict_merge({"a": [1]}, {"a": [2]}) == {"a": [1, 2]}
    assert dict_merge({"a": 1}, {"a": 2}) == {"a": 2}
    assert dict_merge({}, {"a": 1}) == {"a": 1}
''',
        "issue": {
            "title": "dict_merge() crashes on nested dicts because the path is not initialized",
            "description": (
                "Merging `{'a': {'b': 1}}` with `{'a': {'c': 2}}` should recurse and "
                "return the combined nested dict. On this build the recursion path is not "
                "initialized and the call raises TypeError. List and scalar merges are "
                "unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.saltclass import dict_merge",
                ">>> dict_merge({'a': {'b': 1}}, {'a': {'c': 2}})",
            ],
            "expected_behavior": "The nested dicts are merged.",
            "actual_behavior": "The call raises TypeError.",
        },
        "pr": {
            "title": "Initialize the recursion path in dict_merge()",
            "description": "Use an empty list when no path is supplied.",
        },
    },
    # ------------------------------------------------------------------ C99
    {
        "cid": "C99",
        "family": "salt.utils.dictdiffer::deep_diff",
        "source_file": "salt/utils/dictdiffer.py",
        "symbol": "deep_diff",
        "context_symbols": ["deep_diff"],
        "mutation_type": "inverted_condition",
        "find": "                if key in tmp_new and key in ignore:\n",
        "replace": "                if key in tmp_new and key not in ignore:\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+(AssertionError: )?assert None == \{'a': 2\}$",
        "regression_tests": ["test_regression_new_side_reported"],
        "preservation_tests": ["test_preservation_equal_and_old_only"],
        "test_source": _HDR + '''
from salt.utils.dictdiffer import deep_diff


def test_regression_new_side_reported():
    assert deep_diff({"a": 1}, {"a": 2}).get("new") == {"a": 2}


def test_preservation_equal_and_old_only():
    assert deep_diff({"a": 1}, {"a": 1}) == {}
    assert deep_diff({"a": 1}, {}) == {"old": {"a": 1}}
''',
        "issue": {
            "title": "deep_diff() drops the new side for changed keys",
            "description": (
                "`deep_diff({'a': 1}, {'a': 2})` should report both the old and new "
                "values. On this build the new side is removed and only `old` remains. "
                "Equal dicts and old-only removals are unaffected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.dictdiffer import deep_diff",
                ">>> deep_diff({'a': 1}, {'a': 2}).get('new')",
            ],
            "expected_behavior": "The new value {'a': 2} is present.",
            "actual_behavior": "The new value is missing.",
        },
        "pr": {
            "title": "Keep the new side for changed keys in deep_diff()",
            "description": "Only remove keys that are in the ignore list.",
        },
    },
    # ------------------------------------------------------------------ C100
    {
        "cid": "C100",
        "family": "salt.utils.msgpack::kwargs_sanitizing_wrappers",
        "source_file": "salt/utils/msgpack.py",
        "symbol": "packb",
        "context_symbols": ["_sanitize_msgpack_kwargs", "_sanitize_msgpack_unpack_kwargs", "packb"],
        "mutation_type": "wrong_return",
        "find": "    return msgpack.packb(o, **_sanitize_msgpack_kwargs(kwargs))\n",
        "replace": "    return msgpack.packb(o, **_sanitize_msgpack_unpack_kwargs(kwargs))\n",
        "occurrence": 1,
        "expected_failure": r"^E\s+TypeError: .*(raw|strict_map_key)",
        "regression_tests": ["test_regression_packb_uses_pack_options"],
        "preservation_tests": ["test_preservation_unsupported_type_raises"],
        "test_source": _HDR + '''
import pytest

from salt.utils.msgpack import packb, unpackb


def test_regression_packb_uses_pack_options():
    assert unpackb(packb("x"), raw=False) == "x"


def test_preservation_unsupported_type_raises():
    with pytest.raises(TypeError):
        packb(object())
''',
        "issue": {
            "title": "packb() passes unpack-only options to msgpack",
            "description": (
                "`packb('x')` should encode the string. On this build packing applies the "
                "unpack-time sanitizer, so msgpack receives options it does not accept and "
                "the call raises TypeError. Packing an unsupported object still raises "
                "TypeError."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.msgpack import packb",
                ">>> packb('x')",
            ],
            "expected_behavior": "The call returns packed bytes.",
            "actual_behavior": "The call raises TypeError.",
        },
        "pr": {
            "title": "Use the pack sanitizer in packb()",
            "description": "Keep pack and unpack kwargs separate.",
        },
    },
]

# Candidates C101 onwards live in generator/candidate_batches/, one module per
# batch, appended in order so record ids stay stable.
from generator.candidate_batches import load_batches as _load_batches  # noqa: E402

CANDIDATES += _load_batches()
