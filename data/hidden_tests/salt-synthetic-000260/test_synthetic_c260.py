"""Hidden evaluation tests for a SYNTHETIC dataset example. Not upstream Salt code."""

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
