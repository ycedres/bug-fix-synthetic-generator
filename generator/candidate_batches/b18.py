"""Batch 18: C171-C180 (pure parsing helpers in salt/modules)."""

from generator.candidate_batches import HDR

CANDIDATES = [
    # ------------------------------------------------------------------ C171
    {
        "cid": "C171",
        "family": "salt.modules.dnsutil::_to_seconds",
        "source_file": "salt/modules/dnsutil.py",
        "symbol": "_to_seconds",
        "context_symbols": ["_to_seconds"],
        "mutation_type": "wrong_constant",
        "find": '        seconds = int(timestr.replace("D", "")) * 86400\n',
        "replace": '        seconds = int(timestr.replace("D", "")) * 3600\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert 7200 == 172800$",
        "regression_tests": ["test_regression_days"],
        "preservation_tests": ["test_preservation_hours_plain_and_cap"],
        "test_source": HDR + '''
from salt.modules.dnsutil import _to_seconds


def test_regression_days():
    assert _to_seconds("2D") == 172800


def test_preservation_hours_plain_and_cap():
    assert _to_seconds("1h") == 3600
    assert _to_seconds("300") == 300
    assert _to_seconds("2W") == 604800
    assert _to_seconds("soon") == 604800
''',
        "issue": {
            "title": "dnsutil reads day-based TTLs as hours",
            "description": (
                "`salt.modules.dnsutil._to_seconds('2D')` converts a zone-file TTL "
                "to seconds. Two days come back as 7200 seconds (two hours), so "
                "SOA timers parsed from hosts files are far too short. Hour values, "
                "plain seconds and the one-week cap are handled correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.dnsutil import _to_seconds",
                ">>> _to_seconds('2D')",
            ],
            "expected_behavior": "172800",
            "actual_behavior": "7200",
        },
        "pr": {
            "title": "Use seconds per day for D suffixes",
            "description": "A day is 86400 seconds.",
        },
    },
    # ------------------------------------------------------------------ C172
    {
        "cid": "C172",
        "family": "salt.modules.disk::_clean_flags",
        "source_file": "salt/modules/disk.py",
        "symbol": "_clean_flags",
        "context_symbols": ["_clean_flags"],
        "mutation_type": "wrong_assignment",
        "find": "            flags += flag\n",
        "replace": "            flags = flag\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 'T' == 'hT'$",
        "regression_tests": ["test_regression_several_flags_kept"],
        "preservation_tests": ["test_preservation_none_single_and_invalid"],
        "test_source": HDR + '''
import pytest

from salt.exceptions import CommandExecutionError
from salt.modules.disk import _clean_flags


def test_regression_several_flags_kept():
    assert _clean_flags("hT", "disk.usage") == "hT"


def test_preservation_none_single_and_invalid():
    assert _clean_flags(None, "disk.usage") == ""
    assert _clean_flags("i", "disk.inodeusage") == "i"
    with pytest.raises(CommandExecutionError):
        _clean_flags("hz", "disk.usage")
''',
        "issue": {
            "title": "disk.usage keeps only the last df flag",
            "description": (
                "`salt.modules.disk._clean_flags('hT', 'disk.usage')` validates the "
                "flags passed to `df`. It returns `'T'`, so `disk.usage args=hT` "
                "runs `df -T` without human-readable sizes. A single flag, no "
                "flags and invalid flags are handled correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.disk import _clean_flags",
                ">>> _clean_flags('hT', 'disk.usage')",
            ],
            "expected_behavior": "'hT'",
            "actual_behavior": "'T'",
        },
        "pr": {
            "title": "Accumulate allowed flags in _clean_flags()",
            "description": "Keep every allowed flag, in order.",
        },
    },
    # ------------------------------------------------------------------ C173
    {
        "cid": "C173",
        "family": "salt.modules.kmod::_strip_module_name",
        "source_file": "salt/modules/kmod.py",
        "symbol": "_strip_module_name",
        "context_symbols": ["_strip_module_name"],
        "mutation_type": "wrong_index",
        "find": "    return mod.split()[0]\n",
        "replace": "    return mod.split()[-1]\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert 'miimon=1000' == 'bonding'$",
        "regression_tests": ["test_regression_options_stripped"],
        "preservation_tests": ["test_preservation_bare_and_blank"],
        "test_source": HDR + '''
from salt.modules.kmod import _strip_module_name


def test_regression_options_stripped():
    assert _strip_module_name("bonding mode=4 miimon=1000") == "bonding"


def test_preservation_bare_and_blank():
    assert _strip_module_name("loop") == "loop"
    assert _strip_module_name("  ") is False
''',
        "issue": {
            "title": "kmod reads the last option as the module name",
            "description": (
                "Lines in `/etc/modules` may carry options, as in "
                "`bonding mode=4 miimon=1000`. `salt.modules.kmod._strip_module_name()` "
                "returns `miimon=1000` for that line instead of `bonding`, so "
                "`kmod.mod_list` reports bogus modules. Lines with only a module "
                "name, and blank lines, are handled correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.kmod import _strip_module_name",
                ">>> _strip_module_name('bonding mode=4 miimon=1000')",
            ],
            "expected_behavior": "'bonding'",
            "actual_behavior": "'miimon=1000'",
        },
        "pr": {
            "title": "Take the first word as the kernel module name",
            "description": "Options follow the module name.",
        },
    },
    # ------------------------------------------------------------------ C174
    {
        "cid": "C174",
        "family": "salt.modules.logrotate::_is_logfile_token",
        "source_file": "salt/modules/logrotate.py",
        "symbol": "_is_logfile_token",
        "context_symbols": ["_is_logfile_token"],
        "mutation_type": "wrong_call",
        "find": '''    return token.startswith(("/", "~", '"', "'")) or any(c in token for c in "*?[")\n''',
        "replace": '''    return token.startswith(("/", "~", '"', "'")) or all(c in token for c in "*?[")\n''',
        "expected_failure": r"where False = _is_logfile_token\('\*\.log'\)",
        "regression_tests": ["test_regression_relative_glob"],
        "preservation_tests": ["test_preservation_paths_and_directives"],
        "test_source": HDR + '''
from salt.modules.logrotate import _is_logfile_token


def test_regression_relative_glob():
    assert _is_logfile_token("*.log")


def test_preservation_paths_and_directives():
    assert _is_logfile_token("/var/log/app.log")
    assert _is_logfile_token("~/logs/x.log")
    assert not _is_logfile_token("compress")
    assert not _is_logfile_token("missingok")
''',
        "issue": {
            "title": "logrotate parser misreads relative glob stanzas as directives",
            "description": (
                "`salt.modules.logrotate._is_logfile_token()` tells log-file "
                "patterns apart from global directives. A relative glob such as "
                "`*.log` is classified as a directive, so its stanza is parsed "
                "wrongly. Absolute and home-relative paths are recognised and "
                "keywords such as `compress` are not."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.logrotate import _is_logfile_token",
                ">>> _is_logfile_token('*.log')",
            ],
            "expected_behavior": "True",
            "actual_behavior": "False",
        },
        "pr": {
            "title": "Treat any glob character as a log-file pattern",
            "description": "One glob character is enough to mark a pattern.",
        },
    },
    # ------------------------------------------------------------------ C175
    {
        "cid": "C175",
        "family": "salt.modules.pkgin::_splitpkg",
        "source_file": "salt/modules/pkgin.py",
        "symbol": "_splitpkg",
        "context_symbols": ["_splitpkg"],
        "mutation_type": "wrong_call",
        "find": '        return name.split(";", 1)[0].rsplit("-", 1)\n',
        "replace": '        return name.split(";", 1)[0].split("-", 1)\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert \['py39', 'requests-2\.31nb1'\] == \['py39-requests', '2\.31nb1'\]$",
        "regression_tests": ["test_regression_hyphenated_package_name"],
        "preservation_tests": ["test_preservation_simple_and_non_package"],
        "test_source": HDR + '''
from salt.modules.pkgin import _splitpkg


def test_regression_hyphenated_package_name():
    assert _splitpkg("py39-requests-2.31nb1") == ["py39-requests", "2.31nb1"]


def test_preservation_simple_and_non_package():
    assert _splitpkg("foobar-1.0nb1") == ["foobar", "1.0nb1"]
    assert _splitpkg("vim-9.0;y") == ["vim", "9.0"]
    assert _splitpkg("No") is None
    assert _splitpkg("<") is None
''',
        "issue": {
            "title": "pkgin splits hyphenated package names at the wrong hyphen",
            "description": (
                "`salt.modules.pkgin._splitpkg('py39-requests-2.31nb1')` should "
                "return the name and version. It returns `['py39', "
                "'requests-2.31nb1']`, so packages with a hyphen in their name are "
                "listed under the wrong name. Names without a hyphen split "
                "correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.pkgin import _splitpkg",
                ">>> _splitpkg('py39-requests-2.31nb1')",
            ],
            "expected_behavior": "['py39-requests', '2.31nb1']",
            "actual_behavior": "['py39', 'requests-2.31nb1']",
        },
        "pr": {
            "title": "Split the version off at the last hyphen",
            "description": "The version is after the last hyphen.",
        },
    },
    # ------------------------------------------------------------------ C176
    {
        "cid": "C176",
        "family": "salt.modules.system::_strip_quotes",
        "source_file": "salt/modules/system.py",
        "symbol": "_strip_quotes",
        "context_symbols": ["_strip_quotes"],
        "mutation_type": "wrong_operator",
        "find": """    if str_q[0] == str_q[-1] and str_q.startswith(("'", '"')):\n""",
        "replace": """    if str_q[0] == str_q[-1] or str_q.startswith(("'", '"')):\n""",
        "expected_failure": r"""^E\s+(AssertionError: )?assert 'O' == "'OK"$""",
        "regression_tests": ["test_regression_unbalanced_quote_kept"],
        "preservation_tests": ["test_preservation_quoted_and_plain"],
        "test_source": HDR + '''
from salt.modules.system import _strip_quotes


def test_regression_unbalanced_quote_kept():
    assert _strip_quotes("'OK") == "'OK"


def test_preservation_quoted_and_plain():
    assert _strip_quotes("'Europe/Madrid'") == "Europe/Madrid"
    assert _strip_quotes('"x"') == "x"
    assert _strip_quotes("plain") == "plain"
''',
        "issue": {
            "title": "_strip_quotes() strips characters from unbalanced quoted strings",
            "description": (
                "`salt.modules.system._strip_quotes()` removes a matching pair of "
                "quotes around a value read from a config file. A value that only "
                "starts with a quote, such as `'OK`, loses its first and last "
                "characters. Balanced quotes are removed and unquoted values are "
                "kept as expected."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.system import _strip_quotes",
                ">>> _strip_quotes(\"'OK\")",
            ],
            "expected_behavior": "\"'OK\"",
            "actual_behavior": "'O'",
        },
        "pr": {
            "title": "Strip quotes only when both ends match",
            "description": "Require a quote at the start and the same character at the end.",
        },
    },
    # ------------------------------------------------------------------ C177
    {
        "cid": "C177",
        "family": "salt.modules.systemd_service::_strip_scope",
        "source_file": "salt/modules/systemd_service.py",
        "symbol": "_strip_scope",
        "context_symbols": ["_strip_scope"],
        "mutation_type": "wrong_call",
        "find": '        if not line.endswith(".scope"):\n',
        "replace": '        if not line.startswith(".scope"):\n',
        "expected_failure": r"^E\s+(AssertionError: )?assert 'Running scope as unit: run-r1\.scope\\nFailed to start nginx\.service' == 'Failed to start nginx\.service'$",
        "regression_tests": ["test_regression_scope_line_removed"],
        "preservation_tests": ["test_preservation_plain_messages"],
        "test_source": HDR + '''
from salt.modules.systemd_service import _strip_scope


def test_regression_scope_line_removed():
    msg = "Running scope as unit: run-r1.scope\\nFailed to start nginx.service"
    assert _strip_scope(msg) == "Failed to start nginx.service"


def test_preservation_plain_messages():
    assert _strip_scope("Unit foo.service not found.\\n") == "Unit foo.service not found."
    assert _strip_scope("") == ""
''',
        "issue": {
            "title": "systemd error messages still include the 'Running scope' line",
            "description": (
                "When a systemctl command runs with `--scope`, "
                "`salt.modules.systemd_service._strip_scope()` should remove the "
                "`Running scope as unit: ...scope` line from stderr before the error "
                "is raised. The line stays in the message. Other stderr text is "
                "passed through and stripped of surrounding whitespace."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.systemd_service import _strip_scope",
                ">>> _strip_scope('Running scope as unit: run-r1.scope\\nFailed to start nginx.service')",
            ],
            "expected_behavior": "'Failed to start nginx.service'",
            "actual_behavior": "'Running scope as unit: run-r1.scope\\nFailed to start nginx.service'",
        },
        "pr": {
            "title": "Drop lines naming the scope unit in _strip_scope()",
            "description": "The scope line ends with the unit name.",
        },
    },
    # ------------------------------------------------------------------ C178
    {
        "cid": "C178",
        "family": "salt.modules.aptpkg::_parse_selections",
        "source_file": "salt/modules/aptpkg.py",
        "symbol": "_parse_selections",
        "context_symbols": ["_parse_selections"],
        "mutation_type": "wrong_variable",
        "find": "            if _state in ret:\n",
        "replace": "            if _pkg in ret:\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \{'install': \['nano'\]\} == \{'install': \['vim', 'nano'\]\}$",
        "regression_tests": ["test_regression_same_state_accumulates"],
        "preservation_tests": ["test_preservation_distinct_states_and_list_input"],
        "test_source": HDR + '''
from salt.modules.aptpkg import _parse_selections


def test_regression_same_state_accumulates():
    assert _parse_selections("vim install\\nnano install\\n") == {"install": ["vim", "nano"]}


def test_preservation_distinct_states_and_list_input():
    assert _parse_selections("vim install\\nnano hold") == {"install": ["vim"], "hold": ["nano"]}
    assert _parse_selections(["curl deinstall", ""]) == {"deinstall": ["curl"]}
''',
        "issue": {
            "title": "pkg.get_selections lists only one package per state",
            "description": (
                "`salt.modules.aptpkg._parse_selections()` groups `dpkg "
                "--get-selections` output by state. With two packages in state "
                "`install`, only the last one is listed. Packages in different "
                "states, and list input, are grouped correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.aptpkg import _parse_selections",
                ">>> _parse_selections('vim install\\nnano install\\n')",
            ],
            "expected_behavior": "{'install': ['vim', 'nano']}",
            "actual_behavior": "{'install': ['nano']}",
        },
        "pr": {
            "title": "Group selections by state",
            "description": "Append to the state's list when the state was already seen.",
        },
    },
    # ------------------------------------------------------------------ C179
    {
        "cid": "C179",
        "family": "salt.modules.grub_legacy::_parse_line",
        "source_file": "salt/modules/grub_legacy.py",
        "symbol": "_parse_line",
        "context_symbols": ["_parse_line"],
        "mutation_type": "wrong_index",
        "find": "    key = parts.pop(0)\n",
        "replace": "    key = parts.pop()\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \('quiet', 'kernel /vmlinuz ro'\) == \('kernel', '/vmlinuz ro quiet'\)$",
        "regression_tests": ["test_regression_key_is_first_word"],
        "preservation_tests": ["test_preservation_single_word"],
        "test_source": HDR + '''
from salt.modules.grub_legacy import _parse_line


def test_regression_key_is_first_word():
    assert _parse_line("kernel /vmlinuz ro quiet") == ("kernel", "/vmlinuz ro quiet")


def test_preservation_single_word():
    assert _parse_line("hiddenmenu") == ("hiddenmenu", "")
''',
        "issue": {
            "title": "grub.conf parsing swaps the directive and its last argument",
            "description": (
                "`salt.modules.grub_legacy._parse_line('kernel /vmlinuz ro quiet')` "
                "returns `('quiet', 'kernel /vmlinuz ro')`, so `grub.conf` reports "
                "a `quiet` directive. Directives without arguments, such as "
                "`hiddenmenu`, are parsed correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.grub_legacy import _parse_line",
                ">>> _parse_line('kernel /vmlinuz ro quiet')",
            ],
            "expected_behavior": "('kernel', '/vmlinuz ro quiet')",
            "actual_behavior": "('quiet', 'kernel /vmlinuz ro')",
        },
        "pr": {
            "title": "Use the first word as the grub directive",
            "description": "The directive name comes first on the line.",
        },
    },
    # ------------------------------------------------------------------ C180
    {
        "cid": "C180",
        "family": "salt.modules.debconfmod::_unpack_lines",
        "source_file": "salt/modules/debconfmod.py",
        "symbol": "_unpack_lines",
        "context_symbols": ["_unpack_lines"],
        "mutation_type": "missing_condition",
        "find": r'''        "^(?P<package>[^#]\\S+)[\t ]+"''' + "\n",
        "replace": r'''        "^(?P<package>\\S+)[\t ]+"''' + "\n",
        "expected_failure": r"^E\s+(AssertionError: )?assert \[\('#', 'Do', 'you', 'agree\?'\), \('tzdata', 'tzdata/Areas', 'select', 'Europe'\)\] == \[\('tzdata', 'tzdata/Areas', 'select', 'Europe'\)\]$",
        "regression_tests": ["test_regression_comment_lines_skipped"],
        "preservation_tests": ["test_preservation_selection_lines"],
        "test_source": HDR + '''
from salt.modules.debconfmod import _unpack_lines


def test_regression_comment_lines_skipped():
    out = "# Do you agree?\\ntzdata\\ttzdata/Areas\\tselect\\tEurope\\n"
    assert _unpack_lines(out) == [("tzdata", "tzdata/Areas", "select", "Europe")]


def test_preservation_selection_lines():
    out = "tzdata\\ttzdata/Areas\\tselect\\tEurope\\nlocales locales/default select en_US.UTF-8\\n"
    assert _unpack_lines(out) == [
        ("tzdata", "tzdata/Areas", "select", "Europe"),
        ("locales", "locales/default", "select", "en_US.UTF-8"),
    ]
''',
        "issue": {
            "title": "debconf.get_selections returns comment lines as selections",
            "description": (
                "`debconf-get-selections` prints a comment line before each "
                "question. `salt.modules.debconfmod._unpack_lines()` returns those "
                "comments as selections, e.g. `('#', 'Do', 'you', 'agree?')`. "
                "Real selection lines are parsed correctly."
            ),
            "steps_to_reproduce": [
                ">>> from salt.modules.debconfmod import _unpack_lines",
                ">>> _unpack_lines('# Do you agree?\\ntzdata\\ttzdata/Areas\\tselect\\tEurope\\n')",
            ],
            "expected_behavior": "[('tzdata', 'tzdata/Areas', 'select', 'Europe')]",
            "actual_behavior": "[('#', 'Do', 'you', 'agree?'), ('tzdata', 'tzdata/Areas', 'select', 'Europe')]",
        },
        "pr": {
            "title": "Skip comment lines in _unpack_lines()",
            "description": "A package name does not start with '#'.",
        },
    },
]
