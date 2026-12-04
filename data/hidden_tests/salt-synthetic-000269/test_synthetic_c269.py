"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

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
