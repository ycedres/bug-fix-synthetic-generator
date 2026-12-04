"""Batch 27: C261-C270 (salt/states pure helpers; two multi-line fixes)."""

from generator.candidate_batches import HDR

CANDIDATES = [
    # ------------------------------------------------------------------ C261
    {
        "cid": "C261",
        "family": "salt.states.archive::_path_is_abs",
        "source_file": "salt/states/archive.py",
        "symbol": "_path_is_abs",
        "context_symbols": ["_path_is_abs"],
        "mutation_type": "wrong_return_value",
        "find": "    if path is None:\n        return True\n",
        "replace": "    if path is None:\n        return False\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert False is True$",
        "regression_tests": ["test_regression_none_is_accepted"],
        "preservation_tests": ["test_preservation_paths"],
        "test_source": HDR + '''
from salt.states.archive import _path_is_abs


def test_regression_none_is_accepted():
    result = _path_is_abs(None)
    assert result is True


def test_preservation_paths():
    assert _path_is_abs("/srv/archives") is True
    assert _path_is_abs("archives") is False
''',
        "issue": {
            "title": "archive.extracted rejects an omitted optional path",
            "description": (
                "`salt.states.archive._path_is_abs()` validates optional path "
                "arguments. When the argument is not given (None) it returns False, "
                "so `archive.extracted` reports that the path is not absolute even "
                "though no path was set. Absolute and relative paths are "
                "classified correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.archive import _path_is_abs",
                ">>> _path_is_abs(None)",
            ],
            "expected_behavior": "True",
            "actual_behavior": "False",
        },
        "pr": {
            "title": "Accept None in archive._path_is_abs()",
            "description": "An unset optional path is valid.",
        },
    },
    # ------------------------------------------------------------------ C262
    {
        "cid": "C262",
        "family": "salt.states.disk::_validate_int",
        "source_file": "salt/states/disk.py",
        "symbol": "_validate_int",
        "context_symbols": ["_validate_int"],
        "mutation_type": "boundary_condition",
        "find": "            if value < limits[0] or value > limits[1]:\n",
        "replace": "            if value <= limits[0] or value > limits[1]:\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \(0, 'percent must be in the range \[0, 100\] '\) == \(0, ''\)$",
        "regression_tests": ["test_regression_lower_limit_inclusive"],
        "preservation_tests": ["test_preservation_inside_outside_invalid"],
        "test_source": HDR + '''
from salt.states.disk import _validate_int


def test_regression_lower_limit_inclusive():
    assert _validate_int("percent", "0%", (0, 100)) == (0, "")


def test_preservation_inside_outside_invalid():
    assert _validate_int("percent", "50%", (0, 100)) == (50, "")
    assert _validate_int("percent", 100, (0, 100)) == (100, "")
    assert _validate_int("percent", 150, (0, 100))[1] == "percent must be in the range [0, 100] "
    assert _validate_int("percent", "abc", (0, 100))[1] == "percent must be an integer "
''',
        "issue": {
            "title": "disk.status rejects a minimum of 0%",
            "description": (
                "`salt.states.disk._validate_int('percent', '0%', (0, 100))` "
                "returns the comment `percent must be in the range [0, 100]`, "
                "although 0 is inside that range. 100 is accepted, values above "
                "the range and non-integers are rejected as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.disk import _validate_int",
                ">>> _validate_int('percent', '0%', (0, 100))",
            ],
            "expected_behavior": "(0, '')",
            "actual_behavior": "(0, 'percent must be in the range [0, 100] ')",
        },
        "pr": {
            "title": "Include the lower limit in disk._validate_int()",
            "description": "The range is inclusive at both ends.",
        },
    },
    # ------------------------------------------------------------------ C263
    {
        "cid": "C263",
        "family": "salt.states.smartos::_split_docker_uuid",
        "source_file": "salt/states/smartos.py",
        "symbol": "_split_docker_uuid",
        "context_symbols": ["_split_docker_uuid"],
        "mutation_type": "wrong_index",
        "find": "            repo = uuid[0]\n",
        "replace": "            repo = uuid[-1]\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \('plexpass', 'plexpass'\) == \('plexinc/pms-docker', 'plexpass'\)$",
        "regression_tests": ["test_regression_repo_and_tag"],
        "preservation_tests": ["test_preservation_not_docker"],
        "test_source": HDR + '''
from salt.states.smartos import _split_docker_uuid


def test_regression_repo_and_tag():
    assert _split_docker_uuid("plexinc/pms-docker:plexpass") == ("plexinc/pms-docker", "plexpass")


def test_preservation_not_docker():
    assert _split_docker_uuid("e69a0918-055d-11e5-8912-e3ceb6df4cf8") == (None, None)
    assert _split_docker_uuid("") == (None, None)
    assert _split_docker_uuid(None) == (None, None)
''',
        "issue": {
            "title": "smartos.image_present uses the tag as the docker repository",
            "description": (
                "`salt.states.smartos._split_docker_uuid('plexinc/pms-docker:plexpass')` "
                "returns `('plexpass', 'plexpass')`, so the image import asks for a "
                "repository called `plexpass`. Plain SmartOS uuids and empty values "
                "return `(None, None)` as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.smartos import _split_docker_uuid",
                ">>> _split_docker_uuid('plexinc/pms-docker:plexpass')",
            ],
            "expected_behavior": "('plexinc/pms-docker', 'plexpass')",
            "actual_behavior": "('plexpass', 'plexpass')",
        },
        "pr": {
            "title": "Take the docker repository from before the colon",
            "description": "The repository is the first part, the tag the second.",
        },
    },
    # ------------------------------------------------------------------ C264
    {
        "cid": "C264",
        "family": "salt.states.jenkins::_elements_equal",
        "source_file": "salt/states/jenkins.py",
        "symbol": "_elements_equal",
        "context_symbols": ["_elements_equal"],
        "mutation_type": "weakened_comparison",
        "find": "    if e1.attrib != e2.attrib:\n",
        "replace": "    if e1.attrib.keys() != e2.attrib.keys():\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert True is False$",
        "regression_tests": ["test_regression_attribute_values_compared"],
        "preservation_tests": ["test_preservation_equal_and_tag_difference"],
        "test_source": HDR + '''
import xml.etree.ElementTree as ET

from salt.states.jenkins import _elements_equal


def test_regression_attribute_values_compared():
    a = ET.fromstring('<project><scm class="hudson.scm.NullSCM"/></project>')
    b = ET.fromstring('<project><scm class="hudson.plugins.git.GitSCM"/></project>')
    result = _elements_equal(a, b)
    assert result is False


def test_preservation_equal_and_tag_difference():
    xml = '<project><scm class="hudson.scm.NullSCM"/><disabled>false</disabled></project>'
    assert _elements_equal(ET.fromstring(xml), ET.fromstring(xml)) is True
    assert _elements_equal(ET.fromstring("<a/>"), ET.fromstring("<b/>")) is False
    assert _elements_equal(ET.fromstring("<a>1</a>"), ET.fromstring("<a>2</a>")) is False
''',
        "issue": {
            "title": "jenkins.present ignores changed attribute values",
            "description": (
                "`salt.states.jenkins._elements_equal()` compares two job XML "
                "trees. When only an attribute value differs, for example "
                "`<scm class=\"hudson.scm.NullSCM\"/>` versus "
                "`<scm class=\"hudson.plugins.git.GitSCM\"/>`, the trees are "
                "reported as equal and the job is not updated. Differences in "
                "tags and text are detected."
            ),
            "steps_to_reproduce": [
                ">>> import xml.etree.ElementTree as ET",
                ">>> from salt.states.jenkins import _elements_equal",
                ">>> _elements_equal(ET.fromstring('<p><scm class=\"a\"/></p>'), ET.fromstring('<p><scm class=\"b\"/></p>'))",
            ],
            "expected_behavior": "False",
            "actual_behavior": "True",
        },
        "pr": {
            "title": "Compare attribute values in jenkins._elements_equal()",
            "description": "Attributes are equal only if names and values match.",
        },
    },
    # ------------------------------------------------------------------ C265
    {
        "cid": "C265",
        "family": "salt.states.neutron_secgroup_rule::_rule_compare",
        "source_file": "salt/states/neutron_secgroup_rule.py",
        "symbol": "_rule_compare",
        "context_symbols": ["_rule_compare"],
        "mutation_type": "missing_filter",
        "find": "    commonkeys = set(rule1.keys()).intersection(rule2.keys())\n",
        "replace": "    commonkeys = set(rule1.keys())\n",
        "expected_failure": r"KeyError: 'id'",
        "regression_tests": ["test_regression_extra_keys_ignored"],
        "preservation_tests": ["test_preservation_same_keys"],
        "test_source": HDR + '''
from salt.states.neutron_secgroup_rule import _rule_compare


def test_regression_extra_keys_ignored():
    existing = {"id": "6c1d", "protocol": "tcp", "port_range_min": 22}
    wanted = {"protocol": "tcp", "port_range_min": 22}
    assert _rule_compare(existing, wanted) is True


def test_preservation_same_keys():
    assert _rule_compare({"protocol": "tcp"}, {"protocol": "tcp"}) is True
    assert _rule_compare({"protocol": "tcp"}, {"protocol": "udp"}) is False
''',
        "issue": {
            "title": "neutron_secgroup_rule.present fails with KeyError on existing rules",
            "description": (
                "`salt.states.neutron_secgroup_rule._rule_compare()` compares the "
                "keys two security group rules have in common. When the existing "
                "rule has keys the desired rule does not, such as `id`, it raises "
                "`KeyError: 'id'` and the state fails. Rules with the same keys "
                "are compared correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.neutron_secgroup_rule import _rule_compare",
                ">>> _rule_compare({'id': '6c1d', 'protocol': 'tcp'}, {'protocol': 'tcp'})",
            ],
            "expected_behavior": "True",
            "actual_behavior": "KeyError: 'id'",
        },
        "pr": {
            "title": "Compare only shared keys in _rule_compare()",
            "description": "Ignore keys present in one rule only.",
        },
    },
    # ------------------------------------------------------------------ C266
    {
        "cid": "C266",
        "family": "salt.states.rsync::_get_changes",
        "source_file": "salt/states/rsync.py",
        "symbol": "_get_changes",
        "context_symbols": ["_get_changes"],
        "mutation_type": "missing_argument",
        "find": '            deleted.append(line.split(" ", 1)[-1])\n',
        "replace": '            deleted.append(line.split(" ")[-1])\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert 'reports/q1\.txt' == 'old reports/q1\.txt'$",
        "regression_tests": ["test_regression_deleted_name_with_space"],
        "preservation_tests": ["test_preservation_simple_names"],
        "test_source": HDR + '''
from salt.states.rsync import _get_changes


def test_regression_deleted_name_with_space():
    out = "building file list ... done\\ndeleting old reports/q1.txt\\n\\nsent 10 bytes  received 2 bytes"
    assert _get_changes(out)["deleted"] == "old reports/q1.txt"


def test_preservation_simple_names():
    out = "building file list ... done\\ndeleting a.txt\\nnew.txt\\n\\nsent 10 bytes  received 2 bytes"
    ret = _get_changes(out)
    assert (ret["deleted"], ret["copied"], ret["changed"]) == ("a.txt", "new.txt", True)
    ret = _get_changes("building file list ... done\\n\\nsent 10 bytes  received 2 bytes")
    assert ret["changed"] is False
''',
        "issue": {
            "title": "rsync.synchronized truncates deleted paths that contain spaces",
            "description": (
                "`salt.states.rsync._get_changes()` reads `deleting <path>` lines "
                "from rsync output. For `deleting old reports/q1.txt` the deleted "
                "entry is `reports/q1.txt`; the beginning of the path is lost. "
                "Paths without spaces, copied files and the changed flag are "
                "reported correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.rsync import _get_changes",
                ">>> _get_changes('building file list ... done\\ndeleting old reports/q1.txt\\n\\nsent 10 bytes')['deleted']",
            ],
            "expected_behavior": "'old reports/q1.txt'",
            "actual_behavior": "'reports/q1.txt'",
        },
        "pr": {
            "title": "Keep the whole path of deleted files",
            "description": "Only the 'deleting' word is removed.",
        },
    },
    # ------------------------------------------------------------------ C267
    {
        "cid": "C267",
        "family": "salt.states.bigip::_strip_key",
        "source_file": "salt/states/bigip.py",
        "symbol": "_strip_key",
        "context_symbols": ["_strip_key"],
        "mutation_type": "missing_branch",
        "max_changed_lines": 4,
        "find": (
            "        elif isinstance(value, list):\n"
            "            for item in value:\n"
            "                if isinstance(item, dict):\n"
            "                    _strip_key(item, keyword)\n"
        ),
        "replace": "",
        "expected_failure": r"^E\s+(AssertionError: )?assert 5 is None$",
        "regression_tests": ["test_regression_dicts_inside_lists"],
        "preservation_tests": ["test_preservation_top_level_and_nested_dict"],
        "test_source": HDR + '''
from salt.states.bigip import _strip_key


def test_regression_dicts_inside_lists():
    data = {"name": "vs1", "members": [{"name": "m1", "generation": 5}]}
    result = _strip_key(data, "generation")
    assert result["members"][0]["generation"] is None


def test_preservation_top_level_and_nested_dict():
    data = {"generation": 3, "profile": {"generation": 4, "name": "http"}}
    assert _strip_key(data, "generation") == {"generation": None, "profile": {"generation": None, "name": "http"}}
''',
        "issue": {
            "title": "bigip states keep reporting changes for pool members",
            "description": (
                "`salt.states.bigip._strip_key()` clears volatile attributes such "
                "as `generation` before comparing F5 objects. The attribute is "
                "cleared at the top level and in nested dicts, but not in dicts "
                "inside lists, such as pool members, so the comparison sees a "
                "difference and the state keeps reporting changes."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.bigip import _strip_key",
                ">>> _strip_key({'name': 'vs1', 'members': [{'name': 'm1', 'generation': 5}]}, 'generation')",
            ],
            "expected_behavior": "{'name': 'vs1', 'members': [{'name': 'm1', 'generation': None}]}",
            "actual_behavior": "{'name': 'vs1', 'members': [{'name': 'm1', 'generation': 5}]}",
        },
        "pr": {
            "title": "Strip keys in dicts inside lists",
            "description": "Recurse into list items as well as nested dicts.",
        },
    },
    # ------------------------------------------------------------------ C268
    {
        "cid": "C268",
        "family": "salt.states.netsnmp::_expand_config",
        "source_file": "salt/states/netsnmp.py",
        "symbol": "_expand_config",
        "context_symbols": ["_expand_config"],
        "mutation_type": "missing_copy",
        "find": "    expected = copy.deepcopy(defaults) if defaults else {}\n",
        "replace": "    expected = defaults if defaults else {}\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \{'location': 'dc1', 'contact': 'ops'\} == \{'location': 'dc1'\}$",
        "regression_tests": ["test_regression_defaults_not_modified"],
        "preservation_tests": ["test_preservation_merge_result"],
        "test_source": HDR + '''
from salt.states.netsnmp import _expand_config


def test_regression_defaults_not_modified():
    defaults = {"location": "dc1"}
    _expand_config({"contact": "ops"}, defaults)
    assert defaults == {"location": "dc1"}


def test_preservation_merge_result():
    assert _expand_config({"contact": "ops"}, {"location": "dc1"}) == {"location": "dc1", "contact": "ops"}
    assert _expand_config(None, None) == {}
    assert _expand_config({"contact": "ops"}, None) == {"contact": "ops"}
''',
        "issue": {
            "title": "netsnmp.managed changes the caller's defaults",
            "description": (
                "`salt.states.netsnmp._expand_config(config, defaults)` returns the "
                "merged configuration, which is correct, but it also adds the "
                "config keys to the `defaults` dict that was passed in. When the "
                "same defaults are used for several devices, values from one device "
                "leak into the next."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.netsnmp import _expand_config",
                ">>> defaults = {'location': 'dc1'}",
                ">>> _expand_config({'contact': 'ops'}, defaults)",
                ">>> defaults",
            ],
            "expected_behavior": "{'location': 'dc1'}",
            "actual_behavior": "{'location': 'dc1', 'contact': 'ops'}",
        },
        "pr": {
            "title": "Do not modify defaults in _expand_config()",
            "description": "Merge into a copy.",
        },
    },
    # ------------------------------------------------------------------ C269
    {
        "cid": "C269",
        "family": "salt.states.pagerduty_escalation_policy::_escalation_rules_to_string",
        "source_file": "salt/states/pagerduty_escalation_policy.py",
        "symbol": "_escalation_rules_to_string",
        "context_symbols": ["_escalation_rules_to_string"],
        "mutation_type": "wrong_nesting",
        "max_changed_lines": 4,
        "find": (
            '        for target in rule["targets"]:\n'
            '            result += "{}:{} ".format(target["type"], target["id"])\n'
        ),
        "replace": (
            '    for target in rule["targets"]:\n'
            '        result += "{}:{} ".format(target["type"], target["id"])\n'
        ),
        "expected_failure": r"^E\s+(AssertionError: )?assert 'escalation_delay_in_minutes: 30 escalation_delay_in_minutes: 60 schedule:S1 ' == 'escalation_delay_in_minutes: 30 user:U1 escalation_delay_in_minutes: 60 schedule:S1 '$",
        "regression_tests": ["test_regression_targets_of_each_rule"],
        "preservation_tests": ["test_preservation_single_rule"],
        "test_source": HDR + '''
from salt.states.pagerduty_escalation_policy import _escalation_rules_to_string


def test_regression_targets_of_each_rule():
    rules = [
        {"escalation_delay_in_minutes": 30, "targets": [{"type": "user", "id": "U1"}]},
        {"escalation_delay_in_minutes": 60, "targets": [{"type": "schedule", "id": "S1"}]},
    ]
    assert _escalation_rules_to_string(rules) == (
        "escalation_delay_in_minutes: 30 user:U1 escalation_delay_in_minutes: 60 schedule:S1 "
    )


def test_preservation_single_rule():
    rules = [{"escalation_delay_in_minutes": 15, "targets": [{"type": "user", "id": "U1"}, {"type": "user", "id": "U2"}]}]
    assert _escalation_rules_to_string(rules) == "escalation_delay_in_minutes: 15 user:U1 user:U2 "
''',
        "issue": {
            "title": "PagerDuty escalation policy comparison ignores targets of earlier rules",
            "description": (
                "`salt.states.pagerduty_escalation_policy._escalation_rules_to_string()` "
                "builds a string used to compare escalation rules. With two rules, "
                "only the targets of the last rule appear in the string, so a "
                "different target in the first rule is not detected. A policy with "
                "a single rule is converted correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.pagerduty_escalation_policy import _escalation_rules_to_string",
                ">>> _escalation_rules_to_string([{'escalation_delay_in_minutes': 30, 'targets': [{'type': 'user', 'id': 'U1'}]}, {'escalation_delay_in_minutes': 60, 'targets': [{'type': 'schedule', 'id': 'S1'}]}])",
            ],
            "expected_behavior": "'escalation_delay_in_minutes: 30 user:U1 escalation_delay_in_minutes: 60 schedule:S1 '",
            "actual_behavior": "'escalation_delay_in_minutes: 30 escalation_delay_in_minutes: 60 schedule:S1 '",
        },
        "pr": {
            "title": "Include targets of each escalation rule",
            "description": "Add each rule's targets right after its delay.",
        },
    },
    # ------------------------------------------------------------------ C270
    {
        "cid": "C270",
        "family": "salt.states.glassfish::_is_updated",
        "source_file": "salt/states/glassfish.py",
        "symbol": "_is_updated",
        "context_symbols": ["_is_updated"],
        "mutation_type": "missing_case",
        "find": '        if oldval == "null" or oldval == "none":\n',
        "replace": '        if oldval == "null":\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert \{'description': \{'old': 'none', 'new': ''\}\} == \{\}$",
        "regression_tests": ["test_regression_none_equals_empty"],
        "preservation_tests": ["test_preservation_changes_and_null"],
        "test_source": HDR + '''
from salt.states.glassfish import _is_updated


def test_regression_none_equals_empty():
    assert _is_updated({"description": None, "enabled": True}, {"description": "", "enabled": True}) == {}


def test_preservation_changes_and_null():
    assert _is_updated({"enabled": "true"}, {"enabled": False}) == {"enabled": {"old": "true", "new": "false"}}
    assert _is_updated({"description": "null"}, {"description": ""}) == {}
''',
        "issue": {
            "title": "glassfish states report a change for unset descriptions",
            "description": (
                "`salt.states.glassfish._is_updated()` compares the current "
                "GlassFish settings with the state data. A setting that is unset "
                "on the server (None) and empty in the state is reported as "
                "changed from `'none'` to `''`, so the state keeps updating the "
                "resource. The string `null` is already treated as empty, and "
                "real changes are detected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.states.glassfish import _is_updated",
                ">>> _is_updated({'description': None}, {'description': ''})",
            ],
            "expected_behavior": "{}",
            "actual_behavior": "{'description': {'old': 'none', 'new': ''}}",
        },
        "pr": {
            "title": "Treat None as empty in glassfish._is_updated()",
            "description": "Normalise None the same way as null.",
        },
    },
]
