"""Batch 15: C141-C150 (oset.OrderedSet methods, functools, roster_matcher, datastructures).

First batch using ``Class.method`` symbols.
"""

from generator.candidate_batches import HDR

CANDIDATES = [
    # ------------------------------------------------------------------ C141
    {
        "cid": "C141",
        "family": "salt.utils.oset::OrderedSet.discard",
        "source_file": "salt/utils/oset.py",
        "symbol": "OrderedSet.discard",
        "context_symbols": ["OrderedSet.discard"],
        "mutation_type": "wrong_operator",
        "find": "                if v >= i:\n",
        "replace": "                if v < i:\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 3 == 2$",
        "regression_tests": ["test_regression_later_indexes_shift_down"],
        "preservation_tests": ["test_preservation_items_and_missing_keys"],
        "test_source": HDR + '''
from salt.utils.oset import OrderedSet


def test_regression_later_indexes_shift_down():
    s = OrderedSet(["a", "b", "c", "d"])
    s.discard("b")
    assert s.index("d") == 2


def test_preservation_items_and_missing_keys():
    s = OrderedSet(["a", "b", "c"])
    s.discard("zzz")
    assert list(s) == ["a", "b", "c"]
    s.discard("c")
    assert list(s) == ["a", "b"]
    assert "c" not in s
''',
        "issue": {
            "title": "OrderedSet.index() is wrong after discarding an element",
            "description": (
                "After `discard()` removes an element from a "
                "`salt.utils.oset.OrderedSet`, `index()` returns stale positions for "
                "the elements that came after it: with `a, b, c, d`, discarding `b` "
                "leaves `index('d')` at 3 although the set now has three items. The "
                "iteration order and membership are correct."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.oset import OrderedSet",
                ">>> s = OrderedSet(['a', 'b', 'c', 'd'])",
                ">>> s.discard('b')",
                ">>> s.index('d')",
            ],
            "expected_behavior": "2",
            "actual_behavior": "3",
        },
        "pr": {
            "title": "Shift later indexes in OrderedSet.discard()",
            "description": "Elements after the removed one move down by one position.",
        },
    },
    # ------------------------------------------------------------------ C142
    {
        "cid": "C142",
        "family": "salt.utils.oset::OrderedSet.add",
        "source_file": "salt/utils/oset.py",
        "symbol": "OrderedSet.add",
        "context_symbols": ["OrderedSet.add"],
        "mutation_type": "off_by_one",
        "find": "            self.map[key] = len(self.items)\n",
        "replace": "            self.map[key] = len(self.items) - 1\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 0 == 1$",
        "regression_tests": ["test_regression_index_of_second_item"],
        "preservation_tests": ["test_preservation_order_and_dedup"],
        "test_source": HDR + '''
from salt.utils.oset import OrderedSet


def test_regression_index_of_second_item():
    assert OrderedSet(["a", "b"]).index("b") == 1


def test_preservation_order_and_dedup():
    s = OrderedSet(["a", "b", "a"])
    assert list(s) == ["a", "b"]
    assert len(s) == 2
    assert "a" in s
''',
        "issue": {
            "title": "OrderedSet reports indexes one lower than the item's position",
            "description": (
                "`salt.utils.oset.OrderedSet(['a', 'b']).index('b')` returns 0, and "
                "`add()` returns the same value for a new item. The item at "
                "position 0 is `a`. Iteration order, length and duplicate handling "
                "are correct."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.oset import OrderedSet",
                ">>> OrderedSet(['a', 'b']).index('b')",
            ],
            "expected_behavior": "1",
            "actual_behavior": "0",
        },
        "pr": {
            "title": "Record the right index in OrderedSet.add()",
            "description": "A new item's index is the length before it is appended.",
        },
    },
    # ------------------------------------------------------------------ C143
    {
        "cid": "C143",
        "family": "salt.utils.oset::OrderedSet.pop",
        "source_file": "salt/utils/oset.py",
        "symbol": "OrderedSet.pop",
        "context_symbols": ["OrderedSet.pop"],
        "mutation_type": "wrong_index",
        "find": "        elem = self.items[-1]\n",
        "replace": "        elem = self.items[0]\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 'a' == 'c'$",
        "regression_tests": ["test_regression_pop_returns_last"],
        "preservation_tests": ["test_preservation_empty_and_single"],
        "test_source": HDR + '''
import pytest

from salt.utils.oset import OrderedSet


def test_regression_pop_returns_last():
    assert OrderedSet(["a", "b", "c"]).pop() == "c"


def test_preservation_empty_and_single():
    with pytest.raises(KeyError):
        OrderedSet().pop()
    s = OrderedSet(["x"])
    assert s.pop() == "x"
    assert len(s) == 0
''',
        "issue": {
            "title": "OrderedSet.pop() returns the first element",
            "description": (
                "`salt.utils.oset.OrderedSet.pop()` returns the first element, while "
                "the last element is the one removed from the set, so the returned "
                "value is still in the set. Popping from an empty set raises "
                "KeyError as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.oset import OrderedSet",
                ">>> OrderedSet(['a', 'b', 'c']).pop()",
            ],
            "expected_behavior": "'c'",
            "actual_behavior": "'a'",
        },
        "pr": {
            "title": "Return the removed element from OrderedSet.pop()",
            "description": "pop() removes and returns the last element.",
        },
    },
    # ------------------------------------------------------------------ C144
    {
        "cid": "C144",
        "family": "salt.utils.oset::OrderedSet.__eq__",
        "source_file": "salt/utils/oset.py",
        "symbol": "OrderedSet.__eq__",
        "context_symbols": ["OrderedSet.__eq__"],
        "mutation_type": "missing_condition",
        "find": "            return len(self) == len(other) and self.items == other.items\n",
        "replace": "            return len(self) == len(other)\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert True is False$",
        "regression_tests": ["test_regression_order_matters_between_ordered_sets"],
        "preservation_tests": ["test_preservation_equality_cases"],
        "test_source": HDR + '''
from salt.utils.oset import OrderedSet


def test_regression_order_matters_between_ordered_sets():
    same = OrderedSet(["a", "b"]) == OrderedSet(["b", "a"])
    assert same is False


def test_preservation_equality_cases():
    assert OrderedSet(["a", "b"]) == OrderedSet(["a", "b"])
    assert OrderedSet(["a", "b"]) != OrderedSet(["a"])
    assert OrderedSet(["a", "b"]) == {"b", "a"}
    assert (OrderedSet(["a"]) == 5) is False
''',
        "issue": {
            "title": "Two OrderedSets with different order compare equal",
            "description": (
                "Comparing two `salt.utils.oset.OrderedSet` objects should take "
                "their order into account, as documented for the class. "
                "`OrderedSet(['a', 'b']) == OrderedSet(['b', 'a'])` is True. "
                "Comparing with a plain set ignores order as expected, and sets of "
                "different length compare unequal."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.oset import OrderedSet",
                ">>> OrderedSet(['a', 'b']) == OrderedSet(['b', 'a'])",
            ],
            "expected_behavior": "False",
            "actual_behavior": "True",
        },
        "pr": {
            "title": "Compare items when both sides are OrderedSets",
            "description": "Equal length is not enough; the items must match in order.",
        },
    },
    # ------------------------------------------------------------------ C145
    {
        "cid": "C145",
        "family": "salt.utils.oset::OrderedSet.__getitem__",
        "source_file": "salt/utils/oset.py",
        "symbol": "OrderedSet.__getitem__",
        "context_symbols": ["OrderedSet.__getitem__"],
        "mutation_type": "wrong_type_check",
        "find": "            if isinstance(result, list):\n",
        "replace": "            if isinstance(result, tuple):\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 'list' == 'OrderedSet'$",
        "regression_tests": ["test_regression_slice_returns_ordered_set"],
        "preservation_tests": ["test_preservation_int_full_and_fancy_indexing"],
        "test_source": HDR + '''
from salt.utils.oset import OrderedSet


def test_regression_slice_returns_ordered_set():
    s = OrderedSet(["a", "b", "c"])
    assert type(s[0:2]).__name__ == "OrderedSet"


def test_preservation_int_full_and_fancy_indexing():
    s = OrderedSet(["a", "b", "c"])
    assert s[1] == "b"
    assert s[:] is s
    assert list(s[[0, 2]]) == ["a", "c"]
''',
        "issue": {
            "title": "Slicing an OrderedSet returns a plain list",
            "description": (
                "The `salt.utils.oset.OrderedSet.__getitem__` docstring says a slice "
                "returns an OrderedSet. `OrderedSet(['a', 'b', 'c'])[0:2]` returns "
                "a list, so set methods such as `index()` are not available on the "
                "result. Integer indexes, `[:]` and lists of indexes behave as "
                "documented."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.oset import OrderedSet",
                ">>> type(OrderedSet(['a', 'b', 'c'])[0:2]).__name__",
            ],
            "expected_behavior": "'OrderedSet'",
            "actual_behavior": "'list'",
        },
        "pr": {
            "title": "Wrap slice results in OrderedSet",
            "description": "Slicing the underlying list yields a list; wrap it.",
        },
    },
    # ------------------------------------------------------------------ C146
    {
        "cid": "C146",
        "family": "salt.utils.functools::parse_function",
        "source_file": "salt/utils/functools.py",
        "symbol": "parse_function",
        "context_symbols": ["parse_function"],
        "mutation_type": "wrong_type_check",
        "find": "        if isinstance(item, dict):\n",
        "replace": "        if isinstance(item, list):\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \{'args': \['a', \{'k': 1\}\], 'kwargs': \{\}\} == \{'args': \['a'\], 'kwargs': \{'k': 1\}\}$",
        "regression_tests": ["test_regression_dicts_become_kwargs"],
        "preservation_tests": ["test_preservation_plain_args"],
        "test_source": HDR + '''
from salt.utils.functools import parse_function


def test_regression_dicts_become_kwargs():
    assert parse_function(["a", {"k": 1}]) == {"args": ["a"], "kwargs": {"k": 1}}


def test_preservation_plain_args():
    assert parse_function([]) == {"args": [], "kwargs": {}}
    assert parse_function(["a", 2]) == {"args": ["a", 2], "kwargs": {}}
''',
        "issue": {
            "title": "parse_function() passes keyword dicts as positional arguments",
            "description": (
                "`salt.utils.functools.parse_function()` splits a module.run style "
                "argument list into positional args and kwargs. Dict items stay in "
                "`args` and `kwargs` is empty, so `['a', {'k': 1}]` calls the "
                "function with a dict as its second positional argument. Lists of "
                "plain values are split correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.functools import parse_function",
                ">>> parse_function(['a', {'k': 1}])",
            ],
            "expected_behavior": "{'args': ['a'], 'kwargs': {'k': 1}}",
            "actual_behavior": "{'args': ['a', {'k': 1}], 'kwargs': {}}",
        },
        "pr": {
            "title": "Route dict items to kwargs in parse_function()",
            "description": "Dict items carry keyword arguments.",
        },
    },
    # ------------------------------------------------------------------ C147
    {
        "cid": "C147",
        "family": "salt.utils.roster_matcher::_tgt_set",
        "source_file": "salt/utils/roster_matcher.py",
        "symbol": "_tgt_set",
        "context_symbols": ["_tgt_set"],
        "mutation_type": "wrong_constant",
        "find": '        return set(tgt.split(","))\n',
        "replace": '        return set(tgt.split(" "))\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert \['web1,web2'\] == \['web1', 'web2'\]$",
        "regression_tests": ["test_regression_comma_separated_targets"],
        "preservation_tests": ["test_preservation_single_and_iterable"],
        "test_source": HDR + '''
from salt.utils.roster_matcher import _tgt_set


def test_regression_comma_separated_targets():
    assert sorted(_tgt_set("web1,web2")) == ["web1", "web2"]


def test_preservation_single_and_iterable():
    assert _tgt_set("web1") == {"web1"}
    assert sorted(_tgt_set(["web1", "web2"])) == ["web1", "web2"]
''',
        "issue": {
            "title": "salt-ssh list targeting treats 'web1,web2' as one host",
            "description": (
                "With `-L web1,web2`, the roster matcher should select both hosts. "
                "`salt.utils.roster_matcher._tgt_set('web1,web2')` returns a single "
                "name `web1,web2`, so no roster entry matches. A single name or a "
                "Python list of names works."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.roster_matcher import _tgt_set",
                ">>> sorted(_tgt_set('web1,web2'))",
            ],
            "expected_behavior": "['web1', 'web2']",
            "actual_behavior": "['web1,web2']",
        },
        "pr": {
            "title": "Split list targets on commas",
            "description": "List targets are comma-delimited.",
        },
    },
    # ------------------------------------------------------------------ C148
    {
        "cid": "C148",
        "family": "salt.utils.roster_matcher::RosterMatcher.get_data",
        "source_file": "salt/utils/roster_matcher.py",
        "symbol": "RosterMatcher.get_data",
        "context_symbols": ["RosterMatcher.get_data"],
        "mutation_type": "missing_copy",
        "find": '        ret = copy.deepcopy(__opts__.get("roster_defaults", {}))\n',
        "replace": '        ret = __opts__.get("roster_defaults", {})\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert \{'user': 'admin', 'host': '10\.0\.0\.2'\} == \{'user': 'root'\}$",
        "regression_tests": ["test_regression_defaults_not_modified"],
        "preservation_tests": ["test_preservation_merged_data"],
        "test_source": HDR + '''
import salt.utils.roster_matcher as roster_matcher
from salt.utils.roster_matcher import RosterMatcher


def _opts(monkeypatch):
    opts = {"roster_defaults": {"user": "root"}}
    monkeypatch.setattr(roster_matcher, "__opts__", opts, raising=False)
    return opts


def test_regression_defaults_not_modified(monkeypatch):
    opts = _opts(monkeypatch)
    raw = {"db1": {"host": "10.0.0.2", "user": "admin"}}
    RosterMatcher(raw, "db1", "glob").get_data("db1")
    assert opts["roster_defaults"] == {"user": "root"}


def test_preservation_merged_data(monkeypatch):
    _opts(monkeypatch)
    raw = {"web1": "10.0.0.1", "db1": {"host": "10.0.0.2", "port": 2222}, "bad": 5}
    m = RosterMatcher(raw, "*", "glob")
    assert m.get_data("web1") == {"user": "root", "host": "10.0.0.1"}
    assert m.get_data("db1") == {"user": "root", "host": "10.0.0.2", "port": 2222}
    assert m.get_data("bad") is False
''',
        "issue": {
            "title": "Roster entries leak their settings into roster_defaults",
            "description": (
                "salt-ssh merges `roster_defaults` from the master config into each "
                "roster entry via `salt.utils.roster_matcher.RosterMatcher.get_data()`. "
                "After matching an entry that sets `user: admin`, "
                "`roster_defaults` itself contains `user: admin` and the entry's "
                "host, so later hosts inherit them. The merged data returned for "
                "each host looks right."
            ),
            "steps_to_reproduce": [
                ">>> import salt.utils.roster_matcher as rm",
                ">>> rm.__opts__ = {'roster_defaults': {'user': 'root'}}",
                ">>> rm.RosterMatcher({'db1': {'host': '10.0.0.2', 'user': 'admin'}}, 'db1', 'glob').get_data('db1')",
                ">>> rm.__opts__['roster_defaults']",
            ],
            "expected_behavior": "{'user': 'root'}",
            "actual_behavior": "{'user': 'admin', 'host': '10.0.0.2'}",
        },
        "pr": {
            "title": "Do not modify roster_defaults in get_data()",
            "description": "Work on a copy of the defaults for each host.",
        },
    },
    # ------------------------------------------------------------------ C149
    {
        "cid": "C149",
        "family": "salt.utils.datastructures::DefaultOrderedDict.__missing__",
        "source_file": "salt/utils/datastructures.py",
        "symbol": "DefaultOrderedDict.__missing__",
        "context_symbols": ["DefaultOrderedDict.__missing__"],
        "mutation_type": "missing_statement",
        "find": "        self[key] = value = self.default_factory()\n",
        "replace": "        value = self.default_factory()\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \[\] == \[1\]$",
        "regression_tests": ["test_regression_default_value_is_stored"],
        "preservation_tests": ["test_preservation_existing_keys_and_no_factory"],
        "test_source": HDR + '''
import pytest

from salt.utils.datastructures import DefaultOrderedDict


def test_regression_default_value_is_stored():
    d = DefaultOrderedDict(list)
    d["a"].append(1)
    assert d["a"] == [1]


def test_preservation_existing_keys_and_no_factory():
    d = DefaultOrderedDict(list, [("x", [9])])
    assert d["x"] == [9]
    assert d["y"] == []
    with pytest.raises(KeyError):
        DefaultOrderedDict()["missing"]
''',
        "issue": {
            "title": "DefaultOrderedDict loses values added to a missing key",
            "description": (
                "`salt.utils.datastructures.DefaultOrderedDict(list)` should behave "
                "like `collections.defaultdict`. `d['a'].append(1)` has no lasting "
                "effect: `d['a']` is empty again afterwards and `'a'` is not in the "
                "dict. Existing keys and the KeyError without a factory work."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.datastructures import DefaultOrderedDict",
                ">>> d = DefaultOrderedDict(list)",
                ">>> d['a'].append(1)",
                ">>> d['a']",
            ],
            "expected_behavior": "[1]",
            "actual_behavior": "[]",
        },
        "pr": {
            "title": "Store the default value for missing keys",
            "description": "Insert the factory's value into the dict before returning it.",
        },
    },
    # ------------------------------------------------------------------ C150
    {
        "cid": "C150",
        "family": "salt.utils.datastructures::DefaultOrderedDict.__deepcopy__",
        "source_file": "salt/utils/datastructures.py",
        "symbol": "DefaultOrderedDict.__deepcopy__",
        "context_symbols": ["DefaultOrderedDict.__deepcopy__"],
        "mutation_type": "missing_copy",
        "find": "            copy.deepcopy(list(self.items()), memo),\n",
        "replace": "            list(self.items()),\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \[1, 2\] == \[1\]$",
        "regression_tests": ["test_regression_deepcopy_is_independent"],
        "preservation_tests": ["test_preservation_copy_keeps_factory_and_items"],
        "test_source": HDR + '''
import copy

from salt.utils.datastructures import DefaultOrderedDict


def test_regression_deepcopy_is_independent():
    d = DefaultOrderedDict(list, [("a", [1])])
    c = copy.deepcopy(d)
    c["a"].append(2)
    assert d["a"] == [1]


def test_preservation_copy_keeps_factory_and_items():
    d = DefaultOrderedDict(list, [("a", [1]), ("b", [2])])
    c = copy.deepcopy(d)
    assert list(c.items()) == [("a", [1]), ("b", [2])]
    assert c.default_factory is list
    assert c["new"] == []
''',
        "issue": {
            "title": "deepcopy of a DefaultOrderedDict shares its values",
            "description": (
                "`copy.deepcopy()` of a `salt.utils.datastructures.DefaultOrderedDict` "
                "returns a dict whose list values are the same objects as in the "
                "original, so appending to the copy changes the original. Keys, "
                "order and the default factory are copied correctly."
            ),
            "steps_to_reproduce": [
                ">>> import copy",
                ">>> from salt.utils.datastructures import DefaultOrderedDict",
                ">>> d = DefaultOrderedDict(list, [('a', [1])])",
                ">>> copy.deepcopy(d)['a'].append(2)",
                ">>> d['a']",
            ],
            "expected_behavior": "[1]",
            "actual_behavior": "[1, 2]",
        },
        "pr": {
            "title": "Deep-copy values in DefaultOrderedDict.__deepcopy__",
            "description": "Copy the items recursively, passing the memo.",
        },
    },
]
