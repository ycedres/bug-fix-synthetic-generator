"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.virt import _format_pci_address


def test_regression_slot_prefix_removed():
    node = {"domain": "0x0000", "bus": "0x00", "slot": "0x1f", "function": "0x2"}
    assert _format_pci_address(node) == "0000:00:1f.2"


def test_preservation_unprefixed_values():
    node = {"domain": "0000", "bus": "03", "slot": "00", "function": "0"}
    assert _format_pci_address(node) == "0000:03:00.0"
