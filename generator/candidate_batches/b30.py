"""Batch 30: C291-C300 (salt/states helpers; two second mutations)."""

from generator.candidate_batches import HDR

CANDIDATES = [
    # ------------------------------------------------------------------ C291
    {
        "cid": "C291",
        "family": "salt.states.idem::_get_refs",
        "source_file": "salt/states/idem.py",
        "symbol": "_get_refs",
        "context_symbols": ["_get_refs"],
        "mutation_type": "wrong_attribute",
        "find": '            ref = str(path.stem if path.suffix == ".sls" else path.name)\n',
        "replace": "            ref = str(path.name)\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \['web\.sls'\] == \['web'\]$",
        "regression_tests": ["test_regression_sls_suffix_removed"],
        "preservation_tests": ["test_preservation_other_refs"],
        "test_source": HDR + '''
from salt.states.idem import _get_refs


def test_regression_sls_suffix_removed(tmp_path):
    sls = tmp_path / "web.sls"
    sls.write_text("{}")
    sources, refs = _get_refs([str(sls)], None)
    assert refs == ["web"]


def test_preservation_other_refs(tmp_path):
    other = tmp_path / "web.yaml"
    other.write_text("{}")
    sources, refs = _get_refs([str(other), "my.state"], "/srv/idem")
    assert refs == ["web.yaml", "my.state"]
    assert sources == ["file:///srv/idem", f"file://{tmp_path}"]
''',
        "issue": {
            "title": "idem.state references .sls files with their extension",
            "description": (
                "`salt.states.idem._get_refs()` turns sls file paths into "
                "references. For `/srv/idem/web.sls` the reference is `web.sls`, "
                "which idem cannot resolve; it should be `web`. Files with other "
                "extensions and plain references are passed through, and the "
                "source directories are collected correctly."
            ),
            "steps_to_reproduce": [
                "Create an existing file `/tmp/x/web.sls`.",
                ">>> from salt.states.idem import _get_refs",
                ">>> _get_refs(['/tmp/x/web.sls'], None)[1]",
            ],
            "expected_behavior": "['web']",
            "actual_behavior": "['web.sls']",
        },
        "pr": {
            "title": "Drop the .sls extension from idem references",
            "description": "Reference sls files by their stem.",
        },
    },
    # ------------------------------------------------------------------ C292
    {
        "cid": "C292",
        "family": "salt.states.dvs::_get_changes_from_diff_dict",
        "source_file": "salt/states/dvs.py",
        "symbol": "_get_changes_from_diff_dict",
        "context_symbols": ["_get_changes_from_diff_dict"],
        "mutation_type": "missing_conversion",
        "find": '                from_str = "\'{}\'".format(", ".join(diff_dict[p]["val1"]))\n',
        "replace": '                from_str = "\'{}\'".format(diff_dict[p]["val1"])\n',
        "expected_failure": r"""^E\s+(AssertionError: )?assert \["vlans from '\['10', '20'\]' to '30'"\] == \["vlans from '10, 20' to '30'"\]$""",
        "regression_tests": ["test_regression_list_old_value"],
        "preservation_tests": ["test_preservation_strings_and_nesting"],
        "test_source": HDR + '''
from salt.states.dvs import _get_changes_from_diff_dict


def test_regression_list_old_value():
    diff = {"vlans": {"val1": ["10", "20"], "val2": ["30"]}}
    assert _get_changes_from_diff_dict(diff) == ["vlans from '10, 20' to '30'"]


def test_preservation_strings_and_nesting():
    diff = {"uplink": {"mtu": {"val1": 1500, "val2": 9000}, "name": {"val1": "a", "val2": "b"}}}
    assert _get_changes_from_diff_dict(diff) == ["uplink:", "\\tmtu from 1500 to 9000", "\\tname from 'a' to 'b'"]
''',
        "issue": {
            "title": "dvs state comments show old list values as Python lists",
            "description": (
                "`salt.states.dvs._get_changes_from_diff_dict()` formats the "
                "changes of a distributed switch. When the old value is a list, "
                "it is shown as `'['10', '20']'` instead of `'10, 20'`, while the "
                "new value is formatted correctly. Strings, numbers and nested "
                "dicts are formatted correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.dvs import _get_changes_from_diff_dict",
                ">>> _get_changes_from_diff_dict({'vlans': {'val1': ['10', '20'], 'val2': ['30']}})",
            ],
            "expected_behavior": "[\"vlans from '10, 20' to '30'\"]",
            "actual_behavior": "[\"vlans from '['10', '20']' to '30'\"]",
        },
        "pr": {
            "title": "Format old list values like new ones",
            "description": "Join list items for the old value too.",
        },
    },
    # ------------------------------------------------------------------ C293
    {
        "cid": "C293",
        "family": "salt.states.restconf::_compare_changes",
        "source_file": "salt/states/restconf.py",
        "symbol": "_compare_changes",
        "context_symbols": ["_compare_changes"],
        "mutation_type": "wrong_order",
        "find": '    diffout = difflib.unified_diff(old, new, fromfile="before", tofile="after")\n',
        "replace": '    diffout = difflib.unified_diff(new, old, fromfile="before", tofile="after")\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert '\+ mtu: 9000' in ",
        "regression_tests": ["test_regression_new_value_is_added_line"],
        "preservation_tests": ["test_preservation_no_changes"],
        "test_source": HDR + '''
from salt.states.restconf import _compare_changes


def test_regression_new_value_is_added_line():
    diff = _compare_changes({"mtu": 1500}, {"mtu": 9000}).splitlines()
    assert "+ mtu: 9000" in diff
    assert "- mtu: 1500" in diff


def test_preservation_no_changes():
    assert _compare_changes({"mtu": 1500}, {"mtu": 1500}) == ""
''',
        "issue": {
            "title": "restconf.config_manage shows the diff the wrong way round",
            "description": (
                "`salt.states.restconf._compare_changes({'mtu': 1500}, {'mtu': 9000})` "
                "produces a diff in which `mtu: 1500` is the added line and "
                "`mtu: 9000` the removed one, although the headers say `before` "
                "and `after`. Identical data gives an empty diff as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.restconf import _compare_changes",
                ">>> print(_compare_changes({'mtu': 1500}, {'mtu': 9000}))",
            ],
            "expected_behavior": "'- mtu: 1500' and '+ mtu: 9000'",
            "actual_behavior": "'- mtu: 9000' and '+ mtu: 1500'",
        },
        "pr": {
            "title": "Diff old against new in _compare_changes()",
            "description": "Pass the arguments to unified_diff in order.",
        },
    },
    # ------------------------------------------------------------------ C294
    {
        "cid": "C294",
        "family": "salt.states.module::_get_dict_result",
        "source_file": "salt/states/module.py",
        "symbol": "_get_dict_result",
        "context_symbols": ["_get_dict_result"],
        "mutation_type": "wrong_operator",
        "find": '        if (key == "result" and val is False) or (key == "retcode" and val != 0):\n',
        "replace": '        if (key == "result" and val is False) or (key == "retcode" and val > 0):\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert True is False$",
        "regression_tests": ["test_regression_negative_retcode"],
        "preservation_tests": ["test_preservation_zero_and_positive"],
        "test_source": HDR + '''
from salt.states.module import _get_dict_result


def test_regression_negative_retcode():
    result = _get_dict_result({"retcode": -9})
    assert result is False


def test_preservation_zero_and_positive():
    assert _get_dict_result({"retcode": 0}) is True
    assert _get_dict_result({"retcode": 2}) is False
    assert _get_dict_result({"result": False}) is False
''',
        "issue": {
            "title": "module.run treats a negative retcode as success",
            "description": (
                "A process killed by a signal has a negative return code, for "
                "example -9. `salt.states.module._get_dict_result({'retcode': -9})` "
                "returns True, so `module.run` reports success. Return code 0 is "
                "success and positive codes are failures, as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.module import _get_dict_result",
                ">>> _get_dict_result({'retcode': -9})",
            ],
            "expected_behavior": "False",
            "actual_behavior": "True",
        },
        "pr": {
            "title": "Treat any non-zero retcode as failure",
            "description": "Negative return codes are failures too.",
        },
    },
    # ------------------------------------------------------------------ C295
    {
        "cid": "C295",
        "family": "salt.states.heat::_parse_template",
        "source_file": "salt/states/heat.py",
        "symbol": "_parse_template",
        "context_symbols": ["_parse_template"],
        "mutation_type": "missing_statement",
        "find": "                tpl = {}\n",
        "replace": "                pass\n",
        "expected_failure": r"TypeError: argument of type 'NoneType' is not iterable",
        "regression_tests": ["test_regression_empty_template"],
        "preservation_tests": ["test_preservation_valid_template"],
        "test_source": HDR + '''
import pytest

from salt.states.heat import _parse_template


def test_regression_empty_template():
    with pytest.raises(ValueError, match="Template format version not found"):
        _parse_template("  \\n")


def test_preservation_valid_template():
    tpl = _parse_template("heat_template_version: 2018-08-31\\nresources: {}\\n")
    assert tpl["resources"] == {}
''',
        "issue": {
            "title": "heat.deployed crashes on an empty template",
            "description": (
                "`salt.states.heat._parse_template('  \\n')` raises "
                "`TypeError: argument of type 'NoneType' is not iterable` instead "
                "of the usual `ValueError: Template format version not found.`, "
                "so the state fails with a traceback rather than a clear message. "
                "Valid templates are parsed correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.heat import _parse_template",
                ">>> _parse_template('  \\n')",
            ],
            "expected_behavior": "ValueError: Template format version not found.",
            "actual_behavior": "TypeError: argument of type 'NoneType' is not iterable",
        },
        "pr": {
            "title": "Handle empty heat templates",
            "description": "An empty YAML document parses to None.",
        },
    },
    # ------------------------------------------------------------------ C296
    {
        "cid": "C296",
        "family": "salt.states.panos::_build_members",
        "source_file": "salt/states/panos.py",
        "symbol": "_build_members",
        "context_symbols": ["_build_members"],
        "mutation_type": "wrong_assignment",
        "find": '            response += f"<member>{m}</member>"\n',
        "replace": '            response = f"<member>{m}</member>"\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert '<member>tcp-8443</member>' == '<member>tcp-443</member><member>tcp-8443</member>'$",
        "regression_tests": ["test_regression_all_members"],
        "preservation_tests": ["test_preservation_single_member"],
        "test_source": HDR + '''
from salt.states.panos import _build_members


def test_regression_all_members():
    assert _build_members(["tcp-443", "tcp-8443"]) == "<member>tcp-443</member><member>tcp-8443</member>"


def test_preservation_single_member():
    assert _build_members(["tcp-443"]) == "<member>tcp-443</member>"
    assert _build_members("tcp-443") == "<member>tcp-443</member>"
    assert _build_members(["x", "any"], anycheck=True) == "<member>any</member>"
''',
        "issue": {
            "title": "panos rules keep only the last member of a list",
            "description": (
                "`salt.states.panos._build_members(['tcp-443', 'tcp-8443'])` returns "
                "`<member>tcp-8443</member>`, so a security rule configured with "
                "two services is pushed with only the second. Single members and "
                "the `any` shortcut work."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.panos import _build_members",
                ">>> _build_members(['tcp-443', 'tcp-8443'])",
            ],
            "expected_behavior": "'<member>tcp-443</member><member>tcp-8443</member>'",
            "actual_behavior": "'<member>tcp-8443</member>'",
        },
        "pr": {
            "title": "Emit every member in _build_members()",
            "description": "Accumulate the member elements.",
        },
    },
    # ------------------------------------------------------------------ C297
    {
        "cid": "C297",
        "family": "salt.states.pkgbuild::_get_missing_results",
        "source_file": "salt/states/pkgbuild.py",
        "symbol": "_get_missing_results",
        "context_symbols": ["_get_missing_results"],
        "mutation_type": "missing_statement",
        "find": "        present = set()\n",
        "replace": "",
        "expected_failure": r"UnboundLocalError: cannot access local variable 'present'|UnboundLocalError: local variable 'present' referenced before assignment",
        "regression_tests": ["test_regression_missing_dest_dir"],
        "preservation_tests": ["test_preservation_existing_dir"],
        "test_source": HDR + '''
from salt.states.pkgbuild import _get_missing_results


def test_regression_missing_dest_dir(tmp_path):
    missing = tmp_path / "does-not-exist"
    assert _get_missing_results(["b.rpm", "a.rpm"], str(missing)) == ["a.rpm", "b.rpm"]


def test_preservation_existing_dir(tmp_path):
    (tmp_path / "a.rpm").write_text("")
    assert _get_missing_results(["a.rpm", "b.rpm"], str(tmp_path)) == ["b.rpm"]
''',
        "issue": {
            "title": "pkgbuild.built fails when dest_dir does not exist yet",
            "description": (
                "`salt.states.pkgbuild._get_missing_results()` should report all "
                "results as missing when the destination directory does not exist "
                "(the first build). Instead it raises UnboundLocalError for "
                "`present`. With an existing directory, the missing files are "
                "reported correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.pkgbuild import _get_missing_results",
                ">>> _get_missing_results(['a.rpm'], '/nonexistent/dir')",
            ],
            "expected_behavior": "['a.rpm']",
            "actual_behavior": "UnboundLocalError (local variable 'present')",
        },
        "pr": {
            "title": "Treat a missing dest_dir as empty",
            "description": "Initialise the set of present files on error.",
        },
    },
    # ------------------------------------------------------------------ C298
    {
        "cid": "C298",
        "family": "salt.states.github::_member_violates_mfa",
        "source_file": "salt/states/github.py",
        "symbol": "_member_violates_mfa",
        "context_symbols": ["_member_violates_mfa"],
        "mutation_type": "wrong_operator",
        "find": "    return member.lower() in members_without_mfa and (mfa_deadline > enforce_mfa_from)\n",
        "replace": "    return member.lower() in members_without_mfa and (mfa_deadline < enforce_mfa_from)\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert False is True$",
        "regression_tests": ["test_regression_member_past_deadline"],
        "preservation_tests": ["test_preservation_exempt_and_compliant"],
        "test_source": HDR + '''
import datetime

from salt.states.github import _member_violates_mfa

DEADLINE = datetime.datetime(2024, 1, 1)


def test_regression_member_past_deadline():
    result = _member_violates_mfa("Octo", {}, DEADLINE, {"octo"})
    assert result is True


def test_preservation_exempt_and_compliant():
    assert _member_violates_mfa("octo", {"mfa_exempt": True}, DEADLINE, {"octo"}) is False
    assert _member_violates_mfa("hubot", {}, DEADLINE, {"octo"}) is False
''',
        "issue": {
            "title": "github.team_present does not flag members without MFA",
            "description": (
                "`salt.states.github._member_violates_mfa()` should return True "
                "for a member who has no MFA when MFA enforcement for them started "
                "before the deadline (by default it starts in 1970). For such a "
                "member it returns False, so they are not removed. Exempt "
                "members and members with MFA are handled correctly."
            ),
            "steps_to_reproduce": [
                ">>> import datetime",
                ">>> from salt.states.github import _member_violates_mfa",
                ">>> _member_violates_mfa('Octo', {}, datetime.datetime(2024, 1, 1), {'octo'})",
            ],
            "expected_behavior": "True",
            "actual_behavior": "False",
        },
        "pr": {
            "title": "Fix the deadline comparison in _member_violates_mfa()",
            "description": "Compare the deadline with the enforcement start correctly.",
        },
    },
    # ------------------------------------------------------------------ C299
    {
        "cid": "C299",
        "family": "salt.states.glassfish::_json_to_unicode",
        "source_file": "salt/states/glassfish.py",
        "symbol": "_json_to_unicode",
        "context_symbols": ["_json_to_unicode"],
        "mutation_type": "missing_recursion",
        "find": "                ret[key] = _json_to_unicode(value)\n",
        "replace": "                ret[key] = str(value).lower()\n",
        "expected_failure": r"""^E\s+(AssertionError: )?assert \{'properties': "\{'enabled': true\}"\} == \{'properties': \{'enabled': 'true'\}\}$""",
        "regression_tests": ["test_regression_nested_dict"],
        "preservation_tests": ["test_preservation_flat_values"],
        "test_source": HDR + '''
from salt.states.glassfish import _json_to_unicode


def test_regression_nested_dict():
    assert _json_to_unicode({"properties": {"enabled": True}}) == {"properties": {"enabled": "true"}}


def test_preservation_flat_values():
    assert _json_to_unicode({"enabled": True, "name": "jdbc/app", "size": 8}) == {
        "enabled": "true", "name": "jdbc/app", "size": "8",
    }
''',
        "issue": {
            "title": "glassfish states flatten nested properties into a string",
            "description": (
                "`salt.states.glassfish._json_to_unicode({'properties': {'enabled': True}})` "
                "returns `{'properties': \"{'enabled': true}\"}`: the nested dict "
                "becomes a single string, so nested settings are reported as "
                "changed. Flat values are converted correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.glassfish import _json_to_unicode",
                ">>> _json_to_unicode({'properties': {'enabled': True}})",
            ],
            "expected_behavior": "{'properties': {'enabled': 'true'}}",
            "actual_behavior": "{'properties': \"{'enabled': true}\"}",
        },
        "pr": {
            "title": "Convert nested dicts in _json_to_unicode()",
            "description": "Recurse into dict values.",
        },
    },
    # ------------------------------------------------------------------ C300
    {
        "cid": "C300",
        "family": "salt.states.chef::_has_changes",
        "source_file": "salt/states/chef.py",
        "symbol": "_has_changes",
        "context_symbols": ["_has_changes"],
        "mutation_type": "boundary_condition",
        "find": "    return int(regex.group(2)) > 0\n",
        "replace": "    return int(regex.group(2)) >= 0\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert True is False$",
        "regression_tests": ["test_regression_zero_updates"],
        "preservation_tests": ["test_preservation_updates"],
        "test_source": HDR + '''
from salt.states.chef import _has_changes


def test_regression_zero_updates():
    result = _has_changes("Starting Chef Infra Client\\nChef Infra Client finished, 0/12 resources updated in 05 seconds")
    assert result is False


def test_preservation_updates():
    assert _has_changes("Chef Infra Client finished, 3/12 resources updated in 05 seconds") is True
    assert _has_changes("Infra Phase complete, 1/4 resources updated in 2 seconds") is True
''',
        "issue": {
            "title": "chef.client reports changes when no resources were updated",
            "description": (
                "`salt.states.chef._has_changes()` reads the summary line of a "
                "chef run. For `Chef Infra Client finished, 0/12 resources "
                "updated` it returns True, so the state reports changes for a run "
                "that changed nothing. Runs that updated resources are detected "
                "correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.chef import _has_changes",
                ">>> _has_changes('Chef Infra Client finished, 0/12 resources updated in 05 seconds')",
            ],
            "expected_behavior": "False",
            "actual_behavior": "True",
        },
        "pr": {
            "title": "Report changes only when resources were updated",
            "description": "Zero updated resources means no changes.",
        },
    },
]
