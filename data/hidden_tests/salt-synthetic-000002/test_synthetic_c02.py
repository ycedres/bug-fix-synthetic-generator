"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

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
