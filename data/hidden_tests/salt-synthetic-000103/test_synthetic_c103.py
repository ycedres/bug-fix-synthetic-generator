"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

from salt.utils.jid import format_job_instance


def test_regression_cli_kwarg_metadata_is_surfaced():
    job = {
        "fun": "state.apply",
        "arg": ["web", {"__kwarg__": True, "metadata": {"team": "ops"}}],
        "tgt": "*",
        "tgt_type": "glob",
        "user": "admin",
    }
    assert format_job_instance(job).get("Metadata") == {"team": "ops"}


def test_preservation_top_level_and_kwargs_metadata():
    assert format_job_instance({"fun": "a", "metadata": {"x": 1}})["Metadata"] == {"x": 1}
    job = {"fun": "a", "kwargs": {"metadata": {"y": 2}}}
    assert format_job_instance(job)["Metadata"] == {"y": 2}
    job = {"fun": "a", "arg": [{"metadata": {"z": 3}}]}
    assert "Metadata" not in format_job_instance(job)


def test_preservation_defaults():
    ret = format_job_instance({})
    assert ret == {
        "Function": "unknown-function",
        "Arguments": [],
        "Target": "unknown-target",
        "Target-type": "list",
        "User": "root",
    }
