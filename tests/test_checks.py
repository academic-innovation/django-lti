from django.core import checks
from django.test import override_settings

from lti_tool.middleware import LtiLaunchMiddleware


class CustomLtiLaunchMiddleware(LtiLaunchMiddleware):
    """Subclass of LtiLaunchMiddleware for testing subclass detection."""


def function_middleware(get_response):
    """Minimal function-based middleware for testing non-class entries."""

    def middleware(request):
        return get_response(request)

    return middleware


class TestLtiLaunchMiddlewareCheck:
    """Tests for the LtiLaunchMiddleware system check."""

    @override_settings(
        MIDDLEWARE=[
            "django.contrib.sessions.middleware.SessionMiddleware",
        ]
    )
    def test_missing_middleware_reports_error(self):
        errors = [
            err
            for err in checks.run_checks(tags=["lti_tool"])
            if err.id == "lti_tool.E001"
        ]
        assert len(errors) == 1
        assert isinstance(errors[0], checks.Error)
        assert "LtiLaunchMiddleware" in errors[0].msg

    @override_settings(MIDDLEWARE=[])
    def test_empty_middleware_reports_error(self):
        errors = [
            err
            for err in checks.run_checks(tags=["lti_tool"])
            if err.id == "lti_tool.E001"
        ]
        assert len(errors) == 1
        assert isinstance(errors[0], checks.Error)

    @override_settings(MIDDLEWARE=None)
    def test_none_middleware_reports_error(self):
        errors = [
            err
            for err in checks.run_checks(tags=["lti_tool"])
            if err.id == "lti_tool.E001"
        ]
        assert len(errors) == 1
        assert isinstance(errors[0], checks.Error)

    @override_settings(
        MIDDLEWARE=[
            "django.contrib.sessions.middleware.SessionMiddleware",
            "lti_tool.middleware.LtiLaunchMiddleware",
        ]
    )
    def test_present_middleware_passes(self):
        errors = checks.run_checks(tags=["lti_tool"])
        assert errors == []

    @override_settings(
        MIDDLEWARE=[
            "django.contrib.sessions.middleware.SessionMiddleware",
            f"{__name__}.CustomLtiLaunchMiddleware",
        ]
    )
    def test_subclass_middleware_passes(self):
        errors = checks.run_checks(tags=["lti_tool"])
        assert errors == []

    @override_settings(
        MIDDLEWARE=[
            f"{__name__}.function_middleware",
        ]
    )
    def test_function_middleware_without_launch_middleware_reports_error(self):
        errors = [
            err
            for err in checks.run_checks(tags=["lti_tool"])
            if err.id == "lti_tool.E001"
        ]
        assert len(errors) == 1
        assert isinstance(errors[0], checks.Error)

    @override_settings(
        MIDDLEWARE=[
            f"{__name__}.function_middleware",
            "lti_tool.middleware.LtiLaunchMiddleware",
        ]
    )
    def test_function_middleware_with_launch_middleware_passes(self):
        errors = checks.run_checks(tags=["lti_tool"])
        assert errors == []

    @override_settings(
        MIDDLEWARE=[
            "nonexistent.module.MissingMiddleware",
        ]
    )
    def test_unimportable_middleware_ignored_and_reports_error(self):
        errors = [
            err
            for err in checks.run_checks(tags=["lti_tool"])
            if err.id == "lti_tool.E001"
        ]
        assert len(errors) == 1
        assert isinstance(errors[0], checks.Error)

    @override_settings(
        MIDDLEWARE=[
            "nonexistent.module.MissingMiddleware",
            "lti_tool.middleware.LtiLaunchMiddleware",
        ]
    )
    def test_unimportable_middleware_with_launch_middleware_passes(self):
        errors = checks.run_checks(tags=["lti_tool"])
        assert errors == []

    @override_settings(
        ROOT_URLCONF=None,
        MIDDLEWARE=[
            "django.contrib.sessions.middleware.SessionMiddleware",
        ],
    )
    def test_runs_with_default_run_checks(self):
        errors = [err for err in checks.run_checks() if err.id == "lti_tool.E001"]
        assert len(errors) == 1
