"""Batch 26: C251-C260 (salt/modules parsers, utils.templates)."""

from generator.candidate_batches import HDR

CANDIDATES = [
    # ------------------------------------------------------------------ C251
    {
        "cid": "C251",
        "family": "salt.modules.glassfish::_clean_data",
        "source_file": "salt/modules/glassfish.py",
        "symbol": "_clean_data",
        "context_symbols": ["_clean_data"],
        "mutation_type": "wrong_call",
        "find": '        if key.startswith("__pub"):\n',
        "replace": '        if key.endswith("__pub"):\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert \{'__pub_fun': 'glassfish\.create_jdbc_datasource', 'name': 'jdbc/app'\} == \{'name': 'jdbc/app'\}$",
        "regression_tests": ["test_regression_pub_keys_removed"],
        "preservation_tests": ["test_preservation_plain_keys_kept"],
        "test_source": HDR + '''
from salt.modules.glassfish import _clean_data


def test_regression_pub_keys_removed():
    data = {"__pub_fun": "glassfish.create_jdbc_datasource", "name": "jdbc/app"}
    assert _clean_data(data) == {"name": "jdbc/app"}


def test_preservation_plain_keys_kept():
    assert _clean_data({"name": "jdbc/app", "pool": "p1"}) == {"name": "jdbc/app", "pool": "p1"}
''',
        "issue": {
            "title": "glassfish sends Salt's __pub_* kwargs to the REST API",
            "description": (
                "`salt.modules.glassfish._clean_data()` removes the `__pub_*` "
                "keyword arguments that Salt adds to module calls, as its docstring "
                "says. They are kept, so GlassFish receives parameters such as "
                "`__pub_fun` and rejects the request. Ordinary keys are kept as "
                "expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.glassfish import _clean_data",
                ">>> _clean_data({'__pub_fun': 'glassfish.create_jdbc_datasource', 'name': 'jdbc/app'})",
            ],
            "expected_behavior": "{'name': 'jdbc/app'}",
            "actual_behavior": "{'__pub_fun': 'glassfish.create_jdbc_datasource', 'name': 'jdbc/app'}",
        },
        "pr": {
            "title": "Drop __pub kwargs in glassfish._clean_data()",
            "description": "Match the prefix of Salt's publish kwargs.",
        },
    },
    # ------------------------------------------------------------------ C252
    {
        "cid": "C252",
        "family": "salt.modules.zonecfg::_clean_message",
        "source_file": "salt/modules/zonecfg.py",
        "symbol": "_clean_message",
        "context_symbols": ["_clean_message"],
        "mutation_type": "wrong_constant",
        "find": '    message = message.replace("zonecfg: ", "")\n',
        "replace": '    message = message.replace("zonecfg:", "")\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert ' invalid property' == 'invalid property'$",
        "regression_tests": ["test_regression_prefix_removed"],
        "preservation_tests": ["test_preservation_line_markers_and_plain"],
        "test_source": HDR + '''
from salt.modules.zonecfg import _clean_message


def test_regression_prefix_removed():
    assert _clean_message("zonecfg: invalid property") == "invalid property"


def test_preservation_line_markers_and_plain():
    assert _clean_message("On line 1:\\nsyntax error") == "syntax error"
    assert _clean_message("resource added") == "resource added"
''',
        "issue": {
            "title": "zonecfg error messages start with a space",
            "description": (
                "`salt.modules.zonecfg._clean_message('zonecfg: invalid property')` "
                "returns `' invalid property'`. The cleaned message should not keep "
                "the separator from the removed `zonecfg:` prefix. Messages without "
                "the prefix, and `On line` markers, are cleaned correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.zonecfg import _clean_message",
                ">>> _clean_message('zonecfg: invalid property')",
            ],
            "expected_behavior": "'invalid property'",
            "actual_behavior": "' invalid property'",
        },
        "pr": {
            "title": "Remove the complete zonecfg prefix",
            "description": "Include the space in the prefix that is removed.",
        },
    },
    # ------------------------------------------------------------------ C253
    {
        "cid": "C253",
        "family": "salt.modules.zonecfg::_parse_value",
        "source_file": "salt/modules/zonecfg.py",
        "symbol": "_parse_value",
        "context_symbols": ["_parse_value"],
        "mutation_type": "off_by_one",
        "find": "            return listparser.split(value[1:-1])[1::2]\n",
        "replace": "            return listparser.split(value[1:-1])[::2]\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \['', ',', ''\] == \['a', 'b'\]$",
        "regression_tests": ["test_regression_list_notation"],
        "preservation_tests": ["test_preservation_scalars_and_dicts"],
        "test_source": HDR + '''
from salt.modules.zonecfg import _parse_value


def test_regression_list_notation():
    assert _parse_value("[a,b]") == ["a", "b"]


def test_preservation_scalars_and_dicts():
    assert _parse_value(True) == "true"
    assert _parse_value("42") == 42
    assert _parse_value("false") is False
    assert _parse_value("(name=net0,mtu=1500)") == {"name": "net0", "mtu": 1500}
''',
        "issue": {
            "title": "zonecfg list values parse to separators",
            "description": (
                "`salt.modules.zonecfg._parse_value('[a,b]')` returns "
                "`['', ',', '']` instead of the list items, so zone properties "
                "such as `ip-type` lists are compared incorrectly and states keep "
                "reporting changes. Scalars, booleans and the `(key=value,...)` "
                "notation are parsed correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.zonecfg import _parse_value",
                ">>> _parse_value('[a,b]')",
            ],
            "expected_behavior": "['a', 'b']",
            "actual_behavior": "['', ',', '']",
        },
        "pr": {
            "title": "Return the items of zonecfg list values",
            "description": "Take the captured items, not the separators.",
        },
    },
    # ------------------------------------------------------------------ C254
    {
        "cid": "C254",
        "family": "salt.modules.github::_format_pr",
        "source_file": "salt/modules/github.py",
        "symbol": "_format_pr",
        "context_symbols": ["_format_pr"],
        "mutation_type": "wrong_key",
        "find": '        "pr_number": pr_.get("number"),\n',
        "replace": '        "pr_number": pr_.get("id"),\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert 900100 == 42$",
        "regression_tests": ["test_regression_pr_number"],
        "preservation_tests": ["test_preservation_other_fields"],
        "test_source": HDR + '''
from salt.modules.github import _format_pr

PR = {
    "id": 900100,
    "number": 42,
    "state": "open",
    "title": "Fix typo",
    "user": {"login": "octo"},
    "html_url": "https://example.invalid/pull/42",
    "base": {"ref": "main"},
}


def test_regression_pr_number():
    assert _format_pr(dict(PR))["pr_number"] == 42


def test_preservation_other_fields():
    ret = _format_pr(dict(PR))
    assert ret["id"] == 900100
    assert ret["user"] == "octo"
    assert ret["base_branch"] == "main"
    assert ret["title"] == "Fix typo"
''',
        "issue": {
            "title": "github.get_prs reports the internal id as pr_number",
            "description": (
                "`salt.modules.github._format_pr()` sets `pr_number` to the API's "
                "internal object id (for example 900100) instead of the pull "
                "request number shown in the web UI (42). Other fields such as "
                "`id`, `user` and `base_branch` are correct."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.github import _format_pr",
                ">>> _format_pr({'id': 900100, 'number': 42, 'state': 'open', 'title': 't', 'user': {'login': 'octo'}, 'html_url': 'u', 'base': {'ref': 'main'}})['pr_number']",
            ],
            "expected_behavior": "42",
            "actual_behavior": "900100",
        },
        "pr": {
            "title": "Use the PR number for pr_number",
            "description": "Read the number field.",
        },
    },
    # ------------------------------------------------------------------ C255
    {
        "cid": "C255",
        "family": "salt.modules.aws_sqs::_parse_queue_list",
        "source_file": "salt/modules/aws_sqs.py",
        "symbol": "_parse_queue_list",
        "context_symbols": ["_parse_queue_list"],
        "mutation_type": "wrong_index",
        "find": '    queues = {q.split("/")[-1]: q for q in list_output["stdout"]}\n',
        "replace": '    queues = {q.split("/")[4]: q for q in list_output["stdout"]}\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert \['000000000000'\] == \['orders'\]$",
        "regression_tests": ["test_regression_endpoint_with_path"],
        "preservation_tests": ["test_preservation_standard_urls"],
        "test_source": HDR + '''
from salt.modules.aws_sqs import _parse_queue_list


def test_regression_endpoint_with_path():
    url = "http://sqs.local/proxy/000000000000/orders"
    assert list(_parse_queue_list({"stdout": [url]})) == ["orders"]


def test_preservation_standard_urls():
    urls = [
        "https://sqs.eu-west-1.amazonaws.com/123456789012/orders",
        "https://sqs.eu-west-1.amazonaws.com/123456789012/billing",
    ]
    assert _parse_queue_list({"stdout": urls}) == {"orders": urls[0], "billing": urls[1]}
''',
        "issue": {
            "title": "aws_sqs.list_queues uses the account id as the queue name",
            "description": (
                "With an SQS endpoint that has a path prefix, "
                "`salt.modules.aws_sqs._parse_queue_list()` keys the result by the "
                "account id instead of the queue name, so `aws_sqs.queue_exists` "
                "does not find the queue. The queue name is the last path segment "
                "of the URL. Standard AWS queue URLs are parsed correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.aws_sqs import _parse_queue_list",
                ">>> list(_parse_queue_list({'stdout': ['http://sqs.local/proxy/000000000000/orders']}))",
            ],
            "expected_behavior": "['orders']",
            "actual_behavior": "['000000000000']",
        },
        "pr": {
            "title": "Take the queue name from the end of the URL",
            "description": "Do not assume a fixed number of path segments.",
        },
    },
    # ------------------------------------------------------------------ C256
    {
        "cid": "C256",
        "family": "salt.modules.parted_partition::_validate_partition_boundary",
        "source_file": "salt/modules/parted_partition.py",
        "symbol": "_validate_partition_boundary",
        "context_symbols": ["_validate_partition_boundary"],
        "mutation_type": "wrong_pattern",
        "find": '    match = re.search(r"^([\\d.]+)(\\D*)$", boundary)\n',
        "replace": '    match = re.search(r"^(\\d+)(\\D*)$", boundary)\n',
        "expected_failure": r'CommandExecutionError: Invalid partition boundary passed: "1\.5GB"',
        "regression_tests": ["test_regression_fractional_boundary"],
        "preservation_tests": ["test_preservation_integer_and_invalid"],
        "test_source": HDR + '''
import pytest

from salt.exceptions import CommandExecutionError
from salt.modules.parted_partition import _validate_partition_boundary


def test_regression_fractional_boundary():
    assert _validate_partition_boundary("1.5GB") is None


def test_preservation_integer_and_invalid():
    assert _validate_partition_boundary("100MB") is None
    assert _validate_partition_boundary(2048) is None
    with pytest.raises(CommandExecutionError):
        _validate_partition_boundary("10parsecs")
''',
        "issue": {
            "title": "partition.mkpart rejects fractional boundaries like 1.5GB",
            "description": (
                "`salt.modules.parted_partition._validate_partition_boundary('1.5GB')` "
                "raises `CommandExecutionError: Invalid partition boundary passed: "
                "\"1.5GB\"`. parted accepts fractional sizes. Integer boundaries, "
                "with or without a unit, are accepted, and unknown units are "
                "rejected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.parted_partition import _validate_partition_boundary",
                ">>> _validate_partition_boundary('1.5GB')",
            ],
            "expected_behavior": "None (no exception).",
            "actual_behavior": "CommandExecutionError: Invalid partition boundary passed: \"1.5GB\"",
        },
        "pr": {
            "title": "Accept decimal partition boundaries",
            "description": "Allow a decimal point in the number.",
        },
    },
    # ------------------------------------------------------------------ C257
    {
        "cid": "C257",
        "family": "salt.modules.virtualenv_mod::_is_python_binary",
        "source_file": "salt/modules/virtualenv_mod.py",
        "symbol": "_is_python_binary",
        "context_symbols": ["_is_python_binary"],
        "mutation_type": "wrong_pattern",
        "find": '            r"(python|pypy)[0-9.]*(\\.exe)?",\n',
        "replace": '            r"(python|pypy)[0-9]*(\\.exe)?",\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert False is True$",
        "regression_tests": ["test_regression_minor_version_binary"],
        "preservation_tests": ["test_preservation_other_names"],
        "test_source": HDR + '''
from salt.modules.virtualenv_mod import _is_python_binary


def test_regression_minor_version_binary():
    result = _is_python_binary("/usr/bin/python3.11")
    assert result is True


def test_preservation_other_names():
    assert _is_python_binary("python3") is True
    assert _is_python_binary("PyPy3") is True
    assert _is_python_binary("python.exe") is True
    assert _is_python_binary("/usr/bin/virtualenv") is False
''',
        "issue": {
            "title": "virtualenv.create with venv_bin=python3.11 uses the wrong tool",
            "description": (
                "`salt.modules.virtualenv_mod._is_python_binary('/usr/bin/python3.11')` "
                "returns False, so `virtualenv.create` treats the interpreter as a "
                "virtualenv executable and the call fails. `python3`, `pypy3` and "
                "`python.exe` are recognised, and `virtualenv` is not."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.virtualenv_mod import _is_python_binary",
                ">>> _is_python_binary('/usr/bin/python3.11')",
            ],
            "expected_behavior": "True",
            "actual_behavior": "False",
        },
        "pr": {
            "title": "Recognise versioned interpreters such as python3.11",
            "description": "Allow dots in the version suffix.",
        },
    },
    # ------------------------------------------------------------------ C258
    {
        "cid": "C258",
        "family": "salt.modules.solaris_fmadm::_parse_fmadm_config",
        "source_file": "salt/modules/solaris_fmadm.py",
        "symbol": "_parse_fmadm_config",
        "context_symbols": ["_parse_fmadm_config"],
        "mutation_type": "wrong_slice",
        "find": '        entry = entry[0:3] + [" ".join(entry[3:])]\n',
        "replace": "        entry = entry[0:3] + entry[3:4]\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 'CPU/Memory' == 'CPU/Memory Retire Agent'$",
        "regression_tests": ["test_regression_multiword_description"],
        "preservation_tests": ["test_preservation_single_word_description"],
        "test_source": HDR + '''
from salt.modules.solaris_fmadm import _parse_fmadm_config

HEADER = "MODULE                   VERSION STATUS  DESCRIPTION"


def test_regression_multiword_description():
    out = HEADER + "\\ncpumem-retire            1.1     active  CPU/Memory Retire Agent"
    assert _parse_fmadm_config(out)["cpumem-retire"]["description"] == "CPU/Memory Retire Agent"


def test_preservation_single_word_description():
    out = HEADER + "\\nfmd-self-diagnosis       1.0     active  Diagnosis"
    ret = _parse_fmadm_config(out)
    assert dict(ret["fmd-self-diagnosis"]) == {
        "version": "1.0", "status": "active", "description": "Diagnosis",
    }
''',
        "issue": {
            "title": "fmadm.config truncates module descriptions to one word",
            "description": (
                "`salt.modules.solaris_fmadm._parse_fmadm_config()` parses the "
                "output of `fmadm config`. For the module line "
                "`cpumem-retire 1.1 active CPU/Memory Retire Agent` the description "
                "is `'CPU/Memory'`; the rest of the text is lost. One-word "
                "descriptions and the other columns are parsed correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.solaris_fmadm import _parse_fmadm_config",
                ">>> out = 'MODULE VERSION STATUS DESCRIPTION\\ncpumem-retire 1.1 active CPU/Memory Retire Agent'",
                ">>> _parse_fmadm_config(out)['cpumem-retire']['description']",
            ],
            "expected_behavior": "'CPU/Memory Retire Agent'",
            "actual_behavior": "'CPU/Memory'",
        },
        "pr": {
            "title": "Keep the whole fmadm module description",
            "description": "Join the remaining words into the description column.",
        },
    },
    # ------------------------------------------------------------------ C259
    {
        "cid": "C259",
        "family": "salt.modules.xfs::_xr_to_keyset",
        "source_file": "salt/modules/xfs.py",
        "symbol": "_xr_to_keyset",
        "context_symbols": ["_xr_to_keyset"],
        "mutation_type": "missing_normalization",
        "find": "        return f\"'{key.strip()}': '{val.strip()}',\"\n",
        "replace": "        return f\"'{key.strip()}': '{val}',\"\n",
        "expected_failure": r"""^E\s+(AssertionError: )?assert "'session id': ' abc-123'," == "'session id': 'abc-123',"$""",
        "regression_tests": ["test_regression_value_trimmed"],
        "preservation_tests": ["test_preservation_key_only"],
        "test_source": HDR + '''
from salt.modules.xfs import _xr_to_keyset


def test_regression_value_trimmed():
    assert _xr_to_keyset("session id: abc-123") == "'session id': 'abc-123',"


def test_preservation_key_only():
    assert _xr_to_keyset("  media files:") == "'media files': "
''',
        "issue": {
            "title": "xfs.inventory values keep a leading space",
            "description": (
                "`salt.modules.xfs._xr_to_keyset('session id: abc-123')` returns "
                "`\"'session id': ' abc-123',\"`, so values in `xfs.inventory` "
                "start with a space and do not match the session id passed to "
                "`xfs.prune_dump`. Key-only lines are converted correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.xfs import _xr_to_keyset",
                ">>> _xr_to_keyset('session id: abc-123')",
            ],
            "expected_behavior": "\"'session id': 'abc-123',\"",
            "actual_behavior": "\"'session id': ' abc-123',\"",
        },
        "pr": {
            "title": "Trim xfsrestore inventory values",
            "description": "Strip whitespace around the value as for the key.",
        },
    },
    # ------------------------------------------------------------------ C260
    {
        "cid": "C260",
        "family": "salt.utils.templates::_get_jinja_error_slug",
        "source_file": "salt/utils/templates.py",
        "symbol": "_get_jinja_error_slug",
        "context_symbols": ["_get_jinja_error_slug"],
        "mutation_type": "wrong_index",
        "find": "        ][-1]\n",
        "replace": "        ][0]\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 3 == 7$",
        "regression_tests": ["test_regression_innermost_template_frame"],
        "preservation_tests": ["test_preservation_single_and_none"],
        "test_source": HDR + '''
from salt.utils.templates import _get_jinja_error_slug


def test_regression_innermost_template_frame():
    tb = [
        ("/srv/salt/top.sls", 3, "top-level template code", "{% include 'web.sls' %}"),
        ("/usr/lib/python3/jinja2/env.py", 900, "render", "..."),
        ("/srv/salt/web.sls", 7, "template", "{{ undefined.attr }}"),
    ]
    frame = _get_jinja_error_slug(tb)
    assert frame[1] == 7


def test_preservation_single_and_none():
    tb = [("/srv/salt/web.sls", 7, "template", "{{ x }}")]
    assert _get_jinja_error_slug(tb) == tb[0]
    assert _get_jinja_error_slug([("/usr/lib/a.py", 1, "render", "")]) is None
''',
        "issue": {
            "title": "Jinja errors point at the including file, not the failing line",
            "description": (
                "When a template error happens in an included file, "
                "`salt.utils.templates._get_jinja_error_slug()` returns the frame "
                "of the outer template (line 3 of top.sls) instead of the frame "
                "where the error happened (line 7 of web.sls), so the rendering "
                "error message shows the wrong line. Tracebacks with a single "
                "template frame, or none, are handled correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.utils.templates import _get_jinja_error_slug",
                ">>> tb = [('/srv/salt/top.sls', 3, 'top-level template code', ''), ('/srv/salt/web.sls', 7, 'template', '')]",
                ">>> _get_jinja_error_slug(tb)[1]",
            ],
            "expected_behavior": "7",
            "actual_behavior": "3",
        },
        "pr": {
            "title": "Report the innermost template frame",
            "description": "Pick the template frame closest to the error.",
        },
    },
]
