from django.core.checks import Error, run_checks

import pytest

from lti_tool.middleware import LtiLaunchMiddleware

LAUNCH_MIDDLEWARE = "lti_tool.middleware.LtiLaunchMiddleware"
EMBED_MIDDLEWARE = "lti_tool.middleware.LtiEmbedMiddleware"


class CustomLaunchMiddleware(LtiLaunchMiddleware):
    pass


@pytest.fixture(autouse=True)
def disable_url_checks(settings):
    # The test URLconf uses CSP decorators that require Django 6.0.
    settings.ROOT_URLCONF = None


@pytest.mark.parametrize(
    "middleware",
    [
        [EMBED_MIDDLEWARE],
        [EMBED_MIDDLEWARE, LAUNCH_MIDDLEWARE],
    ],
    ids=["missing", "wrong-order"],
)
def test_embed_middleware_requires_earlier_launch_middleware(settings, middleware):
    settings.MIDDLEWARE = middleware

    errors = [error for error in run_checks() if error.id == "lti_tool.E001"]

    assert len(errors) == 1
    assert isinstance(errors[0], Error)
    assert LAUNCH_MIDDLEWARE in errors[0].hint


@pytest.mark.parametrize(
    "middleware",
    [
        [],
        [LAUNCH_MIDDLEWARE, EMBED_MIDDLEWARE],
        [f"{__name__}.CustomLaunchMiddleware", EMBED_MIDDLEWARE],
    ],
    ids=["embedding-disabled", "correct-order", "launch-subclass"],
)
def test_embed_middleware_accepts_valid_configuration(settings, middleware):
    settings.MIDDLEWARE = middleware

    assert not any(error.id == "lti_tool.E001" for error in run_checks())
