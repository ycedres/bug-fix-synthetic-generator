"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.beacons.btmp import _validate_time_range


def test_regression_string_range_rejected():
    status, msg = _validate_time_range("start 9am end 5pm", True, "")
    assert status is False
    assert msg == "The time_range parameter for btmp beacon must be a dictionary."


def test_preservation_empty_valid_and_incomplete():
    assert _validate_time_range({}, True, "ok") == (True, "ok")
    assert _validate_time_range({"start": "8am", "end": "5pm"}, True, "ok") == (True, "ok")
    status, msg = _validate_time_range({"start": "8am"}, True, "")
    assert status is False
    assert "start & end" in msg
