"""Batch 19: C181-C190 (pure parsing helpers in salt/modules)."""

from generator.candidate_batches import HDR

CANDIDATES = [
    # ------------------------------------------------------------------ C181
    {
        "cid": "C181",
        "family": "salt.modules.udev::_normalize_info",
        "source_file": "salt/modules/udev.py",
        "symbol": "_normalize_info",
        "context_symbols": ["_normalize_info"],
        "mutation_type": "wrong_operator",
        "find": "        if len(val) == 1:\n",
        "replace": "        if len(val) > 1:\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \{'N': \['sda'\]\} == \{'N': 'sda'\}$",
        "regression_tests": ["test_regression_single_values_unwrapped"],
        "preservation_tests": ["test_preservation_empty_lists_and_dicts"],
        "test_source": HDR + '''
from salt.modules.udev import _normalize_info


def test_regression_single_values_unwrapped():
    assert _normalize_info({"N": ["sda"]}) == {"N": "sda"}


def test_preservation_empty_lists_and_dicts():
    assert _normalize_info({}) == {}
    assert _normalize_info({"E": []}) == {"E": []}
''',
        "issue": {
            "title": "udev.info keeps one-element lists instead of plain values",
            "description": (
                "`salt.modules.udev._normalize_info()` replaces lists that hold a "
                "single value with that value, so `udev.info` returns `'N': 'sda'`. "
                "Single values stay wrapped in a list (`['sda']`), and lists with "
                "several values are collapsed to their first element instead. "
                "Empty input is returned unchanged."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.udev import _normalize_info",
                ">>> _normalize_info({'N': ['sda']})",
            ],
            "expected_behavior": "{'N': 'sda'}",
            "actual_behavior": "{'N': ['sda']}",
        },
        "pr": {
            "title": "Unwrap one-element lists in _normalize_info()",
            "description": "Only lists with exactly one element are unwrapped.",
        },
    },
    # ------------------------------------------------------------------ C182
    {
        "cid": "C182",
        "family": "salt.modules.ipset::_parse_member",
        "source_file": "salt/modules/ipset.py",
        "symbol": "_parse_member",
        "context_symbols": ["_parse_member"],
        "mutation_type": "wrong_argument",
        "find": "                    part = ipaddress.ip_network(part, strict=strict)\n",
        "replace": "                    part = ipaddress.ip_network(part, strict=True)\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \['10\.0\.0\.1/24'\] == \['10\.0\.0\.0/24'\]$",
        "regression_tests": ["test_regression_non_strict_network"],
        "preservation_tests": ["test_preservation_ports_comments_and_strict"],
        "test_source": HDR + '''
from salt.modules.ipset import _parse_member


def test_regression_non_strict_network():
    assert [str(p) for p in _parse_member("hash:net", "10.0.0.1/24")] == ["10.0.0.0/24"]


def test_preservation_ports_comments_and_strict():
    parsed = _parse_member("hash:ip,port", "10.0.0.1,80 comment")
    assert [str(p) for p in parsed] == ["10.0.0.1", "80", "comment"]
    assert parsed[1] == 80
    assert [str(p) for p in _parse_member("hash:net", "10.0.0.1/24", strict=True)] == ["10.0.0.1/24"]
''',
        "issue": {
            "title": "ipset member parsing ignores strict=False for networks",
            "description": (
                "`salt.modules.ipset._parse_member('hash:net', '10.0.0.1/24')` "
                "defaults to `strict=False`, so a network with host bits set should "
                "be normalised to `10.0.0.0/24`. It is returned as the unparsed "
                "string `10.0.0.1/24`, so `ipset.check` does not find existing "
                "members. Ports, comments and the strict mode are handled correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.ipset import _parse_member",
                ">>> [str(p) for p in _parse_member('hash:net', '10.0.0.1/24')]",
            ],
            "expected_behavior": "['10.0.0.0/24']",
            "actual_behavior": "['10.0.0.1/24']",
        },
        "pr": {
            "title": "Honour the strict argument in _parse_member()",
            "description": "Pass the caller's strict flag to ip_network().",
        },
    },
    # ------------------------------------------------------------------ C183
    {
        "cid": "C183",
        "family": "salt.modules.btrfs::_parse_proplist",
        "source_file": "salt/modules/btrfs.py",
        "symbol": "_parse_proplist",
        "context_symbols": ["_parse_proplist"],
        "mutation_type": "missing_argument",
        "find": '        line = re.split(r"\\s+", line, 1)\n',
        "replace": '        line = re.split(r"\\s+", line)\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert \{\} == \{'ro': 'Set/get read-only flag', 'label': 'Set/get label'\}$",
        "regression_tests": ["test_regression_descriptions_with_spaces"],
        "preservation_tests": ["test_preservation_single_word_values"],
        "test_source": HDR + '''
from salt.modules.btrfs import _parse_proplist


def test_regression_descriptions_with_spaces():
    data = "ro              Set/get read-only flag\\nlabel           Set/get label"
    assert _parse_proplist(data) == {"ro": "Set/get read-only flag", "label": "Set/get label"}


def test_preservation_single_word_values():
    assert _parse_proplist("ro true\\ncompression zstd") == {"ro": "true", "compression": "zstd"}
    assert _parse_proplist("") == {}
''',
        "issue": {
            "title": "btrfs property list drops properties with multi-word descriptions",
            "description": (
                "`salt.modules.btrfs._parse_proplist()` parses `btrfs property list` "
                "output into a dict. Lines whose description contains spaces, "
                "such as `ro   Set/get read-only flag`, are missing from the result. "
                "Properties with one-word values are parsed correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.btrfs import _parse_proplist",
                ">>> _parse_proplist('ro              Set/get read-only flag\\nlabel           Set/get label')",
            ],
            "expected_behavior": "{'ro': 'Set/get read-only flag', 'label': 'Set/get label'}",
            "actual_behavior": "{}",
        },
        "pr": {
            "title": "Split property lines once in _parse_proplist()",
            "description": "Only the first whitespace run separates name and value.",
        },
    },
    # ------------------------------------------------------------------ C184
    {
        "cid": "C184",
        "family": "salt.modules.smartos_imgadm::_split_docker_uuid",
        "source_file": "salt/modules/smartos_imgadm.py",
        "symbol": "_split_docker_uuid",
        "context_symbols": ["_split_docker_uuid"],
        "mutation_type": "wrong_index",
        "find": "            tag = uuid[1]\n",
        "replace": "            tag = uuid[0]\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \('busybox', 'busybox'\) == \('busybox', 'latest'\)$",
        "regression_tests": ["test_regression_tag_after_colon"],
        "preservation_tests": ["test_preservation_invalid_input"],
        "test_source": HDR + '''
from salt.modules.smartos_imgadm import _split_docker_uuid


def test_regression_tag_after_colon():
    assert _split_docker_uuid("busybox:latest") == ("busybox", "latest")


def test_preservation_invalid_input():
    assert _split_docker_uuid(None) == (None, None)
    assert _split_docker_uuid("busybox") == (None, None)
    assert _split_docker_uuid("a:b:c") == (None, None)
''',
        "issue": {
            "title": "SmartOS docker image tag is reported as the repository name",
            "description": (
                "`salt.modules.smartos_imgadm._split_docker_uuid('busybox:latest')` "
                "returns `('busybox', 'busybox')`, so docker images are looked up "
                "with the wrong tag. Input without exactly one colon returns "
                "`(None, None)` as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.smartos_imgadm import _split_docker_uuid",
                ">>> _split_docker_uuid('busybox:latest')",
            ],
            "expected_behavior": "('busybox', 'latest')",
            "actual_behavior": "('busybox', 'busybox')",
        },
        "pr": {
            "title": "Take the tag from after the colon",
            "description": "repo:tag splits into the repository and the tag.",
        },
    },
    # ------------------------------------------------------------------ C185
    {
        "cid": "C185",
        "family": "salt.modules.smartos_imgadm::_is_uuid",
        "source_file": "salt/modules/smartos_imgadm.py",
        "symbol": "_is_uuid",
        "context_symbols": ["_is_uuid"],
        "mutation_type": "wrong_constant",
        "find": '    if uuid and list(len(x) for x in uuid.split("-")) == [8, 4, 4, 4, 12]:\n',
        "replace": '    if uuid and list(len(x) for x in uuid.split("-")) == [8, 4, 4, 12]:\n',
        "expected_failure": r"where False = _is_uuid\('e69a0918-055d-11e5-8912-e3ceb6df4cf8'\)",
        "regression_tests": ["test_regression_standard_uuid"],
        "preservation_tests": ["test_preservation_non_uuids"],
        "test_source": HDR + '''
from salt.modules.smartos_imgadm import _is_uuid


def test_regression_standard_uuid():
    assert _is_uuid("e69a0918-055d-11e5-8912-e3ceb6df4cf8")


def test_preservation_non_uuids():
    assert not _is_uuid("busybox:latest")
    assert not _is_uuid(None)
    assert not _is_uuid("")
''',
        "issue": {
            "title": "imgadm does not recognise image UUIDs",
            "description": (
                "`salt.modules.smartos_imgadm._is_uuid()` returns False for a "
                "standard UUID such as the one in its own docstring, "
                "`e69a0918-055d-11e5-8912-e3ceb6df4cf8`. Image UUIDs are then "
                "treated as docker names. Docker names and empty values are "
                "rejected as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.smartos_imgadm import _is_uuid",
                ">>> _is_uuid('e69a0918-055d-11e5-8912-e3ceb6df4cf8')",
            ],
            "expected_behavior": "True",
            "actual_behavior": "False",
        },
        "pr": {
            "title": "Match the UUID group lengths in _is_uuid()",
            "description": "A UUID has five groups of 8, 4, 4, 4 and 12 characters.",
        },
    },
    # ------------------------------------------------------------------ C186
    {
        "cid": "C186",
        "family": "salt.modules.deb_postgres::_parse_pg_lscluster",
        "source_file": "salt/modules/deb_postgres.py",
        "symbol": "_parse_pg_lscluster",
        "context_symbols": ["_parse_pg_lscluster"],
        "mutation_type": "missing_conversion",
        "find": '            "port": int(port),\n',
        "replace": '            "port": port,\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert '5432' == 5432$",
        "regression_tests": ["test_regression_port_is_int"],
        "preservation_tests": ["test_preservation_other_fields"],
        "test_source": HDR + '''
from salt.modules.deb_postgres import _parse_pg_lscluster

LINE = "15 main 5432 online postgres /var/lib/postgresql/15/main /var/log/postgresql/postgresql-15-main.log"


def test_regression_port_is_int():
    assert _parse_pg_lscluster(LINE)["15/main"]["port"] == 5432


def test_preservation_other_fields():
    info = _parse_pg_lscluster(LINE)["15/main"]
    assert info["status"] == "online"
    assert info["user"] == "postgres"
    assert info["datadir"] == "/var/lib/postgresql/15/main"
    assert _parse_pg_lscluster("") == {}
''',
        "issue": {
            "title": "postgres.cluster_list reports the port as a string",
            "description": (
                "`salt.modules.deb_postgres._parse_pg_lscluster()` parses "
                "`pg_lsclusters` output. The `port` field is the string `'5432'` "
                "instead of an integer, so comparisons with configured ports fail. "
                "The other fields and the `version/name` key are correct."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.deb_postgres import _parse_pg_lscluster",
                ">>> _parse_pg_lscluster('15 main 5432 online postgres /var/lib/postgresql/15/main /var/log/postgresql/postgresql-15-main.log')['15/main']['port']",
            ],
            "expected_behavior": "5432",
            "actual_behavior": "'5432'",
        },
        "pr": {
            "title": "Return the cluster port as an int",
            "description": "Convert the port column to an integer.",
        },
    },
    # ------------------------------------------------------------------ C187
    {
        "cid": "C187",
        "family": "salt.modules.highstate_doc::_format_markdown_link",
        "source_file": "salt/modules/highstate_doc.py",
        "symbol": "_format_markdown_link",
        "context_symbols": ["_format_markdown_link"],
        "mutation_type": "wrong_constant",
        "find": '    link = link.replace(" ", "-")\n',
        "replace": '    link = link.replace(" ", "_")\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert 'Install_nginx_web' == 'Install-nginx-web'$",
        "regression_tests": ["test_regression_spaces_become_hyphens"],
        "preservation_tests": ["test_preservation_symbols_removed"],
        "test_source": HDR + '''
from salt.modules.highstate_doc import _format_markdown_link


def test_regression_spaces_become_hyphens():
    assert _format_markdown_link("Install nginx (web)") == "Install-nginx-web"


def test_preservation_symbols_removed():
    assert _format_markdown_link("nginx") == "nginx"
    assert _format_markdown_link("pkg.installed:vim") == "pkginstalledvim"
''',
        "issue": {
            "title": "highstate_doc anchor links use underscores for spaces",
            "description": (
                "`salt.modules.highstate_doc._format_markdown_link()` builds the "
                "anchor for a state heading. Markdown renderers turn spaces in "
                "headings into hyphens, but the generated link uses underscores "
                "(`Install_nginx_web`), so the table-of-contents links do not "
                "jump to the heading. Punctuation is removed correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.highstate_doc import _format_markdown_link",
                ">>> _format_markdown_link('Install nginx (web)')",
            ],
            "expected_behavior": "'Install-nginx-web'",
            "actual_behavior": "'Install_nginx_web'",
        },
        "pr": {
            "title": "Use hyphens for spaces in markdown anchors",
            "description": "Match the anchors generated by markdown renderers.",
        },
    },
    # ------------------------------------------------------------------ C188
    {
        "cid": "C188",
        "family": "salt.modules.netplan_ip::_to_cidr",
        "source_file": "salt/modules/netplan_ip.py",
        "symbol": "_to_cidr",
        "context_symbols": ["_to_cidr"],
        "mutation_type": "wrong_attribute",
        "find": '        return str(ipaddress.ip_interface(f"{addr}/{netmask}").with_prefixlen)\n',
        "replace": '        return str(ipaddress.ip_interface(f"{addr}/{netmask}").with_netmask)\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert '10\.0\.0\.5/255\.255\.255\.0' == '10\.0\.0\.5/24'$",
        "regression_tests": ["test_regression_dotted_netmask_to_prefix"],
        "preservation_tests": ["test_preservation_existing_cidr_and_invalid"],
        "test_source": HDR + '''
import pytest

from salt.exceptions import CommandExecutionError
from salt.modules.netplan_ip import _to_cidr


def test_regression_dotted_netmask_to_prefix():
    assert _to_cidr("10.0.0.5", "255.255.255.0") == "10.0.0.5/24"


def test_preservation_existing_cidr_and_invalid():
    assert _to_cidr("10.0.0.5/16", None) == "10.0.0.5/16"
    with pytest.raises(CommandExecutionError):
        _to_cidr("10.0.0.500", "24")
''',
        "issue": {
            "title": "netplan_ip writes addresses with a dotted netmask",
            "description": (
                "`salt.modules.netplan_ip._to_cidr()` should combine an address and "
                "netmask into `addr/prefix`, the form netplan expects. "
                "`_to_cidr('10.0.0.5', '255.255.255.0')` returns "
                "`10.0.0.5/255.255.255.0`, which netplan rejects. Addresses already "
                "in CIDR form and invalid input are handled correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.netplan_ip import _to_cidr",
                ">>> _to_cidr('10.0.0.5', '255.255.255.0')",
            ],
            "expected_behavior": "'10.0.0.5/24'",
            "actual_behavior": "'10.0.0.5/255.255.255.0'",
        },
        "pr": {
            "title": "Return prefix notation from _to_cidr()",
            "description": "Use the prefix-length form of the interface.",
        },
    },
    # ------------------------------------------------------------------ C189
    {
        "cid": "C189",
        "family": "salt.modules.yumpkg::_strip_headers",
        "source_file": "salt/modules/yumpkg.py",
        "symbol": "_strip_headers",
        "context_symbols": ["_strip_headers"],
        "mutation_type": "missing_normalization",
        "find": "        if line.lower() not in args_lc:\n",
        "replace": "        if line not in args_lc:\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 'Installed Packages\\nvim\.x86_64 9\.0\\n' == 'vim\.x86_64 9\.0\\n'$",
        "regression_tests": ["test_regression_capitalised_header_removed"],
        "preservation_tests": ["test_preservation_lowercase_and_custom_headers"],
        "test_source": HDR + '''
from salt.modules.yumpkg import _strip_headers


def test_regression_capitalised_header_removed():
    assert _strip_headers("Installed Packages\\nvim.x86_64 9.0") == "vim.x86_64 9.0\\n"


def test_preservation_lowercase_and_custom_headers():
    assert _strip_headers("installed packages\\nvim.x86_64 9.0") == "vim.x86_64 9.0\\n"
    assert _strip_headers("extras\\nvim 9.0", "Extras") == "vim 9.0\\n"
''',
        "issue": {
            "title": "yum output keeps the 'Installed Packages' header",
            "description": (
                "`salt.modules.yumpkg._strip_headers()` removes section headers such "
                "as `Installed Packages` from yum output before it is parsed. "
                "Headers are only removed when written in lower case; yum prints "
                "them capitalised, so the header is parsed as a package. Custom "
                "headers passed as arguments are matched case-insensitively."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.yumpkg import _strip_headers",
                ">>> _strip_headers('Installed Packages\\nvim.x86_64 9.0')",
            ],
            "expected_behavior": "'vim.x86_64 9.0\\n'",
            "actual_behavior": "'Installed Packages\\nvim.x86_64 9.0\\n'",
        },
        "pr": {
            "title": "Compare yum headers case-insensitively",
            "description": "Lower-case each output line before the lookup.",
        },
    },
    # ------------------------------------------------------------------ C190
    {
        "cid": "C190",
        "family": "salt.modules.syslog_ng::_is_reference",
        "source_file": "salt/modules/syslog_ng.py",
        "symbol": "_is_reference",
        "context_symbols": ["_is_reference"],
        "mutation_type": "wrong_call",
        "find": "        and isinstance(next(iter(arg.values())), str)\n",
        "replace": "        and isinstance(next(iter(arg.keys())), str)\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert True is False$",
        "regression_tests": ["test_regression_inline_definition_is_not_reference"],
        "preservation_tests": ["test_preservation_references_and_non_dicts"],
        "test_source": HDR + '''
from salt.modules.syslog_ng import _is_reference


def test_regression_inline_definition_is_not_reference():
    result = _is_reference({"file": {"path": "/var/log/messages"}})
    assert result is False


def test_preservation_references_and_non_dicts():
    assert _is_reference({"source": "s_local"}) is True
    assert _is_reference("s_local") is False
    assert _is_reference({"a": "x", "b": "y"}) is False
''',
        "issue": {
            "title": "syslog_ng treats inline definitions as references",
            "description": (
                "In syslog_ng state data, a reference is a one-key dict whose value "
                "is a name, like `{'source': 's_local'}`. "
                "`salt.modules.syslog_ng._is_reference()` also reports an inline definition such as `{'file': {'path': "
                "'/var/log/messages'}}` as a reference, so the "
                "generated config refers to a statement that does not exist. "
                "Plain references and non-dict values are classified correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.syslog_ng import _is_reference",
                ">>> _is_reference({'file': {'path': '/var/log/messages'}})",
            ],
            "expected_behavior": "False",
            "actual_behavior": "True",
        },
        "pr": {
            "title": "Check the referenced name's type in _is_reference()",
            "description": "A reference's value is a string.",
        },
    },
]
