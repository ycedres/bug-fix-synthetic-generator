"""Batch 29: C281-C290 (salt/states and salt/utils helpers)."""

from generator.candidate_batches import HDR

CANDIDATES = [
    # ------------------------------------------------------------------ C281
    {
        "cid": "C281",
        "family": "salt.states.probes::_expand_probes",
        "source_file": "salt/states/probes.py",
        "symbol": "_expand_probes",
        "context_symbols": ["_expand_probes"],
        "mutation_type": "wrong_variable",
        "find": "                test_defaults\n",
        "replace": "                probe_defaults\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 10 == 15$",
        "regression_tests": ["test_regression_test_defaults_win"],
        "preservation_tests": ["test_preservation_probe_and_general_defaults"],
        "test_source": HDR + '''
from salt.states.probes import _expand_probes


def test_regression_test_defaults_win():
    probes = {"dns": {"defaults": {"probe_count": 10},
                      "t1": {"defaults": {"probe_count": 15}, "target": "192.0.2.53"}}}
    ret = _expand_probes(probes, {"probe_count": 5})
    assert ret["dns"]["t1"]["probe_count"] == 15


def test_preservation_probe_and_general_defaults():
    probes = {"dns": {"defaults": {"probe_count": 10}, "t1": {"target": "192.0.2.53"}}}
    assert _expand_probes(probes, {"probe_count": 5, "test_interval": 3}) == {
        "dns": {"t1": {"probe_count": 10, "test_interval": 3, "target": "192.0.2.53"}}
    }
''',
        "issue": {
            "title": "probes.managed ignores per-test defaults",
            "description": (
                "`salt.states.probes._expand_probes()` merges general, per-probe "
                "and per-test defaults; the most specific level should take "
                "precedence. A `probe_count` set in a test's own `defaults` is "
                "replaced by the per-probe value (10 instead of 15). General and "
                "per-probe defaults are applied correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.probes import _expand_probes",
                ">>> probes = {'dns': {'defaults': {'probe_count': 10}, 't1': {'defaults': {'probe_count': 15}, 'target': '192.0.2.53'}}}",
                ">>> _expand_probes(probes, {'probe_count': 5})['dns']['t1']['probe_count']",
            ],
            "expected_behavior": "15",
            "actual_behavior": "10",
        },
        "pr": {
            "title": "Apply per-test defaults in _expand_probes()",
            "description": "Merge the test's own defaults after the probe's.",
        },
    },
    # ------------------------------------------------------------------ C282
    {
        "cid": "C282",
        "family": "salt.states.grafana4_dashboard::_ensure_panel_ids",
        "source_file": "salt/states/grafana4_dashboard.py",
        "symbol": "_ensure_panel_ids",
        "context_symbols": ["_ensure_panel_ids"],
        "mutation_type": "wrong_nesting",
        "find": "            panel_id += 1\n",
        "replace": "        panel_id += 1\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \[1, 1\] == \[1, 2\]$",
        "regression_tests": ["test_regression_ids_unique_within_row"],
        "preservation_tests": ["test_preservation_one_panel_per_row"],
        "test_source": HDR + '''
from salt.states.grafana4_dashboard import _ensure_panel_ids


def test_regression_ids_unique_within_row():
    dash = {"rows": [{"panels": [{"title": "cpu"}, {"title": "mem"}]}]}
    _ensure_panel_ids(dash)
    assert [p["id"] for p in dash["rows"][0]["panels"]] == [1, 2]


def test_preservation_one_panel_per_row():
    dash = {"rows": [{"panels": [{"title": "cpu"}]}, {"panels": [{"title": "mem"}]}]}
    _ensure_panel_ids(dash)
    assert [r["panels"][0]["id"] for r in dash["rows"]] == [1, 2]
    _ensure_panel_ids({})
''',
        "issue": {
            "title": "grafana4_dashboard gives panels in one row the same id",
            "description": (
                "`salt.states.grafana4_dashboard._ensure_panel_ids()` should give "
                "each panel an auto-incrementing id. Panels in the same row all "
                "get the same id, so Grafana shows only one of them. Dashboards "
                "with one panel per row get distinct ids."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.grafana4_dashboard import _ensure_panel_ids",
                ">>> d = {'rows': [{'panels': [{'title': 'cpu'}, {'title': 'mem'}]}]}",
                ">>> _ensure_panel_ids(d); [p['id'] for p in d['rows'][0]['panels']]",
            ],
            "expected_behavior": "[1, 2]",
            "actual_behavior": "[1, 1]",
        },
        "pr": {
            "title": "Increment the panel id for each panel",
            "description": "Count panels, not rows.",
        },
    },
    # ------------------------------------------------------------------ C283
    {
        "cid": "C283",
        "family": "salt.states.grafana4_dashboard::_stripped",
        "source_file": "salt/states/grafana4_dashboard.py",
        "symbol": "_stripped",
        "context_symbols": ["_stripped"],
        "mutation_type": "weakened_condition",
        "find": "        if v:\n",
        "replace": "        if v is not None:\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \{'description': '', 'title': 'web', 'version': 0\} == \{'title': 'web'\}$",
        "regression_tests": ["test_regression_empty_values_removed"],
        "preservation_tests": ["test_preservation_none_and_truthy"],
        "test_source": HDR + '''
from salt.states.grafana4_dashboard import _stripped


def test_regression_empty_values_removed():
    assert _stripped({"description": "", "title": "web", "version": 0}) == {"title": "web"}


def test_preservation_none_and_truthy():
    assert _stripped({"title": "web", "folder": None, "tags": ["a"]}) == {"title": "web", "tags": ["a"]}
''',
        "issue": {
            "title": "grafana4_dashboard keeps empty strings and zeros when stripping",
            "description": (
                "`salt.states.grafana4_dashboard._stripped()` should drop falsey "
                "entries before dashboards are compared. Empty strings and 0 are "
                "kept, so a dashboard with `description: ''` is reported as "
                "changed against one without a description. None values are "
                "dropped and other values are kept, as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.grafana4_dashboard import _stripped",
                ">>> _stripped({'description': '', 'title': 'web', 'version': 0})",
            ],
            "expected_behavior": "{'title': 'web'}",
            "actual_behavior": "{'description': '', 'title': 'web', 'version': 0}",
        },
        "pr": {
            "title": "Strip all falsey entries in _stripped()",
            "description": "Drop empty and zero values, not only None.",
        },
    },
    # ------------------------------------------------------------------ C284
    {
        "cid": "C284",
        "family": "salt.states.kmod::_append_comment",
        "source_file": "salt/states/kmod.py",
        "symbol": "_append_comment",
        "context_symbols": ["_append_comment"],
        "mutation_type": "missing_normalization",
        "find": '        ret["comment"] = ret["comment"].rstrip() + "\\n" + comment\n',
        "replace": '        ret["comment"] = ret["comment"] + "\\n" + comment\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert 'Loaded kernel module bonding\\n\\nPersisted' == 'Loaded kernel module bonding\\nPersisted'$",
        "regression_tests": ["test_regression_no_blank_line"],
        "preservation_tests": ["test_preservation_empty_and_plain"],
        "test_source": HDR + '''
from salt.states.kmod import _append_comment


def test_regression_no_blank_line():
    ret = _append_comment({"comment": "Loaded kernel module bonding\\n"}, "Persisted")
    assert ret["comment"] == "Loaded kernel module bonding\\nPersisted"


def test_preservation_empty_and_plain():
    assert _append_comment({"comment": ""}, "Persisted")["comment"] == "Persisted"
    assert _append_comment({"comment": "Loaded"}, "Persisted")["comment"] == "Loaded\\nPersisted"
''',
        "issue": {
            "title": "kmod.present comments contain blank lines",
            "description": (
                "`salt.states.kmod._append_comment()` appends a line to the state "
                "comment. When the existing comment ends with a newline, the "
                "result contains an empty line: "
                "`'Loaded kernel module bonding\\n\\nPersisted'`. Comments without "
                "a trailing newline, and empty comments, are handled correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.kmod import _append_comment",
                ">>> _append_comment({'comment': 'Loaded kernel module bonding\\n'}, 'Persisted')['comment']",
            ],
            "expected_behavior": "'Loaded kernel module bonding\\nPersisted'",
            "actual_behavior": "'Loaded kernel module bonding\\n\\nPersisted'",
        },
        "pr": {
            "title": "Avoid blank lines in kmod comments",
            "description": "Remove trailing whitespace before appending.",
        },
    },
    # ------------------------------------------------------------------ C285
    {
        "cid": "C285",
        "family": "salt.states.panos::_build_members",
        "source_file": "salt/states/panos.py",
        "symbol": "_build_members",
        "context_symbols": ["_build_members"],
        "mutation_type": "wrong_condition",
        "find": '        if anycheck and "any" in members:\n',
        "replace": '        if anycheck and members == ["any"]:\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert '<member>10\.0\.0\.0/8</member><member>any</member>' == '<member>any</member>'$",
        "regression_tests": ["test_regression_any_among_members"],
        "preservation_tests": ["test_preservation_other_cases"],
        "test_source": HDR + '''
from salt.states.panos import _build_members


def test_regression_any_among_members():
    assert _build_members(["10.0.0.0/8", "any"], anycheck=True) == "<member>any</member>"


def test_preservation_other_cases():
    assert _build_members(["any"], anycheck=True) == "<member>any</member>"
    assert _build_members(["a", "any"]) == "<member>a</member><member>any</member>"
    assert _build_members("web") == "<member>web</member>"
''',
        "issue": {
            "title": "panos security rules keep other members next to 'any'",
            "description": (
                "With `anycheck=True`, `salt.states.panos._build_members()` should "
                "reduce a member list that contains `any` to a single `any` member, "
                "as the comment in the function says. For "
                "`['10.0.0.0/8', 'any']` both members are emitted, and the "
                "firewall rejects the rule. A list that is only `['any']`, lists "
                "without anycheck and single values work."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.panos import _build_members",
                ">>> _build_members(['10.0.0.0/8', 'any'], anycheck=True)",
            ],
            "expected_behavior": "'<member>any</member>'",
            "actual_behavior": "'<member>10.0.0.0/8</member><member>any</member>'",
        },
        "pr": {
            "title": "Collapse member lists containing 'any'",
            "description": "Check for 'any' anywhere in the list.",
        },
    },
    # ------------------------------------------------------------------ C286
    {
        "cid": "C286",
        "family": "salt.states.reg::_parse_key",
        "source_file": "salt/states/reg.py",
        "symbol": "_parse_key",
        "context_symbols": ["_parse_key"],
        "mutation_type": "wrong_index",
        "find": "    hive = splt.pop(0)\n",
        "replace": "    hive = splt.pop()\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \('Salt', 'HKLM\\\\SOFTWARE'\) == \('HKLM', 'SOFTWARE\\\\Salt'\)$",
        "regression_tests": ["test_regression_hive_first"],
        "preservation_tests": ["test_preservation_hive_only"],
        "test_source": HDR + '''
from salt.states.reg import _parse_key


def test_regression_hive_first():
    assert _parse_key("HKLM\\\\SOFTWARE\\\\Salt") == ("HKLM", "SOFTWARE\\\\Salt")


def test_preservation_hive_only():
    assert _parse_key("HKCU") == ("HKCU", "")
''',
        "issue": {
            "title": "reg.present splits the hive from the wrong end of the key",
            "description": (
                "`salt.states.reg._parse_key('HKLM\\\\SOFTWARE\\\\Salt')` returns "
                "`('Salt', 'HKLM\\\\SOFTWARE')`: the last component is taken as "
                "the hive. The hive is the first component. A key that is only a "
                "hive is split correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.reg import _parse_key",
                ">>> _parse_key('HKLM\\\\SOFTWARE\\\\Salt')",
            ],
            "expected_behavior": "('HKLM', 'SOFTWARE\\\\Salt')",
            "actual_behavior": "('Salt', 'HKLM\\\\SOFTWARE')",
        },
        "pr": {
            "title": "Take the registry hive from the start of the key",
            "description": "Pop the first component.",
        },
    },
    # ------------------------------------------------------------------ C287
    {
        "cid": "C287",
        "family": "salt.utils.thin::_is_shareable",
        "source_file": "salt/utils/thin.py",
        "symbol": "_is_shareable",
        "context_symbols": ["_is_shareable"],
        "mutation_type": "missing_normalization",
        "find": "    return os.path.basename(mod) in shareable\n",
        "replace": "    return mod in shareable\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert False is True$",
        "regression_tests": ["test_regression_module_path"],
        "preservation_tests": ["test_preservation_names"],
        "test_source": HDR + '''
from salt.utils.thin import _is_shareable


def test_regression_module_path():
    result = _is_shareable("/usr/lib/python3/site-packages/jinja2")
    assert result is True


def test_preservation_names():
    assert _is_shareable("msgpack") is True
    assert _is_shareable("/usr/lib/python3/site-packages/yaml") is False
''',
        "issue": {
            "title": "salt-ssh thin does not share jinja2 given as a path",
            "description": (
                "`salt.utils.thin._is_shareable('/usr/lib/python3/site-packages/jinja2')` "
                "returns False, although jinja2 is one of the modules that can be "
                "shared between Python versions. Bare module names are classified "
                "correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.thin import _is_shareable",
                ">>> _is_shareable('/usr/lib/python3/site-packages/jinja2')",
            ],
            "expected_behavior": "True",
            "actual_behavior": "False",
        },
        "pr": {
            "title": "Compare the module name in _is_shareable()",
            "description": "Module paths are accepted as well as names.",
        },
    },
    # ------------------------------------------------------------------ C288
    {
        "cid": "C288",
        "family": "salt.states.smartos::_is_uuid",
        "source_file": "salt/states/smartos.py",
        "symbol": "_is_uuid",
        "context_symbols": ["_is_uuid"],
        "mutation_type": "missing_guard",
        "find": '    if uuid and list(len(x) for x in uuid.split("-")) == [8, 4, 4, 4, 12]:\n',
        "replace": '    if list(len(x) for x in uuid.split("-")) == [8, 4, 4, 4, 12]:\n',
        "expected_failure": r"AttributeError: 'NoneType' object has no attribute 'split'",
        "regression_tests": ["test_regression_none"],
        "preservation_tests": ["test_preservation_strings"],
        "test_source": HDR + '''
from salt.states.smartos import _is_uuid


def test_regression_none():
    assert _is_uuid(None) is False


def test_preservation_strings():
    assert _is_uuid("e69a0918-055d-11e5-8912-e3ceb6df4cf8") is True
    assert _is_uuid("plexinc/pms-docker:plexpass") is False
    assert _is_uuid("") is False
''',
        "issue": {
            "title": "smartos states crash when no image uuid is given",
            "description": (
                "`salt.states.smartos._is_uuid(None)` raises `AttributeError: "
                "'NoneType' object has no attribute 'split'` instead of returning "
                "False, so a vm definition without an image fails with a traceback. "
                "Valid uuids, docker names and empty strings are classified "
                "correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.smartos import _is_uuid",
                ">>> _is_uuid(None)",
            ],
            "expected_behavior": "False",
            "actual_behavior": "AttributeError: 'NoneType' object has no attribute 'split'",
        },
        "pr": {
            "title": "Return False for a missing uuid",
            "description": "Check the value before splitting it.",
        },
    },
    # ------------------------------------------------------------------ C289
    {
        "cid": "C289",
        "family": "salt.states.module::_get_dict_result",
        "source_file": "salt/states/module.py",
        "symbol": "_get_dict_result",
        "context_symbols": ["_get_dict_result"],
        "mutation_type": "missing_statement",
        "max_changed_lines": 2,
        "find": "            if ret is False:\n                break\n",
        "replace": "",
        "expected_failure": r"^E\s+(AssertionError: )?assert True is False$",
        "regression_tests": ["test_regression_later_success_does_not_hide_failure"],
        "preservation_tests": ["test_preservation_simple_cases"],
        "test_source": HDR + '''
from salt.states.module import _get_dict_result


def test_regression_later_success_does_not_hide_failure():
    result = _get_dict_result({"first": {"result": False}, "second": {"result": True}})
    assert result is False


def test_preservation_simple_cases():
    assert _get_dict_result({"retcode": 1}) is False
    assert _get_dict_result({"first": {"result": True}}) is True
    assert _get_dict_result({"first": {"result": True}, "second": {"result": False}}) is False
''',
        "issue": {
            "title": "module.run reports success when an earlier nested result failed",
            "description": (
                "`salt.states.module._get_dict_result()` decides whether a function "
                "result means failure. For `{'first': {'result': False}, "
                "'second': {'result': True}}` it returns True: the failure in the "
                "first entry is hidden by the success of the second. When the "
                "failing entry comes last, or the failure is at the top level, "
                "False is returned."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.module import _get_dict_result",
                ">>> _get_dict_result({'first': {'result': False}, 'second': {'result': True}})",
            ],
            "expected_behavior": "False",
            "actual_behavior": "True",
        },
        "pr": {
            "title": "Stop at the first nested failure in _get_dict_result()",
            "description": "A later success must not overwrite an earlier failure.",
        },
    },
    # ------------------------------------------------------------------ C290
    {
        "cid": "C290",
        "family": "salt.states.heat::_parse_template",
        "source_file": "salt/states/heat.py",
        "symbol": "_parse_template",
        "context_symbols": ["_parse_template"],
        "mutation_type": "missing_case",
        "find": '        or "heat_template_version" in tpl\n',
        "replace": "",
        "expected_failure": r"ValueError: Template format version not found\.",
        "regression_tests": ["test_regression_hot_template"],
        "preservation_tests": ["test_preservation_other_formats"],
        "test_source": HDR + '''
import pytest

from salt.states.heat import _parse_template


def test_regression_hot_template():
    tpl = _parse_template("heat_template_version: 2018-08-31\\nresources: {}\\n")
    assert "resources" in tpl


def test_preservation_other_formats():
    assert _parse_template('{"AWSTemplateFormatVersion": "2010-09-09"}') == {"AWSTemplateFormatVersion": "2010-09-09"}
    with pytest.raises(ValueError):
        _parse_template("resources: {}\\n")
''',
        "issue": {
            "title": "heat.deployed rejects HOT templates",
            "description": (
                "`salt.states.heat._parse_template()` raises `ValueError: Template "
                "format version not found.` for a native Heat (HOT) template that "
                "starts with `heat_template_version: 2018-08-31`. CFN-style "
                "templates are accepted, and templates without any version key "
                "are rejected as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.heat import _parse_template",
                ">>> _parse_template('heat_template_version: 2018-08-31\\nresources: {}\\n')",
            ],
            "expected_behavior": "{'heat_template_version': ..., 'resources': {}}",
            "actual_behavior": "ValueError: Template format version not found.",
        },
        "pr": {
            "title": "Recognise HOT templates in heat._parse_template()",
            "description": "Accept the HOT version key.",
        },
    },
]
