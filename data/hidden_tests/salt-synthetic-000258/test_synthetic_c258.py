"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.modules.solaris_fmadm import _parse_fmadm_config

HEADER = "MODULE                   VERSION STATUS  DESCRIPTION"


def test_regression_multiword_description():
    out = HEADER + "\ncpumem-retire            1.1     active  CPU/Memory Retire Agent"
    assert _parse_fmadm_config(out)["cpumem-retire"]["description"] == "CPU/Memory Retire Agent"


def test_preservation_single_word_description():
    out = HEADER + "\nfmd-self-diagnosis       1.0     active  Diagnosis"
    ret = _parse_fmadm_config(out)
    assert dict(ret["fmd-self-diagnosis"]) == {
        "version": "1.0", "status": "active", "description": "Diagnosis",
    }
